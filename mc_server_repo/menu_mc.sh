#!/bin/bash

MC_SERVER_DIR="$HOME/mc_server"
GESTOR_DIR="$MC_SERVER_DIR/gestor_minecraft"

verde="\e[32m"
azul="\e[36m"
rojo="\e[31m"
fin="\e[0m"

while true; do
    clear
    echo -e "${azul}========================================${fin}"
    echo -e "${verde}   PANEL DE CONTROL - MINECRAFT BEDROCK ${fin}"
    echo -e "${azul}========================================${fin}"
    echo "1) Actualizar servidor"
    echo "2) Hacer respaldo manual"
    echo "3) Restaurar un respaldo"
    echo "4) Ver estado del servicio (status)"
    echo "5) Iniciar servidor (start)"
    echo "6) Detener servidor (stop)"
    echo "7) Reiniciar servidor (restart)"
    echo "8) Ver consola en vivo (Tmux)"
    echo "9) Ver logs del sistema (journalctl)"
    echo "10) Iniciar Gestor Web (Flask)"
    echo "11) Salir"
    echo -e "${azul}========================================${fin}"

    read -p "Elige una opción [1-11]: " opcion

    case $opcion in
        1)
            bash "$MC_SERVER_DIR/actualizar_mc.sh"
            read -p "Presiona Enter para continuar..."
            ;;
        2)
            bash "$MC_SERVER_DIR/respaldo_mc.sh"
            read -p "Presiona Enter para continuar..."
            ;;
        3)
            bash "$MC_SERVER_DIR/restaurar_mc.sh"
            read -p "Presiona Enter para continuar..."
            ;;
        4)
            sudo systemctl status minecraft
            read -p "Presiona Enter para continuar..."
            ;;
        5)
            sudo systemctl start minecraft
            echo "¡Servidor iniciado!"
            sleep 2
            ;;
        6)
            sudo systemctl stop minecraft
            echo "¡Servidor detenido!"
            sleep 2
            ;;
        7)
            sudo systemctl restart minecraft
            echo "¡Servidor reiniciado!"
            sleep 2
            ;;
        8)
            echo "Entrando a Tmux. Para salir presiona Ctrl+B y luego D."
            sleep 2
            tmux attach -t mc
            ;;
        9)
            echo "Mostrando logs. Presiona Ctrl+C para salir."
            sudo journalctl -u minecraft -f
            ;;
        10)
            if [ -f "$GESTOR_DIR/gestor_universal.py" ]; then
                echo "Iniciando gestor web (Ctrl+C para detener)..."
                "$GESTOR_DIR/venv/bin/python3" "$GESTOR_DIR/gestor_universal.py"
            elif [ -f "$MC_SERVER_DIR/gestor_universal.py" ]; then
                echo "Iniciando gestor web (Ctrl+C para detener)..."
                python3 "$MC_SERVER_DIR/gestor_universal.py"
            else
                echo -e "${rojo}No se encontró gestor_universal.py${fin}"
                sleep 2
            fi
            ;;
        11)
            echo "Saliendo del panel..."
            exit 0
            ;;
        *)
            echo -e "${rojo}Opción inválida. Elige del 1 al 11.${fin}"
            sleep 2
            ;;
    esac
done