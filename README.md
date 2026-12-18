# ⛏️ Gestor Universal para Servidor Minecraft Bedrock (Linux) 🐧

> 🚀 **¡Tu propio servidor dedicado de Minecraft Bedrock en minutos, sin pelearte con la consola!**

Suite **portable y automática** en **Bash** y **Python (Flask)** organizada en `~/mc_server` para instalar, respaldar, restaurar, actualizar y administrar tu mundo de **Minecraft Bedrock** en Ubuntu/Debian con **superpoderes**: `systemd`, `tmux`, **Tailscale** y **playit.gg** 🌐🔥.

---

## 📦 ¿Qué trae este repositorio?

```text
mc-server-gestor-bedrock/
├── README.md              # 📖 Esta guía épica
├── install.sh             # ⚙️ Instalador mágico todo-en-uno
├── menu_mc.sh             # 🕹️ Menú interactivo en terminal
├── actualizar_mc.sh       # 🔄 Actualizador seguro de versiones
├── respaldo_mc.sh         # 💾 Respaldos automáticos (retención 7 días)
├── restaurar_mc.sh        # ⏪ Restaurador de mundos
├── gestor_universal.py    # 🌐 Panel web en Flask (puerto 5000)
└── minecraft.service      # 🛡️ Servicio systemd con tmux
```

### ✨ Funciones principales
* **`install.sh`** ⚙️: Crea `~/mc_server` y `~/mc_server/gestor_minecraft`, instala dependencias (`python3`, `python3-pip`, `python3-venv`, `tmux`, `wget`, `curl`, `unzip`, `rsync`, `libcurl4`, `libssl3`), arma el entorno virtual con Flask, genera o conserva tu token `MC_PANEL_TOKEN`, registra los servicios `systemd` y te pide la URL del `.zip` oficial de Bedrock para dejarlo andando al instante.
* **`menu_mc.sh`** 🕹️: Panel de control interactivo en terminal con **11 opciones** (actualizar, respaldar, restaurar, estado, iniciar, detener, reiniciar, consola en vivo con `tmux`, logs y gestor web).
* **`actualizar_mc.sh`** 🔄: Descarga la nueva versión de Bedrock desde una URL `.zip`, resguarda tus mundos y configuraciones (`worlds`, `server.properties`, `permissions.json`, `whitelist.json`) y reinicia el servicio sin perder nada.
* **`respaldo_mc.sh`** 💾: Crea copias de seguridad con fecha y hora en `~/backups` y borra automáticamente los respaldos con más de 7 días de antigüedad.
* **`restaurar_mc.sh`** ⏪: Menú interactivo para volver en el tiempo y restaurar un respaldo anterior.
* **`gestor_universal.py`** 🌐: Panel web en **Flask** (puerto `5000`) para controlar todo desde el navegador:
  * 📤 Subir y clasificar automáticamente archivos `.zip` y `.mcpack` en `resource_packs` o `behavior_packs`.
  * 🧩 Activar, desactivar y reordenar packs en `world_resource_packs.json` y `world_behavior_packs.json`.
  * 🛠️ Editar `server.properties`: nombre del servidor, nombre del mundo (`level-name`), semilla (`level-seed`), tipo de mundo, modo de juego (`survival`/`creative`/`adventure`), dificultad, jugadores máximos, distancia de visión, puertos y **botones rápidos ON/OFF** para lista blanca (`allow-list`), trucos (`allow-cheats`), `online-mode` y `force-gamemode`.
  * 🖥️ Ver la consola en vivo (`tmux`) y ejecutar acciones del servidor protegido con `MC_PANEL_TOKEN`.
* **`minecraft.service`** 🛡️: Plantilla de servicio `systemd` para mantener tu servidor encendido en segundo plano dentro de `tmux`.

---

## 🚀 Paso 1: Clonar e instalar

1. **Clona el repositorio y entra a la carpeta:**
   ```bash
   git clone https://github.com/Fernando17am/mc-server-gestor-bedrock.git
   cd mc-server-gestor-bedrock
   ```

2. **Ejecuta el instalador universal:**
   ```bash
   bash install.sh
   ```

3. **Durante la instalación:**
   * 📥 Se instalarán automáticamente todas las dependencias del sistema y Flask dentro de `~/mc_server/gestor_minecraft/venv`.
   * 🔗 Cuando te lo pida, pega la **URL oficial del `.zip` de Minecraft Bedrock Dedicated Server para Linux** (o presiona `Enter` para omitir y hacerlo después con `bash ~/mc_server/actualizar_mc.sh`).
   * 🔑 Al finalizar, **copia y guarda el `MC_PANEL_TOKEN`** que se imprime en la terminal.

4. *(Opcional)* Si omitiste la descarga en el paso anterior, puedes descargar/instalar el servidor cuando quieras con:
   ```bash
   bash ~/mc_server/actualizar_mc.sh
   ```

5. **Verifica que el binario exista y que los servicios estén activos:**
   ```bash
   ls -la ~/MC/MC/bedrock_server
   sudo systemctl start minecraft
   sudo systemctl status minecraft gestor-minecraft
   ```

---

## 🖥️ Paso 2: Usar la consola en vivo con `tmux`

El servicio `minecraft.service` ejecuta tu servidor dentro de una sesión llamada `mc` para que puedas entrar y salir **sin apagar el mundo** 🌎.

* **Entrar a la consola del servidor:**
  ```bash
  tmux attach -t mc
  ```
* **Salir de la consola SIN apagar el servidor:** presiona `Ctrl + B`, suelta ambas teclas y luego presiona **`D`**.
* **Listar sesiones activas de tmux:**
  ```bash
  tmux ls
  ```
* **Enviar un comando sin entrar a la sesión (ej. dar operador o listar jugadores):**
  ```bash
  tmux send-keys -t mc "list" Enter
  tmux send-keys -t mc "op TuGamertag" Enter
  ```

---

## 🔒 Paso 3: Configurar Tailscale (acceso privado al panel web y SSH)

**Tailscale** crea una red privada entre tus dispositivos para entrar al panel web (`:5000`) y por SSH desde cualquier lugar **sin abrir puertos en el módem** 🛡️.

1. **Instala Tailscale en el servidor Linux:**
   ```bash
   curl -fsSL https://tailscale.com/install.sh | sh
   ```

2. **Inicia sesión y conecta el servidor a tu red:**
   ```bash
   sudo tailscale up
   ```
   *(Abre el enlace que aparece en pantalla e inicia sesión con tu cuenta.)*

3. **Obtén la IP de Tailscale del servidor:**
   ```bash
   tailscale ip -4
   ```

4. **Instala Tailscale en tu PC o celular** con la misma cuenta y abre el panel web en:
   ```text
   http://<IP_DE_TAILSCALE>:5000
   ```

---

## 🌍 Paso 4: Configurar `playit.gg` (para que entren jugadores desde Internet)

Para máxima estabilidad en Minecraft Bedrock, usa **RakNet** por un único túnel **UDP `19132`** ⚡.

1. **Verifica que `~/MC/MC/server.properties` tenga configurado el puerto y transporte:**
   ```ini
   server-port=19132
   transport=raknet
   ```
   *(Si modificas este archivo, reinicia el servidor: `sudo systemctl restart minecraft`.)*

2. **Instala `playit` en Ubuntu/Debian:**
   ```bash
   curl -SsL https://playit-cloud.github.io/ppa/key.gpg | gpg --dearmor | sudo tee /etc/apt/trusted.gpg.d/playit.gpg >/dev/null
   echo "deb [signed-by=/etc/apt/trusted.gpg.d/playit.gpg] https://playit-cloud.github.io/ppa/data ./" | sudo tee /etc/apt/sources.list.d/playit.list
   sudo apt update && sudo apt install -y playit
   ```

3. **Ejecuta `playit` por primera vez** y vincula tu servidor abriendo el enlace (*claim link*) en tu cuenta de [playit.gg](https://playit.gg):
   ```bash
   playit
   ```

4. **En el panel web de `playit.gg`, crea un túnel nuevo:**
   * **Tunnel Type:** `Minecraft Bedrock` (protocolo **UDP**)
   * **Local Address:** `127.0.0.1`
   * **Local Port:** `19132`

5. **Copia el dominio y puerto público** que te asigna `playit.gg` y compártelo con tus amigos para que se unan 🎮.

6. **Habilita `playit` para que arranque solo junto con el servidor:**
   ```bash
   sudo systemctl enable --now playit
   sudo systemctl status playit
   ```

---

## 🌐 Paso 5: Usar el Panel Web (Flask)

1. Abre `http://<IP_DE_TAILSCALE>:5000` (o `http://<IP_LOCAL>:5000` en tu red local).
2. En **Consola del servidor**, pega tu **`MC_PANEL_TOKEN`** y pulsa **Conectar** 🔑.
3. Desde la sección **Configuración (`server.properties`)** puedes:
   * 🔘 Activar o desactivar con un clic la **lista blanca (`allow-list`)**, **trucos (`allow-cheats`)**, **`online-mode`** y **`force-gamemode`**.
   * 📝 Cambiar el nombre del servidor, nombre del mundo (`level-name`), semilla (`level-seed`), modo de juego, dificultad, jugadores máximos y distancia de visión.
   * 🔄 Guardar los cambios y presionar **Reiniciar** en la consola del panel para aplicarlos.

### 🔑 Ver o cambiar el token del panel (`MC_PANEL_TOKEN`)
Si olvidaste el token o quieres cambiar el puerto (`5000`), revisa o edita el servicio:
```bash
sudo cat /etc/systemd/system/gestor-minecraft.service
sudo nano /etc/systemd/system/gestor-minecraft.service
```

Después aplica los cambios:
```bash
sudo systemctl daemon-reload
sudo systemctl restart gestor-minecraft
```

---

## 🧰 Comandos útiles de mantenimiento

* **🕹️ Abrir el menú interactivo en terminal:**
  ```bash
  bash ~/mc_server/menu_mc.sh
  ```
* **⛏️ Controlar el servidor de Minecraft:**
  ```bash
  sudo systemctl start minecraft
  sudo systemctl stop minecraft
  sudo systemctl restart minecraft
  sudo systemctl status minecraft
  ```
* **🌐 Controlar el gestor web:**
  ```bash
  sudo systemctl restart gestor-minecraft
  sudo systemctl status gestor-minecraft
  ```
* **📜 Ver logs en tiempo real:**
  ```bash
  sudo journalctl -u minecraft -f
  sudo journalctl -u gestor-minecraft -f
  ```
* **💾 Hacer respaldo o restaurar manualmente:**
  ```bash
  bash ~/mc_server/respaldo_mc.sh
  bash ~/mc_server/restaurar_mc.sh
  ```
* **🔄 Actualizar el servidor Bedrock:**
  ```bash
  bash ~/mc_server/actualizar_mc.sh
  ```

---

## 🚑 Solución rápida de problemas

* **Los scripts `.sh` dan error `\r` (CRLF por editarse en Windows):**
  ```bash
  sed -i 's/\r$//' ~/mc_server/*.sh ~/mc_server/gestor_minecraft/gestor_universal.py
  chmod +x ~/mc_server/*.sh
  ```
* **No se encuentra `tmux` en `minecraft.service`:**
  Verifica su ruta con `which tmux`. Si no es `/usr/bin/tmux`, edita `ExecStart` y `ExecStop` en `/etc/systemd/system/minecraft.service`, luego ejecuta `sudo systemctl daemon-reload && sudo systemctl restart minecraft`.
* **El panel web no abre en el navegador:**
  Revisa que el servicio esté activo (`sudo systemctl status gestor-minecraft`) y que el firewall permita el puerto `5000` (o accede usando tu IP de **Tailscale**).

---

<p align="center"><b>¡Listo! Ahora sí a picar diamantes con tus amigos 💎⛏️</b></p>