# Quick GitHub Publishing Script
param(
    [Parameter(Mandatory=$true)]
    [string]$GitHubUsername,
    
    [Parameter(Mandatory=$false)]
    [string]$RepoName = "upscaller"
)

Write-Host "Publishing to GitHub..." -ForegroundColor Cyan
Write-Host "Username: $GitHubUsername" -ForegroundColor White
Write-Host "Repository: $RepoName" -ForegroundColor White
Write-Host ""

# Update pyproject.toml
Write-Host "Updating pyproject.toml..." -ForegroundColor Yellow
(Get-Content pyproject.toml) -replace 'YOUR_USERNAME', $GitHubUsername | Set-Content pyproject.toml
git add pyproject.toml
git commit -m "Update repository URLs in pyproject.toml" 2>$null
Write-Host "✓ Updated pyproject.toml" -ForegroundColor Green

# Add remote
Write-Host "Adding remote..." -ForegroundColor Yellow
$remoteUrl = "https://github.com/$GitHubUsername/$RepoName.git"
git remote remove origin 2>$null
git remote add origin $remoteUrl
Write-Host "✓ Remote added: $remoteUrl" -ForegroundColor Green

# Rename branch
Write-Host "Renaming branch to main..." -ForegroundColor Yellow
git branch -M main
Write-Host "✓ Branch renamed" -ForegroundColor Green

# Push
Write-Host ""
Write-Host "Pushing to GitHub..." -ForegroundColor Yellow
Write-Host "You may be prompted for credentials." -ForegroundColor Cyan
Write-Host ""
git push -u origin main

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "✓ Successfully published!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Repository: https://github.com/$GitHubUsername/$RepoName" -ForegroundColor Cyan
} else {
    Write-Host ""
    Write-Host "Push failed. Please check:" -ForegroundColor Red
    Write-Host "1. Repository exists on GitHub" -ForegroundColor Yellow
    Write-Host "2. You have push permissions" -ForegroundColor Yellow
    Write-Host "3. Your credentials are correct" -ForegroundColor Yellow
}
