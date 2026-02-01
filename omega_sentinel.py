import os
import sys
import time
import threading
import subprocess
import json
import logging
from datetime import datetime
from flask import Flask, render_template_string, jsonify, request

# --- KONFIGURACE ---
CORE_DIR = os.path.expanduser("~/OmegaCore")
SHADOW_REALM = os.path.join(CORE_DIR, "SHADOW_REALM")
LOG_FILE = os.path.join(SHADOW_REALM, "sentinel_core.log")
HOST_IP = "0.0.0.0"
PORT = 8080

# --- GLOBAL STATE ---
state = {
    "logs": [],
    "last_error": None
}

app = Flask(__name__)
log = logging.getLogger('werkzeug')
log.setLevel(logging.ERROR)

# --- WEB ROZHRANÍ (ULTIMATE DASHBOARD 2026) ---
HTML_UI = """
<!DOCTYPE html>
<html lang="cs">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>OMEGA SENTINEL // ULTIMATE</title>
    <style>
        :root { --bg: #0d0d0d; --panel: #161616; --neon: #00ff41; --warn: #ffcc00; --err: #ff0033; --text: #e0e0e0; }
        body { margin: 0; background: var(--bg); color: var(--text); font-family: 'Courier New', monospace; height: 100vh; display: grid; grid-template-rows: 50px 1fr; overflow: hidden; }
        
        /* Navbar */
        header { background: var(--panel); border-bottom: 1px solid #333; display: flex; align-items: center; padding: 0 20px; justify-content: space-between; }
        .brand { color: var(--neon); font-weight: bold; font-size: 20px; letter-spacing: 2px; }
        .status-bar { font-size: 12px; color: #666; }
        
        /* Layout */
        .workspace { display: grid; grid-template-columns: 220px 1fr 300px; height: 100%; }
        
        /* Sidebar (Files) */
        .sidebar { background: #111; border-right: 1px solid #333; padding: 10px; overflow-y: auto; }
        .sidebar h3 { font-size: 12px; color: #555; border-bottom: 1px solid #333; padding-bottom: 5px; }
        .file-item { padding: 8px; cursor: pointer; color: #888; display: flex; justify-content: space-between; transition: 0.2s; font-size: 13px; }
        .file-item:hover { color: var(--text); background: #222; }
        .file-run { color: var(--neon); cursor: pointer; font-weight: bold; }
        
        /* Editor Area */
        .editor-container { display: flex; flex-direction: column; background: #1a1a1a; }
        .editor-toolbar { padding: 10px; background: #222; border-bottom: 1px solid #333; display: flex; gap: 10px; align-items: center; }
        .btn { background: #333; color: white; border: 1px solid #444; padding: 5px 15px; cursor: pointer; font-family: monospace; }
        .btn:hover { border-color: var(--neon); color: var(--neon); }
        .btn-run { background: var(--neon); color: black; border: none; font-weight: bold; }
        textarea#code-editor { flex-grow: 1; background: #0d0d0d; color: #ccc; border: none; padding: 20px; font-family: 'Fira Code', monospace; resize: none; outline: none; line-height: 1.5; font-size: 14px; }
        
        /* Right Panel (Logs/AI) */
        .terminal-panel { background: #000; border-left: 1px solid #333; padding: 10px; display: flex; flex-direction: column; }
        .terminal-header { font-size: 12px; color: #555; margin-bottom: 10px; text-transform: uppercase; }
        #log-output { flex-grow: 1; overflow-y: auto; font-size: 11px; margin-bottom: 10px; color: #aaa; font-family: monospace; border-top: 1px solid #222; padding-top: 5px; }
        .log-entry { margin-bottom: 4px; border-left: 2px solid #333; padding-left: 5px; word-wrap: break-word; }
        .log-err { border-color: var(--err); color: var(--err); }
        .log-sys { border-color: var(--neon); }
        
        /* AI Box */
        .ai-box { border-top: 1px solid #333; padding-top: 15px; text-align: center; }
        .btn-ai { width: 100%; background: var(--warn); color: black; border: none; padding: 10px; cursor: pointer; font-weight: bold; margin-bottom: 5px; }
    </style>
</head>
<body>
    <header>
        <div class="brand">👁️ GGEZ SENTINEL</div>
        <div class="status-bar" id="status-display">SYSTEM ONLINE</div>
    </header>

    <div class="workspace">
        <div class="sidebar">
            <h3>~/OmegaCore</h3>
            <div id="file-list">Loading...</div>
            <br>
            <h3>TOOLS</h3>
            <div class="file-item" onclick="cmd('MERCURY_TOGGLE')"><span>🦅 Mercury Toggle</span></div>
            <div class="file-item" onclick="cmd('CLEAN_LOGS')"><span>🧹 Clean Logs</span></div>
        </div>

        <div class="editor-container">
            <div class="editor-toolbar">
                <span id="current-filename" style="margin-right:auto; color:#666;">Select a file...</span>
                <button class="btn" onclick="saveFile()">💾 SAVE</button>
                <button class="btn btn-run" onclick="runCurrentFile()">▶ RUN</button>
            </div>
            <textarea id="code-editor" spellcheck="false">// OMEGA CORE EDITOR v2026</textarea>
        </div>

        <div class="terminal-panel">
            <div class="terminal-header">Neural Link / Logs</div>
            <div id="log-output"></div>
            
            <div class="ai-box">
                <button class="btn-ai" onclick="reportError()">📢 REPORT ERROR TO GEMINI</button>
                <div style="font-size:10px; color:#555;">Copies error logs & code to clipboard</div>
            </div>
        </div>
    </div>

    <script>
        let currentFile = "";

        function refreshFiles() {
            fetch('/api/files').then(r => r.json()).then(data => {
                let html = "";
                data.files.forEach(f => {
                    html += `<div class="file-item">
                        <span onclick="loadFile('${f}')">📄 ${f}</span>
                        <span class="file-run" onclick="runFile('${f}')">▶</span>
                    </div>`;
                });
                document.getElementById('file-list').innerHTML = html;
            });
        }

        function loadFile(name) {
            currentFile = name;
            document.getElementById('current-filename').innerText = name;
            fetch(`/api/read?file=${name}`).then(r => r.text()).then(txt => {
                document.getElementById('code-editor').value = txt;
            });
        }

        function saveFile() {
            if(!currentFile) return;
            const content = document.getElementById('code-editor').value;
            fetch('/api/save', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({file: currentFile, content: content})
            }).then(() => logMsg("SYSTEM", `File ${currentFile} saved.`));
        }

        function runFile(name) {
            logMsg("EXEC", `Spouštím ${name}...`);
            fetch('/api/run', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({file: name})
            });
        }

        function runCurrentFile() { runFile(currentFile); }

        function cmd(c) {
             fetch('/api/cmd', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({cmd: c})
            });
        }

        function reportError() {
            fetch('/api/gemini_bridge').then(r => r.json()).then(data => {
                alert("⚠️ PROTOKOL ZKOPÍROVÁN!\n\nVlož (Paste) obsah schránky do chatu s Gemini pro opravu.");
            });
        }

        function logMsg(type, msg) {
            const d = document.getElementById('log-output');
            const color = type === 'ERROR' ? 'log-err' : 'log-sys';
            d.innerHTML += `<div class="log-entry ${color}">[${type}] ${msg}</div>`;
            d.scrollTop = d.scrollHeight;
        }

        // Auto Refresh Logs
        setInterval(() => {
            fetch('/api/logs').then(r => r.json()).then(data => {
                if(data.logs.length > 0) {
                    data.logs.forEach(l => logMsg(l.type, l.msg));
                }
            });
        }, 1000);

        refreshFiles();
    </script>
</body>
</html>
"""

# --- BACKEND LOGIC ---
def write_log(msg, type="INFO"):
    entry = {"time": datetime.now().strftime("%H:%M:%S"), "msg": msg, "type": type}
    state["logs"].append(entry)
    if type == "ERROR": state["last_error"] = msg

def copy_to_clipboard(text):
    try:
        p = subprocess.Popen(['termux-clipboard-set'], stdin=subprocess.PIPE)
        p.communicate(input=text.encode('utf-8'))
        return True
    except: return False

@app.route('/')
def home(): return render_template_string(HTML_UI)

@app.route('/api/files')
def list_files():
    files = sorted([f for f in os.listdir(CORE_DIR) if f.endswith('.py') or f.endswith('.json') or f.endswith('.csv')])
    return jsonify({"files": files})

@app.route('/api/read')
def read_file():
    path = os.path.join(CORE_DIR, request.args.get('file'))
    if os.path.exists(path):
        with open(path, 'r') as f: return f.read()
    return ""

@app.route('/api/save', methods=['POST'])
def save_file():
    data = request.json
    with open(os.path.join(CORE_DIR, data['file']), 'w') as f: f.write(data['content'])
    write_log(f"Uloženo: {data['file']}", "SYSTEM")
    return jsonify({"status": "OK"})

@app.route('/api/run', methods=['POST'])
def run_script():
    filename = request.json['file']
    def thread_run():
        try:
            cmd = f"python {os.path.join(CORE_DIR, filename)}"
            out = subprocess.check_output(cmd, shell=True, stderr=subprocess.STDOUT)
            write_log(f"Výstup ({filename}):\\n{out.decode()[:500]}...", "EXEC") # Limit výpisu
        except subprocess.CalledProcessError as e:
            write_log(f"CHYBA ({filename}):\\n{e.output.decode()}", "ERROR")
    threading.Thread(target=thread_run).start()
    return jsonify({"status": "STARTED"})

@app.route('/api/cmd', methods=['POST'])
def command_handler():
    c = request.json.get('cmd')
    write_log(f"Příkaz: {c}", "USER")
    if c == 'MERCURY_TOGGLE':
        os.system("nohup python ~/OmegaCore/mercury_daemon.py > /dev/null 2>&1 &")
        write_log("Mercury Restartován.", "SYSTEM")
    if c == 'CLEAN_LOGS':
        state["logs"] = []
    return "OK"

@app.route('/api/logs')
def get_logs():
    l = list(state["logs"])
    state["logs"] = []
    return jsonify({"logs": l})

@app.route('/api/gemini_bridge')
def bridge():
    err = state["last_error"] or "Žádná nedávná kritická chyba."
    prompt = f"[OMEGA REPORT]\\nSTATUS: Error Review\\nLAST LOG: {err}\\n\\nProsím o analýzu a opravu."
    copy_to_clipboard(prompt)
    write_log("Report zkopírován do schránky.", "BRIDGE")
    return jsonify({"status": "COPIED"})

if __name__ == "__main__":
    app.run(host=HOST_IP, port=PORT, debug=False)
