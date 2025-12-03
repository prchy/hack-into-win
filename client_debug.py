import socket
import time
import os
from datetime import datetime

# 🔧 KONFIGURACE
SERVER_IP = '192.168.1.140'
SERVER_PORT = 443
RECONNECT_DELAY = 5
SCREENSHOT_DIR = 'screenshots'

if not os.path.exists(SCREENSHOT_DIR):
    os.makedirs(SCREENSHOT_DIR)

def receive_screenshot_v2(sock):
    """Přijímá screenshot"""
    print("📸 Přijímám screenshot...")
    
    accumulated_data = b''
    print("🔄 Čekám na data ze serveru...")
    
    sock.settimeout(2.0)
    start_time = time.time()
    last_receive_time = time.time()
    
    try:
        while True:
            try:
                chunk = sock.recv(65536)
                if not chunk:
                    break
                accumulated_data += chunk
                last_receive_time = time.time()
                if len(accumulated_data) % 500000 < 65536:
                    print(f"📥 {len(accumulated_data):,} bytes", end='\r')
                if time.time() - last_receive_time > 2:
                    break
            except socket.timeout:
                if len(accumulated_data) > 0:
                    break
                if time.time() - start_time < 10:
                    continue
                else:
                    break
    finally:
        sock.settimeout(None)
    
    print(f"\n📊 Celkem přijato: {len(accumulated_data):,} bytes")
    
    png_header = b'\x89PNG\r\n\x1a\n'
    png_start = accumulated_data.find(png_header)
    
    if png_start == -1:
        print("❌ PNG hlavička nebyla nalezena!")
        return False
    
    print(f"✅ PNG nalezen na pozici: {png_start}")
    
    png_data = accumulated_data[png_start:]
    png_end_marker = b'IEND\xae\x42\x60\x82'
    png_end = png_data.find(png_end_marker)
    
    if png_end != -1:
        png_data = png_data[:png_end + len(png_end_marker)]
        print(f"✅ PNG konec nalezen, finální velikost: {len(png_data):,} bytes")
    
    if len(png_data) < 10000:
        print(f"❌ PNG příliš malý")
        return False
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{SCREENSHOT_DIR}/screenshot_{timestamp}.png"
    
    with open(filename, 'wb') as f:
        f.write(png_data)
    
    file_size = os.path.getsize(filename)
    print(f"✅ Screenshot: {filename} ({file_size/1024/1024:.2f} MB)")
    return True

def send_command(sock, command):
    """Pošle příkaz a vrátí response"""
    sock.sendall((command + '\n').encode('utf-8'))
    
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
        pass
    finally:
        sock.settimeout(None)
    
    return response.replace("--- KONEC VYSTUPU ---", "").strip()

def connect_and_run():
    while True:
        try:
            print(f"⏳ Připojuji se k {SERVER_IP}:{SERVER_PORT}...")
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.connect((SERVER_IP, SERVER_PORT))
            print("✅ PŘIPOJENO!\n")
            
            welcome = sock.recv(4096).decode('utf-8', errors='ignore')
            print(welcome)
            
            while True:
                try:
                    cmd = input("PS> ")
                except EOFError:
                    cmd = 'exit'
                
                if cmd.lower() in ['exit', 'quit']:
                    sock.sendall(b'exit\n')
                    break
                
                # Screenshot
                if cmd.strip().lower() == 'screenshot':
                    sock.sendall(b'screenshot\n')
                    receive_screenshot_v2(sock)
                    continue
                
                # SHOW overlay
                if cmd.strip().lower().startswith('show '):
                    message = cmd[5:].strip()
                    if not message:
                        print("❌ Použití: show Text zprávy")
                        continue
                    
                    print(f"📢 Zobrazuji: '{message}'")
                    
                    # Pošli zprávu do souboru
                    set_msg = f"Set-Content -Path 'C:\\Windows\\Temp\\overlay_message.txt' -Value '{message}'"
                    send_command(sock, set_msg)
                    
                    # Pošli příkaz "show"
                    set_cmd = "Set-Content -Path 'C:\\Windows\\Temp\\overlay_command.txt' -Value 'show'"
                    send_command(sock, set_cmd)
                    
                    print("✅ Overlay zobrazen")
                    continue
                
                # HIDE overlay
                if cmd.strip().lower() == 'hide':
                    print("🔒 Skrývám overlay...")
                    
                    # Pošli příkaz "hide"
                    set_cmd = "Set-Content -Path 'C:\\Windows\\Temp\\overlay_command.txt' -Value 'hide'"
                    send_command(sock, set_cmd)
                    
                    print("✅ Overlay skrytý")
                    continue
                
                # Normální příkaz
                sock.sendall((cmd + '\n').encode('utf-8'))
                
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
                    pass
                finally:
                    sock.settimeout(None)
                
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
    print("  REMOTE CLIENT - S OVERLAY SERVICE")
    print("=" * 60)
    print(f"📁 Screenshoty: {SCREENSHOT_DIR}/")
    print()
    print("💡 Příkazy:")
    print("   screenshot       - Screenshot")
    print("   show TEXT        - Zobraz text (okamžitě!)")
    print("   hide             - Skryj text (okamžitě!)")
    print()
    print("⚠️  DŮLEŽITÉ: Overlay service musí běžet na Windows!")
    print("=" * 60)
    print()
    connect_and_run()