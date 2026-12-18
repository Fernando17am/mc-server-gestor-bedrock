from flask import Flask, jsonify, render_template_string, request
import os, json, zipfile, shutil, re, hmac, secrets, subprocess, sys, threading
from collections import deque
from pathlib import Path

app = Flask(__name__)

# ================= RUTAS UNIVERSALES =================
BASE_HOME = str(Path.home())
MC_SERVER_DIR = os.path.join(BASE_HOME, "mc_server")
WORLD_DIR = os.path.join(BASE_HOME, "MC", "MC", "worlds", "Bedrock level")
RES_FOLDER = os.path.join(WORLD_DIR, "resource_packs")
BEH_FOLDER = os.path.join(WORLD_DIR, "behavior_packs")
RES_JSON = os.path.join(WORLD_DIR, "world_resource_packs.json")
BEH_JSON = os.path.join(WORLD_DIR, "world_behavior_packs.json")
PROP_FILE = os.path.join(BASE_HOME, "MC", "MC", "server.properties")
UPLOAD_TEMP = os.path.join(MC_SERVER_DIR, "mc_upload_temp")

BOOL_KEYS = [
    "allow-list", "allow-cheats", "online-mode", "force-gamemode",
    "enable-lan-visibility", "texturepack-required", "content-log-file-enabled",
    "content-log-console-output-enabled", "server-authoritative-movement-strict",
    "server-authoritative-dismount-strict", "server-authoritative-entity-interactions-strict",
    "disable-player-interaction", "client-side-chunk-generation-enabled",
    "block-network-ids-are-hashes", "disable-persona", "eula", "disable-custom-skins",
    "allow-outbound-script-debugging", "allow-inbound-script-debugging",
    "enable-profiler", "enable-editor-network-metrics", "convert-world-to-editor-project",
]

TEXT_OR_SELECT_KEYS = [
    "server-name", "level-name", "level-seed", "level-type",
    "gamemode", "difficulty", "default-player-permission-level",
    "max-players", "view-distance", "tick-distance",
    "server-port", "server-portv6", "transport",
]

ADMIN_SCRIPTS = {
    "update": "actualizar_mc.sh",
    "backup": "respaldo_mc.sh",
    "restore": "restaurar_mc.sh",
}

TASKS = {}
TASKS_LOCK = threading.Lock()
TASK_OUTPUT_LIMIT = 300

HTML_TEMPLATE = """
<!DOCTYPE html>
<html lang="es">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Gestor Bedrock · Universal</title>
    <style>
        :root {
            color-scheme: dark;
            --bg: #0f1713;
            --card: #1a2821;
            --card-soft: #131e18;
            --line: #344d3e;
            --text: #f0f5ea;
            --muted: #a9bca9;
            --green: #6fbf4a;
            --green-dark: #2f5530;
            --gold: #f0c45e;
            --red: #d96b62;
            --amber: #8a6d33;
        }
        * { box-sizing: border-box; }
        body {
            margin: 0;
            padding: 28px 14px 48px;
            background: radial-gradient(ellipse at 50% -10%, #2f4e34 0%, transparent 50%), var(--bg);
            color: var(--text);
            font-family: system-ui, -apple-system, "Segoe UI", Roboto, sans-serif;
            min-height: 100vh;
        }
        .container {
            width: min(100%, 1020px);
            margin: 0 auto;
            padding: clamp(18px, 3vw, 34px);
            border: 1px solid #415d46;
            border-radius: 18px;
            background: rgba(24, 37, 30, 0.96);
            box-shadow: 0 24px 60px rgba(0, 0, 0, 0.55);
        }
        .eyebrow { margin: 0 0 6px; color: var(--gold); font-size: 12px; font-weight: 800; letter-spacing: .16em; text-transform: uppercase; }
        h1 { margin: 0; font-size: clamp(24px, 4vw, 34px); }
        h3 { margin: 0 0 10px; font-size: 18px; }
        .subtitle { margin: 6px 0 0; color: var(--muted); font-size: 14px; }
        .box {
            margin-top: 18px;
            padding: clamp(16px, 2.5vw, 22px);
            border: 1px solid var(--line);
            border-radius: 12px;
            background: var(--card);
        }
        .msg {
            margin: 16px 0 0;
            padding: 12px 16px;
            border: 1px solid #4d7a47;
            border-radius: 9px;
            background: #233f26;
            color: #d9f5cc;
            font-weight: 600;
        }
        .tabs { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 18px; }
        .tab {
            padding: 10px 16px;
            border: 1px solid var(--line);
            border-radius: 9px;
            background: var(--card-soft);
            color: var(--text);
            text-decoration: none;
            font-weight: 700;
            font-size: 14px;
        }
        .tab.active { background: var(--green); border-color: var(--green); color: #0f1c0d; }
        label { display: block; margin: 12px 0 4px; color: var(--muted); font-size: 13px; font-weight: 700; }
        input[type="text"], input[type="number"], input[type="password"], input[type="file"], select {
            width: 100%;
            padding: 11px 13px;
            border: 1px solid #46634d;
            border-radius: 8px;
            background: #101914;
            color: var(--text);
            font: inherit;
            outline: none;
        }
        input:focus, select:focus { border-color: var(--green); box-shadow: 0 0 0 3px rgba(111, 191, 74, 0.25); }
        button {
            min-height: 40px;
            padding: 9px 14px;
            border: 0;
            border-radius: 8px;
            font: inherit;
            font-weight: 800;
            cursor: pointer;
            transition: filter .15s, transform .12s;
        }
        button:hover { filter: brightness(1.08); transform: translateY(-1px); }
        .btn-gold { width: 100%; margin-top: 14px; background: linear-gradient(#f3d27e, #d7a549); color: #1a160c; }
        .btn-add { background: var(--green); color: #0e1c0c; }
        .btn-move { background: #4a6e4c; color: var(--text); min-width: 38px; padding: 6px 10px; }
        .btn-del { background: #9e4842; color: #fff; min-width: 38px; padding: 6px 10px; }
        .grid-2 { display: grid; grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); gap: 0 16px; }
        .quick-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(210px, 1fr)); gap: 10px; margin-top: 12px; }
        .quick-card {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 10px;
            padding: 12px 14px;
            border: 1px solid var(--line);
            border-radius: 10px;
            background: var(--card-soft);
        }
        .quick-card strong { font-size: 13px; display: block; }
        .quick-card small { color: var(--muted); font-size: 12px; }
        .btn-on { background: var(--green); color: #0d1c0c; min-width: 82px; }
        .btn-off { background: #85433c; color: #fce9e7; min-width: 82px; }
        .item {
            display: flex;
            justify-content: space-between;
            align-items: center;
            gap: 12px;
            padding: 11px 13px;
            margin: 8px 0;
            border: 1px solid var(--line);
            border-radius: 9px;
            background: var(--card-soft);
        }
        .item-meta { display: block; color: var(--muted); font-size: 12px; margin-top: 2px; }
        .item-actions { display: flex; gap: 6px; flex-shrink: 0; }
        .list-head { display: flex; justify-content: space-between; align-items: baseline; margin-top: 20px; }
        .count { color: var(--muted); font-size: 12px; }
        .empty { padding: 14px; border: 1px dashed var(--line); border-radius: 9px; color: var(--muted); text-align: center; font-size: 14px; }
        .console-bar { display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap; gap: 8px; margin-bottom: 10px; }
        .status-pill { padding: 4px 10px; border-radius: 999px; background: #101914; border: 1px solid var(--line); font-size: 12px; color: var(--muted); }
        .row-form { display: flex; gap: 8px; align-items: center; margin-top: 10px; }
        .row-form input { flex: 1; }
        .row-form button { background: var(--green-dark); color: var(--text); white-space: nowrap; }
        .screen {
            min-height: 220px;
            max-height: 360px;
            overflow: auto;
            margin: 10px 0 0;
            padding: 14px;
            border: 1px solid var(--line);
            border-radius: 9px;
            background: #0a0f0c;
            color: #c5e8ba;
            font: 12px/1.55 Consolas, "Courier New", monospace;
            white-space: pre-wrap;
            overflow-wrap: anywhere;
        }
        .actions { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 12px; }
        .actions button { background: var(--green-dark); color: var(--text); font-size: 13px; }
        .actions .danger { background: #85433c; }
        .actions .util { background: var(--amber); }
        @media (max-width: 560px) {
            .row-form { flex-direction: column; align-items: stretch; }
        }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <p class="eyebrow">Minecraft Bedrock · Panel Universal</p>
            <h1>Gestor del Servidor</h1>
            <p class="subtitle">Consola tmux en vivo, control del servicio, configuración del mundo y gestión de addons.</p>
        </header>

        {% if mensaje %}
            <div class="msg">{{ mensaje }}</div>
        {% endif %}

        <!-- CONSOLA Y TERMINAL TMUX -->
        <section class="box">
            <div class="console-bar">
                <h3>Consola en vivo (tmux: mc)</h3>
                <span id="console-status" class="status-pill">Desconectada</span>
            </div>
            <div class="row-form">
                <input id="console-token" type="password" autocomplete="current-password" placeholder="Pega tu MC_PANEL_TOKEN">
                <button type="button" id="console-connect">Conectar</button>
            </div>
            <pre id="server-logs" class="screen">Ingresa tu MC_PANEL_TOKEN y pulsa Conectar para ver la consola del servidor.</pre>
            <form id="cmd-form" class="row-form">
                <input id="cmd-input" type="text" maxlength="256" autocomplete="off" placeholder="Comando de Minecraft (ej: list, op TuGamertag, whitelist add Amigo)">
                <button type="submit">Enviar</button>
            </form>
            <div class="actions">
                <button type="button" data-action="status">Estado</button>
                <button type="button" data-action="start">Iniciar</button>
                <button type="button" data-action="restart">Reiniciar</button>
                <button type="button" class="danger" data-action="stop">Detener</button>
                <button type="button" class="util" data-action="update">Actualizar</button>
                <button type="button" class="util" data-action="backup">Respaldar</button>
                <button type="button" class="util" data-action="restore">Restaurar</button>
            </div>
            <div id="task-panel" hidden style="margin-top: 14px;">
                <div class="console-bar">
                    <strong id="task-status">Tarea en ejecución...</strong>
                </div>
                <pre id="task-output" class="screen" style="min-height: 80px; max-height: 200px;"></pre>
                <form id="task-input-form" class="row-form">
                    <input id="task-input" type="text" maxlength="256" autocomplete="off" placeholder="Respuesta para el script (URL, número de respaldo o s/n)">
                    <button type="submit">Responder</button>
                </form>
            </div>
        </section>

        <!-- NAVEGACIÓN -->
        <nav class="tabs">
            <a class="tab {% if tipo == 'recursos' %}active{% endif %}" href="?tipo=recursos">Resource Packs</a>
            <a class="tab {% if tipo == 'comportamientos' %}active{% endif %}" href="?tipo=comportamientos">Behavior Packs</a>
            <a class="tab {% if tipo == 'propiedades' %}active{% endif %}" href="?tipo=propiedades">Configuración del Mundo</a>
        </nav>

        {% if tipo == 'propiedades' %}
            <!-- BOTONES RÁPIDOS -->
            <section class="box">
                <h3>Botones rápidos</h3>
                <p class="subtitle">Cambia estas opciones con un clic. Reinicia el servidor desde la consola para aplicar.</p>
                <form method="POST">
                    <input type="hidden" name="tipo_actual" value="propiedades">
                    <div class="quick-grid">
                        <div class="quick-card">
                            <div><strong>Lista blanca</strong><small>allow-list ({{ 'Activada' if props.get('allow-list') == 'true' else 'Desactivada' }})</small></div>
                            <button type="submit" name="accion" value="toggle_allow-list" class="{{ 'btn-on' if props.get('allow-list') == 'true' else 'btn-off' }}">
                                {{ 'ON' if props.get('allow-list') == 'true' else 'OFF' }}
                            </button>
                        </div>
                        <div class="quick-card">
                            <div><strong>Trucos</strong><small>allow-cheats ({{ 'Activados' if props.get('allow-cheats') == 'true' else 'Desactivados' }})</small></div>
                            <button type="submit" name="accion" value="toggle_allow-cheats" class="{{ 'btn-on' if props.get('allow-cheats') == 'true' else 'btn-off' }}">
                                {{ 'ON' if props.get('allow-cheats') == 'true' else 'OFF' }}
                            </button>
                        </div>
                        <div class="quick-card">
                            <div><strong>Xbox Live</strong><small>online-mode ({{ 'Activado' if props.get('online-mode') == 'true' else 'Desactivado' }})</small></div>
                            <button type="submit" name="accion" value="toggle_online-mode" class="{{ 'btn-on' if props.get('online-mode') == 'true' else 'btn-off' }}">
                                {{ 'ON' if props.get('online-mode') == 'true' else 'OFF' }}
                            </button>
                        </div>
                        <div class="quick-card">
                            <div><strong>Forzar modo</strong><small>force-gamemode ({{ 'Activado' if props.get('force-gamemode') == 'true' else 'Desactivado' }})</small></div>
                            <button type="submit" name="accion" value="toggle_force-gamemode" class="{{ 'btn-on' if props.get('force-gamemode') == 'true' else 'btn-off' }}">
                                {{ 'ON' if props.get('force-gamemode') == 'true' else 'OFF' }}
                            </button>
                        </div>
                    </div>
                </form>
            </section>

            <!-- CONFIGURACIÓN COMPLETA -->
            <section class="box">
                <h3>Configuración completa (server.properties)</h3>
                <form method="POST">
                    <input type="hidden" name="tipo_actual" value="propiedades">
                    <div class="grid-2">
                        <div>
                            <label>Nombre del servidor (server-name)</label>
                            <input type="text" name="server-name" value="{{ props.get('server-name', '') }}">
                        </div>
                        <div>
                            <label>Nombre del mundo (level-name)</label>
                            <input type="text" name="level-name" value="{{ props.get('level-name', 'Bedrock level') }}">
                        </div>
                        <div>
                            <label>Semilla del mundo (level-seed)</label>
                            <input type="text" name="level-seed" value="{{ props.get('level-seed', '') }}" placeholder="Vacío = aleatoria">
                        </div>
                        <div>
                            <label>Tipo de mundo (level-type)</label>
                            <select name="level-type">
                                <option value="DEFAULT" {% if props.get('level-type', 'DEFAULT') == 'DEFAULT' %}selected{% endif %}>DEFAULT (Normal)</option>
                                <option value="FLAT" {% if props.get('level-type') == 'FLAT' %}selected{% endif %}>FLAT (Plano)</option>
                                <option value="LEGACY" {% if props.get('level-type') == 'LEGACY' %}selected{% endif %}>LEGACY</option>
                            </select>
                        </div>
                        <div>
                            <label>Modo de juego (gamemode)</label>
                            <select name="gamemode">
                                <option value="survival" {% if props.get('gamemode') == 'survival' %}selected{% endif %}>Supervivencia (survival)</option>
                                <option value="creative" {% if props.get('gamemode') == 'creative' %}selected{% endif %}>Creativo (creative)</option>
                                <option value="adventure" {% if props.get('gamemode') == 'adventure' %}selected{% endif %}>Aventura (adventure)</option>
                            </select>
                        </div>
                        <div>
                            <label>Dificultad (difficulty)</label>
                            <select name="difficulty">
                                <option value="peaceful" {% if props.get('difficulty') == 'peaceful' %}selected{% endif %}>Pacífico (peaceful)</option>
                                <option value="easy" {% if props.get('difficulty') == 'easy' %}selected{% endif %}>Fácil (easy)</option>
                                <option value="normal" {% if props.get('difficulty') == 'normal' %}selected{% endif %}>Normal (normal)</option>
                                <option value="hard" {% if props.get('difficulty') == 'hard' %}selected{% endif %}>Difícil (hard)</option>
                            </select>
                        </div>
                        <div>
                            <label>Permiso por defecto</label>
                            <select name="default-player-permission-level">
                                <option value="visitor" {% if props.get('default-player-permission-level') == 'visitor' %}selected{% endif %}>visitor</option>
                                <option value="member" {% if props.get('default-player-permission-level', 'member') == 'member' %}selected{% endif %}>member</option>
                                <option value="operator" {% if props.get('default-player-permission-level') == 'operator' %}selected{% endif %}>operator</option>
                            </select>
                        </div>
                        <div>
                            <label>Protocolo de transporte (transport)</label>
                            <select name="transport">
                                <option value="raknet" {% if props.get('transport', 'raknet') == 'raknet' %}selected{% endif %}>raknet (Recomendado playit.gg)</option>
                                <option value="nethernet" {% if props.get('transport') == 'nethernet' %}selected{% endif %}>nethernet</option>
                            </select>
                        </div>
                        <div>
                            <label>Máximo de jugadores (max-players)</label>
                            <input type="number" name="max-players" value="{{ props.get('max-players', '10') }}">
                        </div>
                        <div>
                            <label>Distancia de visión (view-distance)</label>
                            <input type="number" name="view-distance" value="{{ props.get('view-distance', '32') }}">
                        </div>
                        <div>
                            <label>Distancia de simulación (tick-distance)</label>
                            <input type="number" name="tick-distance" value="{{ props.get('tick-distance', '4') }}">
                        </div>
                        <div>
                            <label>Puerto IPv4 (server-port)</label>
                            <input type="number" name="server-port" value="{{ props.get('server-port', '19132') }}">
                        </div>
                        <div>
                            <label>Puerto IPv6 (server-portv6)</label>
                            <input type="number" name="server-portv6" value="{{ props.get('server-portv6', '19133') }}">
                        </div>
                    </div>

                    <h3 style="margin-top: 22px;">Opciones avanzadas (true / false)</h3>
                    <div class="grid-2">
                        {% for key in bool_keys %}
                            <div>
                                <label>{{ key }}</label>
                                <select name="{{ key }}">
                                    <option value="true" {% if props.get(key) == 'true' %}selected{% endif %}>true (Activado)</option>
                                    <option value="false" {% if props.get(key) == 'false' %}selected{% endif %}>false (Desactivado)</option>
                                </select>
                            </div>
                        {% endfor %}
                    </div>

                    <button type="submit" name="accion" value="guardar_props" class="btn-gold">💾 Guardar server.properties</button>
                </form>
            </section>
        {% else %}
            <!-- SUBIDA DE PACKS -->
            <section class="box">
                <h3>Subir complemento (.zip o .mcpack)</h3>
                <p class="subtitle">Se clasifica automáticamente en Resource Packs o Behavior Packs leyendo su <code>manifest.json</code>.</p>
                <form method="POST" enctype="multipart/form-data">
                    <input type="hidden" name="tipo_actual" value="{{ tipo }}">
                    <input type="file" name="pack_file" required style="margin-top: 10px;">
                    <button type="submit" name="accion" value="subir" class="btn-gold">📤 Subir y clasificar</button>
                </form>
            </section>

            <!-- LISTAS DE PACKS -->
            <section class="box">
                <form method="POST">
                    <input type="hidden" name="tipo_actual" value="{{ tipo }}">

                    <div class="list-head"><h3>Disponibles</h3><span class="count">{{ disponibles|length }} packs</span></div>
                    {% for p in disponibles %}
                        <div class="item">
                            <div><strong>{{ p.name }}</strong><span class="item-meta">Versión {{ p.version|join('.') }}</span></div>
                            <button type="submit" name="accion" value="add_{{ loop.index0 }}" class="btn-add">＋ Añadir</button>
                        </div>
                    {% else %}
                        <div class="empty">No hay packs disponibles en esta sección.</div>
                    {% endfor %}

                    <div class="list-head"><h3>Activos en el mundo</h3><span class="count">{{ activos|length }} activos</span></div>
                    {% for p in activos %}
                        <div class="item">
                            <div><strong>{{ loop.index }}. {{ p.name }}</strong><span class="item-meta">Versión {{ p.version|join('.') }}</span></div>
                            <div class="item-actions">
                                <button type="submit" name="accion" value="up_{{ loop.index0 }}" class="btn-move" title="Subir">⬆</button>
                                <button type="submit" name="accion" value="down_{{ loop.index0 }}" class="btn-move" title="Bajar">⬇</button>
                                <button type="submit" name="accion" value="del_{{ loop.index0 }}" class="btn-del" title="Quitar">✕</button>
                            </div>
                        </div>
                    {% else %}
                        <div class="empty">Aún no hay packs activos en el mundo.</div>
                    {% endfor %}

                    <button type="submit" name="accion" value="guardar" class="btn-gold">💾 Guardar orden en el mundo</button>
                </form>
            </section>
        {% endif %}
    </div>

    <script>
        (() => {
            const tokenInput = document.getElementById("console-token");
            const statusEl = document.getElementById("console-status");
            const logsEl = document.getElementById("server-logs");
            const taskPanel = document.getElementById("task-panel");
            const taskStatus = document.getElementById("task-status");
            const taskOutput = document.getElementById("task-output");
            let logTimer = null, taskTimer = null, taskId = null;

            const saved = sessionStorage.getItem("mcPanelToken");
            if (saved) tokenInput.value = saved;

            async function api(path, options = {}) {
                const res = await fetch(path, {
                    ...options,
                    headers: {
                        "Content-Type": "application/json",
                        "X-Panel-Token": tokenInput.value,
                        ...options.headers
                    }
                });
                const data = await res.json();
                if (!res.ok) throw new Error(data.error || `Error HTTP ${res.status}`);
                return data;
            }

            async function refreshLogs() {
                try {
                    const data = await api("/api/console/logs");
                    logsEl.textContent = data.logs || "(Sin salida reciente)";
                    logsEl.scrollTop = logsEl.scrollHeight;
                    statusEl.textContent = `Conectada · Minecraft: ${data.server_status}`;
                } catch (err) {
                    statusEl.textContent = "Error";
                    logsEl.textContent = err.message;
                    clearInterval(logTimer);
                    logTimer = null;
                }
            }

            async function refreshTask() {
                if (!taskId) return;
                try {
                    const data = await api(`/api/console/tasks/${encodeURIComponent(taskId)}`);
                    taskOutput.textContent = data.output || "(Esperando salida del script...)";
                    taskOutput.scrollTop = taskOutput.scrollHeight;
                    taskStatus.textContent = data.running ? "Tarea en ejecución..." : `Finalizada (código ${data.return_code})`;
                    if (!data.running) { clearInterval(taskTimer); taskTimer = null; }
                } catch (err) {
                    taskStatus.textContent = err.message;
                    clearInterval(taskTimer);
                    taskTimer = null;
                }
            }

            document.getElementById("console-connect").addEventListener("click", async () => {
                sessionStorage.setItem("mcPanelToken", tokenInput.value);
                await refreshLogs();
                if (!logTimer && statusEl.textContent.startsWith("Conectada")) {
                    logTimer = setInterval(refreshLogs, 4000);
                }
            });

            document.getElementById("cmd-form").addEventListener("submit", async (e) => {
                e.preventDefault();
                const input = document.getElementById("cmd-input");
                if (!input.value.trim()) return;
                try {
                    const data = await api("/api/console/command", {
                        method: "POST",
                        body: JSON.stringify({ command: input.value })
                    });
                    statusEl.textContent = data.message;
                    input.value = "";
                    await refreshLogs();
                } catch (err) { statusEl.textContent = err.message; }
            });

            document.querySelectorAll("[data-action]").forEach(btn => {
                btn.addEventListener("click", async () => {
                    const action = btn.dataset.action;
                    if (["stop", "restart", "restore"].includes(action) && !confirm(`¿Confirmas "${btn.textContent.trim()}"?`)) return;
                    try {
                        const data = await api("/api/console/action", {
                            method: "POST",
                            body: JSON.stringify({ action })
                        });
                        statusEl.textContent = data.message;
                        if (data.task_id) {
                            taskId = data.task_id;
                            taskPanel.hidden = false;
                            await refreshTask();
                            if (!taskTimer) taskTimer = setInterval(refreshTask, 1500);
                        } else {
                            await refreshLogs();
                        }
                    } catch (err) { statusEl.textContent = err.message; }
                });
            });

            document.getElementById("task-input-form").addEventListener("submit", async (e) => {
                e.preventDefault();
                if (!taskId) return;
                const input = document.getElementById("task-input");
                try {
                    const data = await api(`/api/console/tasks/${encodeURIComponent(taskId)}/input`, {
                        method: "POST",
                        body: JSON.stringify({ input: input.value })
                    });
                    taskStatus.textContent = data.message;
                    input.value = "";
                } catch (err) { taskStatus.textContent = err.message; }
            });
        })();
    </script>
</body>
</html>
"""

# ================= UTILIDADES =================
def console_error(msg, code):
    return jsonify(error=msg), code

def limpiar_nombre(nombre):
    return re.sub(r"§[0-9a-fk-or]", "", nombre)

def obtener_packs(folder):
    packs = []
    if not os.path.exists(folder):
        return packs
    for carpeta in sorted(os.listdir(folder)):
        mp = os.path.join(folder, carpeta, "manifest.json")
        if os.path.isfile(mp):
            try:
                with open(mp, "r", encoding="utf-8") as f:
                    h = json.load(f).get("header", {})
                    packs.append({
                        "name": limpiar_nombre(h.get("name", carpeta)),
                        "uuid": h.get("uuid"),
                        "version": h.get("version", [1, 0, 0]),
                    })
            except Exception:
                pass
    return packs

def cargar_activos(json_path, disponibles):
    if not os.path.exists(json_path):
        return []
    try:
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        by_uuid = {p["uuid"]: p for p in disponibles}
        return [by_uuid[i["pack_id"]] for i in data if i.get("pack_id") in by_uuid]
    except Exception:
        return []

def leer_propiedades():
    props = {}
    if os.path.exists(PROP_FILE):
        with open(PROP_FILE, "r", encoding="utf-8") as f:
            for line in f:
                s = line.strip()
                if s and not s.startswith("#") and "=" in s:
                    k, v = s.split("=", 1)
                    props[k.strip()] = v.strip()
    return props

def guardar_propiedades(nuevos):
    if not os.path.exists(PROP_FILE):
        return
    with open(PROP_FILE, "r", encoding="utf-8") as f:
        lineas = f.readlines()
    escritas = set()
    salida = []
    for line in lineas:
        s = line.strip()
        if s and not s.startswith("#") and "=" in s:
            k = s.split("=", 1)[0].strip()
            if k in nuevos and nuevos[k] is not None:
                salida.append(f"{k}={nuevos[k]}\n")
                escritas.add(k)
                continue
        salida.append(line)
    for k, v in nuevos.items():
        if k not in escritas and v is not None:
            salida.append(f"{k}={v}\n")
    with open(PROP_FILE, "w", encoding="utf-8") as f:
        f.writelines(salida)

activos_cache = {"recursos": [], "comportamientos": []}

# ================= RUTAS WEB =================
@app.route("/", methods=["GET", "POST"])
def index():
    tipo = request.form.get("tipo_actual") if request.method == "POST" else request.args.get("tipo", "recursos")
    if tipo not in ("recursos", "comportamientos", "propiedades"):
        tipo = "recursos"

    mensaje = ""
    disponibles, activos, props = [], [], {}

    if tipo == "propiedades":
        if request.method == "POST":
            accion = request.form.get("accion", "")
            if accion.startswith("toggle_"):
                key = accion.replace("toggle_", "", 1)
                if key in BOOL_KEYS:
                    actual = leer_propiedades().get(key, "false")
                    nuevo = "false" if actual == "true" else "true"
                    guardar_propiedades({key: nuevo})
                    mensaje = f"{key} cambiado a {nuevo}. Reinicia el servidor para aplicar."
            elif accion == "guardar_props":
                nuevos = {k: request.form.get(k) for k in TEXT_OR_SELECT_KEYS + BOOL_KEYS if k in request.form}
                guardar_propiedades(nuevos)
                mensaje = "server.properties guardado. Reinicia el servidor para aplicar los cambios."
        props = leer_propiedades()
    else:
        folder = RES_FOLDER if tipo == "recursos" else BEH_FOLDER
        json_dest = RES_JSON if tipo == "recursos" else BEH_JSON
        disponibles = obtener_packs(folder)
        activos = activos_cache[tipo] or cargar_activos(json_dest, disponibles)
        activos_cache[tipo] = activos

        if request.method == "POST":
            accion = request.form.get("accion", "")
            if accion == "subir":
                f = request.files.get("pack_file")
                if f and f.filename:
                    os.makedirs(UPLOAD_TEMP, exist_ok=True)
                    zip_path = os.path.join(UPLOAD_TEMP, os.path.basename(f.filename))
                    f.save(zip_path)
                    extract_dir = os.path.join(UPLOAD_TEMP, "extracted")
                    shutil.rmtree(extract_dir, ignore_errors=True)
                    os.makedirs(extract_dir, exist_ok=True)
                    try:
                        with zipfile.ZipFile(zip_path, "r") as z:
                            z.extractall(extract_dir)
                        manifest_path = None
                        for root, _, files in os.walk(extract_dir):
                            if "manifest.json" in files:
                                manifest_path = os.path.join(root, "manifest.json")
                                break
                        if manifest_path:
                            with open(manifest_path, "r", encoding="utf-8") as mf:
                                m_data = json.load(mf)
                            is_beh = any(m.get("type") in ("data", "script") for m in m_data.get("modules", []))
                            target_dir = BEH_FOLDER if is_beh else RES_FOLDER
                            os.makedirs(target_dir, exist_ok=True)
                            src_dir = os.path.dirname(manifest_path)
                            folder_name = os.path.basename(src_dir)
                            if folder_name == "extracted" or not folder_name:
                                folder_name = re.sub(r"[^a-zA-Z0-9_-]+", "_", m_data.get("header", {}).get("name", "addon_nuevo"))
                            dest = os.path.join(target_dir, folder_name)
                            shutil.rmtree(dest, ignore_errors=True)
                            shutil.move(src_dir, dest)
                            mensaje = f"Pack subido como {'Behavior Pack' if is_beh else 'Resource Pack'}."
                        else:
                            mensaje = "Error: No se encontró manifest.json dentro del archivo."
                    except Exception as e:
                        mensaje = f"Error al procesar el archivo: {e}"
                    finally:
                        shutil.rmtree(UPLOAD_TEMP, ignore_errors=True)
                    disponibles = obtener_packs(folder)
            elif accion.startswith("add_"):
                idx = int(accion.split("_")[1])
                if 0 <= idx < len(disponibles) and disponibles[idx] not in activos:
                    activos.append(disponibles[idx])
            elif accion.startswith("del_"):
                idx = int(accion.split("_")[1])
                if 0 <= idx < len(activos):
                    activos.pop(idx)
            elif accion.startswith("up_"):
                idx = int(accion.split("_")[1])
                if idx > 0:
                    activos[idx], activos[idx - 1] = activos[idx - 1], activos[idx]
            elif accion.startswith("down_"):
                idx = int(accion.split("_")[1])
                if idx < len(activos) - 1:
                    activos[idx], activos[idx + 1] = activos[idx + 1], activos[idx]
            elif accion == "guardar":
                os.makedirs(os.path.dirname(json_dest), exist_ok=True)
                with open(json_dest, "w", encoding="utf-8") as f:
                    json.dump([{"pack_id": p["uuid"], "version": p["version"]} for p in activos], f, indent=4)
                mensaje = "Orden guardado en el mundo."

    return render_template_string(
        HTML_TEMPLATE,
        tipo=tipo,
        mensaje=mensaje,
        disponibles=disponibles,
        activos=activos,
        props=props,
        bool_keys=BOOL_KEYS,
    )

# ================= API CONSOLA Y TERMINAL =================
def check_auth():
    if not sys.platform.startswith("linux"):
        return console_error("La consola requiere ejecutarse en Linux.", 501)
    token = os.environ.get("MC_PANEL_TOKEN", "")
    if not token:
        return console_error("Falta configurar MC_PANEL_TOKEN en el entorno.", 503)
    if not hmac.compare_digest(token.encode(), request.headers.get("X-Panel-Token", "").encode()):
        return console_error("Token inválido.", 401)
    return None

def _read_output(proc, tid):
    for line in proc.stdout:
        with TASKS_LOCK:
            if tid in TASKS:
                TASKS[tid]["output"].append(line.rstrip())
    code = proc.wait()
    with TASKS_LOCK:
        if tid in TASKS:
            TASKS[tid]["return_code"] = code

def _run_script(action):
    base = Path(MC_SERVER_DIR).resolve()
    script = (base / ADMIN_SCRIPTS[action]).resolve()
    if script.parent != base or not script.is_file():
        return None, f"No se encontró {ADMIN_SCRIPTS[action]} en {base}."
    with TASKS_LOCK:
        if any(t["process"].poll() is None for t in TASKS.values()):
            return None, "Ya hay una tarea en ejecución."
        proc = subprocess.Popen(
            ["bash", str(script)],
            cwd=str(base),
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            bufsize=1,
            start_new_session=True,
        )
        tid = secrets.token_urlsafe(10)
        TASKS[tid] = {"process": proc, "output": deque(maxlen=TASK_OUTPUT_LIMIT), "return_code": None}
        threading.Thread(target=_read_output, args=(proc, tid), daemon=True).start()
    return tid, None

@app.get("/api/console/logs")
def api_logs():
    err = check_auth()
    if err:
        return err
    try:
        st = subprocess.run(["systemctl", "is-active", "minecraft"], capture_output=True, text=True, timeout=5)
        if subprocess.run(["tmux", "has-session", "-t", "mc"], capture_output=True, timeout=3).returncode != 0:
            return console_error("No existe la sesión tmux 'mc'. Inicia el servidor primero.", 409)
        out = subprocess.run(["tmux", "capture-pane", "-p", "-t", "mc", "-S", "-120"], capture_output=True, text=True, timeout=5)
    except Exception as e:
        return console_error(str(e), 503)
    return jsonify(logs=out.stdout, server_status=st.stdout.strip() or "desconocido")

@app.post("/api/console/command")
def api_command():
    err = check_auth()
    if err:
        return err
    cmd = (request.get_json(silent=True) or {}).get("command", "")
    if not isinstance(cmd, str) or not cmd.strip() or len(cmd) > 256:
        return console_error("Comando inválido.", 400)
    if any(ord(c) < 32 or ord(c) == 127 for c in cmd):
        return console_error("Caracteres no permitidos.", 400)
    if subprocess.run(["tmux", "has-session", "-t", "mc"], capture_output=True, timeout=3).returncode != 0:
        return console_error("No existe la sesión tmux 'mc'.", 409)
    subprocess.run(["tmux", "send-keys", "-t", "mc", "-l", cmd.strip()], timeout=3)
    subprocess.run(["tmux", "send-keys", "-t", "mc", "Enter"], timeout=3)
    return jsonify(message="Comando enviado.")

@app.post("/api/console/action")
def api_action():
    err = check_auth()
    if err:
        return err
    action = (request.get_json(silent=True) or {}).get("action", "")
    if action == "status":
        st = subprocess.run(["systemctl", "is-active", "minecraft"], capture_output=True, text=True, timeout=5)
        return jsonify(message=f"Estado: {st.stdout.strip() or 'desconocido'}")
    if action in ADMIN_SCRIPTS:
        tid, msg = _run_script(action)
        if msg:
            return console_error(msg, 409)
        return jsonify(task_id=tid, message=f"Ejecutando {ADMIN_SCRIPTS[action]}...")
    if action not in ("start", "stop", "restart"):
        return console_error("Acción no válida.", 400)
    res = subprocess.run(["sudo", "-n", "systemctl", action, "minecraft"], capture_output=True, text=True, timeout=15)
    if res.returncode != 0:
        return console_error(res.stderr.strip() or "Permiso denegado en sudo systemctl.", 503)
    return jsonify(message=f"Acción '{action}' enviada.")

@app.get("/api/console/tasks/<tid>")
def api_task(tid):
    err = check_auth()
    if err:
        return err
    with TASKS_LOCK:
        t = TASKS.get(tid)
        if not t:
            return console_error("Tarea no encontrada.", 404)
        return jsonify(output="\n".join(t["output"]), running=t["process"].poll() is None, return_code=t["return_code"])

@app.post("/api/console/tasks/<tid>/input")
def api_task_input(tid):
    err = check_auth()
    if err:
        return err
    val = (request.get_json(silent=True) or {}).get("input", "")
    if not isinstance(val, str) or len(val) > 256 or any(ord(c) < 32 or ord(c) == 127 for c in val):
        return console_error("Entrada inválida.", 400)
    with TASKS_LOCK:
        t = TASKS.get(tid)
        if not t or t["process"].poll() is not None or not t["process"].stdin:
            return console_error("La tarea ya terminó.", 409)
        t["process"].stdin.write(val + "\n")
        t["process"].stdin.flush()
    return jsonify(message="Respuesta enviada.")

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("MC_PANEL_PORT", "5000")))