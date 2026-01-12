# GitHub Publishing Script
# This script helps you publish your project to GitHub

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "GitHub Publishing Helper" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Get GitHub username
$githubUsername = Read-Host "Enter your GitHub username"
if ([string]::IsNullOrWhiteSpace($githubUsername)) {
    Write-Host "Error: GitHub username is required!" -ForegroundColor Red
    exit 1
}

# Get repository name
$repoName = Read-Host "Enter repository name (default: upscaller)"
if ([string]::IsNullOrWhiteSpace($repoName)) {
    $repoName = "upscaller"
}

# Confirm repository creation
Write-Host ""
Write-Host "Before proceeding, make sure you have:" -ForegroundColor Yellow
Write-Host "1. Created a repository named '$repoName' on GitHub" -ForegroundColor Yellow
Write-Host "2. Set it to Public" -ForegroundColor Yellow
Write-Host "3. NOT initialized it with README, .gitignore, or license" -ForegroundColor Yellow
Write-Host ""
$confirm = Read-Host "Have you created the repository? (y/n)"

if ($confirm -ne "y" -and $confirm -ne "Y") {
    Write-Host ""
    Write-Host "Please create the repository first:" -ForegroundColor Yellow
    Write-Host "1. Go to: https://github.com/new" -ForegroundColor Cyan
    Write-Host "2. Repository name: $repoName" -ForegroundColor Cyan
    Write-Host "3. Set to Public" -ForegroundColor Cyan
    Write-Host "4. DO NOT check 'Initialize with README'" -ForegroundColor Cyan
    Write-Host "5. Click 'Create repository'" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Then run this script again." -ForegroundColor Yellow
    exit 0
}

# Update pyproject.toml
Write-Host ""
Write-Host "Updating pyproject.toml with your GitHub username..." -ForegroundColor Green
$pyprojectPath = "pyproject.toml"
if (Test-Path $pyprojectPath) {
    $content = Get-Content $pyprojectPath -Raw
    $content = $content -replace "YOUR_USERNAME", $githubUsername
    Set-Content -Path $pyprojectPath -Value $content
    Write-Host "✓ Updated pyproject.toml" -ForegroundColor Green
}

# Add remote
Write-Host ""
Write-Host "Adding GitHub remote..." -ForegroundColor Green
$remoteUrl = "https://github.com/$githubUsername/$repoName.git"
git remote add origin $remoteUrl 2>$null
if ($LASTEXITCODE -eq 0) {
    Write-Host "✓ Remote added: $remoteUrl" -ForegroundColor Green
} else {
    # Check if remote already exists
    $existingRemote = git remote get-url origin 2>$null
    if ($existingRemote) {
        Write-Host "Remote already exists: $existingRemote" -ForegroundColor Yellow
        $update = Read-Host "Update to $remoteUrl? (y/n)"
        if ($update -eq "y" -or $update -eq "Y") {
            git remote set-url origin $remoteUrl
            Write-Host "✓ Remote updated" -ForegroundColor Green
        }
    } else {
        Write-Host "Error adding remote" -ForegroundColor Red
        exit 1
    }
}

# Rename branch to main
Write-Host ""
Write-Host "Renaming branch to 'main'..." -ForegroundColor Green
git branch -M main
Write-Host "✓ Branch renamed to main" -ForegroundColor Green

# Push to GitHub
Write-Host ""
Write-Host "Pushing to GitHub..." -ForegroundColor Green
Write-Host "This may prompt for your GitHub credentials." -ForegroundColor Yellow
Write-Host ""
git push -u origin main

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "✓ Successfully published to GitHub!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Repository URL: https://github.com/$githubUsername/$repoName" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Next steps:" -ForegroundColor Yellow
    Write-Host "1. Visit your repository on GitHub" -ForegroundColor White
    Write-Host "2. Add topics: image-upscaling, super-resolution, real-esrgan, streamlit, pytorch" -ForegroundColor White
    Write-Host "3. Verify README displays correctly" -ForegroundColor White
    Write-Host ""
} else {
    Write-Host ""
    Write-Host "Error pushing to GitHub. Please check:" -ForegroundColor Red
    Write-Host "1. Repository exists and is accessible" -ForegroundColor Yellow
    Write-Host "2. You have push permissions" -ForegroundColor Yellow
    Write-Host "3. Your GitHub credentials are correct" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "You can also push manually with:" -ForegroundColor Cyan
    Write-Host '  git push -u origin main' -ForegroundColor White
}
