# ===========================================
# KOMPLETNÍ SERVER SE SCREENSHOTEM - OPRAVENÁ VERZE
# ===========================================

# Screenshot funkce
function Get-ScreenCaptureBytes {
    Add-Type -AssemblyName System.Windows.Forms
    Add-Type -AssemblyName System.Drawing

    try {
        $screen = [System.Windows.Forms.Screen]::PrimaryScreen
        $width  = $screen.Bounds.Width
        $height = $screen.Bounds.Height
        $left   = $screen.Bounds.X
        $top    = $screen.Bounds.Y

        $bitmap   = New-Object System.Drawing.Bitmap($width, $height)
        $graphics = [System.Drawing.Graphics]::FromImage($bitmap)

        $graphics.CopyFromScreen($left, $top, 0, 0, $bitmap.Size)
        
        $memoryStream = New-Object System.IO.MemoryStream
        $bitmap.Save($memoryStream, [System.Drawing.Imaging.ImageFormat]::Png)
        $bytes = $memoryStream.ToArray()
        
        $graphics.Dispose()
        $bitmap.Dispose()
        $memoryStream.Dispose()
        
        return $bytes
    }
    catch {
        Write-Host "Screenshot ERROR: $_" -ForegroundColor Red
        return $null
    }
}

# TCP Server
$port = 443
$ip = [System.Net.IPAddress]::Any
$listener = [System.Net.Sockets.TcpListener]::new($ip, $port)

try {
    $listener.Start()
    Write-Host "✅ Server běží na portu $port jako $env:USERNAME" -ForegroundColor Green
}
catch {
    Write-Host "❌ Nelze spustit na portu $port: $_" -ForegroundColor Red
    Read-Host "Stiskni Enter pro ukončení"
    exit
}

# Hlavní smyčka
while ($true) {
    if ($listener.Pending()) {
        $client = $listener.AcceptTcpClient()
        $stream = $client.GetStream()
        $reader = [System.IO.StreamReader]::new($stream)
        $writer = [System.IO.StreamWriter]::new($stream)
        $writer.AutoFlush = $true

        Write-Host "[+] Nové připojení z: $($client.Client.RemoteEndPoint)" -ForegroundColor Cyan
        
        $writer.WriteLine("--- PRIPOJENO K REMOTE SERVERU ---")
        $writer.WriteLine("Current User: $env:USERNAME")
        $writer.WriteLine("Running as: $([System.Security.Principal.WindowsIdentity]::GetCurrent().Name)")
        
        while ($client.Connected) {
            try {
                $command = $reader.ReadLine()
                if ($command -eq $null) { break }
                if ($command -eq "exit") { break }

                Write-Host "[CMD] $command" -ForegroundColor Yellow

                # SPECIÁLNÍ PŘÍKAZ: screenshot
                if ($command.Trim() -eq "screenshot") {
                    $writer.WriteLine("[*] Porizuji screenshot...")
                    $imgBytes = Get-ScreenCaptureBytes
                    
                    if ($imgBytes -and $imgBytes.Length -gt 0) {
                        $writer.WriteLine("[*] Screenshot hotovy, velikost: $($imgBytes.Length) bytes")
                        $writer.WriteLine("[*] Posilam data...")
                        $writer.WriteLine("--- KONEC VYSTUPU ---")
                        $writer.Flush()
                        
                        # Počkej chvíli než klient přejde do binárního režimu
                        Start-Sleep -Milliseconds 100
                        
                        # Pošli binární data
                        $stream.Write($imgBytes, 0, $imgBytes.Length)
                        $stream.Flush()
                        
                        Write-Host "[OK] Screenshot odeslan ($($imgBytes.Length) bytes)" -ForegroundColor Green
                    } 
                    else {
                        $writer.WriteLine("[-] Chyba pri porizovani screenshotu")
                        $writer.WriteLine("    Pravdepodobne bezi pod SYSTEM uctem bez pristupu k desktopu")
                        $writer.WriteLine("    Spust server rucne v PowerShellu (ne jako service)")
                        $writer.WriteLine("--- KONEC VYSTUPU ---")
                    }
                }
                # Normální příkaz
                else {
                    try {
                        $output = Invoke-Expression $command 2>&1 | Out-String
                        $writer.WriteLine($output)
                    }
                    catch {
                        $writer.WriteLine("ERROR: $_")
                    }
                    $writer.WriteLine("--- KONEC VYSTUPU ---")
                }
            }
            catch {
                Write-Host "[!] Chyba: $_" -ForegroundColor Red
                break
            }
        }
        
        Write-Host "[-] Klient odpojen" -ForegroundColor Gray
        $client.Close()
    }
    Start-Sleep -Milliseconds 100
}
