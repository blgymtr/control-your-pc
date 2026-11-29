<p align="center"><img src="docs/icon.png" width="96" height="96" alt="Control Your PC"></p>

[English](README.md) · [Français](README.fr.md) · **Español** · [Deutsch](README.de.md)

<h1 align="center">Control Your PC</h1>

<p align="center">Envía comandos desde tu PC con Windows al Terminal de tu Mac y míralos ejecutarse en ambas pantallas.<br>
Una pequeña aplicación de escritorio discreta que funciona por SSH en tu propia red.</p>

<p align="center"><a href="https://github.com/blgymtr/control-your-pc/releases/latest/download/ControlYourPC.exe"><b>Descargar ControlYourPC.exe</b></a> · <a href="https://github.com/blgymtr/control-your-pc/releases">Todas las versiones</a></p>

![Terminal](docs/terminal.png)

*La página Terminal: un comando enviado desde el PC, su salida y la lista de comandos guardados.*

## Por qué existe

Trabajar en un Mac desde un PC con Windows suele implicar una ventana de escritorio remoto o una terminal configurada a mano. Control Your PC cubre las tareas pequeñas más comunes con una sola aplicación discreta: enviar un comando que también se ve ejecutarse en el Mac, mover un archivo, comprobar la batería o hacer una captura de pantalla. Solo usa las herramientas SSH que ya trae Windows y nada fuera de su propia red.

## Para qué sirve

- Ejecutar comandos en un Mac de la misma red sin tener que cambiar a él.
- Mover archivos entre el PC y una carpeta del Mac, sin sobrescrituras ni borrados accidentales.
- Vigilar un Mac que ejecuta tareas largas o hace de servidor de compilación o doméstico: batería, tiempo encendido, espacio libre, una captura.
- Despertar, suspender o mantener despierto un Mac desde el otro lado de la habitación.
- Pasar texto entre ambos equipos con el portapapeles, o enviar una notificación, una aplicación o un enlace al Mac.

## Qué hace

| | |
| --- | --- |
| **Terminal** | Escribe un comando en tu PC y se ejecuta en una ventana de Terminal en tu Mac, donde puedes verlo. La salida vuelve a la aplicación. Cada comando que envías se guarda en una lista donde puedes cargarlo, editarlo, ejecutarlo de nuevo o eliminarlo. También puedes abrir un shell completo del Mac o Claude Code en una ventana de tu PC. |
| **Resumen** | Batería, tiempo encendido, almacenamiento libre. Activar, apagar la pantalla, suspender, mantener activo. Volumen. Enviar una notificación, abrir una app o un enlace en el Mac. Portapapeles en ambos sentidos. |
| **Archivos** | Subir a una carpeta del Mac y descargar desde ella. Pregunta antes de reemplazar un archivo en el Mac y nunca sobrescribe un archivo en tu PC. Nunca se elimina nada. |
| **Pantalla** | Capturas de pantalla del monitor del Mac, opcionalmente cada 5 segundos. |

![Resumen](docs/overview.png)

*La página Resumen: batería, tiempo encendido, almacenamiento, botones de energía, notificaciones, volumen y portapapeles.*

## Descarga

1. Descarga **[ControlYourPC.exe](https://github.com/blgymtr/control-your-pc/releases/latest/download/ControlYourPC.exe)** de la última versión. No hay nada que instalar; es un único archivo.
2. Ábrelo. Windows puede mostrar un cuadro azul **«Windows protegió su PC»** porque la aplicación no está firmada. Haz clic en **Más información** y después en **Ejecutar de todas formas**.

Requiere Windows 10 u 11 con el cliente OpenSSH y el runtime de WebView2. Ambos vienen con Windows 11.

## Configuración

1. **En el Mac:** Ajustes del Sistema → General → Compartir → activa **Sesión remota**. Permite solo a tu usuario.
2. **En la aplicación, abre Configuración.** Introduce el nombre de host local del Mac (se muestra bajo Sesión remota, p. ej. `MacBook.local`) y tu nombre de usuario del Mac.
3. Haz clic en **Crear** para generar una clave en este PC y después en **Añadir** para ponerla en tu Mac. Una ventana te pide la contraseña del Mac una sola vez.
4. Haz clic en **Probar**. Cuando se ponga en verde, ya está listo.
5. **La primera vez que envíes un comando,** tu Mac preguntará si `sshd-keygen-wrapper` puede controlar Terminal. Haz clic en **OK**.
6. Opcional: en el Mac, Ajustes del Sistema → Batería → Opciones → **Activar para acceso a la red**, para que funcione el botón de activar.

![Configuración](docs/setup.png)

*La página Configuración: la dirección del Mac, la clave y los cuatro pasos para conectar.*

![Archivos](docs/files.png)

*La página Archivos: subida y descarga entre el PC y una carpeta del Mac.*

## Privacidad

- Usa únicamente el cliente OpenSSH integrado en Windows (`ssh`, `scp`, `ssh-keygen`).
- No se comunica con ningún servidor aparte de tu Mac. Sin cuentas, sin telemetría.
- La contraseña de tu Mac se escribe una sola vez, en una ventana de SSH, al añadir la clave. La aplicación nunca la ve ni la guarda.
- Los ajustes y tu lista de comandos se quedan en tu PC, en `%USERPROFILE%\.control-your-pc`.

## Solución de problemas

- **«Your Mac blocked this» al enviar un comando:** en el Mac, abre Ajustes del Sistema → Privacidad y seguridad → Automatización y permite que `sshd-keygen-wrapper` controle Terminal.
- **Los comandos no aparecen en el Mac:** tiene que haber alguien con la sesión iniciada en el Mac (la pantalla puede estar bloqueada). Para ejecutar un comando sin abrir Terminal, desmarca **Show on Mac**.
- **Un comando sigue ejecutándose (top, un servidor, un editor):** la aplicación deja de esperar al cabo de un minuto y el comando sigue ejecutándose en Terminal en el Mac. El siguiente comando se abre en una ventana nueva.
- **Las capturas de pantalla solo muestran el fondo de escritorio:** en el Mac, permite `sshd-keygen-wrapper` en Privacidad y seguridad → Grabación de pantalla y audio del sistema.
- **Claude te pide iniciar sesión de nuevo por SSH:** marca **Unlock keychain** en la página Terminal.
- **No se puede acceder al Mac:** comprueba que ambos equipos estén en la misma red y que la sesión remota siga activada. Prueba con la dirección IP del Mac en lugar de su nombre.
- **Revocar el acceso:** elimina la línea `control-your-pc` de `~/.ssh/authorized_keys` en el Mac.
- La clave de host SSH del Mac se acepta en la primera conexión. Si cambia más adelante, la aplicación se niega a conectarse.

## Ideas para el futuro

- Pruebas para las funciones de SSH y de análisis; hoy el repositorio no tiene ninguna.
- Compatibilidad con más de un Mac, con un selector (los ajustes guardan un único host).
- Una forma de mostrar en directo la salida de comandos largos en lugar de dejar de esperar tras un minuto.
- Un destino Linux, ya que la mayoría de las tareas dependen de SSH y no de funciones exclusivas del Mac.
- Firmar el exe para que Windows no muestre el aviso de SmartScreen.
- Traducir la interfaz (solo está en inglés; el README sí está traducido).
- Atajos de teclado y un orden de foco más claro para la accesibilidad.

*Son ideas, no promesas.*
