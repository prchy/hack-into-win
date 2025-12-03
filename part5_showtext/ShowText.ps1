# Načtení potřebných .NET knihoven pro GUI
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

# --- KONFIGURACE ---
$zprava = "⚠️ SYSTEM MAINTENANCE: RESTART IN 15 MIN"
$velikostPisma = 14
$pruhlednost = 0.6  # 0.0 = neviditelné, 1.0 = plně viditelné (0.6 je tak akorát "ghost")
$barvaTextu = [System.Drawing.Color]::LightGray
$barvaPozadi = [System.Drawing.Color]::Black
$dobaZobrazeniSec = 10 # Jak dlouho bude okno viset (0 = napořád, dokud se na něj neklikne)

# --- VYTVOŘENÍ FORMULÁŘE ---
$form = New-Object System.Windows.Forms.Form
$form.Text = "OverlayNotification"
$form.TopMost = $true            # Always-on-top
$form.FormBorderStyle = "None"   # Žádné rámečky ani křížek
$form.Opacity = $pruhlednost
$form.BackColor = $barvaPozadi
$form.StartPosition = "Manual"   # Pozici určíme ručně
$form.ShowInTaskbar = $false     # Nebude strašit na liště

# --- VYTVOŘENÍ TEXTU (LABEL) ---
$label = New-Object System.Windows.Forms.Label
$label.Text = $zprava
$label.Font = New-Object System.Drawing.Font("Segoe UI", $velikostPisma, [System.Drawing.FontStyle]::Bold)
$label.ForeColor = $barvaTextu
$label.AutoSize = $true
$label.TextAlign = "MiddleCenter"

# Přidání labelu do formu
$form.Controls.Add($label)

# --- POZICOVÁNÍ A LOGIKA ---
# Nejdřív musíme form "přednačíst", abychom znali jeho reálnou velikost podle textu
$form.Add_Load({
    # Zarovnání labelu na střed okna
    $label.Location = New-Object System.Drawing.Point(10, 5)
    
    # Nastavení velikosti okna podle velikosti textu + padding
    $form.Width = $label.Width + 20
    $form.Height = $label.Height + 10

    # Výpočet pozice: Střed obrazovky, nahoře
    $screen = [System.Windows.Forms.Screen]::PrimaryScreen
    $screenWidth = $screen.Bounds.Width
    $left = ($screenWidth - $form.Width) / 2
    $top = 0 # Úplně nahoře
    
    $form.Location = New-Object System.Drawing.Point($left, $top)
})

# --- EVENTY (Kliknutí zavře okno) ---
$clickAction = { $form.Close() }
$form.Add_Click($clickAction)
$label.Add_Click($clickAction)

# --- ČASOVAČ (Volitelné auto-zavření) ---
if ($dobaZobrazeniSec -gt 0) {
    $timer = New-Object System.Windows.Forms.Timer
    $timer.Interval = $dobaZobrazeniSec * 1000
    $timer.Add_Tick({
        $form.Close()
        $timer.Stop()
    })
    $timer.Start()
}

# --- SPUŠTĚNÍ ---
[void]$form.ShowDialog()