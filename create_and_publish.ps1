# Script to create GitHub repository and publish
param(
    [Parameter(Mandatory=$false)]
    [string]$GitHubUsername = "RobertConley",
    
    [Parameter(Mandatory=$false)]
    [string]$RepoName = "upscaller"
)

Write-Host "========================================" -ForegroundColor Cyan
Write-Host "GitHub Repository Creation & Publishing" -ForegroundColor Cyan
Write-Host "========================================" -ForegroundColor Cyan
Write-Host ""

# Check if repository exists
Write-Host "Checking if repository exists..." -ForegroundColor Yellow
$repoUrl = "https://github.com/$GitHubUsername/$RepoName"
$response = Invoke-WebRequest -Uri $repoUrl -Method Head -ErrorAction SilentlyContinue

if ($response.StatusCode -eq 200) {
    Write-Host "✓ Repository already exists!" -ForegroundColor Green
} else {
    Write-Host "Repository does not exist. Please create it:" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "1. Go to: https://github.com/new" -ForegroundColor Cyan
    Write-Host "2. Repository name: $RepoName" -ForegroundColor White
    Write-Host "3. Description: AI-powered image and video upscaler using RealESRGAN, BSRGAN, SwinIR, and BasicVSR++" -ForegroundColor White
    Write-Host "4. Set to PUBLIC" -ForegroundColor White
    Write-Host "5. DO NOT check 'Initialize with README'" -ForegroundColor White
    Write-Host "6. Click 'Create repository'" -ForegroundColor White
    Write-Host ""
    $continue = Read-Host "Press Enter after you've created the repository, or type 'skip' to exit"
    
    if ($continue -eq 'skip') {
        Write-Host "Exiting. Run this script again after creating the repository." -ForegroundColor Yellow
        exit 0
    }
}

# Verify remote
Write-Host ""
Write-Host "Verifying git remote..." -ForegroundColor Yellow
$remote = git remote get-url origin 2>$null
if ($remote) {
    Write-Host "✓ Remote configured: $remote" -ForegroundColor Green
} else {
    Write-Host "Adding remote..." -ForegroundColor Yellow
    git remote add origin "https://github.com/$GitHubUsername/$RepoName.git"
    Write-Host "✓ Remote added" -ForegroundColor Green
}

# Push to GitHub
Write-Host ""
Write-Host "Pushing to GitHub..." -ForegroundColor Yellow
Write-Host "You may be prompted for credentials." -ForegroundColor Cyan
Write-Host ""

git push -u origin main

if ($LASTEXITCODE -eq 0) {
    Write-Host ""
    Write-Host "========================================" -ForegroundColor Green
    Write-Host "✓ Successfully published to GitHub!" -ForegroundColor Green
    Write-Host "========================================" -ForegroundColor Green
    Write-Host ""
    Write-Host "Repository: $repoUrl" -ForegroundColor Cyan
    Write-Host ""
    Write-Host "Next steps:" -ForegroundColor Yellow
    Write-Host "1. Visit your repository" -ForegroundColor White
    Write-Host "2. Go to Settings → Topics" -ForegroundColor White
    Write-Host "3. Add topics: image-upscaling, super-resolution, real-esrgan, streamlit, pytorch, cuda, gpu-acceleration, python, video-upscaling, basicvsr" -ForegroundColor White
} else {
    Write-Host ""
    Write-Host "Push failed. Common issues:" -ForegroundColor Red
    Write-Host "1. Repository doesn't exist - create it at https://github.com/new" -ForegroundColor Yellow
    Write-Host "2. Authentication required - use Personal Access Token" -ForegroundColor Yellow
    Write-Host "3. Wrong credentials - check your GitHub username" -ForegroundColor Yellow
    Write-Host ""
    Write-Host "You can also push manually:" -ForegroundColor Cyan
    Write-Host "  git push -u origin main" -ForegroundColor White
}
