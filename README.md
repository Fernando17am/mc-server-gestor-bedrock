# Gestor Universal para Servidor Minecraft Bedrock (Linux)

Suite portable en Bash y Python (Flask) organizada en `~/mc_server` para instalar, respaldar, restaurar, actualizar y administrar un servidor dedicado de **Minecraft Bedrock** en Ubuntu/Debian usando `systemd`, `tmux` y una interfaz web accesible de forma remota (por ejemplo, vía Tailscale).

## Contenido del repositorio

* `install.sh`: Instalador automático. Crea `~/mc_server` y `~/mc_server/gestor_minecraft`, instala dependencias (`python3`, `python3-venv`, `tmux`, `wget`, `curl`, `unzip`, `rsync`, `libcurl4`, `libssl3`), configura un entorno virtual con Flask, genera el token `MC_PANEL_TOKEN` y registra los servicios de `systemd`.
* `menu_mc.sh`: Panel de control interactivo en terminal (incluye inicio, detención, reinicio, respaldos, restauración, consola en `tmux` y gestor web).
* `actualizar_mc.sh`: Descarga la nueva versión de Bedrock desde una URL `.zip`, resguarda mundos y configuraciones (`worlds`, `server.properties`, `permissions.json`, `whitelist.json`) y reinicia el servicio.
* `respaldo_mc.sh`: Crea copias de seguridad fechadas en `~/backups` y elimina respaldos con más de 7 días de antigüedad.
* `restaurar_mc.sh`: Menú interactivo para restaurar un respaldo anterior.
* `gestor_universal.py`: Panel web en Flask (puerto `5000` por defecto) para:
  * Subir y clasificar automáticamente `.zip` y `.mcpack` en `resource_packs` o `behavior_packs`.
  * Activar, desactivar y reordenar packs en `world_resource_packs.json` y `world_behavior_packs.json`.
  * Editar `server.properties` desde el navegador.
  * Consultar la consola en vivo (`tmux`) y ejecutar acciones del servidor mediante token (`MC_PANEL_TOKEN`).
* `minecraft.service`: Plantilla de servicio `systemd` para ejecutar el servidor Bedrock en `tmux`.

## Instalación rápida

1. Clona o descarga este repositorio en tu servidor Ubuntu/Debian:
   ```bash
   git clone https://github.com/Fernando17am/mc-server-gestor-bedrock.git
   cd mc-server-gestor-bedrock
   bash install.sh
