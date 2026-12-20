# Reels video üretim yöntemi (Ömer, @omershowr)

Onaylanan örnek: "Claude Projeler Reels" (35 sn, 9:16). Betikler ve karakter dosyaları `reels-motoru/` klasöründe.
Hepsi kodla üretilir. Higgsfield yok, video üretici yapay zekâ yok.

## Kurallar (Ömer'in tercihleri)
- Ses: SesLab, selfmantrend klonu, her video için tek take. Robot sesi `elif`.
- Müzik: "Hell's Kitchen (Truth Fadeaway) INSTRUMENTAL", 7. saniyeden başlar, ses altında. Son onaylı seviye: loudnorm -26 LUFS yatağı, ardından `volume=0.45`.
- Her videoda altyazı, hareketli kartlar, baloncuklar, glitch geçişler, giriş bipi.
- İlk kare beyaz olmaz (kapak için). Her videoda farklı ortam; kullanılan ortam: karlı Boğaz vapuru.
- Gerçek içerik: kaynaklı kart. 10'a ulaşamazsa dürüstçe söyle.
- Bitmiş veya paylaşılmış videolara dokunma. Onaysız yayınlama.

## Adımlar
1. **Senaryo**: ig-reel skill'i. Kanca, kısa cümleler, son cümle çağrı.
2. **Ses**: `seslab-ses-fabrikasi` deposuna `istekler/<ad>.json` ekle ve `main`'e push et. Workflow `sesler/<ad>/ses.mp3` üretir, `git pull` ile al. Kredi harcar, Ömer'in onayı şart. API anahtarı hiç istenmez.
3. **Zamanlama** (`timing.py`): ses 16 kHz wav, 100 Hz RMS zarfı (`env.npy`). Duraklamaları bul (>=0,14 sn). Cümle sınırlarını DP ile duraklamalara oturt (karakter oranına en yakın). Kelime zamanı cümle içinde harf sayısına orantılı. Kelime damgası gerçek değil, tahmin.
4. **Karakter** (`rigmod.py`): şeffaf 3D dönüş setinden (`kitT/on.png`) tek katmanlı kukla. Sağ kol pivottan döner (el sallama), ağız ses zarfıyla açılır (`mouth_at`), nefes ve hafif sallanma. Bilinen kusur: omuzda koyu daire.
5. **Sahne** (`build.py`): arka plan kodla (gökyüzü, siluet, köprü, su, korkuluk, Noel ışıkları, kar). Kartlar `cards.py`, her cümleye bir kart, pop animasyonu. Düzen: kart y 250-840, altyazı y~935, karakter altta, sağda 230 px boş. Kare kare JPEG, iki işlemle (`python3 build.py a b`).
6. **SFX** (`sfx.py`): bip, geçiş whoosh, tık sesleri, numpy ile.
7. **Karışım**: ses `volume=0.8`, müzik `atrim`, `volume=0.45`, son 1,2 sn fade, SFX `0.7`, `amix normalize=0`, `alimiter`. Sonra `ffmpeg` ile libx264 crf 20, yuv420p.
8. **Kontrol**: örnek karelerden kontak sayfası, ilk kare parlaklığı, kart taşmaları. Hata deseni: `back()` easing sıfıra çok yakın pozitif döndürür, `p<=1e-3` eşiğiyle ele.

## Çalıştırma
```
cd reels-motoru
python3 timing.py                # env.npy ve timing.json gerekir (sesten üret)
python3 build.py 0 1063          # kareler fr/ altına
ffmpeg -framerate 30 -i fr/%05d.jpg ...
```
`env.npy`: 16 kHz wav üzerinde 320 örnek pencere, 160 hop RMS. Bu videonun sesi ve müziği depoda yok.
