#!/bin/bash

USER_NAME=$(whoami)
USER_HOME=$HOME
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MC_SERVER_DIR="$USER_HOME/mc_server"
GESTOR_DIR="$MC_SERVER_DIR/gestor_minecraft"

echo "=== Configurando entorno universal en $MC_SERVER_DIR para el usuario: $USER_NAME ==="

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

echo "Preparando directorios..."
mkdir -p "$MC_SERVER_DIR"
mkdir -p "$GESTOR_DIR"
mkdir -p "$USER_HOME/MC/MC/worlds/Bedrock level/resource_packs"
mkdir -p "$USER_HOME/MC/MC/worlds/Bedrock level/behavior_packs"
mkdir -p "$USER_HOME/mc-bedrock"
mkdir -p "$USER_HOME/backups"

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

echo "Configurando entorno virtual e instalando Flask..."
python3 -m venv "$GESTOR_DIR/venv"
"$GESTOR_DIR/venv/bin/pip" install --upgrade pip
"$GESTOR_DIR/venv/bin/pip" install flask

echo "Asignando permisos de ejecución a los scripts..."
chmod +x "$MC_SERVER_DIR"/*.sh 2>/dev/null

echo "Configurando servicio minecraft.service..."
if [ -f "$MC_SERVER_DIR/minecraft.service" ]; then
    sed "s/tu_usuario/$USER_NAME/g" "$MC_SERVER_DIR/minecraft.service" > /tmp/minecraft.service
    sudo cp /tmp/minecraft.service /etc/systemd/system/minecraft.service
    rm -f /tmp/minecraft.service
fi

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

sudo systemctl daemon-reload
[ -f /etc/systemd/system/minecraft.service ] && sudo systemctl enable minecraft
sudo systemctl enable --now gestor-minecraft

echo "=== ¡Instalación universal completada en $MC_SERVER_DIR! ==="
echo "=========================================="
echo "Token del panel web (MC_PANEL_TOKEN):"
echo "$PANEL_TOKEN"
echo "=========================================="