# Caveman — Claude Code kurulumu

Kaynak: github.com/JuliusBrussee/caveman (Apache-2.0)

Ne yapar: Ajanın yanıtlarını kısa, "mağara adamı" üslubunda yazdırır. Çıktı tokenını ~%65-75 azaltır, teknik doğruluğu korur.

## Kurulum (önerilen: plugin)

Claude Code oturumunun içinde:

```text
/plugin marketplace add JuliusBrussee/caveman
/plugin install caveman@caveman
```

Ya da terminalden:

```bash
claude plugin marketplace add JuliusBrussee/caveman && claude plugin install caveman@caveman
```

## Doğrulama

- Oturumda `/caveman-stats` yaz; kullanım istatistiği görünmeli.

## Dikkat

- `npx @caveman-ai/cli@latest` tam kurulum, proxy ve statusline de ekler. Bu rehberdeki "Privacy" bölümünü okumadan kullanma. Plugin yolu daha sade ve yeterli.
- Plugin hook'ları her oturum başında otomatik çalışır.
- Kaldırmak için Claude Code'da `/plugin` menüsünden caveman'i sil.
