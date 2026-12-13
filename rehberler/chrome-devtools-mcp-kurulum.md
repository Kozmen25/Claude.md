# Claude'un Gözleri Var: Chrome DevTools MCP Kurulum Rehberi

**@firat_ozbey_** · Kasım 2026

Kodlama ajanına gerçek bir Chrome ver. Ajan sayfayı açar, tıklar, form doldurur, konsol ve ağ hatalarını okur, hız ölçer. Sonra bulduğu hatayı kodda düzeltir.

| | |
|---|---|
| **Proje** | `ChromeDevTools/chrome-devtools-mcp` (Chrome DevTools ekibi) |
| **Lisans** | Apache-2.0 |
| **Ne verir** | Ajanına canlı bir Chrome ve 11 kategoride 57 araç (tıklama, form, gezinme, konsol, ağ, performans, Lighthouse, bellek…) |
| **Rehberde** | Claude Code · Cursor · VS Code kurulumu (+ Codex, Gemini CLI) · 10 hazır Türkçe test promptu · sorun giderme |

---

## 1) Bu dosya nasıl kullanılır?

**Claude ile (önerilen):** Bu dosyayı terminal erişimi olan Claude'a (Claude Code vb.) ver ve şunu yaz:

```text
Bu rehberi uygula. Önce hangi araçta kurmak istediğimi sor.
```

**Elle:** "Ön koşullar" bölümünü tamamla, sonra kullandığın aracın bölümündeki komutu çalıştır. Kurulum tek bir araç için 1–2 satır.

---

## 2) 🤖 CLAUDE İÇİN TALİMATLAR

1. Kullanıcının işletim sistemini algıla (macOS / Linux / Windows / WSL) ve sonraki komutları ona göre seç.
2. Kurulumdan önce kullanıcıya şu listeyi göster ve hangisine kurmak istediğini sor. **Cevap gelmeden hiçbir şey kurma.**
   `A Claude Code · B Cursor · C VS Code / Copilot · D Codex · E Gemini CLI`
3. "Ön koşullar" tablosundaki kontrol komutlarını çalıştır. Eksik olanı kurmadan önce ne kuracağını tek satırla açıkla.
4. Seçilen araç için kurulumu yap, ardından "Doğrula" adımını çalıştır. İki denemede çalışmazsa "Sorun giderme" tablosuna bak, yine olmazsa atla, hatayı not al, devam et.
5. **Giriş ve API anahtarı adımlarını kullanıcıya bırak.** Bu kurulum anahtar istemez; yine de hiçbir şifreyi veya anahtarı sohbete, dosyaya ya da komut satırına yazma.
6. `sudo`, global ayar değişikliği (`--scope user`, `git config --global`, `brew`, `winget`) veya shell profili değişikliğinden önce kullanıcıdan onay al.
7. Kullanıcıya şunu hatırlat: MCP istemcisi tarayıcıdaki **her veriyi görebilir ve değiştirebilir.** Test için ayrı profil (`--isolated`) kullanmasını, banka/e-posta gibi hesaplarda oturum açık bir profili bağlamamasını öner.
8. Sonunda şu tabloyu ver:

| Araç | Kuruldu mu | Sürüm | Giriş gerekiyor mu | Sıradaki adım |
|---|---|---|---|---|

---

## 3) Ön koşullar

| Araç | Neden | Kontrol komutu | Gerekli sürüm |
|---|---|---|---|
| Node.js + npm | Sunucu `npx` ile çalışır | `node -v && npm -v` | Güncel LTS |
| Google Chrome | Ajanın kullanacağı tarayıcı | macOS: `"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --version` · Linux: `google-chrome --version` | Güncel stable veya daha yeni |
| Bir MCP istemcisi | Sunucuyu çağıracak ajan | `claude --version` / `codex --version` / `gemini --version` | Claude Code, Cursor, VS Code, Codex, Gemini CLI… |

### Node.js (LTS)

```bash
# macOS
brew install node

# Linux (nvm ile): önce https://github.com/nvm-sh/nvm adresindeki güncel
# kurulum satırını çalıştır, terminali yeniden aç, sonra:
nvm install --lts
```

```powershell
# Windows
winget install OpenJS.NodeJS.LTS
```

### Google Chrome

```bash
# macOS
brew install --cask google-chrome

# Ubuntu / Debian / WSL
wget https://dl.google.com/linux/direct/google-chrome-stable_current_amd64.deb
sudo dpkg -i google-chrome-stable_current_amd64.deb
```

```powershell
# Windows
winget install Google.Chrome
```

---

## 4) Kurulum: aracını seç

> Hepsi aynı sunucuyu kurar. Tarayıcı, sunucu bağlandığında değil, ajan tarayıcı gerektiren ilk aracı kullandığında açılır.

### A · Claude Code (eklenti — önerilen)

Claude Code'un **içinde** şu iki satırı yaz. Eklenti MCP sunucusunu ve paketteki skill'leri birlikte kurar.

```text
/plugin marketplace add ChromeDevTools/chrome-devtools-mcp
/plugin install chrome-devtools-mcp@chrome-devtools-plugins
```

**Alternatif (sadece MCP sunucusu, skill'ler olmadan)** — terminalde:

```bash
claude mcp add chrome-devtools --scope user npx chrome-devtools-mcp@latest
```

**Doğrula:** Claude Code'u yeniden başlat, içinde `/mcp` yaz. Listede `chrome-devtools` görünmeli.

---

### B · Cursor

**Tek tık:** Bu linki aç, Cursor kurulumu kendisi yapar:

```text
https://cursor.com/en/install-mcp?name=chrome-devtools&config=eyJjb21tYW5kIjoibnB4IC15IGNocm9tZS1kZXZ0b29scy1tY3BAbGF0ZXN0In0%3D
```

**Elle:** Cursor Settings → MCP → New MCP Server. Açılan `mcp.json` dosyasına:

```json
{
  "mcpServers": {
    "chrome-devtools": {
      "command": "npx",
      "args": ["-y", "chrome-devtools-mcp@latest"]
    }
  }
}
```

**Doğrula:** Cursor Settings → MCP ekranında `chrome-devtools` yeşil (aktif) görünmeli.

---

### C · VS Code / GitHub Copilot

**Eklenti olarak:** Komut paletini aç (`Ctrl/Cmd + Shift + P`) → **Chat: Install Plugin From Source** → `ChromeDevTools/chrome-devtools-mcp` yaz.

**Komut satırından (sadece MCP sunucusu):**

```bash
# macOS / Linux
code --add-mcp '{"name":"io.github.ChromeDevTools/chrome-devtools-mcp","command":"npx","args":["-y","chrome-devtools-mcp"],"env":{}}'
```

```powershell
# Windows (PowerShell) — tırnaklar bilerek üçlü
code --add-mcp '{"""name""":"""io.github.ChromeDevTools/chrome-devtools-mcp""","""command""":"""npx""","""args""":["""-y""","""chrome-devtools-mcp"""]}'
```

**Doğrula:** Copilot Chat'i **Agent** modunda aç, araç (🔧) listesinde chrome-devtools araçları görünmeli.

---

### D · Codex (bonus)

```bash
codex mcp add chrome-devtools -- npx chrome-devtools-mcp@latest
```

**Windows 11 notu:** `.codex/config.toml` dosyasına:

```toml
[mcp_servers.chrome-devtools]
command = "cmd"
args = [
    "/c",
    "npx",
    "-y",
    "chrome-devtools-mcp@latest",
]
env = { SystemRoot="C:\\Windows", PROGRAMFILES="C:\\Program Files" }
startup_timeout_ms = 20_000
```

---

### E · Gemini CLI (bonus)

```bash
gemini extensions install --auto-update https://github.com/ChromeDevTools/chrome-devtools-mcp
```

---

### Diğer istemciler (JSON kabul eden her MCP istemcisi)

```json
{
  "mcpServers": {
    "chrome-devtools": {
      "command": "npx",
      "args": ["-y", "chrome-devtools-mcp@latest"]
    }
  }
}
```

---

## 5) İlk görev

Ajanına yaz (resmi dokümandaki ilk test):

```text
Check the performance of https://developers.chrome.com
```

Chrome açılmalı ve bir performans kaydı (trace) alınmalı. Türkçesi de çalışır:

```text
https://developers.chrome.com sayfasının performansını ölç, en önemli 3 bulguyu açıkla.
```

---

## 6) Faydalı ayarlar (isteğe bağlı)

Bayrakları `args` dizisine ekle, ör. `["-y", "chrome-devtools-mcp@latest", "--isolated"]`.

| Bayrak | Ne yapar | Ne zaman kullan |
|---|---|---|
| `--isolated` | Geçici profil kullanır, tarayıcı kapanınca silinir | **Önerilen.** Testler gerçek oturumlarına dokunmasın |
| `--headless` | Chrome'u görünmez çalıştırır | Sunucu / CI ortamı |
| `--viewport=1280x720` | Başlangıç pencere boyutu | Mobil/masaüstü görünüm testleri |
| `--channel=beta` | Chrome kanalı seçer (`stable`, `beta`, `dev`, `canary`) | Yeni Chrome özelliklerini test ederken |
| `--browser-url=http://127.0.0.1:9222` | Zaten açık, debug modundaki bir Chrome'a bağlanır | Sandbox engeli, WSL |
| `--autoConnect` | Açık olan Chrome 144+'a bağlanır (önce `chrome://inspect/#remote-debugging` açılmalı) | Kendi tarayıcında çalışsın istiyorsan — dikkatli kullan |
| `--slim` | Sadece 3 araç (gezinme, script, ekran görüntüsü) | Bağlamı küçük tutmak için |
| `--no-usage-statistics` | Kullanım istatistiği göndermez | Gizlilik |
| `--no-performance-crux` | Performans araçlarının URL'leri Google CrUX API'sine göndermesini kapatır | Yerel / gizli projeler |

> Profil varsayılan olarak `$HOME/.cache/chrome-devtools-mcp/chrome-profile` klasöründe tutulur.

> ⚠️ **Güvenlik:** MCP istemcisi tarayıcıdaki her veriyi görebilir, inceleyebilir ve değiştirebilir. Paylaşmak istemediğin kişisel bilgilerin açık olduğu bir profili bağlama.

---

## 7) Carousel'deki "SEN YAZ, O TEST ETSİN" — 10 hazır Türkçe prompt

İlk 4'ü carousel'deki akış (01. Aç ve gez → 02. Formu zorla → 03. Hatayı yakala → 04. Hızını ölç). `localhost:3000` yerine kendi adresini yaz.

**01 · Aç ve gez**
```text
http://localhost:3000 ana sayfasını aç. Sayfadaki tüm iç linkleri tek tek dene; kırık link, 404 veya boş sayfa varsa listele.
```

**02 · Formu zorla**
```text
http://localhost:3000/kayit sayfasındaki kayıt formunu 3 kez dene: tamamen boş, hatalı e-posta ve kısa şifreyle, sonra geçerli verilerle. Her denemede ne olduğunu ekran görüntüsüyle raporla; hata mesajı göstermeyen durumları kodda düzelt.
```

**03 · Hatayı yakala**
```text
http://localhost:3000'i aç ve 3 sayfada gez. Konsoldaki hataları ve başarısız ağ isteklerini (4xx/5xx) topla, her birinin koddaki sebebini bul ve düzelt. Düzelttikten sonra sayfayı yeniden açıp hatanın gittiğini kontrol et.
```

**04 · Hızını ölç**
```text
http://localhost:3000 için Lighthouse denetimi ve bir performans kaydı al. Sayfayı en çok yavaşlatan 3 şeyi önem sırasına koy, her biri için kodda düzeltme yap ve sonra tekrar ölç.
```

**05 · Mobil görünüm**
```text
http://localhost:3000'i 375x812 mobil boyutta aç. Yatay kayma, taşan yazı veya üst üste binen öğe var mı kontrol et; varsa CSS'te düzelt ve önce/sonra ekran görüntüsü al.
```

**06 · Yavaş internet**
```text
http://localhost:3000'i yavaş 3G ağ koşulunu taklit ederek aç. Sayfanın ilk ne zaman kullanılabilir hale geldiğini ölç ve yükleme sırasında boş kalan alanları raporla.
```

**07 · Uçtan uca akış**
```text
Şu akışı test et: ana sayfa → bir ürüne tıkla → sepete ekle → sepet sayfası. Her adımda sayfanın doğru yüklendiğini, konsolda hata olmadığını kontrol et ve akışın kırıldığı ilk adımı söyle.
```

**08 · Erişilebilirlik**
```text
http://localhost:3000 için Lighthouse erişilebilirlik denetimi yap. Alt metni olmayan görselleri, etiketi olmayan form alanlarını ve kontrastı düşük yazıları listele ve kodda düzelt.
```

**09 · Görsel karşılaştırma**
```text
http://localhost:3000 ana sayfasının ekran görüntüsünü al. Ben kodu değiştirdikten sonra tekrar al ve iki görüntü arasındaki farkları madde madde yaz.
```

**10 · Bug raporu**
```text
Şu hatayı yeniden üret: "<hatayı buraya yaz>". Adımları tarayıcıda uygula, konsol ve ağ kayıtlarıyla birlikte sebebini bul, düzelt ve düzeltmenin çalıştığını aynı adımlarla kanıtla.
```

### 4 günlük deneme planı (günde ~20 dk)

- **1. gün:** Ön koşullar + kurulum + "İlk görev". Ardından Prompt 01.
- **2. gün:** Prompt 02 ve 05 — formlar ve mobil görünüm.
- **3. gün:** Prompt 03 ve 07 — hatalar ve uçtan uca akış.
- **4. gün:** Prompt 04 ve 08 — hız ve erişilebilirlik.

**Puanlama:** Her prompta 1–5 puan ver: *Bulduğu hata gerçek miydi? · Düzeltme çalıştı mı? · Elle kaç dakika kazandırdı?* Toplamı 12 ve üstü olanları kendi "test" komutun olarak kaydet (Claude Code'da bir skill veya proje notu olarak).

---

## 8) Toplu doğrulama

```bash
# macOS / Linux
echo "node: $(node -v 2>/dev/null || echo YOK)"
echo "npm:  $(npm -v 2>/dev/null || echo YOK)"
(google-chrome --version 2>/dev/null || "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" --version 2>/dev/null || echo "chrome: YOK")
npx --yes chrome-devtools-mcp@latest --help >/dev/null 2>&1 && echo "chrome-devtools-mcp: OK" || echo "chrome-devtools-mcp: HATA"
command -v claude >/dev/null 2>&1 && claude mcp list 2>/dev/null | grep -i chrome-devtools || echo "Claude Code: chrome-devtools listede değil (eklentiyle kurduysan Claude Code içinde /mcp ile bak)"
```

```powershell
# Windows
"node: " + (node -v)
"npm: " + (npm -v)
if (Test-Path "$env:ProgramFiles\Google\Chrome\Application\chrome.exe") { "chrome: OK" } else { "chrome: YOK" }
npx --yes chrome-devtools-mcp@latest --help *> $null; if ($LASTEXITCODE -eq 0) { "chrome-devtools-mcp: OK" } else { "chrome-devtools-mcp: HATA" }
```

---

## 9) Sorun giderme

| Belirti | Çözüm |
|---|---|
| Sunucu hiç başlamıyor | Önce `npx chrome-devtools-mcp@latest --help` çalıştır. MCP istemcisinin terminalinle aynı Node/npm sürümünü kullandığından emin ol. `npx`'e `--yes` ekle. |
| `ERR_MODULE_NOT_FOUND` | Genelde desteklenmeyen Node sürümü veya bozuk npx önbelleği. Node LTS'e geç; `rm -rf ~/.npm/_npx` ve `npm cache clean --force` çalıştır (onay al — diğer npx araçlarını da siler), sonra yeniden kur. |
| `Target closed` | Tarayıcı açılamadı. Açık Chrome pencerelerini kapat, güncel stable Chrome kur. |
| Windows 10: `MCP error -32000: Connection closed` | Ayarda `"command": "cmd"`, `"args": ["/c", "npx", "-y", "chrome-devtools-mcp@latest"]` kullan. Olmazsa `npx`'in tam yolunu (`.cmd`/`.ps1`, çift ters bölü) yaz. |
| Claude Code eklentisi `Failed to clone repository` | 443 portu engelli. Alternatif kurulumu kullan: `claude mcp add chrome-devtools --scope user npx chrome-devtools-mcp@latest` (skill'ler olmadan). |
| macOS/Linux sandbox Chrome'u engelliyor | İstemcide bu sunucu için sandbox'ı kapat ya da Chrome'u elle debug modunda aç ve `--browser-url` ile bağlan. |
| Root olarak çalışınca Chrome hemen kapanıyor | Sunucuyu root olmayan kullanıcıyla çalıştır. Konteynerde yetkisiz bir kullanıcı oluşturup ona geç. |
| WSL'de Chrome yok | Chrome'u WSL içine kur (Ön koşullar'daki `wget` + `dpkg` satırları) ya da PowerShell / Git Bash kullan. |
| `--autoConnect` zaman aşımı | Chrome 144+ açık olmalı; `chrome://inspect/#remote-debugging` adresinden uzaktan hata ayıklamayı aç ve tarayıcıdaki onayı kabul et. Aynı portu başka araç kullanmasın. |
| macOS: `--autoConnect` `EPERM` / `DevToolsActivePort` bulunamadı | Sistem Ayarları → Gizlilik ve Güvenlik → Dosyalar ve Klasörler'den terminale/uygulamaya Google Chrome erişimi ver. |
| Araçlar Claude Code'da görünmüyor | Claude Code'u tamamen kapatıp aç, `/mcp` ile kontrol et. |
| Ayrıntılı log lazım | `NODE_DEBUG=* npx chrome-devtools-mcp@latest --log-file=/tmp/chrome-devtools-mcp.log` |

---

## 10) Kaldırma

```text
# Claude Code eklentisi: Claude Code içinde /plugin menüsünden chrome-devtools-mcp'yi kaldır
```

```bash
# Claude Code (claude mcp add ile kurduysan)
claude mcp remove chrome-devtools --scope user

# Codex: ~/.codex/config.toml içindeki [mcp_servers.chrome-devtools] bölümünü sil

# Gemini CLI
gemini extensions uninstall chrome-devtools-mcp

# Tarayıcı profilini de silmek istersen
rm -rf ~/.cache/chrome-devtools-mcp
```

> Cursor: Settings → MCP → chrome-devtools → sil. VS Code: MCP sunucuları listesinden (`MCP: List Servers`) kaldır.

---

## 11) Kaynaklar

- https://github.com/ChromeDevTools/chrome-devtools-mcp
- https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/docs/client-configurations.md
- https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/docs/configuration.md
- https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/docs/tool-reference.md
- https://github.com/ChromeDevTools/chrome-devtools-mcp/blob/main/docs/troubleshooting.md

Komutlar Kasım 2026'da resmi README ve dokümanlardan kontrol edildi. Proje hızlı değişiyor; bir komut çalışmazsa önce reponun güncel README'sine bak.

Takılırsan DM at: **@firat_ozbey_**
