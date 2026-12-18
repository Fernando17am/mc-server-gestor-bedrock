#!/bin/bash
SERVER_DIR="$HOME/MC/MC"
BACKUP_DIR="$HOME/backups"

echo "=== TUS RESPALDOS DISPONIBLES ==="
select BACKUP_CHOICE in "$BACKUP_DIR"/backup_*; do
    if [ -n "$BACKUP_CHOICE" ]; then
        echo "Seleccionaste: $BACKUP_CHOICE"
        break
    else
        echo "Opción inválida. Intenta de nuevo."
    fi
done

read -p "¿Estás seguro de restaurar este respaldo? Se sobrescribirá el estado actual (s/n): " CONFIRM
if [ "$CONFIRM" != "s" ] && [ "$CONFIRM" != "S" ]; then
    echo "Restauración cancelada."
    exit 0
fi

echo "Deteniendo el servicio de Minecraft..."
sudo systemctl stop minecraft
sleep 5

echo "Restaurando archivos desde el respaldo..."
rm -rf "$SERVER_DIR/worlds"
cp -r "$BACKUP_CHOICE/worlds" "$SERVER_DIR/" 2>/dev/null
cp "$BACKUP_CHOICE/server.properties" "$SERVER_DIR/" 2>/dev/null
cp "$BACKUP_CHOICE/permissions.json" "$SERVER_DIR/" 2>/dev/null
cp "$BACKUP_CHOICE/whitelist.json" "$SERVER_DIR/" 2>/dev/null

echo "Ajustando permisos..."
sudo chown -R "$USER:$USER" "$SERVER_DIR"

echo "Iniciando servidor..."
sudo systemctl start minecraft
echo "¡Restauración completada con éxito!"