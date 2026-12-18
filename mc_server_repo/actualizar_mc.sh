#!/bin/bash
MC_SERVER_DIR="$HOME/mc_server"
SERVER_DIR="$HOME/MC/MC"
BACKUP_DIR="$HOME/backups"
TEMP_BACKUP="$MC_SERVER_DIR/mc_full_backup"
ZIP_PATH="$MC_SERVER_DIR/bedrock-server.zip"

read -p "Pega la URL completa de descarga del .zip: " DOWNLOAD_URL

if [ -z "$DOWNLOAD_URL" ]; then
    echo "No ingresaste ninguna URL. Cancelando."
    exit 1
fi

echo "=== INICIANDO ACTUALIZACIÓN SEGURA ==="

echo "Deteniendo el servicio de Minecraft..."
sudo systemctl stop minecraft
sleep 5

echo "Resguardando archivos de configuración y mundos..."
rm -rf "$TEMP_BACKUP"
mkdir -p "$TEMP_BACKUP"
mkdir -p "$BACKUP_DIR"
cp -r "$SERVER_DIR/worlds" "$TEMP_BACKUP/" 2>/dev/null
cp "$SERVER_DIR/server.properties" "$TEMP_BACKUP/" 2>/dev/null
cp "$SERVER_DIR/permissions.json" "$TEMP_BACKUP/" 2>/dev/null
cp "$SERVER_DIR/whitelist.json" "$TEMP_BACKUP/" 2>/dev/null

echo "Descargando la nueva versión..."
wget -O "$ZIP_PATH" "$DOWNLOAD_URL"

echo "Actualizando archivos..."
rm -rf "$SERVER_DIR"/*
unzip -o "$ZIP_PATH" -d "$SERVER_DIR/"
rm -f "$ZIP_PATH"

echo "Restaurando configuraciones y mundos..."
cp -r "$TEMP_BACKUP/worlds" "$SERVER_DIR/" 2>/dev/null
cp "$TEMP_BACKUP/server.properties" "$SERVER_DIR/" 2>/dev/null
cp "$TEMP_BACKUP/permissions.json" "$SERVER_DIR/" 2>/dev/null
cp "$TEMP_BACKUP/whitelist.json" "$SERVER_DIR/" 2>/dev/null

echo "Ajustando permisos..."
sudo chown -R "$USER:$USER" "$SERVER_DIR"

echo "Iniciando servidor actualizado..."
sudo systemctl start minecraft
echo "¡Actualización completada y configuraciones restauradas!"