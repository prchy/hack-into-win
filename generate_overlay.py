#!/usr/bin/env python3
"""
Helper script pro posílání overlay zpráv na Windows přes remote PowerShell
"""

import sys
import base64

def generate_overlay_command(message, font_size=14, opacity=0.8, seconds=10):
    """Vygeneruje PowerShell one-liner příkaz pro zobrazení overlay"""
    
    # PowerShell script jako string
    ps_script = f'''
Add-Type -AssemblyName System.Windows.Forms
Add-Type -AssemblyName System.Drawing

$form = New-Object System.Windows.Forms.Form
$form.Text = "Alert"
$form.TopMost = $true
$form.FormBorderStyle = "None"
$form.Opacity = {opacity}
$form.BackColor = [System.Drawing.Color]::DarkRed
$form.StartPosition = "Manual"
$form.ShowInTaskbar = $false

$label = New-Object System.Windows.Forms.Label
$label.Text = "{message}"
$label.Font = New-Object System.Drawing.Font("Segoe UI", {font_size}, [System.Drawing.FontStyle]::Bold)
$label.ForeColor = [System.Drawing.Color]::White
$label.AutoSize = $true
$label.TextAlign = "MiddleCenter"

$form.Controls.Add($label)

$form.Add_Load({{
    $label.Location = New-Object System.Drawing.Point(10, 5)
    $form.Width = $label.Width + 20
    $form.Height = $label.Height + 10
    
    $screen = [System.Windows.Forms.Screen]::PrimaryScreen
    $screenWidth = $screen.Bounds.Width
    $left = ($screenWidth - $form.Width) / 2
    $top = 20
    
    $form.Location = New-Object System.Drawing.Point($left, $top)
}})

$clickAction = {{ $form.Close() }}
$form.Add_Click($clickAction)
$label.Add_Click($clickAction)

$timer = New-Object System.Windows.Forms.Timer
$timer.Interval = {seconds * 1000}
$timer.Add_Tick({{
    $form.Close()
    $timer.Stop()
}})
$timer.Start()

[void]$form.ShowDialog()
'''
    
    # Odstraň extra whitespace a newlines
    ps_script = ' '.join(ps_script.split())
    
    return ps_script

def main():
    if len(sys.argv) < 2:
        print("=" * 60)
        print("  OVERLAY MESSAGE GENERATOR")
        print("=" * 60)
        print()
        print("Použití:")
        print("  python3 generate_overlay.py 'Tvoje zpráva'")
        print()
        print("Příklady:")
        print("  python3 generate_overlay.py 'You were hacked!'")
        print("  python3 generate_overlay.py 'System will restart in 5 minutes'")
        print("  python3 generate_overlay.py '⚠️ VIRUS DETECTED ⚠️'")
        print()
        print("Pak zkopíruj vygenerovaný příkaz a vlož ho do terminálu")
        print("=" * 60)
        return
    
    message = sys.argv[1]
    
    # Parametry (můžeš je upravit)
    font_size = 16
    opacity = 0.9
    seconds = 15
    
    command = generate_overlay_command(message, font_size, opacity, seconds)
    
    print("=" * 60)
    print("  ZKOPÍRUJ TENTO PŘÍKAZ DO TERMINÁLU:")
    print("=" * 60)
    print()
    print(command)
    print()
    print("=" * 60)
    print(f"📝 Zpráva: {message}")
    print(f"🔤 Velikost písma: {font_size}")
    print(f"👻 Průhlednost: {opacity}")
    print(f"⏱️  Zobrazení: {seconds} sekund")
    print("=" * 60)

if __name__ == "__main__":
    main()
