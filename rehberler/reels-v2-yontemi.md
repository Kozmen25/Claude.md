# Reels v2 yöntemi (Openwork + Memos videolarından, 20 Aralık 2026)

Temel motor `reels-video-uretim-yontemi.md` ve `reels-motoru/`. v2 şunları ekler. Ömer: "artık videolar böyle üretilecek".

## Her videoda zorunlu
1. **Yeni ortam**: hiçbir ortam tekrar edilmez. Kullanılanlar: karlı Boğaz vapuru (Claude Projeler), Kapadokya gündoğumu + balonlar (Openwork), yağmurlu neon Tokyo gecesi (Memos). Arka plan kodla (cv2), neon parıltı katmanları ayrı, titreme, yağmur, dalga halkaları.
2. **Konu araştırması Composio ile**: GitHub (Composio GitHub araçları, bağlı hesap Kozmen25), serper/getanyapi. README'den gerçek bilgi al, rakamı uydurma.
3. **En az 10 gerçek görsel**: repo README ekran görüntüleri ve logoları (`raw.githubusercontent.com/<org>/.github/...`), Wikimedia logoları (`commons.wikimedia.org/wiki/Special:FilePath/<ad>?width=600`). Ağ listesi: raw.githubusercontent.com, avatars.githubusercontent.com ve commons.wikimedia.org açık; github.com/user-attachments ve çoğu api.github.com kapalı. Gerçek kişi, özel kişi, çocuk fotoğrafı ve katkıcı avatarları kullanılmaz.
4. **Blender karakterleri**: `pip install bpy`, `blender/chars.py` (Robo, Kutu, Kuş) ve `chars2.py` (Defter, Sunucu, Kalem). Cycles CPU, 40 örnek, Standard view transform, world strength 0.45, 640x640 şeffaf PNG. Her videoda konuya uyan yeni karakter(ler) tasarla, kartlarda ve sol altta "misafir" olarak kullan.
5. **Sonda yorum çağrısı**: repo videolarında "Linki istiyorsan beni takip et, yoruma REPO yaz." Genel videolarda yorum sorusu. Yorum→DM görevi repoyu "tamam" cevabından sonra gönderir.
6. Ses tek take, selfmantrend, yalnızca seslab-ses-fabrikasi deposu üzerinden (istekler/<ad>.json). Metinde kısaltmaları okunuş yazımıyla yaz (Dokır, Markdaun, Kırom, M I T); altyazı SENT listesine doğru yazımı.

## Düzen sabitleri
Kart y 250-890 (yükseklik <=640), altyazı y=955, kukla ayak y=1790, kukla boyu 770, misafir karakter x=125 boy 300 sol altta, sağ 230 px boş, marka @omershowr y=105, baloncuk (185,1135). Karışım: ses 0.8, sfx 0.7, müzik 0.45 (7. sn), son 1.2 sn fade, `amix normalize=0`, `alimiter=limit=0.95`. Render iki işlemle (`build3.py 0 520` ve `520 1040`), ~2 dk.

## Dosyalar
- `reels-motoru-v2/build2.py, cards2.py, sfx2.py`: Openwork (Kapadokya).
- `reels-motoru-v2/v3-neon-tokyo/`: Memos. `bg3.py` arka plan, `build3.py` motor, `cards3.py` kartlar, `sfx3.py`, `timing.py`.
- `reels-motoru-v2/blender/`: karakter betikleri ve PNG'ler.
Yeni video: v3 klasörünü kopyala, `bg3.py` yerine yeni ortam, `cards3.py` ve `timing.py` SENT listesini değiştir. Gerekli ses/kit dosyaları (`kitT/`, `ses.mp3`, `env.npy`, müzik) depoda yok; `reels-motoru/kitT` kullan.

## Yayın zamanlama yöntemi
Instagram Graph API'nin kendi zamanlaması yok. Yöntem: mp4'ü herkese açık `Kozmen25/reels-videolar/videos/<ad>.mp4` deposuna yükle (raw URL 200 döndürmeli), her video için tek seferlik zamanlanmış görev oluştur: "Yayın: <Ad> (IG + YouTube) <gün> <saat>", `run_once_at` Europe/Istanbul. Görev IG Reels (thumb_offset 1500, kapak beyaz olmasın), YouTube Shorts (başlık sonu #Shorts, kategori 28) ve TikTok yükler; repo videolarında `repo_map.json`'a kayıt ekler. Günlük saatler: 11:12, 17:12, 21:12. Açıklama: ilk 125 karakterde kanca, tek çağrı, <=5 hashtag, son satır "🎙️ Seslendirme yapay zekâ ile üretilmiştir."
