Write-Host "🔧 Konfiguruji LAB prostředí... moment." -ForegroundColor Cyan

# 1. Defender
Write-Host "-> Vypínám Defender..."
Set-MpPreference -DisableRealtimeMonitoring $true -ErrorAction SilentlyContinue
Set-MpPreference -DisableIOAVProtection $true -ErrorAction SilentlyContinue
Set-MpPreference -DisableScriptScanning $true -ErrorAction SilentlyContinue
Set-MpPreference -SubmitSamplesConsent 0 -ErrorAction SilentlyContinue
Set-MpPreference -MAPSReporting 0 -ErrorAction SilentlyContinue

# 2. Firewall
Write-Host "-> Vypínám Firewall..."
Set-NetFirewallProfile -Profile Domain,Public,Private -Enabled False

# 3. Logging
Write-Host "-> Vypínám PowerShell Logging..."
$logPath = "HKLM:\SOFTWARE\Policies\Microsoft\Windows\PowerShell\ScriptBlockLogging"
if (!(Test-Path $logPath)) { New-Item -Path $logPath -Force | Out-Null }
Set-ItemProperty -Path $logPath -Name "EnableScriptBlockLogging" -Value 0

# 4. Execution Policy
Write-Host "-> Povoluji skripty..."
Set-ExecutionPolicy -ExecutionPolicy Unrestricted -Force

Write-Host "✅ Hotovo. Prostředí je připraveno (a nechráněno)." -ForegroundColor Green