# Cesta: C:\Management\server.ps1
# Popis: TCP Server naslouchající na portu 443

$port = 443
$ip = [System.Net.IPAddress]::Any
$listener = [System.Net.Sockets.TcpListener]::new($ip, $port)

# Start listeneru
try {
    $listener.Start()
    Write-Host "Server naslouchá na portu $port..."
}
catch {
    Write-Error "Nelze spustit na portu $port. Běžíš jako Admin?"
    exit
}

# Hlavní smyčka serveru (nekonečná)
while ($true) {
    if ($listener.Pending()) {
        $client = $listener.AcceptTcpClient()
        $stream = $client.GetStream()
        $reader = [System.IO.StreamReader]::new($stream)
        $writer = [System.IO.StreamWriter]::new($stream)
        $writer.AutoFlush = $true

        # Uvítací zpráva
        $writer.WriteLine("--- PRIIPOJENO K REMOTE SERVERU ---")
        $writer.WriteLine("Current User: $env:USERNAME")
        
        # Smyčka pro konkrétního klienta
        while ($client.Connected) {
            try {
                # Čekání na příkaz (pokud klient nic neposílá, smyčka zde stojí)
                $command = $reader.ReadLine()

                if ($command -eq $null) { break } # Klient ukončil spojení
                if ($command -eq "exit") { break }

                # Vykonání příkazu a zachycení výstupu
                # Používáme Invoke-Expression pro spuštění stringu jako kódu
                $output = Invoke-Expression $command 2>&1 | Out-String

                # Odeslání odpovědi
                $writer.WriteLine($output)
                $writer.WriteLine("--- KONEC VYSTUPU ---")
            }
            catch {
                $writer.WriteLine("CHYBA: $_")
            }
        }
        $client.Close()
    }
    # Krátká pauza pro snížení zátěže CPU
    Start-Sleep -Milliseconds 100
}