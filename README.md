# ⛏️ Gestor Universal para Servidor Minecraft Bedrock (Linux) 🐧

> 🚀 **¡Tu propio servidor dedicado de Minecraft Bedrock en minutos, sin pelearte con la consola!**

Suite **portable y automática** en **Bash** y **Python (Flask)** organizada en `~/mc_server` para instalar, respaldar, restaurar, actualizar y administrar tu mundo de **Minecraft Bedrock** en Ubuntu/Debian con **superpoderes**: `systemd`, `tmux`, **Tailscale** y **playit.gg** 🌐🔥.

## 📦 ¿Qué trae este repositorio?

```
mc-server-gestor-bedrock/
├── README.md              # 📖 Esta guía completa
├── install.sh             # ⚙️ Instalador mágico todo-en-uno (incluye Tailscale y playit.gg)
├── menu_mc.sh             # 🕹️ Menú interactivo en terminal
├── actualizar_mc.sh       # 🔄 Actualizador seguro de versiones
├── respaldo_mc.sh         # 💾 Respaldos automáticos (retención 7 días)
├── restaurar_mc.sh        # ⏪ Restaurador de mundos
├── gestor_universal.py    # 🌐 Panel web en Flask (puerto 5000)
└── minecraft.service      # 🛡️ Servicio systemd con tmux

```

### ✨ Funciones principales

* **`install.sh`** ⚙️: Crea `~/mc_server` y `~/mc_server/gestor_minecraft`, instala dependencias del sistema, **Tailscale**, **playit.gg** y Flask en un entorno virtual (`venv`), genera o conserva tu token `MC_PANEL_TOKEN`, registra los servicios `systemd` y te pide la URL del `.zip` oficial de Bedrock para dejarlo andando al instante.

* **`menu_mc.sh`** 🕹️: Panel de control interactivo en terminal con **11 opciones** (actualizar, respaldar, restaurar, estado, iniciar, detener, reiniciar, consola en vivo con `tmux`, logs y gestor web).

* **`actualizar_mc.sh`** 🔄: Descarga la nueva versión de Bedrock desde una URL `.zip`, resguarda tus mundos y configuraciones (`worlds`, `server.properties`, `permissions.json`, `whitelist.json`) y reinicia el servicio sin perder nada.

* **`respaldo_mc.sh`** 💾: Crea copias de seguridad con fecha y hora en `~/backups` y borra automáticamente los respaldos con más de 7 días de antigüedad.

* **`restaurar_mc.sh`** ⏪: Menú interactivo para volver en el tiempo y restaurar un respaldo anterior.

* **`gestor_universal.py`** 🌐: Panel web en **Flask** (puerto `5000`) para controlar todo desde el navegador:

  * 📤 Subir y clasificar automáticamente archivos `.zip` y `.mcpack` en `resource_packs` o `behavior_packs`.

  * 🧩 Activar, desactivar y reordenar packs en `world_resource_packs.json` y `world_behavior_packs.json`.

  * 🛠️ Editar `server.properties`: nombre del servidor, nombre del mundo (`level-name`), semilla (`level-seed`), tipo de mundo, modo de juego (`survival`/`creative`/`adventure`), dificultad, jugadores máximos, distancia de visión, transporte (`nethernet`/`raknet`), puertos y **botones rápidos ON/OFF** para lista blanca (`allow-list`), trucos (`allow-cheats`), `online-mode` y `force-gamemode`.

  * 🖥️ Ver la consola en vivo (`tmux`) y ejecutar acciones del servidor protegido con `MC_PANEL_TOKEN`.

* **`minecraft.service`** 🛡️: Plantilla de servicio `systemd` para mantener tu servidor encendido en segundo plano dentro de `tmux`.

## 🔐 Paso 1: Instalar y habilitar SSH

Antes de todo, instala y activa **SSH** en tu servidor Ubuntu/Debian para poder administrarlo cómodamente desde otra computadora o desde tu celular:

1. **Instala OpenSSH Server:**

   ```
   sudo apt update && sudo apt install -y openssh-server
   
   ```

2. **Habilita e inicia el servicio SSH:**

   ```
   sudo systemctl enable --now ssh
   sudo systemctl status ssh
   
   ```

3. **Consulta tu usuario e IP local** (para conectarte desde otro equipo):

   ```
   whoami
   hostname -I
   
   ```

### 💻📱 Cómo abrir SSH desde otra computadora o celular

* **Desde otra PC (Windows, Linux o macOS):**
  Abre la terminal (o PowerShell/CMD en Windows) y ejecuta:

  ```
  ssh <TU_USUARIO>@<IP_LOCAL_DEL_SERVIDOR>
  
  ```

  *(Escribe `yes` la primera vez y luego ingresa la contraseña de tu usuario en Linux.)*

* **Desde tu celular (Android o iOS):**
  Instala una app de cliente SSH (por ejemplo **Termius** o **JuiceSSH**), crea una conexión nueva con:

  * **Host / IP:** `<IP_LOCAL_DEL_SERVIDOR>`

  * **Puerto:** `22`

  * **Usuario:** `<TU_USUARIO>`

  * **Contraseña:** tu contraseña de Linux.

> 💡 *Más adelante, cuando conectes **Tailscale**, podrás usar exactamente los mismos pasos pero cambiando `<IP_LOCAL_DEL_SERVIDOR>` por tu `<IP_DE_TAILSCALE>` para entrar desde cualquier lugar.*

## 🚀 Paso 2: Clonar y ejecutar el instalador universal

El instalador **`install.sh`** se encarga de todo: instala dependencias, **Flask**, **Tailscale**, **playit.gg**, configura los servicios `systemd` y descarga el servidor de Minecraft Bedrock si le pasas la URL.

1. **Clona el repositorio y entra a la carpeta:**

   ```
   git clone https://github.com/Fernando17am/mc-server-gestor-bedrock.git
   cd mc-server-gestor-bedrock
   
   ```

2. **Ejecuta el instalador universal:**

   ```
   bash install.sh
   
   ```

3. **Durante la instalación:**

   * 🔗 Cuando te lo pida, pega la **URL oficial del `.zip` de Minecraft Bedrock Dedicated Server para Linux** (o presiona `Enter` para omitir y hacerlo después con `bash ~/mc_server/actualizar_mc.sh`).

   * 🔑 Al finalizar, **copia y guarda el `MC_PANEL_TOKEN`** que aparece en la terminal.

4. **Verifica que el binario exista y arranca el servidor:**

   ```
   ls -la ~/MC/MC/bedrock_server
   sudo systemctl start minecraft
   sudo systemctl status minecraft gestor-minecraft
   
   ```

## 🔒 Paso 3: Conectar Tailscale (acceso privado por SSH y panel web)

Como `install.sh` ya dejó instalado **Tailscale**, solo falta vincular tu servidor a tu red privada:

1. **Inicia sesión y conecta el servidor:**

   ```
   sudo tailscale up
   
   ```

   *(Abre el enlace que aparece en pantalla e inicia sesión con tu cuenta.)*

2. **Obtén la IP de Tailscale del servidor:**

   ```
   tailscale ip -4
   
   ```

3. **Instala Tailscale en tu PC o celular** con la misma cuenta. Ahora puedes conectarte desde cualquier red:

   * **SSH:** `ssh <TU_USUARIO>@<IP_DE_TAILSCALE>`

   * **Panel Web:** `http://<IP_DE_TAILSCALE>:5000`

## 🌍 Paso 4: Vincular y configurar `playit.gg` (acceso público)

Como `install.sh` ya dejó instalado **`playit`**, normalmente solo necesitas vincular tu cuenta y crear el túnel. Si prefieres instalarlo manualmente usando el repositorio oficial APT:

```bash
curl -SsL https://packages.playit.gg/keys/playit.gpg | gpg --dearmor | sudo tee /usr/share/keyrings/playit.gpg >/dev/null
sudo chmod 0644 /usr/share/keyrings/playit.gpg
sudo curl -fsSL -o /etc/apt/sources.list.d/playit.list https://packages.playit.gg/repo-files/playit-debian.list
sudo apt update && sudo apt install -y playit
```

1. **Verifica que `~/MC/MC/server.properties` tenga configurado:**

   ```
   server-port=19132
   transport=raknet
   
   ```

   *(Si modificas el archivo, reinicia el servidor: `sudo systemctl restart minecraft`.)*

2. **Ejecuta `playit` por primera vez** y abre el enlace (*claim link*) en tu cuenta de [playit.gg](https://playit.gg):

   ```
   playit
   
   ```

3. **En el panel web de `playit.gg`, crea un túnel nuevo:**

   * **Tunnel Type:** `Minecraft Bedrock` (protocolo **UDP**)

   * **Local Address:** `127.0.0.1`

   * **Local Port:** `19132`

4. **Copia el dominio y puerto público** que te asigna `playit.gg` y compártelo con tus amigos para que se unan 🎮.

5. **Habilita `playit` para que arranque solo al encender el servidor:**

   ```
   sudo systemctl enable --now playit
   sudo systemctl status playit
   
   ```

## 🖥️ Paso 5: Consola en vivo (`tmux`) y Panel Web (Flask)

### 🎮 Consola con `tmux`

* **Entrar a la consola del servidor:** `tmux attach -t mc`

* **Salir SIN apagar el servidor:** presiona `Ctrl + B`, suelta y presiona **`D`**.

* **Listar sesiones activas:** `tmux ls`

* **Enviar comando sin entrar:** `tmux send-keys -t mc "list" Enter`

### 🌐 Panel Web (Flask)

1. Abre `http://<IP_DE_TAILSCALE>:5000` (o `http://<IP_LOCAL>:5000`).

2. En **Consola en vivo**, pega tu **`MC_PANEL_TOKEN`** y pulsa **Conectar** 🔑.

3. Desde **Configuración del Mundo** puedes editar `server.properties` y usar los botones rápidos **ON/OFF** (`allow-list`, `allow-cheats`, `online-mode`, `force-gamemode`).

### 🔑 Ver o cambiar el token (`MC_PANEL_TOKEN`)

```
sudo cat /etc/systemd/system/gestor-minecraft.service
sudo nano /etc/systemd/system/gestor-minecraft.service
sudo systemctl daemon-reload
sudo systemctl restart gestor-minecraft

```

## 🧰 Comandos útiles de mantenimiento

* **🕹️ Abrir menú interactivo en terminal:** `bash ~/mc_server/menu_mc.sh`

* **⛏️ Controlar Minecraft:** `sudo systemctl {start|stop|restart|status} minecraft`

* **🌐 Controlar gestor web:** `sudo systemctl {restart|status} gestor-minecraft`

* **📜 Ver logs en tiempo real:** `sudo journalctl -u minecraft -f`

* **💾 Respaldo o restauración manual:** `bash ~/mc_server/respaldo_mc.sh` / `bash ~/mc_server/restaurar_mc.sh`

* **🔄 Actualizar servidor Bedrock:** `bash ~/mc_server/actualizar_mc.sh`

## 🚑 Solución rápida de problemas

* **Error `\r` (CRLF) en scripts `.sh`:**

  ```
  sed -i 's/\r$//' ~/mc_server/*.sh ~/mc_server/gestor_minecraft/gestor_universal.py
  chmod +x ~/mc_server/*.sh
  
  ```

* **No se encuentra `tmux` en `minecraft.service`:** Verifica su ruta con `which tmux`. Si no es `/usr/bin/tmux`, edita `/etc/systemd/system/minecraft.service`, luego ejecuta `sudo systemctl daemon-reload && sudo systemctl restart minecraft`.

* **El panel web no abre:** Revisa `sudo systemctl status gestor-minecraft` y asegúrate de usar tu IP de **Tailscale** en el puerto `5000`.

* **No conecta por `playit.gg`:** Confirma `sudo systemctl status playit`, que el túnel sea **UDP** hacia `127.0.0.1:19132` y que `server.properties` tenga `server-port=19132` y `transport=raknet`.