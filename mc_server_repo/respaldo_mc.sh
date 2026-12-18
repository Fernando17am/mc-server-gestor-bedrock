#!/bin/bash
SERVER_DIR="$HOME/MC/MC"
BACKUP_DIR="$HOME/backups"
DATE=$(date +%Y-%m-%d_%H-%M)
DEST_DIR="$BACKUP_DIR/backup_$DATE"

echo "Iniciando respaldo de Minecraft..."
mkdir -p "$DEST_DIR"

cp -r "$SERVER_DIR/worlds" "$DEST_DIR/" 2>/dev/null
cp "$SERVER_DIR/server.properties" "$DEST_DIR/" 2>/dev/null
cp "$SERVER_DIR/permissions.json" "$DEST_DIR/" 2>/dev/null
cp "$SERVER_DIR/whitelist.json" "$DEST_DIR/" 2>/dev/null

echo "Respaldo completado en: $DEST_DIR"

find "$BACKUP_DIR" -type d -mtime +7 -exec rm -rf {} +