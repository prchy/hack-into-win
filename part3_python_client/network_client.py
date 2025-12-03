import socket
import time

# 🔧 KONFIGURACE
SERVER_IP = '192.168.1.140'  # ← ZMĚŇ NA IP WINDOWS PC
SERVER_PORT = 443
RECONNECT_DELAY = 5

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
                
                # Čti odpověď až do "--- KONEC VYSTUPU ---"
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
    connect_and_run()