Tady je robustní **TCP klient v Pythonu**, který zvládne text, binární data i automatický reconnect, postavený na jednoduchém protokolu (Hlavička + Data) pro spolehlivost.

⚠️ **Důležité:** Aby TCP spolehlivě rozlišilo, kde končí text a začíná obrázek (a jak je velký), používám v kódu jednoduchý protokol: **1 byte (typ)** + **4 byty (délka dat)** + **samotná data**. Server musí posílat data v tomto formátu.

### 🐍 Kompletní Python Script

Tento skript běží ve dvou vláknech: jedno naslouchá příkazům (pro odesílání) a druhé neustále čte data ze serveru (příjem).

```python
import socket
import time
import struct
import threading
import os

# --- 🔧 KONFIGURACE ---
SERVER_IP = '127.0.0.1'
SERVER_PORT = 5000
RECONNECT_DELAY = 5  # Sekundy
IMAGE_DIR = 'received_images'

# Typy zpráv (protokol)
TYPE_TEXT = b'T'
TYPE_IMAGE = b'I'

# Vytvoření složky pro obrázky
if not os.path.exists(IMAGE_DIR):
    os.makedirs(IMAGE_DIR)

class RemoteConsoleClient:
    def __init__(self, ip, port):
        self.ip = ip
        self.port = port
        self.sock = None
        self.connected = False
        self.running = True

    def _recv_exact(self, size):
        """Pomocná funkce: Přečte přesně 'size' bytů (nutné pro binární data)."""
        data = b''
        while len(data) < size:
            packet = self.sock.recv(size - len(data))
            if not packet:
                return None
            data += packet
        return data

    def connect_loop(self):
        """🔄 Smyčka pro připojení a automatický reconnect."""
        while self.running:
            try:
                print(f"⏳ Připojuji se k {self.ip}:{self.port}...")
                self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                self.sock.connect((self.ip, self.port))
                self.connected = True
                print("✅ PŘIPOJENO! Můžeš psát příkazy.")
                
                # Spustíme naslouchání
                self.listen_for_data()
                
            except (ConnectionRefusedError, socket.timeout, OSError) as e:
                print(f"❌ Chyba připojení: {e}")
            finally:
                self.connected = False
                if self.sock:
                    self.sock.close()
                
                if self.running:
                    print(f"🔁 Zkusím to znovu za {RECONNECT_DELAY}s...")
                    time.sleep(RECONNECT_DELAY)

    def listen_for_data(self):
        """👂 Hlavní smyčka pro příjem dat (Text i Binární)."""
        try:
            while self.running:
                # 1. Přečíst TYP zprávy (1 byte)
                msg_type = self._recv_exact(1)
                if not msg_type: break

                # 2. Přečíst DÉLKU dat (4 byty, big-endian integer)
                length_bytes = self._recv_exact(4)
                if not length_bytes: break
                data_length = struct.unpack('>I', length_bytes)[0]

                # 3. Přečíst SAMOTNÁ DATA
                payload = self._recv_exact(data_length)
                if not payload: break

                # 4. Zpracování podle typu
                if msg_type == TYPE_TEXT:
                    print(f"\n📩 SERVER: {payload.decode('utf-8')}")
                
                elif msg_type == TYPE_IMAGE:
                    filename = f"{IMAGE_DIR}/img_{int(time.time())}.png"
                    with open(filename, 'wb') as f:
                        f.write(payload)
                    print(f"\n🖼️ OBRÁZEK PŘIJAT: Uloženo jako {filename} ({data_length} bytes)")
                
                else:
                    print(f"\n⚠️ Neznámý typ dat: {msg_type}")

        except Exception as e:
            print(f"\n❌ Chyba při příjmu dat: {e}")

    def send_command(self, command):
        """📤 Odeslání textového příkazu."""
        if not self.connected or not self.sock:
            print("⚠️ Nejsi připojen!")
            return

        try:
            # Odesíláme čistý text (server by měl umět přečíst)
            # Pokud server taky čeká hlavičku, přidej ji sem podobně jako u příjmu
            self.sock.sendall(command.encode('utf-8'))
        except Exception as e:
            print(f"❌ Chyba při odesílání: {e}")
            self.sock.close() # To vyvolá reconnect v hlavní smyčce

    def start(self):
        # Vlákno pro síťovou komunikaci (příjem + reconnect)
        net_thread = threading.Thread(target=self.connect_loop, daemon=True)
        net_thread.start()

        # Hlavní vlákno pro uživatelský vstup
        try:
            while self.running:
                cmd = input() # Čeká na vstup od uživatele
                if cmd.lower() in ['exit', 'quit']:
                    self.running = False
                    break
                self.send_command(cmd)
        except KeyboardInterrupt:
            print("\nUkončuji...")
            self.running = False

if __name__ == "__main__":
    client = RemoteConsoleClient(SERVER_IP, SERVER_PORT)
    client.start()
```

-----

### 💡 Klíčové vlastnosti řešení

  * **📦 Protokol (Struct):** Používám `struct.pack/unpack`. Proč? Protože TCP je stream (proud dat). Nemůžeš se spolehnout, že jeden `recv()` přečte celý obrázek. Musíš vědět předem, kolik bytů číst (`recv_exact`).
  * **🔁 Reconnect smyčka:** Celá logika připojení je zabalená v `while True` bloku s `try/except`. Jakmile spojení spadne (socket error), klient počká 5 vteřin a zkusí to znovu.
  * **🖼️ Binární režim:** Pokud přijde byte `I` (Image), skript automaticky přepne do režimu ukládání souboru ("wb" - write binary) a uloží data do složky `received_images`.
  * **🧵 Threading:** Používám vlákna, aby `input()` (čekání na tvé psaní) neblokoval `recv()` (příjem zpráv ze serveru).

### 👉 Příklad použití (co se děje na pozadí)

1.  Klient se připojí.
2.  Server pošle binární data: `b'I'` (typ) + `b'\x00\x00\x04\x00'` (délka 1024) + `[1024 bytů obrázku]`.
3.  Klient to rozezná, přečte přesně 1024 bytů a uloží jako `.png`.
4.  Server spadne.
5.  Klient vypíše `❌ Chyba připojení`, počká 5s a zkusí to znovu, dokud se server neprobere.

**Mám ti k tomu napsat i jednoduchý "dummy" server, aby sis to mohl hned otestovat proti sobě?**