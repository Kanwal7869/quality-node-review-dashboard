# One-time: gh auth login
# Then run: .\scripts\publish-to-github.ps1

$ErrorActionPreference = "Stop"
$gh = "$env:USERPROFILE\.local\bin\gh.exe"
if (-not (Test-Path $gh)) { $gh = "gh" }

$repoRoot = Split-Path $PSScriptRoot -Parent

Set-Location $repoRoot

& $gh auth status
if ($LASTEXITCODE -ne 0) {
  Write-Host "Run: gh auth login"
  exit 1
}

$name = "quality-node-review-dashboard"
$remote = (& $gh repo view $name --json url -q .url 2>$null)
if (-not $remote) {
  & $gh repo create $name --public --description "Quality Node manual review dashboard (34 Google Docs)" --source=. --remote=origin
} else {
  git remote get-url origin 2>$null
  if ($LASTEXITCODE -ne 0) { git remote add origin "https://github.com/$((& $gh api user -q .login))/$name.git" }
}

git push -u origin main

Write-Host ""
Write-Host "Enable Pages: GitHub repo -> Settings -> Pages -> Build: GitHub Actions"
Write-Host "Or push already triggers .github/workflows/pages.yml on main."