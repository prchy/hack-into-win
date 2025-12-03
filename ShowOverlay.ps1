# Overlay script s parametrem pro zprávu
param(
    [string]$Message = "⚠️ SYSTEM MAINTENANCE",
    [int]$FontSize = 14,
    [double]$Opacity = 0.8,
    [int]$DisplaySeconds = 10
)

Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

$form = New-Object System.Windows.Forms.Form
$form.Text = "Alert"
$form.TopMost = $true
$form.FormBorderStyle = "None"
$form.Opacity = $Opacity
$form.BackColor = [System.Drawing.Color]::DarkRed
$form.StartPosition = "Manual"
$form.ShowInTaskbar = $false

$label = New-Object System.Windows.Forms.Label
$label.Text = $Message
$label.Font = New-Object System.Drawing.Font("Segoe UI", $FontSize, [System.Drawing.FontStyle]::Bold)
$label.ForeColor = [System.Drawing.Color]::White
$label.AutoSize = $true
$label.TextAlign = "MiddleCenter"

$form.Controls.Add($label)

$form.Add_Load({
    $label.Location = New-Object System.Drawing.Point(10, 5)
    $form.Width = $label.Width + 20
    $form.Height = $label.Height + 10
    
    $screen = [System.Windows.Forms.Screen]::PrimaryScreen
    $screenWidth = $screen.Bounds.Width
    $left = ($screenWidth - $form.Width) / 2
    $top = 20
    
    $form.Location = New-Object System.Drawing.Point($left, $top)
})

$clickAction = { $form.Close() }
$form.Add_Click($clickAction)
$label.Add_Click($clickAction)

if ($DisplaySeconds -gt 0) {
    $timer = New-Object System.Windows.Forms.Timer
    $timer.Interval = $DisplaySeconds * 1000
    $timer.Add_Tick({
        $form.Close()
        $timer.Stop()
    })
    $timer.Start()
}

[void]$form.ShowDialog()
