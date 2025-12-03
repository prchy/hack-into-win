# Jak to nasadit (Krok za krokem)
## Příprava:

Vytvoř složku C:\Management.

Ulož první skript jako C:\Management\server.ps1.

## Firewall:

Protože používáš port 443 (HTTPS), musíš ho na serveru povolit pro příchozí spojení, pokud tam neběží IIS.


New-NetFirewallRule -DisplayName "Allow PoshRemote 443" -Direction Inbound -LocalPort 443 -Protocol TCP -Action Allow

## Instalace:

Spusť install_service.ps1 jako Administrator.

## Ověření:

Otevři Task Manager -> Services, najdi "PoshRemoteMgmt" a ověř, že běží.

**Otevři CMD a napiš netstat -an | find "443". Měl bys vidět stav LISTENING.**

## Jak se připojit (Client Side)
Z jakéhokoliv jiného počítače (nebo pro test z téhož přes Putty/Telnet/Netcat):

### Pomocí PowerShellu:

$client = [System.Net.Sockets.TcpClient]::new("IP_ADRESA_SERVERU", 443)
$stream = $client.GetStream()
$writer = [System.IO.StreamWriter]::new($stream)
$reader = [System.IO.StreamReader]::new($stream)
$writer.AutoFlush = $true

# Přečti uvítání
Write-Host $reader.ReadLine()

# Pošli příkaz
$writer.WriteLine("Get-Service | Where-Object Status -eq 'Running' | Select -First 5")

# Čti odpověď
while($stream.DataAvailable -or $client.Connected) {
    $line = $reader.ReadLine()
    if ($line -eq "--- KONEC VYSTUPU ---") { break }
    Write-Host $line
}```