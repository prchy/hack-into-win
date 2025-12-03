# Nastavení
$Port = 5000
$Listener = New-Object System.Net.Sockets.TcpListener([System.Net.IPAddress]::Any, $Port)
$Listener.Start()

Write-Host "🎧 Naslouchám na portu $Port... (čekám na screenshot)" -ForegroundColor Cyan

while ($true) {
    if ($Listener.Pending()) {
        $Client = $Listener.AcceptTcpClient()
        $Stream = $Client.GetStream()

        # 1. Přečíst velikost (první 4 byty)
        $LengthBuffer = New-Object byte[] 4
        $BytesRead    = $Stream.Read($LengthBuffer, 0, 4)
        
        if ($BytesRead -eq 4) {
            $ImageSize = [BitConverter]::ToInt32($LengthBuffer, 0)
            Write-Host "Příchozí obrázek, velikost: $ImageSize bytů" -ForegroundColor Yellow

            # 2. Přečíst samotná data obrázku
            $ImageBuffer = New-Object byte[] $ImageSize
            $TotalRead   = 0
            
            # Musíme smyčkovat, dokud nemáme všechna data (TCP pakety chodí po kouskách)
            while ($TotalRead -lt $ImageSize) {
                $Read = $Stream.Read($ImageBuffer, $TotalRead, ($ImageSize - $TotalRead))
                if ($Read -eq 0) { break }
                $TotalRead += $Read
            }

            # 3. Uložit pro kontrolu
            [System.IO.File]::WriteAllBytes("$env:TEMP\prijaty_screen.png", $ImageBuffer)
            Write-Host "💾 Uloženo do $env:TEMP\prijaty_screen.png" -ForegroundColor Green
            # Invoke-Item "$env:TEMP\prijaty_screen.png"
        }
        $Client.Close()
    }
    Start-Sleep -Milliseconds 100
}