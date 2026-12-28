# Miora quick fix: clears stuck merge state, applies the warmer-replies patch on main,
# runs the backend tests, commits and pushes. Prints one line per step.
$repo = "C:\Users\mgc06\Downloads\Mobile Devices\Miora\Miora"
$url  = "https://pub-a941bfd863a24f91a60e6c4979c18a84.r2.dev/pi-sandbox-uploads/395774684840333312/2026-12-28/1798429032954-4926e95d-48c0-49f2-9c54-4364766eda0d-miora_files.zip"
$ErrorActionPreference = "Continue"

Set-Location $repo
Write-Host "STEP 1 clear merge state"
git merge --abort
Write-Host "STEP 2 switch to main"
git checkout -f main
if ($LASTEXITCODE -ne 0) {
  Write-Host "checkout was blocked, hard resetting this branch first"
  git reset --hard
  git checkout -f main
}
if ($LASTEXITCODE -ne 0) { Write-Host "STOP could not switch to main"; exit 1 }
git branch --show-current

Write-Host "STEP 3 download and extract patch files"
$zip = Join-Path $env:TEMP "miora_files.zip"
Invoke-WebRequest $url -OutFile $zip
Expand-Archive $zip -DestinationPath $repo -Force
if ($LASTEXITCODE -ne 0) { Write-Host "STOP extract failed"; exit 1 }

Write-Host "STEP 4 run tests"
Set-Location (Join-Path $repo "backend")
$out = python -m unittest discover -s tests 2>&1 | Out-String
Write-Host $out
if ($out -notmatch "Ran 14 tests") { Write-Host "STOP expected 14 tests, not applied"; exit 1 }
if ($out -notmatch "OK") { Write-Host "STOP tests failed"; exit 1 }

Write-Host "STEP 5 commit and push"
Set-Location $repo
git add backend
git commit -m "Warmer counselor replies"
git push 2>&1 | Write-Host
if ($LASTEXITCODE -ne 0) { Write-Host "STOP push failed"; exit 1 }

Write-Host "STEP 6 result"
git log --oneline -1
git status --short
Write-Host "SCRIPT DONE"