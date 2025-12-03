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

def receive_until_marker(sock, marker):
    """Přijímá data dokud nenajde marker"""
    data = b''
    marker_bytes = marker.encode('utf-8')
    
    while True:
        chunk = sock.recv(4096)
        if not chunk:
            return None
        data += chunk
        
        # Zkontroluj jestli máme marker
        if marker_bytes in data:
            # Rozdělíme na část před markerem a po něm
            before_marker = data.split(marker_bytes)[0]
            return before_marker.decode('utf-8', errors='ignore')

def receive_screenshot(sock):
    """Speciální handling pro screenshot - přijímá binární data"""
    print("📸 Přijímám screenshot...")
    
    # Screenshot server pošle nejdřív textové zprávy, pak binární data
    # Musíme počkat až přijdou binární data
    
    binary_data = b''
    text_finished = False
    timeout_counter = 0
    max_timeout = 50  # 5 sekund (50 * 0.1s)
    
    sock.settimeout(0.1)  # 100ms timeout pro každý recv
    
    try:
        while timeout_counter < max_timeout:
            try:
                chunk = sock.recv(8192)
                if not chunk:
                    break
                
                # Pokud data začínají '[' nebo obsahují text markery, je to ještě text
                if not text_finished:
                    chunk_str = chunk.decode('utf-8', errors='ignore')
                    if '--- KONEC VYSTUPU ---' in chunk_str:
                        # Našli jsme konec textu, teď začínají binární data
                        # Odstraníme textovou část a zbytek jsou binární data
                        parts = chunk.split(b'--- KONEC VYSTUPU ---')
                        if len(parts) > 1:
                            binary_data += parts[1].strip()
                        text_finished = True
                        timeout_counter = 0  # Reset timeout
                        continue
                    else:
                        # Stále text, zobrazíme ho
                        print(chunk_str.strip())
                        continue
                
                # Jsme v režimu binárních dat
                binary_data += chunk
                timeout_counter = 0  # Reset když dostaneme data
                
            except socket.timeout:
                timeout_counter += 1
                if text_finished and len(binary_data) > 0:
                    # Máme nějaká binární data a timeout = konec přenosu
                    break
                continue
    finally:
        sock.settimeout(None)  # Vrátíme blocking režim
    
    # Uložíme screenshot pokud máme data
    if len(binary_data) > 1000:  # PNG je větší než 1KB
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{SCREENSHOT_DIR}/screenshot_{timestamp}.png"
        
        with open(filename, 'wb') as f:
            f.write(binary_data)
        
        print(f"✅ Screenshot uložen: {filename} ({len(binary_data)} bytes)")
        return True
    else:
        print("⚠️ Screenshot se nepodařilo přijmout (žádná nebo malá data)")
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
                    receive_screenshot(sock)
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
    print("=" * 50)
    print("  REMOTE POWERSHELL CLIENT WITH SCREENSHOT")
    print("=" * 50)
    print(f"📁 Screenshoty se ukládají do: {SCREENSHOT_DIR}/")
    print("💡 Příkazy: screenshot, whoami, Get-Process, exit")
    print("=" * 50)
    connect_and_run()
