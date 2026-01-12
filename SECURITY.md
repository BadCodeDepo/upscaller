# Security Policy

## Supported Versions

We actively support the following versions with security updates:

| Version | Supported          |
| ------- | ------------------ |
| 1.0.x   | :white_check_mark: |

## Security Considerations

### No Sensitive Data Required

This application runs entirely locally on your machine:
- **No API keys needed** - All processing happens on your GPU
- **No cloud services** - Everything runs locally
- **No authentication** - Local web interface only
- **No data collection** - Images are processed locally and not transmitted

### Model Downloads

Models are downloaded from official GitHub releases:
- RealESRGAN models from: `github.com/xinntao/Real-ESRGAN`
- BSRGAN models from: `github.com/cszn/BSRGAN`
- SwinIR models from: `github.com/JingyunLiang/SwinIR`
- GFPGAN models from: `github.com/TencentARC/GFPGAN`

All downloads use HTTPS and verify checksums automatically.

### Local Processing

- Images are processed entirely on your local GPU
- No data leaves your machine
- Streamlit runs on `localhost:8501` by default
- You can configure Streamlit to bind to specific interfaces if needed

### Reporting Security Vulnerabilities

If you discover a security vulnerability, please **DO NOT** open a public issue. Instead:

1. Email security concerns to the repository maintainers
2. Include details about the vulnerability
3. Allow time for the issue to be addressed before public disclosure

### Best Practices

- Keep your dependencies updated: `pip install -r requirements.txt --upgrade`
- Use a virtual environment to isolate dependencies
- Review model downloads if you're concerned about supply chain security
- Run the application on a trusted network only

## Privacy

This application:
- Does not collect any user data
- Does not send images to external services
- Does not track usage
- Processes all data locally

Your images and processing remain completely private on your local machine.
