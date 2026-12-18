from flask import Flask, jsonify, render_template_string, request
import os, json, zipfile, shutil
import hmac
import secrets
import subprocess
import sys
import threading
from collections import deque
from pathlib import Path

app = Flask(__name__)

BASE_HOME = str(Path.home())
MC_SERVER_DIR = os.path.join(BASE_HOME, "mc_server")
RES_FOLDER = os.path.join(BASE_HOME, "MC/MC/worlds/Bedrock level/resource_packs")
BEH_FOLDER = os.path.join(BASE_HOME, "MC/MC/worlds/Bedrock level/behavior_packs")
RES_JSON = os.path.join(BASE_HOME, "MC/MC/worlds/Bedrock level/world_resource_packs.json")
BEH_JSON = os.path.join(BASE_HOME, "MC/MC/worlds/Bedrock level/world_behavior_packs.json")
PROP_FILE = os.path.join(BASE_HOME, "MC/MC/server.properties")
UPLOAD_TEMP = os.path.join(MC_SERVER_DIR, "mc_upload_temp")

BOOL_KEYS = [
    'allow-list', 'allow-cheats', 'online-mode', 'force-gamemode',
    'enable-lan-visibility', 'texturepack-required', 'content-log-file-enabled',
    'content-log-console-output-enabled', 'server-authoritative-movement-strict',
    'server-authoritative-dismount-strict', 'server-authoritative-entity-interactions-strict',
    'disable-player-interaction', 'client-side-chunk-generation-enabled',
    'block-network-ids-are-hashes', 'disable-persona', 'eula', 'disable-custom-skins',
    'allow-outbound-script-debugging', 'allow-inbound-script-debugging',
    'enable-profiler', 'enable-editor-network-metrics', 'convert-world-to-editor-project'
]

TEXT_OR_SELECT_KEYS = [
    'server-name', 'level-name', 'level-seed', 'gamemode', 'difficulty',
    'max-players', 'view-distance', 'tick-distance', 'server-port', 'server-portv6',
    'default-player-permission-level', 'level-type'
]

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>Gestor Bedrock - Universal</title>
    <style>
        :root {
            color-scheme: dark;
            --page: #101a16;
            --panel: #1b2922;
            --panel-raised: #24372c;
            --panel-soft: #17231d;
            --line: #3b5744;
            --text: #f1f5e9;
            --muted: #b7c7b8;
            --green: #72bd54;
            --green-dark: #355d35;
            --gold: #f2c86b;
            --red: #e27b70;
        }
        * { box-sizing: border-box; }
        body {
            min-height: 100vh;
            margin: 0;
            padding: 38px 18px;
            color: var(--text);
            font-family: "Trebuchet MS", Arial, sans-serif;
            background: radial-gradient(ellipse at 50% -15%, #41633f 0, transparent 48%), linear-gradient(145deg, #101a16, #18261f 60%, #111b17);
        }
        .container {
            width: min(100%, 980px);
            margin: 0 auto;
            padding: clamp(18px, 4vw, 38px);
            border: 1px solid #496147;
            border-radius: 18px;
            background: linear-gradient(160deg, rgba(34, 51, 40, .98), rgba(23, 35, 29, .98));
            box-shadow: 0 22px 70px #0008, inset 0 1px #ffffff0d;
        }
        .page-header { margin-bottom: 26px; }
        .eyebrow { margin: 0 0 8px; color: var(--gold); font-size: 12px; font-weight: 800; letter-spacing: .18em; text-transform: uppercase; }
        h2 { margin: 0; font-size: clamp(25px, 4vw, 36px); line-height: 1.15; letter-spacing: -.035em; }
        h3 { margin: 0 0 14px; font-size: 18px; }
        .subtitle { margin: 9px 0 0; color: var(--muted); }
        .box { margin: 18px 0; padding: clamp(16px, 3vw, 24px); border: 1px solid var(--line); border-radius: 13px; background: linear-gradient(145deg, #263a2e, #1d2c23); box-shadow: 0 8px 20px #0002; }
        input[type="file"], input[type="text"], input[type="number"], select {
            display: block;
            width: 100%;
            margin: 7px 0 15px;
            padding: 12px 14px;
            border: 1px solid #4b6851;
            border-radius: 9px;
            outline: none;
            background: #142019;
            color: var(--text);
            font: inherit;
            transition: border-color .18s, box-shadow .18s;
        }
        input:focus, select:focus { border-color: var(--green); box-shadow: 0 0 0 3px #72bd5430; }
        input[type="file"]::file-selector-button { margin-right: 12px; padding: 8px 12px; border: 0; border-radius: 6px; background: var(--panel-raised); color: var(--text); font-weight: 700; cursor: pointer; }
        label { display: block; margin: 12px 0 4px; color: var(--muted); font-size: 13px; font-weight: 700; }
        button { min-height: 40px; padding: 9px 14px; border: 1px solid transparent; border-radius: 8px; cursor: pointer; color: #142016; font: inherit; font-weight: 800; transition: transform .15s, filter .15s, box-shadow .15s; }
        button:hover { filter: brightness(1.09); transform: translateY(-1px); box-shadow: 0 5px 14px #0003; }
        button:focus-visible { outline: 3px solid #fff9; outline-offset: 2px; }
        .btn-upload { width: 100%; background: linear-gradient(#f3d27e, #d9a94d); }
        .section-select { display: grid; grid-template-columns: 1fr; align-items: end; gap: 8px; }
        .section-select label { margin-top: 0; }
        .item { display: flex; align-items: center; justify-content: space-between; gap: 14px; margin: 8px 0; padding: 12px 14px; border: 1px solid #354b3a; border-radius: 10px; background: var(--panel-soft); transition: border-color .15s, background .15s, transform .15s; }
        .item:hover { transform: translateY(-1px); border-color: #638354; background: #1b2b20; }
        .item-name { min-width: 0; overflow-wrap: anywhere; }
        .item-name b { font-size: 14px; }
        .item-meta { display: block; margin-top: 4px; color: var(--muted); font-size: 12px; }
        .item-actions { display: flex; flex-shrink: 0; gap: 6px; }
        .btn-add { background: linear-gradient(#8bd467, #5f9e45); }
        .btn-move { min-width: 40px; padding: 7px 10px; background: #547b54; color: #f1f5e9; }
        .btn-del { background: #a74f49; color: white; }
        .btn-save { width: 100%; margin-top: 16px; padding: 13px; background: linear-gradient(#f3d27e, #d9a94d); font-size: 15px; }
        .msg { margin: 0 0 16px; padding: 13px 16px; border: 1px solid #52794c; border-radius: 9px; background: #28452c; color: #d7f2c9; font-weight: 700; }
        .list-heading { display: flex; align-items: baseline; justify-content: space-between; gap: 12px; margin-top: 26px; }
        .list-heading h3 { margin-bottom: 8px; }
        .count { color: var(--muted); font-size: 12px; }
        .empty-state { padding: 18px; border: 1px dashed #496147; border-radius: 9px; color: var(--muted); text-align: center; }
        .quick-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 12px; margin-top: 14px; }
        .quick-card { padding: 14px; border: 1px solid #354b3a; border-radius: 10px; background: var(--panel-soft); display: flex; justify-content: space-between; align-items: center; gap: 10px; }
        .quick-card span { font-size: 13px; font-weight: 700; }
        .quick-card small { display: block; color: var(--muted); font-weight: 400; margin-top: 2px; }
        .btn-toggle-on { background: linear-gradient(#8bd467, #5f9e45); color: #10200d; min-width: 105px; }
        .btn-toggle-off { background: #854840; color: #f8e8e6; min-width: 105px; }
        .grid-2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(260px, 1fr)); gap: 0 16px; }
        .console-screen { min-height: 220px; max-height: 360px; overflow: auto; padding: 14px; border: 1px solid #354b3a; border-radius: 9px; background: #0b100d; color: #c9e7bf; font: 12px/1.55 Consolas, "Courier New", monospace; white-space: pre-wrap; overflow-wrap: anywhere; }
        .console-form { display: flex; gap: 8px; align-items: center; }
        .console-form input { flex: 1; min-width: 0; margin: 0; }
        .console-controls { display: flex; flex-wrap: wrap; gap: 8px; margin: 12px 0; }
        .console-controls button, .console-form button { background: var(--green-dark); color: var(--text); }
        .console-controls .danger { background: #854840; }
        .console-controls .utility { background: #725c31; }
        .console-toolbar { display: flex; justify-content: space-between; align-items: center; gap: 12px; margin-bottom: 10px; }
        .console-status { color: var(--muted); font-size: 13px; }
        .console-token { display: flex; gap: 8px; align-items: center; margin-bottom: 12px; }
        .console-token input { margin: 0; }
        .console-token button { background: #547b54; color: var(--text); }
        .console-task { margin-top: 14px; }
        .console-task-output { min-height: 70px; max-height: 180px; }
        @media (min-width: 650px) { .section-select { grid-template-columns: minmax(0, 1fr) 2fr; } }
        @media (max-width: 520px) {
            body { padding: 16px 10px; }
            .container { border-radius: 13px; }
            .item { align-items: flex-start; }
            .item-actions { flex-direction: column; }
            .btn-add { align-self: center; }
            .console-form, .console-token { align-items: stretch; flex-direction: column; }
        }
    </style>
</head>
<body>
    <div class="container">
        <header class="page-header">
            <p class="eyebrow">Minecraft Bedrock · Panel de mundo</p>
            <h2>Gestor de complementos</h2>
            <p class="subtitle">Organiza tus packs y configura tu servidor en un solo lugar.</p>
        </header>
        {% if mensaje %}
            <p class="msg">{{ mensaje }}</p>
        {% endif %}

        <section class="box" aria-labelledby="console-title">
            <div class="console-toolbar">
                <h3 id="console-title">Consola del servidor</h3>
                <span id="console-status" class="console-status">Desconectada</span>
            </div>
            <p class="subtitle">Consola tmux en vivo y comandos de Minecraft. No ejecuta comandos de la terminal del sistema.</p>
            <div class="console-token">
                <input id="console-token" type="password" autocomplete="current-password" placeholder="Token del panel (MC_PANEL_TOKEN)" aria-label="Token del panel">
                <button type="button" id="console-connect">Conectar</button>
            </div>
            <pre id="server-logs" class="console-screen" aria-live="polite">Configura MC_PANEL_TOKEN y conecta para leer la sesión tmux mc.</pre>
            <form id="minecraft-command-form" class="console-form">
                <input id="minecraft-command" type="text" maxlength="256" autocomplete="off" placeholder="Comando de Minecraft, por ejemplo: list" aria-label="Comando de Minecraft">
                <button type="submit">Enviar</button>
            </form>
            <div class="console-controls" aria-label="Acciones del servidor">
                <button type="button" data-console-action="status">Estado</button>
                <button type="button" data-console-action="start">Iniciar</button>
                <button type="button" data-console-action="restart">Reiniciar</button>
                <button type="button" class="danger" data-console-action="stop">Detener</button>
                <button type="button" class="utility" data-console-action="update">Actualizar</button>
                <button type="button" class="utility" data-console-action="backup">Crear respaldo</button>
                <button type="button" class="utility" data-console-action="restore">Restaurar respaldo</button>
            </div>
            <div id="console-task" class="console-task" hidden>
                <div class="console-toolbar"><strong id="console-task-status">Tarea en ejecución</strong></div>
                <pre id="console-task-output" class="console-screen console-task-output" aria-live="polite"></pre>
                <form id="console-task-input-form" class="console-form">
                    <input id="console-task-input" type="text" maxlength="256" autocomplete="off" placeholder="Respuesta para el script (si la solicita)" aria-label="Respuesta para el script">
                    <button type="submit">Responder</button>
                </form>
            </div>
        </section>

        <div class="box section-select">
            <label for="section-choice">Sección</label>
            <form method="GET">
                <select id="section-choice" name="tipo" onchange="this.form.submit()">
                    <option value="recursos" {% if tipo == 'recursos' %}selected{% endif %}>Resource Packs</option>
                    <option value="comportamientos" {% if tipo == 'comportamientos' %}selected{% endif %}>Behavior Packs</option>
                    <option value="propiedades" {% if tipo == 'propiedades' %}selected{% endif %}>Configuración (server.properties)</option>
                </select>
            </form>
        </div>

        {% if tipo == 'propiedades' %}
            <div class="box">
                <h3>Botones rápidos</h3>
                <p class="subtitle">Activa o desactiva las opciones principales al instante. Reinicia el servidor para aplicar los cambios.</p>
                <form method="POST">
                    <input type="hidden" name="tipo_actual" value="propiedades">
                    <div class="quick-grid">
                        <div class="quick-card">
                            <div><span>Lista blanca (allow-list)</span><small>{{ 'Activada' if props.get('allow-list') == 'true' else 'Desactivada' }}</small></div>
                            <button type="submit" name="accion" value="toggle_allow-list" class="{{ 'btn-toggle-on' if props.get('allow-list') == 'true' else 'btn-toggle-off' }}">
                                {{ 'ON' if props.get('allow-list') == 'true' else 'OFF' }}
                            </button>
                        </div>
                        <div class="quick-card">
                            <div><span>Trucos (allow-cheats)</span><small>{{ 'Activados' if props.get('allow-cheats') == 'true' else 'Desactivados' }}</small></div>
                            <button type="submit" name="accion" value="toggle_allow-cheats" class="{{ 'btn-toggle-on' if props.get('allow-cheats') == 'true' else 'btn-toggle-off' }}">
                                {{ 'ON' if props.get('allow-cheats') == 'true' else 'OFF' }}
                            </button>
                        </div>
                        <div class="quick-card">
                            <div><span>Modo online (Xbox Live)</span><small>{{ 'Activado' if props.get('online-mode') == 'true' else 'Desactivado' }}</small></div>
                            <button type="submit" name="accion" value="toggle_online-mode" class="{{ 'btn-toggle-on' if props.get('online-mode') == 'true' else 'btn-toggle-off' }}">
                                {{ 'ON' if props.get('online-mode') == 'true' else 'OFF' }}
                            </button>
                        </div>
                        <div class="quick-card">
                            <div><span>Forzar modo de juego</span><small>{{ 'Activado' if props.get('force-gamemode') == 'true' else 'Desactivado' }}</small></div>
                            <button type="submit" name="accion" value="toggle_force-gamemode" class="{{ 'btn-toggle-on' if props.get('force-gamemode') == 'true' else 'btn-toggle-off' }}">
                                {{ 'ON' if props.get('force-gamemode') == 'true' else 'OFF' }}
                            </button>
                        </div>
                    </div>
                </form>
            </div>

            <div class="box">
                <h3>Configuración completa del servidor y mundo</h3>
                <p class="subtitle">Ajusta el nombre del mundo, la semilla, el modo de juego, la dificultad y el resto de parámetros de <code>server.properties</code>.</p>
                <form method="POST">
                    <input type="hidden" name="tipo_actual" value="propiedades">
                    <div class="grid-2">
                        <div>
                            <label>Nombre del servidor (server-name):</label>
                            <input type="text" name="server-name" value="{{ props.get('server-name', '') }}">
                        </div>
                        <div>
                            <label>Nombre del mundo (level-name):</label>
                            <input type="text" name="level-name" value="{{ props.get('level-name', 'Bedrock level') }}">
                        </div>
                        <div>
                            <label>Semilla del mundo (level-seed):</label>
                            <input type="text" name="level-seed" value="{{ props.get('level-seed', '') }}" placeholder="Vacío para aleatoria">
                        </div>
                        <div>
                            <label>Tipo de mundo (level-type):</label>
                            <select name="level-type">
                                <option value="DEFAULT" {% if props.get('level-type', 'DEFAULT') == 'DEFAULT' %}selected{% endif %}>DEFAULT (Normal)</option>
                                <option value="FLAT" {% if props.get('level-type') == 'FLAT' %}selected{% endif %}>FLAT (Plano)</option>
                                <option value="LEGACY" {% if props.get('level-type') == 'LEGACY' %}selected{% endif %}>LEGACY</option>
                            </select>
                        </div>
                        <div>
                            <label>Modo de juego (gamemode):</label>
                            <select name="gamemode">
                                <option value="survival" {% if props.get('gamemode') == 'survival' %}selected{% endif %}>Supervivencia (survival)</option>
                                <option value="creative" {% if props.get('gamemode') == 'creative' %}selected{% endif %}>Creativo (creative)</option>
                                <option value="adventure" {% if props.get('gamemode') == 'adventure' %}selected{% endif %}>Aventura (adventure)</option>
                            </select>
                        </div>
                        <div>
                            <label>Dificultad (difficulty):</label>
                            <select name="difficulty">
                                <option value="peaceful" {% if props.get('difficulty') == 'peaceful' %}selected{% endif %}>Pacífico (peaceful)</option>
                                <option value="easy" {% if props.get('difficulty') == 'easy' %}selected{% endif %}>Fácil (easy)</option>
                                <option value="normal" {% if props.get('difficulty') == 'normal' %}selected{% endif %}>Normal (normal)</option>
                                <option value="hard" {% if props.get('difficulty') == 'hard' %}selected{% endif %}>Difícil (hard)</option>
                            </select>
                        </div>
                        <div>
                            <label>Permiso por defecto (default-player-permission-level):</label>
                            <select name="default-player-permission-level">
                                <option value="visitor" {% if props.get('default-player-permission-level') == 'visitor' %}selected{% endif %}>visitor</option>
                                <option value="member" {% if props.get('default-player-permission-level', 'member') == 'member' %}selected{% endif %}>member</option>
                                <option value="operator" {% if props.get('default-player-permission-level') == 'operator' %}selected{% endif %}>operator</option>
                            </select>
                        </div>
                        <div>
                            <label>Máximo de jugadores (max-players):</label>
                            <input type="number" name="max-players" value="{{ props.get('max-players', '10') }}">
                        </div>
                        <div>
                            <label>Distancia de visión (view-distance):</label>
                            <input type="number" name="view-distance" value="{{ props.get('view-distance', '32') }}">
                        </div>
                        <div>
                            <label>Distancia de simulación (tick-distance):</label>
                            <input type="number" name="tick-distance" value="{{ props.get('tick-distance', '4') }}">
                        </div>
                        <div>
                            <label>Puerto IPv4 (server-port):</label>
                            <input type="number" name="server-port" value="{{ props.get('server-port', '19132') }}">
                        </div>
                        <div>
                            <label>Puerto IPv6 (server-portv6):</label>
                            <input type="number" name="server-portv6" value="{{ props.get('server-portv6', '19133') }}">
                        </div>
                    </div>

                    <div class="list-heading"><h3>Opciones avanzadas (true / false)</h3></div>
                    <div class="grid-2">
                        {% for key in bool_keys %}
                            <div>
                                <label>{{ key }}:</label>
                                <select name="{{ key }}">
                                    <option value="true" {% if props.get(key) == 'true' %}selected{% endif %}>true (Activado)</option>
                                    <option value="false" {% if props.get(key) == 'false' %}selected{% endif %}>false (Desactivado)</option>
                                </select>
                            </div>
                        {% endfor %}
                    </div>

                    <button type="submit" name="accion" value="guardar_props" class="btn-save">💾 Guardar server.properties</button>
                </form>
            </div>
        {% else %}
            <div class="box">
                <h3>Agregar un complemento</h3>
                <p class="subtitle">Importa un archivo .zip o .mcpack; el gestor detectará su tipo automáticamente.</p>
                <form method="POST" enctype="multipart/form-data">
                    <input type="hidden" name="tipo_actual" value="{{ tipo }}">
                    <input type="file" name="pack_file" required>
                    <button type="submit" name="accion" value="subir" class="btn-upload">📤 Subir y Clasificar Automáticamente</button>
                </form>
            </div>

            <form method="POST">
                <input type="hidden" name="tipo_actual" value="{{ tipo }}">
                <div class="list-heading"><h3>Disponibles</h3><span class="count">{{ disponibles|length }} packs</span></div>
                {% for p in disponibles %}
                    <div class="item">
                        <span class="item-name"><b>{{ p.name }}</b><small class="item-meta">Versión {{ p.version|join('.') }}</small></span>
                        <button type="submit" name="accion" value="add_{{ loop.index0 }}" class="btn-add">＋ Añadir</button>
                    </div>
                {% else %}
                    <p class="empty-state">No hay packs disponibles en esta sección todavía.</p>
                {% endfor %}

                <div class="list-heading"><h3>Activos en el mundo</h3><span class="count">{{ activos|length }} packs · orden de carga</span></div>
                {% for p in activos %}
                    <div class="item">
                        <span class="item-name"><b>{{ loop.index }}.</b> {{ p.name }}<small class="item-meta">Versión {{ p.version|join('.') }}</small></span>
                        <div class="item-actions">
                            <button type="submit" name="accion" value="up_{{ loop.index0 }}" class="btn-move" aria-label="Subir {{ p.name }}" title="Subir">⬆</button>
                            <button type="submit" name="accion" value="down_{{ loop.index0 }}" class="btn-move" aria-label="Bajar {{ p.name }}" title="Bajar">⬇</button>
                            <button type="submit" name="accion" value="del_{{ loop.index0 }}" class="btn-del" aria-label="Quitar {{ p.name }}" title="Quitar">✕</button>
                        </div>
                    </div>
                {% else %}
                    <p class="empty-state">Aún no has activado packs. Añade alguno desde la lista de disponibles.</p>
                {% endfor %}

                {% if activos %}
                    <button type="submit" name="accion" value="guardar" class="btn-save">💾 Guardar Cambios en el Mundo</button>
                {% endif %}
            </form>
        {% endif %}
    </div>
    <script>
        (() => {
            const tokenInput = document.getElementById("console-token");
            const status = document.getElementById("console-status");
            const logs = document.getElementById("server-logs");
            const taskPanel = document.getElementById("console-task");
            const taskOutput = document.getElementById("console-task-output");
            const taskStatus = document.getElementById("console-task-status");
            const savedToken = sessionStorage.getItem("mcPanelToken");
            let taskId = null;
            let logTimer = null;
            let taskTimer = null;
            if (savedToken) tokenInput.value = savedToken;

            async function api(path, options = {}) {
                const response = await fetch(path, {
                    ...options,
                    headers: {
                        "Content-Type": "application/json",
                        "X-Panel-Token": tokenInput.value,
                        ...options.headers
                    }
                });
                const data = await response.json();
                if (!response.ok) throw new Error(data.error || `Error HTTP ${response.status}`);
                return data;
            }

            async function refreshLogs() {
                try {
                    const data = await api("/api/console/logs");
                    logs.textContent = data.logs || "(Sin salida reciente)";
                    logs.scrollTop = logs.scrollHeight;
                    status.textContent = `Conectada · Minecraft ${data.server_status}`;
                } catch (error) {
                    status.textContent = "Error de conexión";
                    logs.textContent = error.message;
                    if (logTimer) clearInterval(logTimer);
                    logTimer = null;
                }
            }

            async function refreshTask() {
                if (!taskId) return;
                try {
                    const data = await api(`/api/console/tasks/${encodeURIComponent(taskId)}`);
                    taskOutput.textContent = data.output || "(El script aún no ha producido salida)";
                    taskOutput.scrollTop = taskOutput.scrollHeight;
                    taskStatus.textContent = data.running ? "Tarea en ejecución" : `Tarea terminada (código ${data.return_code})`;
                    if (!data.running) {
                        clearInterval(taskTimer);
                        taskTimer = null;
                    }
                } catch (error) {
                    taskStatus.textContent = error.message;
                    clearInterval(taskTimer);
                    taskTimer = null;
                }
            }

            document.getElementById("console-connect").addEventListener("click", async () => {
                sessionStorage.setItem("mcPanelToken", tokenInput.value);
                await refreshLogs();
                if (!logTimer && status.textContent.startsWith("Conectada")) logTimer = setInterval(refreshLogs, 4000);
            });

            document.getElementById("minecraft-command-form").addEventListener("submit", async (event) => {
                event.preventDefault();
                const input = document.getElementById("minecraft-command");
                if (!input.value.trim()) return;
                try {
                    const data = await api("/api/console/command", { method: "POST", body: JSON.stringify({ command: input.value }) });
                    status.textContent = data.message;
                    input.value = "";
                    await refreshLogs();
                } catch (error) { status.textContent = error.message; }
            });

            document.querySelectorAll("[data-console-action]").forEach((button) => {
                button.addEventListener("click", async () => {
                    const action = button.dataset.consoleAction;
                    if (["stop", "restart", "restore"].includes(action) &&
                        !window.confirm(`¿Confirmas la acción "${button.textContent.trim()}"?`)) return;
                    try {
                        const data = await api("/api/console/action", { method: "POST", body: JSON.stringify({ action }) });
                        status.textContent = data.message;
                        if (data.task_id) {
                            taskId = data.task_id;
                            taskPanel.hidden = false;
                            await refreshTask();
                            if (!taskTimer) taskTimer = setInterval(refreshTask, 1500);
                        } else { await refreshLogs(); }
                    } catch (error) { status.textContent = error.message; }
                });
            });

            document.getElementById("console-task-input-form").addEventListener("submit", async (event) => {
                event.preventDefault();
                if (!taskId) return;
                const input = document.getElementById("console-task-input");
                try {
                    const data = await api(`/api/console/tasks/${encodeURIComponent(taskId)}/input`, {
                        method: "POST", body: JSON.stringify({ input: input.value })
                    });
                    taskStatus.textContent = data.message;
                    input.value = "";
                } catch (error) { taskStatus.textContent = error.message; }
            });
        })();
    </script>
</body>
</html>
"""

ADMIN_SCRIPTS = {
    "update": "actualizar_mc.sh",
    "backup": "respaldo_mc.sh",
    "restore": "restaurar_mc.sh",
}
TASKS = {}
TASKS_LOCK = threading.Lock()
TASK_OUTPUT_LIMIT = 300


def console_error(message, status_code):
    return jsonify(error=message), status_code


def limpiar_nombre(nombre):
    import re
    return re.sub(r'§[0-9a-fk-or]', '', nombre)

def obtener_packs(folder):
    packs = []
    if not os.path.exists(folder): return packs
    for carpeta in os.listdir(folder):
        mp = os.path.join(folder, carpeta, "manifest.json")
        if os.path.isfile(mp):
            try:
                with open(mp, 'r', encoding='utf-8') as f:
                    d = json.load(f)
                    h = d.get("header", {})
                    nombre_raw = h.get("name", carpeta)
                    packs.append({
                        "name": limpiar_nombre(nombre_raw),
                        "uuid": h.get("uuid"),
                        "version": h.get("version", [1,0,0])
                    })
            except: pass
    return packs

def cargar_activos(json_path, disponibles):
    if not os.path.exists(json_path): return []
    try:
        with open(json_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            activos = []
            for item in data:
                uid = item.get("pack_id")
                for p in disponibles:
                    if p["uuid"] == uid:
                        activos.append(p)
                        break
            return activos
    except: return []

def leer_propiedades():
    props = {}
    if os.path.exists(PROP_FILE):
        with open(PROP_FILE, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    k, v = line.split('=', 1)
                    props[k.strip()] = v.strip()
    return props

def guardar_propiedades(nuevos_valores):
    if not os.path.exists(PROP_FILE): return
    with open(PROP_FILE, 'r', encoding='utf-8') as f:
        lineas = f.readlines()

    claves_escritas = set()
    nuevas_lineas = []
    for line in lineas:
        stripped = line.strip()
        if stripped and not stripped.startswith('#') and '=' in stripped:
            k = stripped.split('=', 1)[0].strip()
            if k in nuevos_valores and nuevos_valores[k] is not None:
                nuevas_lineas.append(f"{k}={nuevos_valores[k]}\n")
                claves_escritas.add(k)
                continue
        nuevas_lineas.append(line)

    for k, v in nuevos_valores.items():
        if k not in claves_escritas and v is not None:
            nuevas_lineas.append(f"{k}={v}\n")

    with open(PROP_FILE, 'w', encoding='utf-8') as f:
        f.writelines(nuevas_lineas)

activos_cache = []

@app.route('/', methods=['GET', 'POST'])
def index():
    global activos_cache
    tipo = request.args.get('tipo', 'recursos')
    if request.method == 'POST':
        tipo = request.form.get('tipo_actual', 'recursos')

    mensaje = ""
    disponibles = []
    props = {}

    if tipo == 'propiedades':
        accion = request.form.get('accion', '') if request.method == 'POST' else ''
        if accion.startswith('toggle_'):
            key = accion.replace('toggle_', '', 1)
            if key in BOOL_KEYS:
                actual = leer_propiedades().get(key, 'false')
                nuevo = 'false' if actual == 'true' else 'true'
                guardar_propiedades({key: nuevo})
                mensaje = f"¡{key} cambiado a {nuevo}! Reinicia el servidor para aplicar."
        elif accion == 'guardar_props':
            nuevos_valores = {}
            for key in TEXT_OR_SELECT_KEYS:
                if key in request.form:
                    nuevos_valores[key] = request.form.get(key)
            for key in BOOL_KEYS:
                if key in request.form:
                    nuevos_valores[key] = request.form.get(key)
            guardar_propiedades(nuevos_valores)
            mensaje = "¡server.properties actualizado correctamente! Reinicia el servidor para aplicar cambios."
        props = leer_propiedades()
    else:
        folder = RES_FOLDER if tipo == 'recursos' else BEH_FOLDER
        json_dest = RES_JSON if tipo == 'recursos' else BEH_JSON
        disponibles = obtener_packs(folder)

        if request.method == 'POST':
            accion = request.form.get('accion', '')

            if accion == 'subir':
                f = request.files.get('pack_file')
                if f:
                    os.makedirs(UPLOAD_TEMP, exist_ok=True)
                    zip_path = os.path.join(UPLOAD_TEMP, f.filename)
                    f.save(zip_path)

                    extract_dir = os.path.join(UPLOAD_TEMP, "extracted")
                    if os.path.exists(extract_dir): shutil.rmtree(extract_dir)
                    os.makedirs(extract_dir)

                    try:
                        with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                            zip_ref.extractall(extract_dir)

                        manifest_path = None
                        for root, dirs, files in os.walk(extract_dir):
                            if "manifest.json" in files:
                                manifest_path = os.path.join(root, "manifest.json")
                                break

                        if manifest_path:
                            with open(manifest_path, 'r', encoding='utf-8') as mf:
                                m_data = json.load(mf)
                                modules = m_data.get("modules", [])
                                tipo_pack = "resources"
                                for mod in modules:
                                    if mod.get("type") in ["data", "script"]:
                                        tipo_pack = "behavior"
                                        break

                            target_dir = RES_FOLDER if tipo_pack == "resources" else BEH_FOLDER
                            folder_name = os.path.basename(os.path.dirname(manifest_path))
                            if folder_name == "extracted" or not folder_name:
                                folder_name = m_data.get("header", {}).get("name", "addon_nuevo")

                            final_dest = os.path.join(target_dir, folder_name)
                            if os.path.exists(final_dest): shutil.rmtree(final_dest)
                            shutil.move(os.path.dirname(manifest_path), final_dest)
                            mensaje = f"¡Pack subido y clasificado correctamente como {'Recurso' if tipo_pack == 'resources' else 'Comportamiento'}!"
                        else:
                            mensaje = "Error: El archivo no contiene un manifest.json válido."
                    except Exception as e:
                        mensaje = f"Error al procesar el archivo: {e}"

                    if os.path.exists(UPLOAD_TEMP): shutil.rmtree(UPLOAD_TEMP)
                    disponibles = obtener_packs(folder)

            elif accion.startswith('add_'):
                idx = int(accion.split('_')[1])
                if disponibles[idx] not in activos_cache: activos_cache.append(disponibles[idx])
            elif accion.startswith('del_'):
                activos_cache.pop(int(accion.split('_')[1]))
            elif accion.startswith('up_'):
                idx = int(accion.split('_')[1])
                if idx > 0: activos_cache[idx], activos_cache[idx-1] = activos_cache[idx-1], activos_cache[idx]
            elif accion.startswith('down_'):
                idx = int(accion.split('_')[1])
                if idx < len(activos_cache) - 1: activos_cache[idx], activos_cache[idx+1] = activos_cache[idx+1], activos_cache[idx]
            elif accion == 'guardar':
                resultado = [{"pack_id": p["uuid"], "version": p["version"]} for p in activos_cache]
                with open(json_dest, 'w', encoding='utf-8') as f:
                    json.dump(resultado, f, indent=4)
                mensaje = "¡Configuración guardada en el mundo con éxito!"

        if not activos_cache:
            activos_cache = cargar_activos(json_dest, disponibles)

    return render_template_string(
        HTML_TEMPLATE,
        disponibles=disponibles,
        activos=activos_cache,
        tipo=tipo,
        mensaje=mensaje,
        props=props,
        bool_keys=BOOL_KEYS,
    )


def console_platform_error():
    if not sys.platform.startswith("linux"):
        return console_error("La consola del servidor requiere que Flask se ejecute en el mismo servidor Linux.", 501)
    return None


def console_token_error():
    configured_token = os.environ.get("MC_PANEL_TOKEN", "")
    if not configured_token:
        return console_error("Configura un token fuerte en la variable de entorno MC_PANEL_TOKEN y reinicia Flask.", 503)
    if not hmac.compare_digest(configured_token.encode("utf-8"), request.headers.get("X-Panel-Token", "").encode("utf-8")):
        return console_error("Token del panel incorrecto.", 401)
    return None


def read_task_output(process, task_id):
    if process.stdout is None:
        return
    for line in process.stdout:
        with TASKS_LOCK:
            task = TASKS.get(task_id)
            if task is not None:
                task["output"].append(line.rstrip())
    return_code = process.wait()
    with TASKS_LOCK:
        task = TASKS.get(task_id)
        if task is not None:
            task["return_code"] = return_code


def launch_admin_script(action):
    scripts_dir = Path(MC_SERVER_DIR).resolve()
    script_path = (scripts_dir / ADMIN_SCRIPTS[action]).resolve()
    if script_path.parent != scripts_dir or not script_path.is_file():
        return None, f"No se encontró {ADMIN_SCRIPTS[action]} en {scripts_dir}."

    with TASKS_LOCK:
        if any(task["process"].poll() is None for task in TASKS.values()):
            return None, "Ya hay una tarea administrativa en ejecución. Espera a que termine antes de iniciar otra."
        try:
            process = subprocess.Popen(
                ["bash", str(script_path)],
                cwd=str(scripts_dir),
                stdin=subprocess.PIPE,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                bufsize=1,
                start_new_session=True,
            )
        except OSError as error:
            return None, f"No se pudo iniciar el script: {error}"
        task_id = secrets.token_urlsafe(12)
        TASKS[task_id] = {
            "process": process,
            "output": deque(maxlen=TASK_OUTPUT_LIMIT),
            "return_code": None,
        }
        for old_id in list(TASKS):
            if len(TASKS) <= 20:
                break
            if TASKS[old_id]["process"].poll() is not None and old_id != task_id:
                del TASKS[old_id]
        threading.Thread(target=read_task_output, args=(process, task_id), daemon=True).start()
    return task_id, None


@app.get("/api/console/logs")
def api_console_logs():
    error = console_platform_error() or console_token_error()
    if error:
        return error
    try:
        status = subprocess.run(
            ["systemctl", "is-active", "minecraft"],
            capture_output=True, text=True, timeout=5, check=False,
        )
        session = subprocess.run(
            ["tmux", "has-session", "-t", "mc"],
            capture_output=True, text=True, timeout=3, check=False,
        )
        if session.returncode != 0:
            return console_error("No está disponible la sesión tmux 'mc' para leer la consola del servidor.", 409)
        console = subprocess.run(
            ["tmux", "capture-pane", "-p", "-t", "mc", "-S", "-120"],
            capture_output=True, text=True, timeout=5, check=False,
        )
    except FileNotFoundError as error:
        return console_error(f"No se encontró una herramienta del sistema: {error.filename}", 503)
    except subprocess.TimeoutExpired:
        return console_error("La consulta a systemd o tmux excedió el tiempo límite.", 504)
    if console.returncode != 0:
        return console_error(console.stderr.strip() or "tmux no pudo leer la consola del servidor.", 503)
    return jsonify(logs=console.stdout, server_status=status.stdout.strip() or "desconocido")


@app.post("/api/console/command")
def api_console_command():
    error = console_platform_error() or console_token_error()
    if error:
        return error
    data = request.get_json(silent=True)
    command = data.get("command") if isinstance(data, dict) else None
    if not isinstance(command, str) or not command.strip() or len(command) > 256:
        return console_error("Escribe un comando de Minecraft de hasta 256 caracteres.", 400)
    if any(ord(character) < 32 or ord(character) == 127 for character in command):
        return console_error("El comando no puede contener caracteres de control ni saltos de línea.", 400)
    try:
        session = subprocess.run(
            ["tmux", "has-session", "-t", "mc"],
            capture_output=True, text=True, timeout=3, check=False,
        )
        if session.returncode != 0:
            return console_error("No está disponible la sesión tmux llamada 'mc'.", 409)
        sent = subprocess.run(
            ["tmux", "send-keys", "-t", "mc", "-l", command.strip()],
            capture_output=True, text=True, timeout=3, check=False,
        )
        if sent.returncode != 0:
            return console_error(sent.stderr.strip() or "tmux no aceptó el comando.", 503)
        entered = subprocess.run(
            ["tmux", "send-keys", "-t", "mc", "Enter"],
            capture_output=True, text=True, timeout=3, check=False,
        )
    except FileNotFoundError as error:
        return console_error(f"No se encontró la herramienta requerida: {error.filename}", 503)
    except subprocess.TimeoutExpired:
        return console_error("La comunicación con tmux excedió el tiempo límite.", 504)
    if entered.returncode != 0:
        return console_error(entered.stderr.strip() or "No se pudo enviar Enter a tmux.", 503)
    return jsonify(message="Comando enviado a la consola de Minecraft.")


@app.post("/api/console/action")
def api_console_action():
    error = console_platform_error() or console_token_error()
    if error:
        return error
    data = request.get_json(silent=True)
    action = data.get("action") if isinstance(data, dict) else None
    if action == "status":
        try:
            result = subprocess.run(
                ["systemctl", "is-active", "minecraft"],
                capture_output=True, text=True, timeout=5, check=False,
            )
        except FileNotFoundError as error:
            return console_error(f"No se encontró systemctl: {error.filename}", 503)
        except subprocess.TimeoutExpired:
            return console_error("Consultar el servicio excedió el tiempo límite.", 504)
        return jsonify(message=f"Estado del servidor: {result.stdout.strip() or result.stderr.strip() or 'desconocido'}")

    if action in ADMIN_SCRIPTS:
        task_id, error_message = launch_admin_script(action)
        if error_message:
            return console_error(error_message, 409)
        return jsonify(task_id=task_id, message=f"Script {ADMIN_SCRIPTS[action]} iniciado.")

    service_actions = {"start": "start", "stop": "stop", "restart": "restart"}
    if action not in service_actions:
        return console_error("Acción desconocida. Solo se permiten acciones predefinidas del servidor.", 400)
    try:
        result = subprocess.run(
            ["sudo", "-n", "systemctl", service_actions[action], "minecraft"],
            capture_output=True, text=True, timeout=15, check=False,
        )
    except FileNotFoundError as error:
        return console_error(f"No se encontró la herramienta requerida: {error.filename}", 503)
    except subprocess.TimeoutExpired:
        return console_error("La acción de systemd excedió el tiempo límite.", 504)
    if result.returncode != 0:
        detail = result.stderr.strip() or result.stdout.strip() or "Permiso denegado o fallo de systemd."
        return console_error(detail, 503)
    return jsonify(message=f"Acción '{action}' enviada a systemd.")


@app.get("/api/console/tasks/<task_id>")
def api_console_task(task_id):
    error = console_platform_error() or console_token_error()
    if error:
        return error
    with TASKS_LOCK:
        task = TASKS.get(task_id)
        if task is None:
            return console_error("No se encontró esa tarea administrativa.", 404)
        return jsonify(
            output="\n".join(task["output"]),
            running=task["process"].poll() is None,
            return_code=task["return_code"],
        )


@app.post("/api/console/tasks/<task_id>/input")
def api_console_task_input(task_id):
    error = console_platform_error() or console_token_error()
    if error:
        return error
    data = request.get_json(silent=True)
    value = data.get("input") if isinstance(data, dict) else None
    if not isinstance(value, str) or len(value) > 256:
        return console_error("La respuesta debe tener entre 1 y 256 caracteres.", 400)
    if any(ord(character) < 32 or ord(character) == 127 for character in value):
        return console_error("La respuesta no puede contener caracteres de control ni saltos de línea.", 400)
    with TASKS_LOCK:
        task = TASKS.get(task_id)
        if task is None:
            return console_error("No se encontró esa tarea administrativa.", 404)
        process = task["process"]
        if process.poll() is not None or process.stdin is None:
            return console_error("El script ya terminó y no puede recibir respuestas.", 409)
        try:
            process.stdin.write(value + "\n")
            process.stdin.flush()
        except (BrokenPipeError, OSError) as error:
            return console_error(f"El script dejó de aceptar respuestas: {error}", 409)
    return jsonify(message="Respuesta enviada al script.")


if __name__ == '__main__':
    port = int(os.environ.get("MC_PANEL_PORT", "5000"))
    app.run(host='0.0.0.0', port=port)