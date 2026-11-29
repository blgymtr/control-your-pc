<p align="center"><img src="docs/icon.png" width="96" height="96" alt="Control Your PC"></p>

[English](README.md) · [Français](README.fr.md) · [Español](README.es.md) · **Deutsch**

<h1 align="center">Control Your PC</h1>

<p align="center">Sende Befehle von deinem Windows-PC an das Terminal deines Macs und sieh zu, wie sie auf beiden Bildschirmen laufen.<br>
Eine kleine, unauffällige Desktop-App, die über SSH in deinem eigenen Netzwerk arbeitet.</p>

<p align="center"><a href="https://github.com/blgymtr/control-your-pc/releases/latest/download/ControlYourPC.exe"><b>ControlYourPC.exe herunterladen</b></a> · <a href="https://github.com/blgymtr/control-your-pc/releases">Alle Releases</a></p>

![Terminal](docs/terminal.png)

## Was sie kann

| | |
| --- | --- |
| **Terminal** | Gib einen Befehl auf deinem PC ein, und er läuft in einem Terminal-Fenster auf deinem Mac, wo du ihn sehen kannst. Die Ausgabe kommt in die App zurück. Jeder gesendete Befehl wird in einer Liste gespeichert, in der du ihn laden, bearbeiten, erneut ausführen oder löschen kannst. Du kannst auch eine vollständige Mac-Shell oder Claude Code in einem Fenster auf deinem PC öffnen. |
| **Übersicht** | Akku, Laufzeit, freier Speicher. Aufwecken, Display aus, Ruhezustand, wach halten. Lautstärke. Eine Benachrichtigung senden, eine App oder einen Link auf dem Mac öffnen. Zwischenablage in beide Richtungen. |
| **Dateien** | Hochladen in einen Ordner auf dem Mac und Herunterladen daraus. Fragt nach, bevor eine Datei auf dem Mac ersetzt wird, und überschreibt nie eine Datei auf deinem PC. Es wird nie etwas gelöscht. |
| **Bildschirm** | Screenshots des Mac-Displays, auf Wunsch alle 5 Sekunden. |

![Übersicht](docs/overview.png)

## Download

1. Lade **[ControlYourPC.exe](https://github.com/blgymtr/control-your-pc/releases/latest/download/ControlYourPC.exe)** aus dem neuesten Release herunter. Es ist nichts zu installieren; es ist eine einzelne Datei.
2. Öffne sie. Windows zeigt möglicherweise ein blaues Fenster **„Der Computer wurde durch Windows geschützt“**, weil die App nicht signiert ist. Klicke auf **Weitere Informationen** und dann auf **Trotzdem ausführen**.

Erfordert Windows 10 oder 11 mit dem OpenSSH-Client und der WebView2-Runtime. Beides ist in Windows 11 enthalten.

## Einrichtung

1. **Auf dem Mac:** Systemeinstellungen → Allgemein → Teilen → schalte **Entfernte Anmeldung** ein. Erlaube nur deinen Benutzer.
2. **Öffne in der App Einrichtung.** Gib den lokalen Hostnamen des Macs (unter Entfernte Anmeldung angezeigt, z. B. `MacBook.local`) und deinen Mac-Benutzernamen ein.
3. Klicke auf **Erstellen**, um auf diesem PC einen Schlüssel zu erzeugen, und dann auf **Hinzufügen**, um ihn auf deinen Mac zu übertragen. Ein Fenster fragt einmalig nach deinem Mac-Passwort.
4. Klicke auf **Testen**. Wenn es grün wird, bist du startklar.
5. **Beim ersten Senden eines Befehls** fragt dein Mac, ob `sshd-keygen-wrapper` das Terminal steuern darf. Klicke auf **OK**.
6. Optional: Auf dem Mac Systemeinstellungen → Batterie → Optionen → **Für Netzwerkzugriff aufwecken**, damit die Aufwecken-Schaltfläche funktioniert.

![Einrichtung](docs/setup.png)

![Dateien](docs/files.png)

## Datenschutz

- Verwendet nur den in Windows eingebauten OpenSSH-Client (`ssh`, `scp`, `ssh-keygen`).
- Kommuniziert mit keinem anderen Server als deinem Mac. Keine Konten, keine Telemetrie.
- Dein Mac-Passwort wird einmalig beim Hinzufügen des Schlüssels in ein SSH-Fenster eingegeben. Die App sieht oder speichert es nie.
- Einstellungen und deine Befehlsliste bleiben auf deinem PC, in `%USERPROFILE%\.control-your-pc`.

## Fehlerbehebung

- **„Your Mac blocked this“ beim Senden eines Befehls:** Öffne auf dem Mac Systemeinstellungen → Datenschutz & Sicherheit → Automation und erlaube `sshd-keygen-wrapper`, das Terminal zu steuern.
- **Befehle erscheinen nicht auf dem Mac:** Auf dem Mac muss jemand angemeldet sein (der Bildschirm darf gesperrt sein). Um einen Befehl auszuführen, ohne das Terminal zu öffnen, entferne das Häkchen bei **Show on Mac**.
- **Ein Befehl läuft weiter (top, ein Server, ein Editor):** Die App wartet nach einer Minute nicht mehr, und der Befehl läuft im Terminal auf dem Mac weiter. Der nächste Befehl öffnet sich in einem neuen Fenster.
- **Screenshots zeigen nur das Hintergrundbild:** Erlaube auf dem Mac `sshd-keygen-wrapper` unter Datenschutz & Sicherheit → Bildschirm- & Systemaudioaufnahme.
- **Claude fordert über SSH erneut zur Anmeldung auf:** Setze auf der Seite Terminal das Häkchen bei **Unlock keychain**.
- **Der Mac ist nicht erreichbar:** Prüfe, ob beide Computer im selben Netzwerk sind und die entfernte Anmeldung noch eingeschaltet ist. Versuche es mit der IP-Adresse des Macs statt mit seinem Namen.
- **Zugriff widerrufen:** Entferne die Zeile `control-your-pc` aus `~/.ssh/authorized_keys` auf dem Mac.
- Der SSH-Hostschlüssel des Macs wird bei der ersten Verbindung als vertrauenswürdig akzeptiert. Ändert er sich später, verweigert die App die Verbindung.
