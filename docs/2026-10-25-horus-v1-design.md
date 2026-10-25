# HORUS v1 — Tasarım Belgesi

Tarih: 2026-10-25 · Durum: taslak (onay bekliyor)

## 1. Ne ve neden

HORUS, kullanıcının bilgisayarını Claude Code'un (bir MCP sunucusu üzerinden) görmesini ve kontrol etmesini sağlayan kişisel araçtır. Windows-MCP 0.8.8'in (CursorTouch, yazar Jeomon George, MIT lisansı) bize ait, adı değiştirilmiş bir çatalıdır (fork). Yayınlanmayacak; tek kullanıcı, tek bilgisayar.

Uzun vadeli vizyon (kullanıcının sözleri): bilgisayarın yapay zekâsı olmak; bir sorun çıktığında ekrana bağlanıp sorunu analiz etmek, yardım etmek, gerekirse çözmek; çok ileride sesli asistan. Kullanıcının en büyük şikâyeti: yapay zekânın sorunu tam anlamaması / çözememesi.

**v1'in tek hedefi (kullanıcının sözü):** "bilgisayarıma erişimi yapay zekanın senin eli gözü olması, olabildiğince hızlı ve doğru aksiyon alabilmesi."

Bugünkü durum: aynı iş dört parçaya dağılmış — `E:\MCP\windows-mcp\.venv` içinde pip paketi olarak kurulu Windows-MCP (elle yamalı), `E:\Proje\1DMG\tools\media.ps1` ve `yt.ps1` betikleri, Chrome eklentisi, `/dc` skill'i. Paket yamalı olduğu için bir güncelleme yamayı siler.

## 2. Hedefler

1. **Sahiplik:** Kod `E:\HORUS` altında, bizim git deposumuzda. Güncelleme yamaları silmez; her değişiklik geçmişte görünür.
2. **Hızlı:**
   - Ekran gerektirmeyen işler ekransız yapılır (medya, YouTube açma). Bu iki betik HORUS'un kendi MCP araçları olur (`Media`, `YouTube`), PowerShell çağırma yükü olmadan.
   - Ekran gerektiğinde önce bölge (region) ekran görüntüsü kullanılır — bu özellik 0.8.8'de zaten var, korunur.
3. **Doğru:**
   - `Media`: işlemden sonra hedef duruma (Playing/Paused) gelindiğini doğrular, sonucu (uygulama | durum | başlık) döndürür; `app` filtresi ile yalnız istenen uygulamayı (ör. Chrome) etkiler. Mevcut `media.ps1` davranışı birebir korunur.
   - `YouTube`: kanal handle'ı + n → RSS (UULF, Shorts hariç) → Chrome'da açar, önceki Chrome videosunu duraklatır, yeni videonun oynadığını doğrular. Mevcut `yt.ps1` davranışı ve `yt_channels.json` önbelleği korunur.
4. **Kullanıcıyı rahatsız etmemek:** Kullanıcı fare/klavyeye dokununca HORUS durur (0.8.8 davranışı). Bekleme süresi şu an 5 sn; elle yama yerine **ayar** olur (ortam değişkeni, varsayılan 5.0).
5. **Geri dönüş yolu:** Eski kurulum (`E:\MCP\windows-mcp`) silinmez; Claude Code ayarında `windows-mcp` yerine `horus` kaydedilir, sorun çıkarsa tek komutla eskiye dönülür.

## 3. Hedef olmayanlar (v1'de yok)

- Sesli asistan.
- Sormadan kendi kendine sorun tespit/düzeltme (otomatik mod).
- Yayınlama, paketleme, PyPI.
- Discord'a özel işler — Chrome eklentisi + `/dc` skill'inde kalır.
- Yeni yetki sınırları / yasak listesi: **v1'in yetkileri Windows-MCP 0.8.8 ile aynı** (kullanıcı kararı: "şuanlık yok, windows mcp gibi olsun başta, ileride kendimiz yapılandırırız").
- Windows-MCP'nin diğer araçlarını yeniden yazmak / yeniden düzenlemek.

## 4. Anti-hedefler (çalışsa bile başarısızlık sayılır)

- Bugün çalışan bir şeyin bozulması: ekran görüntüsü, tıklama, yazma, Snapshot, PowerShell aracı vb. 0.8.8 ile aynı çalışmalı.
- Yanlış uygulamayı etkilemek (ör. Opera'daki videoyu durdurmak). Kullanıcı Opera'yı kullanmamızı istemiyor.
- Telemetri / dışarıya veri göndermek.
- Herhangi bir şeyin H: diskine kurulması (disk ölüyor).

## 5. Kısıtlar

- Konum: `E:\HORUS` (kod), `E:\HORUS\docs` (belgeler). H: kullanılmaz.
- Windows 11, Python 3.14, uv; uv önbelleği ve Python kurulumu E: altında (mevcut `E:\MCP` düzeni gibi).
- MIT: orijinal `LICENSE` ve "Copyright (c) Jeomon George" satırı korunur; README'de "Windows-MCP çatalıdır, resmi değildir" yazar.
- Kalıcı silme yok; kaldırılan dosyalar Geri Dönüşüm Kutusu'na.
- Sistem/güvenlik ayarı değiştirilmez.
- Kullanıcı yeni başlayan; adımlar Türkçe ve sade anlatılır, Claude Code yeniden bağlama (/mcp) gibi kullanıcı adımları açıkça söylenir.

## 6. Kararlar

**Kullanıcının kararları:**
- Ad: HORUS. Kişisel kullanım, yayın yok.
- Temel: Windows-MCP. v1 önceliği: hızlı + doğru eller/gözler.
- v1 yetkileri Windows-MCP ile aynı.
- Teknik seçimler şimdilik Claude'da; ileride birlikte değiştirilebilir.

**Claude'un kararları (kullanıcı itiraz edebilir):**
- Dil Python kalır; MCP sunucusu olarak Claude Code'a stdio ile bağlanır.
- Kaynak: GitHub'daki Windows-MCP **v0.8.8 etiketi** (testler ve pyproject dahil), pip'le kurulmuş paket değil. 5 sn yaması bu kaynağa ayar olarak yeniden uygulanır.
- Paket/modül ve komut adı `horus` olur (`windows_mcp` → `horus`); MCP sunucu adı `horus`.
- Telemetri (PostHog analytics) kodu tamamen çıkarılır (sadece kapatılmaz).
- Bekleme süresi ayarı: ortam değişkeni `HORUS_USER_QUIET_S`, varsayılan 5.0.
- `Media` ve `YouTube` araçları Python'a taşınır (Windows medya oturumu API'si — ör. `winrt`/`winsdk` paketi — ve RSS); taşıma mümkün değilse/yavaşsa mevcut .ps1 betikleri HORUS içinden çağrılır. Ses tuşları (volup/voldown/mute) da `Media`'ya girer.
- Git deposu `E:\HORUS`'ta; uzak depo (GitHub) yok.
- `Media`'da `app` verilmezse varsayılan **Chrome** olur (kullanıcı: "Opera'yı tamamen unut, işin sadece Chrome ile"). Opera oturumuna hiçbir komut gitmez; `media.ps1`'den tek bilinçli fark budur.
- `Media` ve `YouTube` kullanıcı-etkinlik beklemesine (`HORUS_USER_QUIET_S`) **girmez**: fare/klavye kullanmazlar, beklemek hız hedefini bozar. Ses kontrolü sahte tuş yerine Windows ses API'siyle yapılır (tuş basmadığı için beklemeye gerek kalmaz).
- Geçiş kapsamı: `C:\Users\edm_a\.claude.json`'daki MCP kaydı (`horus`, telemetri env'leri artık gereksiz), `C:\Users\edm_a\.claude\settings.json`'daki izinler (bugün izinli olan 11 `mcp__windows-mcp__*` aracının `mcp__horus__*` karşılıkları + `Media` + `YouTube`; PowerShell/FileSystem/Registry/Process bugünkü gibi izin sorar) ve araç adlarını anan hafıza dosyaları güncellenir. Geri dönüş: bu iki ayar dosyasının geçiş öncesi yedeği + `windows-mcp` kaydını geri ekleme komutu.

## 7. Başarı ölçütleri

- HORUS Claude Code'a bağlı, `windows-mcp` kaydı yerine geçmiş; 0.8.8'in tüm araçları çalışıyor (orijinal testler geçiyor + elle duman testi: Screenshot bölge, Click, Type, Snapshot).
- Kullanıcı fareyi oynatınca bekleme 5 sn; ortam değişkeniyle değiştirilebiliyor.
- `Media status/play/pause` Chrome'u hedefleyip doğru sonucu döndürüyor, Opera'ya dokunmuyor.
- `YouTube` "elraenn 1" isteğinde videoyu açıp oynatıyor; süre mevcut `yt.ps1`'den (önbellekli ~0,25 sn + oynatma kontrolü) yavaş değil.
- Dışarıya telemetri isteği yok.
- Eski `windows-mcp`'ye geri dönüş komutu belgelenmiş ve denenmiş.

## 8. Builder'a bırakılanlar

- Yeniden adlandırmanın mekaniği (import yolları, entry point, logo/metinler).
- Media/YouTube'un Python'da hangi kütüphaneyle yazılacağı; .ps1'ye geri düşme kararı (ölçüme göre).
- Test kurgusu (yeni araçlar için küçük testler).
- `E:\Proje\1DMG\tools` içindeki .ps1 betikleri v1'de yerinde kalır (izinli komutlar ayarda bağlı); HORUS'a taşındıktan sonra kaldırılıp kaldırılmayacağı kullanıcıya sorulur.
