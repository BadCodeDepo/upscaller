# Publish to GitHub - Quick Commands

## Step 1: Create Repository on GitHub

1. Go to: **https://github.com/new**
2. Repository name: `upscaller` (or your choice)
3. Description: `AI-powered image upscaler using RealESRGAN, BSRGAN, and SwinIR with GPU acceleration`
4. Set to **Public**
5. **DO NOT** check "Initialize with README"
6. Click **Create repository**

## Step 2: Run These Commands

**Replace `YOUR_USERNAME` with your GitHub username and `REPO_NAME` with your repository name:**

```powershell
# Update pyproject.toml (replace YOUR_USERNAME)
(Get-Content pyproject.toml) -replace 'YOUR_USERNAME', 'YOUR_GITHUB_USERNAME' | Set-Content pyproject.toml

# Add remote
git remote add origin https://github.com/YOUR_USERNAME/REPO_NAME.git

# Rename branch to main
git branch -M main

# Push to GitHub
git push -u origin main
```

## Example (if your username is "johndoe" and repo is "upscaller"):

```powershell
(Get-Content pyproject.toml) -replace 'YOUR_USERNAME', 'johndoe' | Set-Content pyproject.toml
git remote add origin https://github.com/johndoe/upscaller.git
git branch -M main
git push -u origin main
```

## After Publishing

1. Visit your repository on GitHub
2. Go to Settings → Topics
3. Add these topics: `image-upscaling`, `super-resolution`, `real-esrgan`, `streamlit`, `pytorch`, `cuda`, `gpu-acceleration`, `python`
4. Verify README displays correctly

---

**Need help?** If you get authentication errors, you may need to:
- Use a Personal Access Token instead of password
- Set up SSH keys
- Use GitHub Desktop
