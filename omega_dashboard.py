from flask import Flask, render_template_string
import json, os

app = Flask(__name__)
MEMORY_FILE = "omega_ltm.json"

# HTML Šablona (Opraveno: odstraněno 'reversed' z cyklu)
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>OMEGA NEURAL LINK</title>
    <meta charset="UTF-8">
    <meta http-equiv="refresh" content="5">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        body { background-color: #0d1117; color: #00ff41; font-family: monospace; padding: 15px; }
        h1 { border-bottom: 2px solid #00ff41; font-size: 1.2rem; }
        .memory-card { border: 1px solid #30363d; background: #161b22; margin: 10px 0; padding: 10px; border-radius: 6px; }
        .time { color: #8b949e; font-size: 0.7em; margin-bottom: 5px; }
        .tags { margin-bottom: 5px; }
        .tag { background: #1f6feb; color: white; padding: 2px 5px; border-radius: 3px; font-size: 0.7em; margin-right: 5px; }
        .content { font-size: 0.9em; white-space: pre-wrap; }
    </style>
</head>
<body>
    <h1>👁️ OMEGA NEURAL STREAM</h1>
    
    {% for memory in memories %}
    <div class="memory-card">
        <div class="time">{{ memory.timestamp }}</div>
        <div class="tags">
            {% for tag in memory.tags %}
            <span class="tag">{{ tag }}</span>
            {% endfor %}
        </div>
        <div class="content">{{ memory.content }}</div>
    </div>
    {% else %}
    <div class="memory-card" style="color: yellow;">
        <p>Paměť je prázdná nebo nebyla načtena.</p>
    </div>
    {% endfor %}
</body>
</html>
"""

@app.route('/')
def index():
    memories = []
    if os.path.exists(MEMORY_FILE):
        try:
            with open(MEMORY_FILE, 'r') as f:
                memories = json.load(f)
                # OTOČENÍ SEZNAMU ZDE (v Pythonu to funguje vždy)
                memories.reverse()
        except Exception as e:
            print(f"Chyba čtení: {e}")
            
    return render_template_string(HTML_TEMPLATE, memories=memories)

if __name__ == '__main__':
    print(">>> OMEGA DASHBOARD OPRAVEN <<<")
    print(">>> Otevři v prohlížeči: http://localhost:5000 <<<")
    app.run(host='0.0.0.0', port=5000)
