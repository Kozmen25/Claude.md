# Claude'un 10 Kör Noktası — 10 Ücretsiz Yama (Kurulum Rehberi)

> **@firat_ozbey_** · Sürüm: Kasım 2026
> Unslop · UI/UX Pro Max · Diagram Design · Humanizer · Last 30 Days · Scrapling · book-to-skill · Ponytail · Caveman · Superpowers

---

## Bu dosya nasıl kullanılır?

**En hızlı yol (önerilen):** Bu dosyayı terminal erişimi olan bir Claude'a ver (Claude Code ya da bilgisayarına bağlı Claude) ve şunu yaz:

```
Bu rehberi uygula. Önce bana hangi yamaları kurmak istediğimi sor.
```

Claude işletim sistemini algılar, eksik ön koşulları kurar, seçtiğin repoları yükler, her birini test eder ve sonunda bir durum tablosu verir.

**Elle kurmak istersen:** Her bölüm kendi başına çalışır. Önce Bölüm 1'e bak, sonra istediğin reponun bölümüne geç.

**Hangisinden başlayacağını bilmiyorsan:** Bölüm 14'teki seçim tablosuna bak. Onunu birden kurma; en çok canını yakanla başla.

**Komutlar nereye yazılır?**
- `/plugin ...` ile başlayanlar → **Claude Code oturumunun içine** yazılır.
- `claude plugin ...`, `npx ...`, `pip ...` ile başlayanlar → **normal terminale** yazılır.

---

## 🤖 CLAUDE İÇİN TALİMATLAR

Bu bölüm, rehberi uygulayan yapay zekâ asistanı içindir. Sırayla uygula:

1. **Sistemi algıla.** macOS/Linux'ta `uname -sm`, Windows'ta PowerShell'de `$PSVersionTable` ile işletim sistemini belirle.
2. **Kullanıcıya sor:** "Hangi yamaları kurayım?" Seçenekler: hepsi (10), tasarım paketi (Unslop · UI/UX Pro Max · Diagram Design), yazı ve araştırma paketi (Humanizer · Last 30 Days · Scrapling · book-to-skill), kod paketi (Ponytail · Caveman · Superpowers), ya da tek tek seçim. Cevap gelmeden kurulum başlatma.
3. **Ön koşulları kontrol et** (Bölüm 1). Eksik olanı kurmadan önce hangi aracı neden kuracağını tek satırla söyle.
4. **Her repoyu sırayla kur.** Bölümdeki `Kurulum` komutunu çalıştır, sonra `Doğrula` adımını uygula. `/plugin` komutları Claude Code oturumu içinde çalışır; terminalden kuruyorsan aynı işi yapan `claude plugin ...` biçimini kullan. Hata alırsan Bölüm 13'e bak; iki denemede çözülmezse o repoyu atla, not al, devam et.
5. **Giriş ve anahtar adımlarını kullanıcıya bırak.** Bazı opsiyonel kaynaklar (örn. Last 30 Days'in ek kaynakları) anahtar ister. Anahtarları asla sohbete, dosyaya ya da komut satırına yazma; kullanıcıya hangi dosyayı açıp hangi satırı ekleyeceğini göster.
6. **Sistem ayarlarını değiştirmeden önce sor.** `sudo`, global `pip`/`npm` kurulumu, `-g` ile global skill kurulumu ya da shell profili değişikliği gerekiyorsa önce onay al.
7. **Bitirince Bölüm 12'deki toplu doğrulamayı çalıştır** ve şu tabloyu ver:

| Repo | Kuruldu mu | Sürüm / konum | Giriş gerekiyor mu | Sıradaki adım |
|---|---|---|---|---|

8. **Son olarak** kullanıcıya Claude Code'u yeniden başlatmasını ve her repo bölümündeki **İlk görev** promptunu denemesini hatırlat.

---

## 1. Ön koşullar

| Araç | Neden | Kontrol | Gerekli sürüm |
|---|---|---|---|
| **Claude Code** | Plugin ve skill'lerin hepsi Claude Code içinde çalışır | `claude --version` | güncel (Humanizer plugin'i 2.1.142+ ister) |
| **Node.js** | `npx skills add` ile kurulanlar (Diagram Design, book-to-skill) | `node --version` | güncel LTS |
| **Python** | Scrapling (3.10+), UI/UX Pro Max'in arama betiği (3.x), book-to-skill'in çıkarıcısı | `python3 --version` | **3.10+** |
| **git** | Elle kurulum ve klonlama | `git --version` | herhangi güncel |
| **FFmpeg** (opsiyonel) | Sadece Unslop'un "story video" özelliği | `ffmpeg -version` | herhangi güncel |

Claude Code kurulu değilse: `curl -fsSL https://claude.ai/install.sh | bash` (macOS/Linux) veya `irm https://claude.ai/install.ps1 | iex` (Windows PowerShell). Güncellemek için `claude update`.

**macOS (Homebrew)**

```bash
brew install node python git
brew install ffmpeg        # opsiyonel, Unslop story video için
```

**Ubuntu / Debian**

```bash
sudo apt update && sudo apt install -y python3 python3-pip python3-venv git
# Node için nvm (sudo gerektirmez):
curl -fsSL https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.3/install.sh | bash
# terminali yeniden aç, sonra:
nvm install --lts
```

**Windows (PowerShell)**

```powershell
winget install -e --id OpenJS.NodeJS.LTS
winget install -e --id Git.Git
winget install -e --id Python.Python.3.12
```

**skills CLI hakkında:** `npx skills add <sahip>/<repo>` varsayılan olarak skill'i **bulunduğun projeye** kurar. Her projede kullanmak istersen `-g` ekle. Kurulu skill'leri görmek için `npx skills list`, kaldırmak için `npx skills remove <skill>`.

---

## 2. Unslop — "Bunu AI yaptı" görüntüsünü silmek

Vibecoded, AI kokan arayüzü (kalabalık rozetler, emojili başlıklar, gereksiz gradyan ve parıltı) tespit eder ve tasarlanmış bir arayüze çevirir. Lisans: CC-BY-4.0.

**Kurulum — terminalden**

```bash
claude plugin marketplace add heydamir/unslop
claude plugin install unslop@heydamir
```

Sadece bir projeye kurmak istersen ikinci satırın sonuna `--scope project` ekle.

**Doğrula:** Claude Code'u yeniden başlat, oturumda `/` yaz; listede `/unslop` görünmeli.

**İlk görev**

```
/unslop ana sayfamın hero bölümünü. Önce neyin AI kokduğunu madde madde söyle, sonra tek tek düzelt. Marka renklerim turuncu #FF5722, siyah ve beyaz; bunların dışına çıkma.
```

---

## 3. UI/UX Pro Max — Kodlamadan önce tasarım sistemi

İşinin türüne göre stil, renk paleti ve font eşleşmesi önerir; Claude koda geçmeden bir tasarım sistemi çıkarır. Lisans: MIT. Arama betiği Python 3 standart kütüphanesiyle çalışır, ağ bağlantısı kurmaz.

**Kurulum — Claude Code içinde**

```
/plugin marketplace add nextlevelbuilder/ui-ux-pro-max-skill
/plugin install ui-ux-pro-max@ui-ux-pro-max-skill
```

**Alternatif — CLI ile (çoklu ajan)**

```bash
npm install -g ui-ux-pro-max-cli
```

**Doğrula:** Oturumda `/plugin` yaz, kurulu listede `ui-ux-pro-max` görünmeli.

**İlk görev**

```
İstanbul'da butik bir kahve dükkanı için tek sayfalık site yapacağız. Kod yazmadan önce bana bir tasarım sistemi öner: stil, 3 renkli palet, başlık ve gövde fontu, buton ve kart kuralları. Neden bu seçimleri yaptığını 1'er cümleyle açıkla, onayımı bekle.
```

---

## 4. Diagram Design — Düz cümleden temiz şema

Sistemi düz cümleyle anlatırsın; gölgesiz, tek vurgulu, tek dosyalık bir HTML + SVG şema verir. 45 şema tipi destekler. Lisans: MIT.

**Kurulum — terminalden (hızlı yol)**

```bash
npx skills add cathrynlavery/diagram-design
```

**Kurulum — Claude Code marketplace (güncelleme + slash komutları)**

```
/plugin marketplace add cathrynlavery/diagram-design
/plugin install diagram-design@diagram-design
```

Marketplace sürümü `/diagram-design:import-mermaid` ve `/diagram-design:import-drawio` gibi ek komutları da getirir. `npx skills add` sadece skill'i kurar.

**Doğrula:** `npx skills list` çıktısında `diagram-design` görünmeli (marketplace ile kurduysan oturumda `/plugin`).

**İlk görev**

```
Şu akışın şemasını çiz: Takipçi yoruma "YAMA" yazar → otomasyon yorumu yakalar → DM'den rehber linki gider → takipçi rehberi Claude'a verir → Claude kurulumu yapar. Tek vurgu rengi #FF5722 olsun, gerisi siyah-beyaz. Instagram için 4:5 boyutunda ver.
```

---

## 5. Humanizer — Robot gibi duran metni insanlaştırmak

AI yazısının izlerini (boş girişler, "derinlemesine dalalım" tipi kalıplar, süs için kalın yazı, sahte otorite, kimsenin sormadığı itirazları çürütme) bulup temizler; anlamı değiştirmez. Lisans: MIT.

**Kurulum — Claude Code içinde**

```
/plugin marketplace add blader/humanizer
/plugin install humanizer@humanizer
```

Claude Code sürümün 2.1.142'den eskiyse, terminalden:

```bash
npx skills add blader/humanizer --global --agent claude-code
```

**Doğrula:** Oturumda `/` yaz; `/humanizer` görünmeli.

**İlk görev**

```
/humanizer Aşağıdaki LinkedIn gönderisini insan yazmış gibi yap. Anlamı ve bilgiyi değiştirme, sadece AI izlerini temizle. Sonunda neleri değiştirdiğini kısa bir liste olarak ver.

[metnini buraya yapıştır]
```

---

## 6. Last 30 Days — Gündemi gerçekten bilmek

Bir konuyu Reddit, X, YouTube, Hacker News, Polymarket ve web'de son 30 gün için tarar; insanların gerçekte ne dediğini tek bir özet halinde verir. Lisans: MIT.

**Kurulum — Claude Code içinde (önerilen)**

```
/plugin marketplace add mvanhorn/last30days-skill
/plugin install last30days
```

**Alternatif — diğer ajanlar**

```bash
npx skills add mvanhorn/last30days-skill -g
```

**Not:** Bazı ek kaynaklar (Telegram, Amazon, Trustpilot vb.) opsiyoneldir ve kendi anahtarını ya da CLI'ını ister. Bunları kurmak istersen anahtarı **sen** eklersin; Claude'a yazdırma.

**Doğrula:** Oturumda `/` yaz; `/last30days` görünmeli.

**İlk görev**

```
/last30days Claude Code skill'leri
Sonucu bana Türkçe özetle: en çok konuşulan 5 konu, her biri için insanların tek cümlelik yorumu ve kaynak linki. Sonra bunlardan hangisinin bir Instagram carousel'i olabileceğini söyle.
```

---

## 7. Scrapling — Bot korumalı sayfayı okumak

Tek istekten tüm site taramasına kadar çalışan web kazıma çatısı. Korumalı sayfaları açabilir, sayfayı temiz metne/Markdown'a çevirir. MCP sunucusuyla doğrudan Claude Code'a bağlanır. Lisans: BSD-3-Clause. **Sadece erişim hakkın olan ve kazımaya izin veren sitelerde kullan; sitenin kullanım koşullarına uy.**

**Gereksinim:** Python 3.10+.

**Kurulum — terminalden**

```bash
python3 -m venv ~/.venvs/scrapling
source ~/.venvs/scrapling/bin/activate          # Windows: ~/.venvs/scrapling/Scripts/activate
pip install "scrapling[ai]"
scrapling install                               # tarayıcı bağımlılıklarını kurar
```

**Claude Code'a MCP olarak bağla**

```bash
claude mcp add ScraplingServer "$(which scrapling-mcp)"
```

Windows'ta yolu `where scrapling-mcp` ile bul ve tırnak içine onu yaz.

**Doğrula**

```bash
claude mcp list        # listede ScraplingServer görünmeli
```

**İlk görev**

```
ScraplingServer'ı kullanarak https://ornek-magaza.com/fiyatlar sayfasını aç ve ürün adı + fiyat tablosunu Markdown olarak ver. Sayfa açılmazsa ne denediğini söyle.
```

(URL'yi kendi erişimin olan bir sayfayla değiştir.)

---

## 8. book-to-skill — Kitabı Claude'un bildiği bir skill'e çevirmek

PDF, EPUB, DOCX, MD, HTML, RTF, MOBI dosyalarını ya da bir doküman klasörünü yapılandırılmış bir skill'e çevirir. Sonra Claude cevabı ilgili bölümü okuyup gerçek sayfalardan verir. Lisans: MIT.

**Kurulum — terminalden**

```bash
npx skills add virgiliojr94/book-to-skill
```

**Elle**

```bash
git clone https://github.com/virgiliojr94/book-to-skill.git ~/.claude/skills/book-to-skill
```

**Not:** Çıkarıcı Python ile çalışır. Bir format için gereken araç eksikse, skill hangi komutu çalıştırman gerektiğini kendisi söyler. Düz metin ve Markdown ek bir şey istemez.

**Doğrula:** Claude Code'u yeniden başlat, oturumda `/` yaz; `/book-to-skill` görünmeli.

**İlk görev**

```
/book-to-skill ~/Kitaplar/pazarlama-kitabi.pdf pazarlama
Dönüştürme bitince bana skill'in bölüm listesini göster. Sonra /pazarlama ile şunu sor: "Kitaba göre bir lansman postunun ilk cümlesi nasıl olmalı?" Cevabı hangi bölümden aldığını da yaz.
```

---

## 9. Ponytail — Gereğinden fazla kod yazdırmamak

Ajanı "odadaki en tembel kıdemli geliştirici" gibi düşündürür: en iyi kod, hiç yazılmayan koddur. Sadece işin gerektirdiği kadar kod, testler yerinde. Lisans: MIT. Ek ayar gerekmez.

**Kurulum — Claude Code içinde**

```
/plugin marketplace add DietrichGebert/ponytail
/plugin install ponytail@ponytail
```

**Opsiyonel:** Varsayılan seviyeyi `~/.config/ponytail/config.json` dosyası veya `PONYTAIL_DEFAULT_MODE` ortam değişkeniyle ayarlayabilirsin; şart değil.

**Doğrula:** Oturumda `/plugin` yaz; kurulu listede `ponytail` görünmeli.

**İlk görev**

```
Bu projede iletişim formuna e-posta doğrulaması ekle. En az kodla yap: yeni bağımlılık ekleme, mevcut yardımcı fonksiyonları kullan. Bitince kaç satır eklediğini ve hangi testin bunu doğruladığını söyle.
```

---

## 10. Caveman — Token faturasını küçültmek

"Az kelime, aynı iş." Kısa cevaplar, küçültülmüş araç çıktıları; orijinal çıktı her zaman geri alınabilir. Skill + yerel proxy olarak çalışır. Lisans: Apache-2.0.

**Kurulum — Claude Code içinde (plugin)**

```
/plugin marketplace add JuliusBrussee/caveman
/plugin install caveman@caveman
```

**Alternatif — terminalden tek satır**

```bash
claude plugin marketplace add JuliusBrussee/caveman && claude plugin install caveman@caveman
```

**Tam kurulum (skill + proxy, birden çok ajan):** `npx @caveman-ai/cli@latest`. Bu yol proxy'yi de kurar; ne yaptığını görmek için önce reponun README'sindeki "Privacy" bölümünü oku.

**Doğrula:** Oturumda `/caveman-stats` yaz; bu oturumun gerçek token kullanımını göstermeli.

**İlk görev**

```
Bu projedeki testleri çalıştır, sadece başarısız olanları ve nedenini tek satırda söyle. Uzun açıklama yapma. Sonunda /caveman-stats sonucunu göster.
```

---

## 11. Superpowers — "Bitti" demeden önce gerçekten bitirmek

Ajan için bir geliştirme metodolojisi: önce ne istediğini sorar, planı kısa parçalar halinde gösterir, testi önce yazar, sonra kodlar ve kontrol etmeden "tamam" demez. Lisans: MIT.

**Kurulum — Claude Code içinde (resmi marketplace)**

```
/plugin install superpowers@claude-plugins-official
```

**Alternatif marketplace**

```
/plugin marketplace add obra/superpowers-marketplace
/plugin install superpowers@superpowers-marketplace
```

**Doğrula:** Oturumda `/plugin` yaz; kurulu listede `superpowers` görünmeli.

**İlk görev**

```
Superpowers akışıyla ilerle: Instagram yorumlarındaki anahtar kelimeleri sayan küçük bir Python betiği istiyorum. Önce bana 3 soru sor, sonra planı göster, onayımdan sonra testleri yaz ve en son kodu yaz. Testler geçmeden "bitti" deme.
```

---

## 12. Toplu doğrulama

```bash
echo "— Araçlar —"
for c in claude node npx python3 git ffmpeg; do
  if command -v "$c" >/dev/null 2>&1; then echo "✓ $c"; else echo "✕ $c (yok)"; fi
done
echo "— skills CLI —"
npx skills list 2>/dev/null
echo "— MCP —"
claude mcp list 2>/dev/null
```

```powershell
# Windows
foreach ($c in "claude","node","npx","python","git","ffmpeg") {
  if (Get-Command $c -ErrorAction SilentlyContinue) { "✓ $c" } else { "✕ $c (yok)" }
}
npx skills list
claude mcp list
```

Plugin olarak kurulanları görmek için Claude Code oturumunda `/plugin` yaz. Slash komutlarını (`/unslop`, `/humanizer`, `/last30days`, `/book-to-skill`) görmek için oturumda `/` yaz.

---

## 13. Sorun giderme

| Belirti | Çözüm |
|---|---|
| `/plugin` komutu terminalde "bulunamadı" diyor | `/plugin` Claude Code oturumunun **içinde** çalışır. Terminalde `claude plugin ...` biçimini kullan. |
| Yeni skill/plugin görünmüyor | Claude Code'u kapatıp yeniden aç. Projeye kurduysan Claude'u o proje klasöründen başlat; her yerde istiyorsan `-g` ile kur. |
| Humanizer plugin'i kurulmuyor | `claude --version` 2.1.142'den eskiyse `claude update` çalıştır ya da Bölüm 5'teki `npx skills add` yolunu kullan. |
| `npx skills add` başka bir ajana kurdu | Seçicide Claude Code'u işaretle ya da `--agent claude-code` ekle. |
| pip → **externally managed environment** | Bölüm 7'deki gibi bir sanal ortam (venv) aç ve içinde kur. |
| `scrapling install` hata veriyor | `scrapling install --force` ile tekrar dene. |
| `claude mcp add` sonrası Scrapling görünmüyor | `which scrapling-mcp` boş dönüyorsa venv aktif değildir; `source ~/.venvs/scrapling/bin/activate` çalıştırıp komutu tekrarla. |
| book-to-skill bir PDF'i okuyamıyor | Skill'in önerdiği çıkarıcı komutunu çalıştır; taranmış (resim) PDF'ler metin içermeyebilir. |
| Unslop story video oluşmuyor | `ffmpeg -version` çalışmıyorsa FFmpeg'i kur ve PATH'e ekle. |
| Komut README'dekinden farklı davranıyor | Bu repolar çok hızlı güncelleniyor; ilgili reponun README'sine bak. |

---

## 14. Seçim tablosu ve ilk hafta planı (carousel'deki 12. sayfa)

| Sorunun | Yaman |
|---|---|
| Siten AI kokuyor | Unslop |
| Tasarım kararı yok | UI/UX Pro Max |
| Şema lazım | Diagram Design |
| Metin robot gibi | Humanizer |
| Gündemi takip etmek | Last 30 Days |
| Site botu engelliyor | Scrapling |
| Kitap / doküman yığını | book-to-skill |
| Kod şişiyor | Ponytail |
| Token faturası | Caveman |
| "Bitti" deyip bitirmiyor | Superpowers |

**Önerilen ilk hafta (her gün bir yama):**

| Gün | Yama | Görev | Neye bak |
|---|---|---|---|
| **PZT.** | Last 30 Days | Nişinde bu ay ne konuşuluyor, bul. | Gerçekten güncel mi, kaynak linkleri var mı? |
| **SAL.** | book-to-skill | En çok başvurduğun kitabı skill yap. | Cevap doğru bölümden mi geliyor? |
| **ÇAR.** | Humanizer | Bir gönderini insanlaştır. | Anlam korundu mu? |
| **PER.** | UI/UX Pro Max + Unslop | Bir sayfanın tasarım sistemini çıkar, sonra AI izlerini temizle. | Önce/sonra farkı belirgin mi? |
| **CUM.** | Superpowers + Ponytail | Küçük bir özelliği plan-test-kod sırasıyla, en az kodla yaptır. | Testler geçti mi, kaç satır eklendi? |
| **Bonus** | Caveman | Aynı görevi Caveman açık ve kapalı dene. | `/caveman-stats` farkı ne gösteriyor? |
| **Bonus** | Diagram Design · Scrapling | Bir süreci şemaya dök; izinli bir sayfadan veri çek. | Şema tek bakışta anlaşılıyor mu? |

**Puanlama (her yama için 1–5):**

| Yama | Sonuç kalitesi | Hız | Kurulum kolaylığı | Gerçekten kullanır mıyım? | Toplam |
|---|---|---|---|---|---|
| | | | | | |

3'ün altında kalanı kaldır (Bölüm 15). Az ama işe yarayan kurulum, çok ama dağınık kurulumdan iyidir.

---

## 15. Kaldırma

**Plugin olarak kurulanlar** (Unslop, UI/UX Pro Max, Diagram Design marketplace sürümü, Humanizer, Last 30 Days, Ponytail, Caveman, Superpowers): Claude Code oturumunda `/plugin` yaz, açılan menüden ilgili plugin'i seçip kaldır.

**skills CLI ile kurulanlar**

```bash
npx skills list                       # kurulu skill adlarını gör
npx skills remove diagram-design
npx skills remove book-to-skill
npx skills remove last30days -g       # -g ile kurduysan
```

book-to-skill'i elle klonladıysan: `rm -rf ~/.claude/skills/book-to-skill`

**UI/UX Pro Max (CLI ile kurduysan)**

```bash
uipro uninstall
```

**Caveman (tam kurulum yaptıysan)**

```bash
npx -y github:JuliusBrussee/caveman -- --uninstall
```

**Scrapling**

```bash
claude mcp remove ScraplingServer
rm -rf ~/.venvs/scrapling
```

---

## Kaynaklar

- Unslop — github.com/heydamir/unslop
- UI/UX Pro Max — github.com/nextlevelbuilder/ui-ux-pro-max-skill
- Diagram Design — github.com/cathrynlavery/diagram-design
- Humanizer — github.com/blader/humanizer
- Last 30 Days — github.com/mvanhorn/last30days-skill
- Scrapling — github.com/D4Vinci/Scrapling · scrapling.readthedocs.io/en/latest/ai/mcp-server.html
- book-to-skill — github.com/virgiliojr94/book-to-skill
- Ponytail — github.com/DietrichGebert/ponytail
- Caveman — github.com/JuliusBrussee/caveman
- Superpowers — github.com/obra/superpowers
- skills CLI — github.com/vercel-labs/skills

Komutlar Kasım 2026'da repo README'lerinden ve resmi dokümanlardan kontrol edildi. Bu repolar çok hızlı güncelleniyor; bir komut çalışmazsa önce ilgili reponun README'sine bak.

Bölüm 14'teki plan ve puanlama kişisel önerimdir, resmi bir karşılaştırma değildir. Her bölümdeki "İlk görev" promptları bu rehber için yazıldı; kendi işine göre uyarla.

---

**@firat_ozbey_** · Senin Claude'unun en büyük kör noktası hangisi? Yorumda yaz.
