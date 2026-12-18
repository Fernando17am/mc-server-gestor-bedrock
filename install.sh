#!/bin/bash

USER_NAME=$(whoami)
USER_HOME=$HOME
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MC_SERVER_DIR="$USER_HOME/mc_server"
GESTOR_DIR="$MC_SERVER_DIR/gestor_minecraft"
SERVER_DIR="$USER_HOME/MC/MC"

echo "=== Configurando entorno universal en $MC_SERVER_DIR para el usuario: $USER_NAME ==="

# 1. Instalar Python y herramientas base del sistema
echo "Instalando paquetes del sistema..."
sudo apt update && sudo apt install -y \
    python3 \
    python3-pip \
    python3-venv \
    tmux \
    wget \
    curl \
    unzip \
    rsync \
    libcurl4 \
    libssl3

# 2. Crear carpetas del proyecto, respaldos y mundo de Minecraft Bedrock
echo "Preparando directorios..."
mkdir -p "$MC_SERVER_DIR"
mkdir -p "$GESTOR_DIR"
mkdir -p "$SERVER_DIR/worlds/Bedrock level/resource_packs"
mkdir -p "$SERVER_DIR/worlds/Bedrock level/behavior_packs"
mkdir -p "$USER_HOME/mc-bedrock"
mkdir -p "$USER_HOME/backups"

# 3. Copiar scripts y gestor a ~/mc_server si aplica
if [ "$SCRIPT_DIR" != "$MC_SERVER_DIR" ]; then
    echo "Copiando scripts a $MC_SERVER_DIR..."
    cp -f "$SCRIPT_DIR"/*.sh "$MC_SERVER_DIR/" 2>/dev/null
    [ -f "$SCRIPT_DIR/minecraft.service" ] && cp -f "$SCRIPT_DIR/minecraft.service" "$MC_SERVER_DIR/"
fi

if [ -f "$SCRIPT_DIR/gestor_universal.py" ] && [ "$SCRIPT_DIR/gestor_universal.py" != "$GESTOR_DIR/gestor_universal.py" ]; then
    cp -f "$SCRIPT_DIR/gestor_universal.py" "$GESTOR_DIR/gestor_universal.py"
elif [ -f "$MC_SERVER_DIR/gestor_universal.py" ] && [ "$MC_SERVER_DIR/gestor_universal.py" != "$GESTOR_DIR/gestor_universal.py" ]; then
    cp -f "$MC_SERVER_DIR/gestor_universal.py" "$GESTOR_DIR/gestor_universal.py"
fi

# 4. Crear entorno virtual e instalar Flask
echo "Configurando entorno virtual e instalando Flask..."
python3 -m venv "$GESTOR_DIR/venv"
"$GESTOR_DIR/venv/bin/pip" install --upgrade pip
"$GESTOR_DIR/venv/bin/pip" install flask

# 5. Dar permisos de ejecución y limpiar saltos de línea CRLF si vienen de Windows
echo "Asignando permisos de ejecución a los scripts..."
sed -i 's/\r$//' "$MC_SERVER_DIR"/*.sh "$GESTOR_DIR/gestor_universal.py" 2>/dev/null
chmod +x "$MC_SERVER_DIR"/*.sh 2>/dev/null

# 6. Configurar servicio systemd del servidor Minecraft
echo "Configurando servicio minecraft.service..."
if [ -f "$MC_SERVER_DIR/minecraft.service" ]; then
    sed "s/tu_usuario/$USER_NAME/g" "$MC_SERVER_DIR/minecraft.service" > /tmp/minecraft.service
    sudo cp /tmp/minecraft.service /etc/systemd/system/minecraft.service
    rm -f /tmp/minecraft.service
fi

# 7. Generar o conservar token y configurar servicio systemd del gestor web
PANEL_TOKEN=""
if [ -f /etc/systemd/system/gestor-minecraft.service ]; then
    PANEL_TOKEN=$(grep -oP 'MC_PANEL_TOKEN=\K[^"]+' /etc/systemd/system/gestor-minecraft.service 2>/dev/null)
fi

if [ -z "$PANEL_TOKEN" ]; then
    if command -v openssl >/dev/null 2>&1; then
        PANEL_TOKEN=$(openssl rand -hex 24)
    else
        PANEL_TOKEN=$(python3 -c 'import secrets; print(secrets.token_hex(24))')
    fi
fi

echo "Configurando servicio gestor-minecraft.service..."
sudo bash -c "cat > /etc/systemd/system/gestor-minecraft.service" << EOF
[Unit]
Description=Gestor Web Minecraft Bedrock
After=network.target

[Service]
User=$USER_NAME
WorkingDirectory=$GESTOR_DIR
Environment="MC_PANEL_TOKEN=$PANEL_TOKEN"
ExecStart=$GESTOR_DIR/venv/bin/python3 $GESTOR_DIR/gestor_universal.py
Restart=always

[Install]
WantedBy=multi-user.target
EOF

# 7b. Permitir a Flask controlar minecraft.service sin contraseña
SYSTEMCTL_BIN=$(command -v systemctl || echo "/usr/bin/systemctl")
SUDOERS_FILE="/etc/sudoers.d/mc-panel"
sudo bash -c "cat > '$SUDOERS_FILE'" << EOF
$USER_NAME ALL=(ALL) NOPASSWD: $SYSTEMCTL_BIN start minecraft, $SYSTEMCTL_BIN stop minecraft, $SYSTEMCTL_BIN restart minecraft
EOF
sudo chmod 0440 "$SUDOERS_FILE"
sudo visudo -cf "$SUDOERS_FILE" >/dev/null 2>&1 || { echo "Error en sudoers, eliminando..."; sudo rm -f "$SUDOERS_FILE"; }

sudo systemctl daemon-reload
[ -f /etc/systemd/system/minecraft.service ] && sudo systemctl enable minecraft
sudo systemctl enable --now gestor-minecraft

# 8. Descarga opcional del servidor oficial de Minecraft Bedrock
echo ""
echo "=========================================="
read -p "Pega la URL oficial del .zip de Minecraft Bedrock Server para Linux (Enter para omitir): " MC_URL
if [ -n "$MC_URL" ]; then
    ZIP_PATH="$MC_SERVER_DIR/bedrock-server.zip"
    echo "Descargando Minecraft Bedrock Server..."
    if wget -O "$ZIP_PATH" "$MC_URL"; then
        unzip -o "$ZIP_PATH" -d "$SERVER_DIR/"
        rm -f "$ZIP_PATH"
        chmod +x "$SERVER_DIR/bedrock_server" 2>/dev/null
        sudo chown -R "$USER_NAME:$USER_NAME" "$SERVER_DIR"
        echo "¡Servidor descargado y extraído en $SERVER_DIR!"
        sudo systemctl start minecraft
    else
        echo "Error al descargar la URL. Puedes intentarlo después con: bash $MC_SERVER_DIR/actualizar_mc.sh"
    fi
fi

# 9. Instalar Tailscale (acceso privado)
if ! command -v tailscale >/dev/null 2>&1; then
    echo "Instalando Tailscale..."
    curl -fsSL https://tailscale.com/install.sh | sh
else
    echo "Tailscale ya está instalado."
fi

# 10. Instalar playit.gg (túnel público)
if ! command -v playit >/dev/null 2>&1; then
    echo "Instalando playit.gg..."
    curl -SsL https://packages.playit.gg/keys/playit.gpg | gpg --dearmor | sudo tee /usr/share/keyrings/playit.gpg >/dev/null
    sudo chmod 0644 /usr/share/keyrings/playit.gpg
    sudo curl -fsSL -o /etc/apt/sources.list.d/playit.list https://packages.playit.gg/repo-files/playit-debian.list
    sudo apt update && sudo apt install -y playit
else
    echo "playit.gg ya está instalado."
fi

echo "=== ¡Instalación universal completada en $MC_SERVER_DIR! ==="
echo "=========================================="
echo "Token del panel web (MC_PANEL_TOKEN):"
echo "$PANEL_TOKEN"
echo "=========================================="
