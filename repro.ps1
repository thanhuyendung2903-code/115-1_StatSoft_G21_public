# repro.ps1 - 獨立重跑並保存完整紀錄（Windows PowerShell 5.1 / 7 皆可）
# 用法：在專案根目錄開 PowerShell，執行  .\repro.ps1
# 若出現「running scripts is disabled」，先執行：Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
# 注意：Start-Transcript 在 PowerShell 5.1 不會記錄 python、Rscript 等外部程式的輸出，所以這裡改用 Tee-Object。

$root = Split-Path -Parent $MyInvocation.MyCommand.Path
Set-Location $root
New-Item -ItemType Directory -Force -Path repro_logs | Out-Null
$log = Join-Path $root ("repro_logs\repro_run_{0}.log" -f (Get-Date -Format "yyyyMMdd_HHmmss"))

function Step([string]$title, [scriptblock]$cmd) {
    "`n=== $title === ($(Get-Date -Format 'yyyy-MM-dd HH:mm:ss'))" | Tee-Object -FilePath $log -Append
    & $cmd 2>&1 | ForEach-Object { "$_" } | Tee-Object -FilePath $log -Append
}

if (Test-Path ".\.venv\Scripts\Activate.ps1") { . ".\.venv\Scripts\Activate.ps1" }

Step "位置與版本" {
    "資料夾：$root"
    "電腦：$env:COMPUTERNAME　使用者：$env:USERNAME"
    [System.Environment]::OSVersion.VersionString
    python --version
    Rscript --version
    node --version
    git rev-parse HEAD
}

Step "原始資料（SHA-256 前 16 碼，應與 README 相同）" {
    Get-ChildItem data\raw -File | Where-Object { $_.Name -ne "NOTICE.md" } | ForEach-Object {
        "{0}  {1}" -f (Get-FileHash $_.FullName -Algorithm SHA256).Hash.Substring(0,16).ToLower(), $_.Name
    }
}

Step "Python 完整流程（run_all.bat，含 pytest 與 R）" { cmd /c "run_all.bat < nul" }

Step "pytest 摘要" { python -m pytest tests -q -p no:warnings }

Step "R 檢核（R/check.R）" { Rscript R/check.R }

Step "產出檔案檢查" {
    foreach ($f in @("data\processed\daily.csv", "output\improved\brier_all.csv", "output\improved\backtest_by_source.csv",
                     "output\improved\r_vs_python.csv", "output\improved\R_sessionInfo.txt", "site\calculator.html")) {
        "{0,-45} {1}" -f $f, $(if (Test-Path $f) { "OK" } else { "缺少" })
    }
    if (Test-Path "output\improved\r_vs_python.csv") { Get-Content "output\improved\r_vs_python.csv" }
}

"`n紀錄已存到：$log" | Tee-Object -FilePath $log -Append
