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

def receive_screenshot_v2(sock):
    """Přijímá screenshot - opravená verze bez mixování text/binary"""
    print("📸 Přijímám screenshot...")
    
    # Nastavíme socket do RAW binary režimu
    accumulated_data = b''
    
    # Fáze 1: Čteme vše jako binární data
    print("🔄 Čekám na data ze serveru...")
    
    sock.settimeout(2.0)  # 2 sekundy timeout
    start_time = time.time()
    last_receive_time = time.time()
    
    try:
        while True:
            try:
                chunk = sock.recv(65536)  # Velký buffer
                
                if not chunk:
                    break
                
                accumulated_data += chunk
                last_receive_time = time.time()
                
                # Progress
                if len(accumulated_data) % 500000 < 65536:
                    print(f"📥 {len(accumulated_data):,} bytes", end='\r')
                
                # Pokud jsme nenačetli nic 2 sekundy, končíme
                if time.time() - last_receive_time > 2:
                    break
                    
            except socket.timeout:
                # Timeout = pravděpodobně konec dat
                if len(accumulated_data) > 0:
                    break
                # Pokud jsme nečekali moc dlouho, zkusíme znovu
                if time.time() - start_time < 10:
                    continue
                else:
                    break
                    
    finally:
        sock.settimeout(None)
    
    print(f"\n📊 Celkem přijato: {len(accumulated_data):,} bytes")
    
    # Teď najdeme PNG data uvnitř
    # PNG soubory začínají: \x89PNG\r\n\x1a\n
    png_header = b'\x89PNG\r\n\x1a\n'
    
    png_start = accumulated_data.find(png_header)
    
    if png_start == -1:
        print("❌ PNG hlavička nebyla nalezena!")
        print(f"První bytes: {accumulated_data[:100].hex()}")
        return False
    
    print(f"✅ PNG nalezen na pozici: {png_start}")
    
    # Extrahuj PNG data
    png_data = accumulated_data[png_start:]
    
    # PNG končí specifickým markerem: IEND + CRC
    # Můžeme to najít, nebo prostě uložit vše od začátku PNG
    png_end_marker = b'IEND\xae\x42\x60\x82'
    png_end = png_data.find(png_end_marker)
    
    if png_end != -1:
        png_data = png_data[:png_end + len(png_end_marker)]
        print(f"✅ PNG konec nalezen, finální velikost: {len(png_data):,} bytes")
    else:
        print(f"⚠️ PNG konec marker nenalezen, používám vše ({len(png_data):,} bytes)")
    
    # Kontrola velikosti
    if len(png_data) < 10000:
        print(f"❌ PNG je příliš malý: {len(png_data)} bytes")
        return False
    
    # Uložení
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{SCREENSHOT_DIR}/screenshot_{timestamp}.png"
    
    with open(filename, 'wb') as f:
        f.write(png_data)
    
    file_size = os.path.getsize(filename)
    print(f"✅ Screenshot uložen: {filename}")
    print(f"   Velikost: {file_size:,} bytes ({file_size/1024/1024:.2f} MB)")
    
    return True

def connect_and_run():
    while True:
        try:
            print(f"⏳ Připojuji se k {SERVER_IP}:{SERVER_PORT}...")
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((SERVER_IP, SERVER_PORT))
            print("✅ PŘIPOJENO!\n")
            
            # Přečti uvítací zprávy (text režim)
            welcome = sock.recv(4096).decode('utf-8', errors='ignore')
            print(welcome)
            
            # Hlavní smyčka pro příkazy
            while True:
                try:
                    cmd = input("PS> ")
                except EOFError:
                    cmd = 'exit'
                
                if cmd.lower() in ['exit', 'quit']:
                    sock.sendall(b'exit\n')
                    break
                
                # Pošli příkaz
                sock.sendall((cmd + '\n').encode('utf-8'))
                
                # SPECIÁLNÍ: Screenshot příkaz
                if cmd.strip().lower() == 'screenshot':
                    receive_screenshot_v2(sock)
                    continue
                
                # Normální příkaz - čti textovou odpověď
                response = ""
                sock.settimeout(5.0)
                
                try:
                    while True:
                        chunk = sock.recv(4096).decode('utf-8', errors='ignore')
                        if not chunk:
                            break
                        response += chunk
                        if "--- KONEC VYSTUPU ---" in response:
                            break
                except socket.timeout:
                    if response:
                        print("⚠️ Timeout, ale mám nějaká data:")
                    else:
                        print("⚠️ Timeout, žádná odpověď")
                finally:
                    sock.settimeout(None)
                
                # Vypiš odpověď
                output = response.replace("--- KONEC VYSTUPU ---", "").strip()
                if output:
                    print(output)
            
            sock.close()
            break
            
        except (ConnectionRefusedError, socket.timeout, OSError) as e:
            print(f"❌ Chyba: {e}")
            print(f"🔁 Zkusím znovu za {RECONNECT_DELAY}s...")
            time.sleep(RECONNECT_DELAY)
        except KeyboardInterrupt:
            print("\n👋 Ukončuji...")
            break

if __name__ == "__main__":
    print("=" * 60)
    print("  REMOTE POWERSHELL CLIENT v2.0")
    print("=" * 60)
    print(f"📁 Screenshoty: {SCREENSHOT_DIR}/")
    print("💡 Příkazy: screenshot, whoami, ipconfig, exit")
    print("=" * 60)
    print()
    connect_and_run()
