# Control Your PC

Control your Mac from a Windows PC on the same network. A small, quiet desktop app over SSH.

[Türkçe](#türkçe)

![Overview](docs/overview.png)

## What it does

| | |
| --- | --- |
| **Overview** | Battery, uptime, free storage. Wake, display off, sleep, keep awake. Volume. Send a notification, open an app or a link on the Mac. Clipboard both ways. |
| **Terminal** | Opens a Mac shell or Claude Code in a new window on your PC, in a folder you choose. Runs one-off commands inline. |
| **Files** | Upload to and download from a folder on the Mac. Asks before replacing a file on the Mac and never overwrites a file on your PC. Nothing is ever deleted. |
| **Screen** | Screenshots of the Mac's display, optionally every 5 seconds. |

![Files](docs/files.png)

## Privacy

- Uses only the OpenSSH client built into Windows (`ssh`, `scp`, `ssh-keygen`).
- Talks to no server other than your Mac. No accounts, no telemetry.
- Your Mac password is typed once, into an SSH window, when installing the key. The app never sees or stores it.
- Settings live in `%USERPROFILE%\.control-your-pc\settings.json`.

## Setup

1. **On the Mac:** System Settings → General → Sharing → **Remote Login**. Allow only your user.
2. **In the app (Setup):** enter the Mac's Local hostname (e.g. `MacBook.local`) and your Mac username.
3. **Create** a key, then **Install** it. A window asks for your Mac password once.
4. **Test connection.** Green means ready.
5. Optional: on the Mac, System Settings → Battery → Options → **Wake for network access**, so the Wake button works.

![Setup](docs/setup.png)

## Run

```powershell
pip install -r requirements.txt
python control_your_pc.py
```

Build a single `.exe` (needs PyInstaller):

```powershell
python build.py
```

Requires Windows 10/11 with the OpenSSH client and the WebView2 runtime (both are included in Windows 11).

## Notes

- **Screenshots show only the wallpaper:** on the Mac, allow `sshd-keygen-wrapper` under Privacy & Security → Screen & System Audio Recording.
- **Claude asks you to sign in again over SSH:** tick “Unlock keychain first” in Terminal.
- **Revoke access:** remove the `control-your-pc` line from `~/.ssh/authorized_keys` on the Mac.
- The Mac's SSH host key is trusted on first connection. If it changes later the app refuses to connect.

---

## Türkçe

Aynı ağdaki Mac'ini Windows bilgisayardan yönet. SSH üzerinden çalışan küçük, sade bir masaüstü uygulaması.

**Neler yapar**

- **Overview:** Pil, açık kalma süresi, boş alan. Uyandırma, ekranı kapatma, uyutma, uyanık tutma. Ses düzeyi. Mac'e bildirim gönderme, uygulama ya da bağlantı açma. İki yönlü pano.
- **Terminal:** Seçtiğin klasörde Mac kabuğunu ya da Claude Code'u bilgisayarında yeni bir pencerede açar. Tek seferlik komutları uygulama içinde çalıştırır.
- **Files:** Mac'teki bir klasöre dosya gönderir, oradan dosya indirir. Mac'te aynı adlı bir dosyanın üzerine yazmadan önce sorar. Bilgisayarındaki hiçbir dosyanın üzerine yazmaz. Hiçbir dosyayı silmez.
- **Screen:** Mac ekranının görüntüsünü alır; istersen 5 saniyede bir yeniler.

**Gizlilik**

- Uygulama yalnız Windows'un kendi OpenSSH istemcisini kullanır.
- Mac'in dışında hiçbir sunucuya bağlanmaz. Hesap ya da telemetri yoktur.
- Mac parolası, anahtar kurulurken bir kez SSH penceresine yazılır. Uygulama parolayı görmez ve saklamaz.

**Kurulum**

1. Mac'te Sistem Ayarları → Genel → Paylaşma → **Uzaktan Giriş**'i aç.
2. Uygulamanın Setup ekranında Mac'in yerel adını (ör. `MacBook.local`) ve Mac kullanıcı adını yaz.
3. **Create** ile anahtar oluştur, **Install** ile Mac'e kur.
4. **Test connection** ile dene.

**Çalıştırma**

`pip install -r requirements.txt`, ardından `python control_your_pc.py`. Tek dosyalık `.exe` için `python build.py`.
