import socket
import time
import os
from datetime import datetime

# 🔧 KONFIGURACE
SERVER_IP = '192.168.1.140'
SERVER_PORT = 443
RECONNECT_DELAY = 5
SCREENSHOT_DIR = 'screenshots'

# Vytvoř složku pro screenshoty
if not os.path.exists(SCREENSHOT_DIR):
    os.makedirs(SCREENSHOT_DIR)

def receive_screenshot(sock):
    """Přijímá screenshot - vylepšená verze"""
    print("📸 Přijímám screenshot...")
    
    # Fáze 1: Přečti textové zprávy až do "--- KONEC VYSTUPU ---"
    text_buffer = ""
    while True:
        try:
            chunk = sock.recv(1024).decode('utf-8', errors='ignore')
            if not chunk:
                print("⚠️ Spojení ukončeno během čtení textu")
                return False
            
            text_buffer += chunk
            print(chunk.strip())  # Zobraz co přichází
            
            if "--- KONEC VYSTUPU ---" in text_buffer:
                break
        except Exception as e:
            print(f"⚠️ Chyba při čtení textu: {e}")
            return False
    
    print("\n🔄 Textová část dokončena, čekám na binární data...")
    time.sleep(0.2)  # Krátké čekání než server začne posílat
    
    # Fáze 2: Přečti binární data (PNG obrázek)
    binary_data = b''
    sock.settimeout(0.5)  # 500ms timeout pro každý chunk
    
    consecutive_timeouts = 0
    max_timeouts = 10  # Když 10x za sebou timeout, končíme
    
    try:
        while consecutive_timeouts < max_timeouts:
            try:
                chunk = sock.recv(65536)  # Velký buffer pro rychlejší přenos
                
                if not chunk:
                    print("⚠️ Prázdný chunk, server ukončil posílání")
                    break
                
                binary_data += chunk
                consecutive_timeouts = 0  # Reset při úspěšném příjmu
                
                # Progress indikátor
                if len(binary_data) % 100000 < 65536:  # Každých ~100KB
                    print(f"📥 Přijato: {len(binary_data):,} bytes", end='\r')
                
            except socket.timeout:
                consecutive_timeouts += 1
                if len(binary_data) > 0:
                    # Máme data a timeout = pravděpodobně konec přenosu
                    break
            except Exception as e:
                print(f"\n⚠️ Chyba při příjmu: {e}")
                break
    finally:
        sock.settimeout(None)  # Vrátíme blocking režim
    
    print(f"\n📊 Celkem přijato: {len(binary_data):,} bytes")
    
    # Kontrola: PNG začína magic bytes
    if len(binary_data) > 8:
        png_header = binary_data[:8]
        expected = b'\x89PNG\r\n\x1a\n'
        if png_header != expected:
            print(f"⚠️ Varování: Data nezačínají PNG hlavičkou!")
            print(f"   Očekáváno: {expected.hex()}")
            print(f"   Dostali jsme: {png_header.hex()}")
    
    # Uložení
    if len(binary_data) > 1000:  # Alespoň 1KB
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{SCREENSHOT_DIR}/screenshot_{timestamp}.png"
        
        with open(filename, 'wb') as f:
            f.write(binary_data)
        
        # Ověření souboru
        file_size = os.path.getsize(filename)
        print(f"✅ Screenshot uložen: {filename}")
        print(f"   Velikost souboru: {file_size:,} bytes ({file_size/1024/1024:.2f} MB)")
        
        return True
    else:
        print(f"❌ Screenshot příliš malý: {len(binary_data)} bytes")
        return False

def connect_and_run():
    while True:
        try:
            print(f"⏳ Připojuji se k {SERVER_IP}:{SERVER_PORT}...")
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((SERVER_IP, SERVER_PORT))
            print("✅ PŘIPOJENO!")
            
            # Přečti uvítací zprávy
            welcome = sock.recv(4096).decode('utf-8', errors='ignore')
            print(welcome)
            
            # Hlavní smyčka pro příkazy
            while True:
                cmd = input("PS> ")
                
                if cmd.lower() in ['exit', 'quit']:
                    sock.sendall(b'exit\n')
                    break
                
                # Pošli příkaz (s newline na konci!)
                sock.sendall((cmd + '\n').encode('utf-8'))
                
                # SPECIÁLNÍ: Screenshot příkaz
                if cmd.strip().lower() == 'screenshot':
                    if not receive_screenshot(sock):
                        print("⚠️ Screenshot se nezdařil")
                    continue
                
                # Normální příkaz - čti odpověď až do "--- KONEC VYSTUPU ---"
                response = ""
                while True:
                    chunk = sock.recv(4096).decode('utf-8', errors='ignore')
                    if not chunk:
                        break
                    response += chunk
                    if "--- KONEC VYSTUPU ---" in response:
                        break
                
                # Vypiš odpověď (bez koncové značky)
                output = response.replace("--- KONEC VYSTUPU ---", "").strip()
                print(output)
            
            sock.close()
            break  # Exit byl zadán, nebudeme reconnectovat
            
        except (ConnectionRefusedError, socket.timeout, OSError) as e:
            print(f"❌ Chyba: {e}")
            print(f"🔁 Zkusím znovu za {RECONNECT_DELAY}s...")
            time.sleep(RECONNECT_DELAY)
        except KeyboardInterrupt:
            print("\n👋 Ukončuji...")
            break

if __name__ == "__main__":
    print("=" * 60)
    print("  REMOTE POWERSHELL CLIENT WITH SCREENSHOT (DEBUG MODE)")
    print("=" * 60)
    print(f"📁 Screenshoty se ukládají do: {SCREENSHOT_DIR}/")
    print("💡 Příkazy: screenshot, whoami, Get-Process, exit")
    print("=" * 60)
    connect_and_run()
