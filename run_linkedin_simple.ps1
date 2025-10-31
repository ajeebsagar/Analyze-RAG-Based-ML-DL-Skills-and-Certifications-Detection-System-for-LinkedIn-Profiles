# PowerShell script to run LinkedIn ML/DL Skills Analyzer

Write-Host "LinkedIn ML/DL Skills Analyzer" -ForegroundColor Green
Write-Host "==================================================" -ForegroundColor Green

# Set Groq API key
$env:GROQ_API_KEY = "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"
$env:LINKEDIN_EMAIL = "sriganesh957061@gmail.com"

Write-Host "Groq API key and LinkedIn email set successfully!" -ForegroundColor Green

# Get LinkedIn password
Write-Host ""
Write-Host "LinkedIn Password Setup" -ForegroundColor Yellow
Write-Host "==========================================" -ForegroundColor Yellow
Write-Host "Email: sriganesh957061@gmail.com" -ForegroundColor Cyan

$password = Read-Host "Enter your LinkedIn password" -AsSecureString
$BSTR = [System.Runtime.InteropServices.Marshal]::SecureStringToBSTR($password)
$plainPassword = [System.Runtime.InteropServices.Marshal]::PtrToStringAuto($BSTR)

if ($plainPassword) {
    $env:LINKEDIN_PASSWORD = $plainPassword
    Write-Host "Password set successfully!" -ForegroundColor Green
    
    # Ask user what to do
    Write-Host ""
    Write-Host "What would you like to do?" -ForegroundColor Yellow
    Write-Host "1. Run demo with sample data (safe)" -ForegroundColor White
    Write-Host "2. Run real LinkedIn analysis (requires password)" -ForegroundColor White
    Write-Host "3. Exit" -ForegroundColor White
    
    $choice = Read-Host "Enter your choice (1-3)"
    
    switch ($choice) {
        "1" {
            Write-Host ""
            Write-Host "Running demo..." -ForegroundColor Green
            python demo.py
        }
        "2" {
            Write-Host ""
            Write-Host "Running real LinkedIn analysis..." -ForegroundColor Green
            python main.py jsr.csv --max-profiles 5
        }
        "3" {
            Write-Host "Goodbye!" -ForegroundColor Green
        }
        default {
            Write-Host "Invalid choice!" -ForegroundColor Red
        }
    }
} else {
    Write-Host "Password cannot be empty!" -ForegroundColor Red
}

Write-Host ""
Write-Host "Press Enter to continue..." -ForegroundColor Gray
Read-Host
