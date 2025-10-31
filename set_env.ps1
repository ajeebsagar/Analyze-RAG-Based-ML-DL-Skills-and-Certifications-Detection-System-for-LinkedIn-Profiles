# PowerShell script to set environment variables for LinkedIn ML/DL Skills Analyzer

# Set Groq API key
$env:GROQ_API_KEY = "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"

# Set LinkedIn credentials
$env:LINKEDIN_EMAIL = "ajeebsagar1@gmail.com"
$env:LINKEDIN_PASSWORD = "your_linkedin_password_here"

# Display the set environment variables
Write-Host "✅ Environment variables set successfully!" -ForegroundColor Green
Write-Host "🔑 GROQ_API_KEY: $env:GROQ_API_KEY" -ForegroundColor Yellow
Write-Host "📧 LINKEDIN_EMAIL: $env:LINKEDIN_EMAIL" -ForegroundColor Yellow
Write-Host "🔒 LINKEDIN_PASSWORD: $env:LINKEDIN_PASSWORD" -ForegroundColor Yellow

Write-Host "`n🚀 Now you can run the demo with Groq LLM support!" -ForegroundColor Green
Write-Host "   python demo.py" -ForegroundColor Cyan

# Keep the environment variables active for the current session
Write-Host "`n💡 Note: These environment variables are only active for this PowerShell session." -ForegroundColor Blue
Write-Host "   To make them permanent, add them to your PowerShell profile or use the .env file." -ForegroundColor Blue
