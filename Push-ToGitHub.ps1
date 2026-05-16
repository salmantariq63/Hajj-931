# Creates a GitHub repo from this folder and pushes main. Run `gh auth login` first.
param(
    [string]$RepoName = "hajj-931"
)

$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot

cmd /c "gh auth status >nul 2>nul"
if ($LASTEXITCODE -ne 0) {
    Write-Host "Not logged in. Run: gh auth login" -ForegroundColor Yellow
    exit 1
}

if (git remote get-url origin 2>$null) {
    Write-Host "Remote 'origin' already exists:" (git remote get-url origin)
    Write-Host "Pushing..."
    git push -u origin main
    exit $LASTEXITCODE
}

gh repo create $RepoName --private --source=. --remote=origin --push `
    --description "Hajj 931 registrant search (Streamlit)"

if ($LASTEXITCODE -eq 0) {
    $url = gh repo view --json url -q .url 2>$null
    if ($url) { Write-Host "Repository: $url" -ForegroundColor Green }
}
