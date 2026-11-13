# HORUS — başka bilgisayara kurulum rehberi

> **Tüm sistemi (HORUS + Thoth + Grabbit) sıfırdan kuruyorsan önce `memte1410-design/tot-sesli-asistan` deposundaki `GENEL-KURULUM.md` dosyasını oku:** önce kurulacak programlar, depolar, MCP'ler ve sıra orada.

> **Bu dosya Claude Code için yazıldı.** Kullanıcı "bu depoyu kur" dediyse adımları sırayla sen uygula,
> her adımdan sonra çıktıyı kontrol et. Kullanıcıya yalnızca işaretli (👤) adımları yaptır.
> Kullanıcı yeni başlayan olabilir: kısa, Türkçe, adım adım anlat.

## Bu proje ne?

HORUS, Claude Code'un Windows masaüstünü kullanmasını sağlayan bir MCP sunucusu: ekran görüntüsü,
tıklama, yazma, pencere/uygulama, PowerShell, dosya, kayıt defteri, medya ve YouTube araçları.
[CursorTouch/Windows-MCP](https://github.com/CursorTouch/Windows-MCP) projesinin çatalıdır; teknik mimari
için `CLAUDE.md` ve `README.md` (üst proje belgeleri) geçerli. Bu çatalda eklenenler:

- **Telemetri yok** (üst projedeki PostHog kapalı).
- `Media` (oynat/duraklat/ses) ve `YouTube` (kanal kısayoluyla video açma) araçları.
- `Click(name=..., window_name=...)`: düğmeyi görünen adıyla bulur (önce Snapshot gerekmez).
- `Guide` (öğretici mod): tıklamaz, düğmeyi turuncu çerçeveyle gösterir, kullanıcının tıklamasını bekler.
- `Recipe`: adım dizisini kaydeder/tekrar oynatır (`%LOCALAPPDATA%\HORUS\recipes`).
- Kullanıcı fareyi/klavyeyi kullanırken araçlar `USER_CONTROL` hatası verip bekler (fare kapışması olmaz).
  Bu hatayı alan Claude ~6 sn bekleyip aynı adımı tekrar denemeli.
- Tıklama önizleme: imleç hedefe kayıp 0.3 sn bekler (`HORUS_CLICK_PREVIEW=0` kapatır).
- Durdurma bayrağı `%LOCALAPPDATA%\HORUS\halt` (Thoth sesli asistanı "Tot dur" deyince yazar).

## Gereksinimler

- Windows 10/11
- [uv](https://docs.astral.sh/uv/) — `winget install astral-sh.uv` (Python 3.14'ü uv kendisi indirir)
- Claude Code

## Kurulum adımları

1. **Depoyu indir** (👤 gizli depo: kullanıcının GitHub'da davet edilmiş olması gerekir):
   ```powershell
   gh repo clone memte1410-design/HORUS C:\Projeler\HORUS
   cd C:\Projeler\HORUS
   git checkout horus-v1
   ```
   Aşağıda bu klasöre `HORUS` diyoruz.

2. **Ortam ve test:**
   ```powershell
   uv sync
   uv run pytest -q
   ```

3. **Claude Code'a ekle** (kullanıcı kapsamında, tüm projelerde görünsün):
   ```powershell
   claude mcp add --scope user horus -- HORUS\.venv\Scripts\horus.exe serve
   ```
   `HORUS` yerine gerçek tam yolu yaz. Sonra 👤 Claude Code'u yeniden başlat; `/mcp` içinde `horus` bağlı görünmeli.

4. **(Önerilir) Sık araçlara izin ver** — `~/.claude/settings.json` → `permissions.allow` içine:
   `mcp__horus__Screenshot`, `mcp__horus__Snapshot`, `mcp__horus__Click`, `mcp__horus__Scroll`,
   `mcp__horus__Move`, `mcp__horus__Shortcut`, `mcp__horus__Type`, `mcp__horus__Wait`, `mcp__horus__WaitFor`,
   `mcp__horus__App`, `mcp__horus__ControlStatus`, `mcp__horus__Media`, `mcp__horus__YouTube`.
   PowerShell / FileSystem / Registry / Process **izin sorarak** kalsın (güvenlik).

5. **Dene:** Claude'a "ekrana bak" de → `mcp__horus__Screenshot` çalışmalı.

## Kişiye özel olanlar

- `data/yt_channels.json` — YouTube aracının kanal kısayolları (sahibinin kanalları); yeni kişi kendi
  kanallarıyla değiştirebilir.
- `scripts/switch-to-horus.ps1`, `scripts/rollback-to-windows-mcp.ps1` — sahibinin eski Windows-MCP
  kurulumundan geçiş betikleri; yeni kurulumda **çalıştırma**.
- `docs/` içindeki planlarda sahibinin yolları geçer; sadece tarihçe, kurulumu etkilemez.

## Güvenlik notu

Bu araç Claude'a fare, klavye, PowerShell ve kayıt defteri erişimi verir. İzin listesine yalnızca
yukarıdaki okuma/tıklama araçlarını ekle; sistem değiştiren araçlar her seferinde onay istesin.
