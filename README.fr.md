<p align="center"><img src="docs/icon.png" width="96" height="96" alt="Control Your PC"></p>

[English](README.md) · **Français** · [Español](README.es.md) · [Deutsch](README.de.md)

<h1 align="center">Control Your PC</h1>

<p align="center">Envoyez des commandes depuis votre PC Windows vers le Terminal de votre Mac et regardez-les s'exécuter sur les deux écrans.<br>
Une petite application de bureau discrète qui fonctionne via SSH sur votre propre réseau.</p>

<p align="center"><a href="https://github.com/blgymtr/control-your-pc/releases/latest/download/ControlYourPC.exe"><b>Télécharger ControlYourPC.exe</b></a> · <a href="https://github.com/blgymtr/control-your-pc/releases">Toutes les versions</a></p>

![Terminal](docs/terminal.png)

## Ce qu'elle fait

| | |
| --- | --- |
| **Terminal** | Saisissez une commande sur votre PC et elle s'exécute dans une fenêtre Terminal sur votre Mac, où vous pouvez la voir. La sortie revient dans l'application. Chaque commande envoyée est conservée dans une liste où vous pouvez la charger, la modifier, la relancer ou la supprimer. Vous pouvez aussi ouvrir un shell Mac complet ou Claude Code dans une fenêtre sur votre PC. |
| **Aperçu** | Batterie, durée de fonctionnement, stockage libre. Réveil, extinction de l'écran, mise en veille, maintien de l'éveil. Volume. Envoi d'une notification, ouverture d'une app ou d'un lien sur le Mac. Presse-papiers dans les deux sens. |
| **Fichiers** | Envoi vers un dossier du Mac et téléchargement depuis celui-ci. Demande confirmation avant de remplacer un fichier sur le Mac et n'écrase jamais un fichier sur votre PC. Rien n'est jamais supprimé. |
| **Écran** | Captures d'écran de l'affichage du Mac, éventuellement toutes les 5 secondes. |

![Aperçu](docs/overview.png)

## Téléchargement

1. Téléchargez **[ControlYourPC.exe](https://github.com/blgymtr/control-your-pc/releases/latest/download/ControlYourPC.exe)** depuis la dernière version. Il n'y a rien à installer ; il s'agit d'un seul fichier.
2. Ouvrez-le. Windows peut afficher une fenêtre bleue **« Windows a protégé votre ordinateur »** parce que l'application n'est pas signée. Cliquez sur **Informations complémentaires**, puis sur **Exécuter quand même**.

Nécessite Windows 10 ou 11 avec le client OpenSSH et le runtime WebView2. Les deux sont fournis avec Windows 11.

## Configuration

1. **Sur le Mac :** Réglages Système → Général → Partage → activez **Session à distance**. N'autorisez que votre utilisateur.
2. **Dans l'application, ouvrez Configuration.** Saisissez le nom d'hôte local du Mac (affiché sous Session à distance, par exemple `MacBook.local`) et votre nom d'utilisateur Mac.
3. Cliquez sur **Créer** pour générer une clé sur ce PC, puis sur **Ajouter** pour la placer sur votre Mac. Une fenêtre vous demande une seule fois votre mot de passe Mac.
4. Cliquez sur **Tester**. Quand le voyant passe au vert, vous êtes prêt.
5. **La première fois que vous envoyez une commande,** votre Mac demande si `sshd-keygen-wrapper` peut contrôler Terminal. Cliquez sur **OK**.
6. Facultatif : sur le Mac, Réglages Système → Batterie → Options → **Réactiver pour l'accès au réseau**, afin que le bouton de réveil fonctionne.

![Configuration](docs/setup.png)

![Fichiers](docs/files.png)

## Confidentialité

- N'utilise que le client OpenSSH intégré à Windows (`ssh`, `scp`, `ssh-keygen`).
- Ne communique avec aucun serveur autre que votre Mac. Ni compte, ni télémétrie.
- Votre mot de passe Mac est saisi une seule fois, dans une fenêtre SSH, lors de l'ajout de la clé. L'application ne le voit ni ne le stocke jamais.
- Les paramètres et votre liste de commandes restent sur votre PC, dans `%USERPROFILE%\.control-your-pc`.

## Dépannage

- **« Your Mac blocked this » lors de l'envoi d'une commande :** sur le Mac, ouvrez Réglages Système → Confidentialité et sécurité → Automatisation et autorisez `sshd-keygen-wrapper` à contrôler Terminal.
- **Les commandes n'apparaissent pas sur le Mac :** quelqu'un doit être connecté sur le Mac (l'écran peut être verrouillé). Pour exécuter une commande sans ouvrir Terminal, décochez **Show on Mac**.
- **Une commande continue de s'exécuter (top, un serveur, un éditeur) :** l'application cesse d'attendre au bout d'une minute et la commande continue de tourner dans Terminal sur le Mac. La commande suivante s'ouvre dans une nouvelle fenêtre.
- **Les captures d'écran n'affichent que le fond d'écran :** sur le Mac, autorisez `sshd-keygen-wrapper` sous Confidentialité et sécurité → Enregistrement de l'écran et de l'audio système.
- **Claude vous demande de vous reconnecter via SSH :** cochez **Unlock keychain** sur la page Terminal.
- **Le Mac est injoignable :** vérifiez que les deux ordinateurs sont sur le même réseau et que la session à distance est toujours activée. Essayez l'adresse IP du Mac à la place de son nom.
- **Révoquer l'accès :** supprimez la ligne `control-your-pc` de `~/.ssh/authorized_keys` sur le Mac.
- La clé d'hôte SSH du Mac est approuvée lors de la première connexion. Si elle change par la suite, l'application refuse de se connecter.
