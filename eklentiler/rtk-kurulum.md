# RTK (Rust Token Killer) — Claude Code kurulumu

Kaynak: github.com/rtk-ai/rtk (resmi repo)

Ne yapar: Komut çıktılarını (git, ls, grep, test vb.) LLM'in okuduğu tokena indirgeyen tek binary'lik bir CLI proxy'si. Sayfada 60-90% tasarruf iddia ediliyor.

## Kurulum

- macOS / Homebrew: `brew install rtk`
- Windows: `winget install rtk-ai.rtk`
- Linux / macOS / WSL / Git Bash:
  `curl -fsSL https://raw.githubusercontent.com/rtk-ai/rtk/refs/heads/master/install.sh | sh`
  (Pipe-to-shell. Çalıştırmadan önce script'i okumanı öneririm.)

## Doğrulama

- `rtk gain` — bu RTK'nın doğru sürümü mü? (crates.io'da başka bir "rtk" projesi var.)

## Claude Code'a bağlama

- `rtk init -g`
- Claude Code'u yeniden başlat. Bundan sonra `git status` gibi komutlar otomatik RTK'dan geçer.

## Dikkat

- Bash komutlarını hook ile süzdüğü için dosya okuma gibi yerleşik araçlar bu hook'tan geçmez.
- Sorun yaşarsan çıktıyı filtrelemeden çalıştırmak için `rtk proxy <komut>` kullan.
- Telemetri varsayılan olarak kapalı. Açmak için `rtk telemetry enable` gerekir; açma.
- Kaldırmak için rtk'nın kendi dokümanındaki uninstall adımını izle.
