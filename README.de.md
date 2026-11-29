<p align="center"><img src="docs/icon.png" width="96" height="96" alt="Control Your PC"></p>

[English](README.md) · [Français](README.fr.md) · [Español](README.es.md) · **Deutsch**

<h1 align="center">Control Your PC</h1>

<p align="center">Sende Befehle von deinem Windows-PC an das Terminal deines Macs und sieh zu, wie sie auf beiden Bildschirmen laufen.<br>
Eine kleine, unauffällige Desktop-App, die über SSH in deinem eigenen Netzwerk arbeitet.</p>

<p align="center"><a href="https://github.com/blgymtr/control-your-pc/releases/latest/download/ControlYourPC.exe"><b>ControlYourPC.exe herunterladen</b></a> · <a href="https://github.com/blgymtr/control-your-pc/releases">Alle Releases</a></p>

![Terminal](docs/terminal.png)

*Die Seite Terminal: ein vom PC gesendeter Befehl, seine Ausgabe und die gespeicherte Befehlsliste.*

## Warum es das gibt

Wer von einem Windows-PC aus an einem Mac arbeitet, braucht meist ein Fenster für den Fernzugriff oder ein von Hand eingerichtetes Terminal. Control Your PC deckt die häufigen kleinen Aufgaben mit einer unauffälligen App ab: einen Befehl senden, den man auch auf dem Mac ablaufen sieht, eine Datei verschieben, den Akku prüfen oder einen Screenshot machen. Sie nutzt nur die in Windows eingebauten SSH-Werkzeuge und nichts außerhalb des eigenen Netzwerks.

## Wofür es gut ist

- Befehle auf einem Mac im selben Netzwerk ausführen, ohne zu ihm zu wechseln.
- Dateien zwischen dem PC und einem Ordner auf dem Mac verschieben, ohne versehentliches Überschreiben oder Löschen.
- Einen Mac im Blick behalten, der lange Aufgaben erledigt oder als Build- oder Heimserver dient: Akku, Laufzeit, freier Speicher, ein Screenshot.
- Einen Mac aufwecken, in den Ruhezustand schicken oder wach halten, ohne aufzustehen.
- Text über die Zwischenablage zwischen beiden Rechnern austauschen oder eine Benachrichtigung, eine App oder einen Link an den Mac senden.

## Was sie kann

| | |
| --- | --- |
| **Terminal** | Gib einen Befehl auf deinem PC ein, und er läuft in einem Terminal-Fenster auf deinem Mac, wo du ihn sehen kannst. Die Ausgabe kommt in die App zurück. Jeder gesendete Befehl wird in einer Liste gespeichert, in der du ihn laden, bearbeiten, erneut ausführen oder löschen kannst. Du kannst auch eine vollständige Mac-Shell oder Claude Code in einem Fenster auf deinem PC öffnen. |
| **Übersicht** | Akku, Laufzeit, freier Speicher. Aufwecken, Display aus, Ruhezustand, wach halten. Lautstärke. Eine Benachrichtigung senden, eine App oder einen Link auf dem Mac öffnen. Zwischenablage in beide Richtungen. |
| **Dateien** | Hochladen in einen Ordner auf dem Mac und Herunterladen daraus. Fragt nach, bevor eine Datei auf dem Mac ersetzt wird, und überschreibt nie eine Datei auf deinem PC. Es wird nie etwas gelöscht. |
| **Bildschirm** | Screenshots des Mac-Displays, auf Wunsch alle 5 Sekunden. |

![Übersicht](docs/overview.png)

*Die Seite Übersicht: Akku, Laufzeit, Speicher, Energie-Schaltflächen, Benachrichtigungen, Lautstärke und Zwischenablage.*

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

*Die Seite Einrichtung: die Mac-Adresse, der Schlüssel und die vier Schritte zum Verbinden.*

![Dateien](docs/files.png)

*Die Seite Dateien: Hoch- und Herunterladen zwischen dem PC und einem Ordner auf dem Mac.*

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

## Ideen für die Zukunft

- Tests für die SSH- und Parsing-Hilfsfunktionen; das Repository hat derzeit keine.
- Unterstützung für mehr als einen Mac mit Umschalter (die Einstellungen speichern bisher nur einen Host).
- Eine Möglichkeit, die Ausgabe lang laufender Befehle live anzuzeigen, statt nach einer Minute aufzuhören zu warten.
- Ein Linux-Ziel, da die meisten Aufgaben auf SSH und nicht auf Mac-spezifischen Funktionen beruhen.
- Die exe signieren, damit Windows keine SmartScreen-Warnung zeigt.
- Die Oberfläche übersetzen (sie ist nur auf Englisch; die README ist übersetzt).
- Tastenkürzel und eine klarere Fokusreihenfolge für die Barrierefreiheit.

*Das sind Ideen, keine Zusagen.*
