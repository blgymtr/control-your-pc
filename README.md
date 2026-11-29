<p align="center"><img src="docs/icon.png" width="96" height="96" alt="Control Your PC"></p>

**English** · [Français](README.fr.md) · [Español](README.es.md) · [Deutsch](README.de.md)

<h1 align="center">Control Your PC</h1>

<p align="center">Send commands from your Windows PC to the Terminal on your Mac, and watch them run on both screens.<br>
A small, quiet desktop app that works over SSH on your own network.</p>

<p align="center"><a href="https://github.com/blgymtr/control-your-pc/releases/latest/download/ControlYourPC.exe"><b>Download ControlYourPC.exe</b></a> · <a href="https://github.com/blgymtr/control-your-pc/releases">All releases</a></p>

![Terminal](docs/terminal.png)

*The Terminal page: a command sent from the PC, its output, and the saved command list.*

## Why it exists

Working on a Mac from a Windows PC usually means a remote-desktop window or a terminal you set up by hand. Control Your PC covers the common small jobs with one quiet app: send a command that you can also watch run on the Mac, move a file, check the battery or grab a screenshot. It uses only the SSH tools already built into Windows and nothing outside your own network.

## What it is good for

- Running commands on a Mac that sits on the same network, without switching to it.
- Moving files between the PC and a folder on the Mac, with no accidental overwrites or deletions.
- Checking on a Mac that runs long jobs or acts as a build or home server: battery, uptime, free storage, a screenshot.
- Waking, sleeping or keeping awake a Mac from across the room.
- Passing text between the two machines through the clipboard, or sending a notification, an app or a link to the Mac.

## What it does

| | |
| --- | --- |
| **Terminal** | Type a command on your PC and it runs in a Terminal window on your Mac, where you can see it. The output comes back to the app. Every command you send is kept in a list where you can load it, edit it, run it again or delete it. You can also open a full Mac shell or Claude Code in a window on your PC. |
| **Overview** | Battery, uptime, free storage. Wake, display off, sleep, keep awake. Volume. Send a notification, open an app or a link on the Mac. Clipboard both ways. |
| **Files** | Upload to and download from a folder on the Mac. Asks before replacing a file on the Mac and never overwrites a file on your PC. Nothing is ever deleted. |
| **Screen** | Screenshots of the Mac's display, optionally every 5 seconds. |

![Overview](docs/overview.png)

*The Overview page: battery, uptime, storage, power buttons, notifications, volume and the clipboard.*

## Download

1. Download **[ControlYourPC.exe](https://github.com/blgymtr/control-your-pc/releases/latest/download/ControlYourPC.exe)** from the latest release. There is nothing to install; it is a single file.
2. Open it. Windows may show a blue **"Windows protected your PC"** box because the app isn't signed. Click **More info**, then **Run anyway**.

Needs Windows 10 or 11 with the OpenSSH client and the WebView2 runtime. Both come with Windows 11.

## Setup

1. **On the Mac:** System Settings → General → Sharing → turn on **Remote Login**. Allow only your user.
2. **In the app, open Setup.** Enter the Mac's Local hostname (shown under Remote Login, e.g. `MacBook.local`) and your Mac username.
3. Click **Create** to make a key on this PC, then **Add** to put it on your Mac. A window asks for your Mac password once.
4. Click **Test**. When it turns green, you're ready.
5. **The first time you send a command,** your Mac asks whether `sshd-keygen-wrapper` may control Terminal. Click **OK**.
6. Optional: on the Mac, System Settings → Battery → Options → **Wake for network access**, so the Wake button works.

![Setup](docs/setup.png)

*The Setup page: the Mac address, the key and the four steps to connect.*

![Files](docs/files.png)

*The Files page: upload and download between the PC and a folder on the Mac.*

## Privacy

- Uses only the OpenSSH client built into Windows (`ssh`, `scp`, `ssh-keygen`).
- Talks to no server other than your Mac. No accounts, no telemetry.
- Your Mac password is typed once, into an SSH window, when adding the key. The app never sees or stores it.
- Settings and your command list stay on your PC, in `%USERPROFILE%\.control-your-pc`.

## Troubleshooting

- **"Your Mac blocked this" when sending a command:** on the Mac, open System Settings → Privacy & Security → Automation and allow `sshd-keygen-wrapper` to control Terminal.
- **Commands don't appear on the Mac:** someone has to be logged in on the Mac (the screen can be locked). To run a command without opening Terminal, untick **Show on Mac**.
- **A command keeps running (top, a server, an editor):** the app stops waiting after a minute and the command keeps running in Terminal on the Mac. The next command opens in a new window.
- **Screenshots show only the wallpaper:** on the Mac, allow `sshd-keygen-wrapper` under Privacy & Security → Screen & System Audio Recording.
- **Claude asks you to sign in again over SSH:** tick **Unlock keychain** on the Terminal page.
- **The Mac can't be reached:** check that both computers are on the same network and that Remote Login is still on. Try the Mac's IP address instead of its name.
- **Revoke access:** remove the `control-your-pc` line from `~/.ssh/authorized_keys` on the Mac.
- The Mac's SSH host key is trusted on first connection. If it changes later, the app refuses to connect.

## Ideas for future work

- Tests for the SSH and parsing helpers; the repository has none today.
- Support for more than one Mac, with a switcher (settings hold a single host now).
- A way to stream the output of long-running commands instead of stopping after a minute.
- A Linux target, since the commands rely on SSH rather than on Mac-only features for most tasks.
- Sign the exe so Windows does not show the SmartScreen warning.
- Translate the interface (it is English only; the README is translated).
- Keyboard shortcuts and a clearer focus order for accessibility.

*These are ideas, not promises.*
