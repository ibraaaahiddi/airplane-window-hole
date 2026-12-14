$ErrorActionPreference = "Continue"
$root = "$env:USERPROFILE\kaggle-video\explainer3d-src"
$b = "$env:USERPROFILE\kaggle-video\blender\blender-4.5.9-windows-x64\blender.exe"
Set-Location $root

$env:KIT_ENGINE   = "CYCLES"
$env:KIT_SAMPLES  = "32"
$env:KIT_PNG      = "1"
$env:KIT_DENOISE  = "0"
$env:KIT_ADAPT    = "0.05"
$env:KIT_BOUNCES  = "6"
$env:KIT_TBOUNCES = "8"

$log = Join-Path $root "render.log"
"RUN START $(Get-Date -Format o)" | Out-File -Append -Encoding utf8 $log

foreach ($s in @("sun", "prism", "molecules", "sunset")) {
    "SHOT START $s $(Get-Date -Format o)" | Out-File -Append -Encoding utf8 $log
    & $b -b -P "blender\render.py" -- --short sky-blue --shot $s --percent 100 *>> $log
    "SHOT END $s exit=$LASTEXITCODE $(Get-Date -Format o)" | Out-File -Append -Encoding utf8 $log
}

"RUN DONE $(Get-Date -Format o)" | Out-File -Append -Encoding utf8 $log
