# Nutné spustit jako Administrator!

$serviceName = "PoshRemoteMgmt"
$scriptPath = "C:\Management\server.ps1" # Uprav dle reality

# Kontrola, zda soubor existuje
if (-not (Test-Path $scriptPath)) {
    Write-Error "Soubor $scriptPath nebyl nalezen!"
    exit
}

# Vytvoření služby
# -WindowStyle Hidden: Zajistí skrytý režim
# -NonInteractive: Zabrání čekání na vstupy
$args = "-NoProfile -ExecutionPolicy Bypass -NonInteractive -WindowStyle Hidden -File ""$scriptPath"""

New-Service -Name $serviceName `
            -DisplayName "PowerShell Remote Management" `
            -BinaryPathName "powershell.exe $args" `
            -Description "Custom remote management listener on port 443" `
            -StartupType Automatic

# Nastavení restartu služby při pádu (pro robustnost)
sc.exe failure $serviceName reset= 86400 actions= restart/60000/restart/60000/restart/60000

Write-Host "Služba $serviceName byla vytvořena." -ForegroundColor Green
Write-Host "Startuji službu..."
Start-Service $serviceName