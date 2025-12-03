function Get-ScreenCaptureBytes {
    <#
    .SYNOPSIS
        Pořídí screenshot primárního monitoru a vrátí ho jako Byte Array (PNG).
    .DESCRIPTION
        Využívá System.Drawing a Windows.Forms. Vše probíhá v MemoryStreamu,
        nevytváří žádné soubory na disku.
    #>
    
    # 1. Načtení nutných assembly pro práci s grafikou
    Add-Type -AssemblyName System.Windows.Forms
    Add-Type -AssemblyName System.Drawing

    # 2. Zjištění rozlišení obrazovky
    $screen = [System.Windows.Forms.Screen]::PrimaryScreen
    $width  = $screen.Bounds.Width
    $height = $screen.Bounds.Height
    $left   = $screen.Bounds.X
    $top    = $screen.Bounds.Y

    # 3. Příprava bitmapy a grafického objektu
    $bitmap   = New-Object System.Drawing.Bitmap $width, $height
    $graphics = [System.Drawing.Graphics]::FromImage($bitmap)

    try {
        # 4. Samotné sejmutí obrazovky (CopyFromScreen)
        $graphics.CopyFromScreen($left, $top, 0, 0, $bitmap.Size)

        # 5. Uložení do MemoryStreamu (RAM) místo na disk
        $memoryStream = New-Object System.IO.MemoryStream
        $bitmap.Save($memoryStream, [System.Drawing.Imaging.ImageFormat]::Png)

        # 6. Převod na Byte Array pro přenos
        return $memoryStream.ToArray()
    }
    catch {
        Write-Error "Nepodařilo se pořídit screenshot: $_"
    }
    finally {
        # 7. Úklid (Dispose) je kritický, aby nedošlo k memory leaku!
        if ($graphics)     { $graphics.Dispose() }
        if ($bitmap)       { $bitmap.Dispose() }
        if ($memoryStream) { $memoryStream.Dispose() }
    }
}

function Send-ScreenCaptureTcp {
    param (
        [Parameter(Mandatory=$true)] [string]$ServerIP,
        [Parameter(Mandatory=$true)] [int]$Port,
        [Parameter(Mandatory=$true)] [byte[]]$Data
    )

    try {
        # 1. Připojení k serveru
        $tcpClient = New-Object System.Net.Sockets.TcpClient($ServerIP, $Port)
        $stream    = $tcpClient.GetStream()

        # 2. Odeslání VELIKOSTI dat (hlavička - 4 byty)
        # To je nutné, aby server věděl, kdy přestat číst.
        $dataLength = $Data.Length
        $lengthBytes = [BitConverter]::GetBytes([int]$dataLength)
        $stream.Write($lengthBytes, 0, $lengthBytes.Length)

        # 3. Odeslání SAMOTNÝCH dat (obrázku)
        $stream.Write($Data, 0, $Data.Length)
        
        Write-Host "✅ Odesláno $dataLength bytů na $ServerIP" -ForegroundColor Green
    }
    catch {
        Write-Error "Chyba při odesílání: $_"
    }
    finally {
        # Úklid spojení
        if ($stream)    { $stream.Close() }
        if ($tcpClient) { $tcpClient.Close() }
    }
}