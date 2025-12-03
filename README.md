# hack-into-win

Materiály a kód pro výuku **Windows remote management / ethical hacking**:
- vzdálený PowerShell server (TCP na portu 443),
- pořizování screenshotů na cílovém Windows stroji a jejich stahování,
- nenápadné zobrazování zpráv (overlay) na ploše uživatele,
- Python klient běžící např. na macOS.

> Repo je určené **jen pro studijní a testovací účely** v lab prostředí (virtuálky, vlastní síť, stroje s výslovným souhlasem).
> Nepoužívej tento kód proti systémům, ke kterým nemáš povolení.

---

## Architektura

V nejjednodušší podobě:

1. Na **Windows cíli** běží PowerShell server na portu 443 (`server_final_fixed.ps1`).
2. Na stejném Windows cíli běží **overlay service** (skript, který čeká na příkazy v `C:\Windows\Temp`).
3. Na **tvojí stanici** (např. macOS) běží Python klient `client_debug.py`, který:
   - umí posílat PowerShell příkazy,
   - umí vyžádat screenshot (`screenshot`),
   - umí řídit overlay (`show TEXT`, `hide`).

---

## Struktura repozitáře

- `part1_psserver/` – základní PowerShell TCP server + instalace jako služba.
- `part2_screenshoter/` – funkce pro pořizování screenshotů v PowerShellu.
- `part3_python_client/` – obecný Python TCP klient (příklad vlastního protokolu).
- `part4_turnoffsec/` – skript pro úpravu bezpečnostních nastavení (lab only).
- `part5_showtext/` – jednoduché skripty pro zobrazení textu na obrazovce.
- `server_final_fixed.ps1` – finální PowerShell server se screenshot podporou.
- `client_debug.py` – hlavní Python klient s podporou screenshotů a overlaye.
- `ShowOverlay.ps1`, `part5_showtext/ShowText.ps1` – jednoduché jednorázové overlay okno.
- `screenshots/` – ukázkové přijaté screenshoty (výstup z klienta).

---

## Požadavky

### Cílový Windows stroj

- Windows 10/11 (GUI session, ne čistě headless server bez přihlášeného uživatele).
- PowerShell (ideálně 5.x+).
- Práva k otevření portu 443 a spuštění skriptů (`ExecutionPolicy` podle potřeby).
- TCP port **443** povolený ve firewallu pro příchozí spojení na daném stroji.

### Tvoje stanice (např. macOS)

- Python 3.10+ (testováno s `python3`).
- Síťová konektivita na IP cílového Windows stroje (port 443).

---

## 1. Nasazení serveru na Windows cíli

### 1.1 Jednoduché spuštění serveru (ručně)

1. Zkopíruj `server_final_fixed.ps1` na cílový Windows stroj, např. do `C:\Management`.
2. Otevři PowerShell **jako Administrator**.
3. Ujisti se, že port 443 je povolený:

   ```powershell
   New-NetFirewallRule -DisplayName "Allow PoshRemote 443" -Direction Inbound -LocalPort 443 -Protocol TCP -Action Allow
   ```

4. Spusť server:

   ```powershell
   Set-Location C:\Management
   .\server_final_fixed.ps1
   ```

Pokud se vše povede, uvidíš hlášku, že server naslouchá na portu 443.

> Poznámka: Pro trvalý běh jako služba se můžeš inspirovat v `part1_psserver/` (skript `install_service.ps1`).

---

## 2. Overlay service na Windows (zobrazení zpráv)

Pro to, aby příkazy `show` / `hide` z klienta fungovaly:

1. Na cílovém Windows musí běžet **overlay service** (PowerShell skript), který:
   - pravidelně kontroluje soubory `C:\Windows\Temp\overlay_command.txt` a `overlay_message.txt`,
   - pokud najde příkaz `show`, zobrazí průhledné always-on-top okno s textem,
   - pokud najde příkaz `hide`, okno skryje.

2. V tomto repozitáři máš pro inspiraci skripty:
   - `ShowOverlay.ps1`
   - `part5_showtext/ShowText.ps1`

Tyhle skripty jsou jednorázové (zobrazí okno a skončí). Pro trvalou službu můžeš použít vlastní variantu, která běží na pozadí (např. jako plánovaná úloha / služba), podobnou té, kterou jsme ladili (timer + TopMost fix).

Důležité je pouze to, že:

- zpráva se čte z `C:\Windows\Temp\overlay_message.txt`,
- příkaz `show` / `hide` se bere z `C:\Windows\Temp\overlay_command.txt`.

---

## 3. Spuštění Python klienta (např. na macOS)

Na tvé stanici v root složce repozitáře:

```bash
python3 client_debug.py
```

Ujisti se, že v `client_debug.py` máš nastaveno:

```python
SERVER_IP = 'IP_TVEHO_WINDOWS_STROJE'
SERVER_PORT = 443
```

Po spuštění uvidíš přehled příkazů a prompt `PS>`.

---

## 4. Ovládání z klienta (`client_debug.py`)

Z příkazové řádky klienta (`PS>`):

### 4.1 Běžný PowerShell příkaz

Zadej libovolný PowerShell příkaz, např.:

```text
Get-Process | Select-Object -First 5
```

Výstup uvidíš v terminálu, server vždy ukončuje odpověď markerem `--- KONEC VYSTUPU ---`.

### 4.2 Screenshot plochy

```text
screenshot
```

- Server na Windows zavolá `Get-ScreenCaptureBytes`.
- PNG data se pošlou po TCP.
- Klient je uloží do složky `screenshots/` jako `screenshot_YYYYMMDD_HHMMSS.png`.

### 4.3 Zobrazení overlay zprávy

```text
show Tohle je testovací zprava
```

- Klient zapíše text do `C:\Windows\Temp\overlay_message.txt`.
- Klient zapíše `show` do `C:\Windows\Temp\overlay_command.txt`.
- Overlay service na Windows to zpracuje a zobrazí průhledné okno s daným textem.

### 4.4 Skrytí overlay zprávy

```text
hide
```

- Klient zapíše `hide` do `C:\Windows\Temp\overlay_command.txt`.
- Overlay service okno skryje.

### 4.5 Ukončení klienta

```text
exit
```

Odešle se `exit` na server a klient skončí.

---

## 5. Bezpečnost a „ethical hacking“ poznámky

- Kód je určený **výhradně** pro lab prostředí a výuku.
- Nepoužívej ho na počítačích a sítích, ke kterým nemáš **výslovné písemné povolení**.
- V produkci bys řešil:
  - autentizaci / šifrování komunikace,
  - robustnější protokol (oddělené kanály pro text/binární data, framing),
  - logování a audit,
  - hardening skriptů a prostředí.

Autor neručí za jakékoli škody způsobené zneužitím tohoto kódu. Vždy dodržuj legislativu své země a interní pravidla zákazníka.
