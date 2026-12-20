# Hepsiburada "Efsane Kasım 2026" video çalışması (20 Aralık 2026)

## Sonuç
- Son sürüm: ornek_hepsiburada_sinema.mp4 (37.4 sn, -14.6 LUFS). Hiçbir şey paylaşılmadı.
- Referans: 111 sn bağaj-barkod videosu (karanlık sinematik 3D, DOF/bloom, üstte tek satır altyazı, sağ altta avatar). Kodla tam seviyeye çıkılamıyor; yapay zekâ sahne üretimi (ElevenLabs) kredi harcar, kullanıcı "kredi harcama" dedi. Higgsfield yasak.

## Doğrulanmış rakamlar (Hepsiburada, 1 Aralık 2026 açıklaması)
~3 milyon indirim kuponu; 81 ilin hepsinden sipariş; en yoğun gün 11 Kasım, zirve 21:00; elektronikte cep telefonu + robot süpürge; elektronik dışı oto lastik + sıvı çamaşır deterjanı; cam silme robotu satışı +%91; en çok artış Niğde; en hızlı teslimat 47 dk (HepsiJET). 2022 ve 2025 rakamları eski, kullanma.

## Teknik tarif
- Python + cairocffi + PIL + OpenCV, kareler ffmpeg'e boru (720x1280, 24 fps, loudnorm -14 LUFS). Betikler: lib.py, v_2b.py, v_pil.py, v_sip.py, v_sip2.py, v_hb.py (konteyner /home/claude/repo/ornek, geçici).
- Three.js sahneleri: gr/dep.html + shot3.js (playwright + Chrome, swiftshader). DARK=1 ile karanlık sinematik mod (noktasal turuncu/mavi ışık, parlak zemin, ShadowMaterial). Parlama: parlak bölgeyi çeyrek boyutta bulanıklaştırıp ekle + vinyet.
- Gerçek site ekranı: kullanıcının PC'sinde headless Chrome (iPhone UA, --window-size=500,1200, --force-device-scale-factor=2, --virtual-time-budget=20000, --screenshot) Desktop Commander start_process ile; dosyalar D:\CLAUDE İNSTAGRAM\hb\. Bulut kabuğu hepsiburada.com'a erişemez (403).
- Ses: SesLab selfmantrend klonu (voice_id ce419a3d-3d61-4b17-98ab-601342ef17b1), tek take.

## Ders / kurallar
- Başkasının videosunun birebir kopyası yapılmaz; kendi sözleri ve sahneleriyle yapılır.
- Satıcı ürün fotoğrafları üçüncü taraf telif riski taşır.
- Kapak: ilk kare turuncu, yüklemede thumb_offset 1500.
- Bekleyen: zamanlanmış görevler (yorum→DM, günlük analiz) için karar verilmedi.
