Param(
    [string]$Python = "python"
)

Write-Host "Creating virtual environment using: $Python"
& $Python -m venv venv

Write-Host "Activating venv and installing dependencies..."
try {
    # Attempt to run the activation script for the current session
    .\venv\Scripts\Activate.ps1
} catch {
    Write-Host "Activation script cannot be run in this session. You can activate manually: .\\venv\\Scripts\\Activate.ps1"
}

pip install --upgrade pip
pip install -r requirements.txt

Write-Host "Done. Activate with: .\\venv\\Scripts\\Activate.ps1"
