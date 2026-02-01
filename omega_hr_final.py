import uuid
import json
import os
import requests
import random
import string
import time
from flask import Flask, redirect, request, session, render_template_string, url_for
from mojeid_config import MOJEID_CONFIG

app = Flask(__name__)
app.secret_key = 'omega_hr_enterprise_secret'

# --- DATABÁZE ---
INVITES_FILE = "hr_invites.json"
EMPLOYEES_FILE = "hr_employees.json"

def load_data(filename):
    if not os.path.exists(filename): return {} if 'invites' in filename else []
    with open(filename, 'r') as f: return json.load(f)

def save_data(filename, data):
    with open(filename, 'w') as f: json.dump(data, f, indent=4)

# --- HTML ŠABLONY ---
HTML_HR_ADMIN = """
<!DOCTYPE html>
<html>
<head>
    <title>OMEGA HR PORTAL</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { font-family: sans-serif; background: #e9ecef; display: flex; justify-content: center; padding-top: 20px; }
        .panel { background: white; padding: 20px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); width: 100%; max-width: 500px; margin: 10px; }
        h2 { color: #2c3e50; }
        .btn { background: #3498db; color: white; padding: 15px 30px; text-decoration: none; border-radius: 5px; display: block; font-weight: bold; border: none; cursor: pointer; width: 100%; text-align: center; }
        .invite-box { background: #fff3cd; border: 1px solid #ffeeba; padding: 15px; margin-top: 20px; word-break: break-all; border-radius: 5px; }
        .label { font-weight: bold; color: #856404; margin-bottom: 5px; }
        a { color: #0056b3; }
    </style>
</head>
<body>
    <div class="panel">
        <h2>👨‍💼 HR Admin</h2>
        <form action="/hr/generate" method="post">
            <button type="submit" class="btn">⚡ NOVÁ POZVÁNKA</button>
        </form>

        {% if new_link %}
        <div class="invite-box">
            <div class="label">ODKAZ PRO ZAMĚSTNANCE:</div>
            <a href="{{ new_link }}">{{ new_link }}</a>
        </div>
        {% endif %}

        <h3>Tým Omega ({{ employees|length }}):</h3>
        <ul>
        {% for emp in employees[-3:] %}
            <li>{{ emp.personal_data.name }}<br><small>{{ emp.company_email }}</small></li>
        {% endfor %}
        </ul>
    </div>
</body>
</html>
"""

HTML_WELCOME = """
<!DOCTYPE html>
<html>
<head>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { font-family: sans-serif; text-align: center; padding: 20px; background: #f0f2f5; }
        .card { background: white; padding: 30px; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); max-width: 400px; margin: auto; }
        h1 { color: green; margin-bottom: 5px; }
        .details { background:#f8f9fa; padding:15px; border-radius:10px; text-align: left; margin-top: 20px; font-size: 0.9em; }
        .label { color: #666; font-size: 0.8em; font-weight: bold; }
        .value { color: #333; font-weight: bold; margin-bottom: 10px; }
    </style>
</head>
<body>
    <div class="card">
        <h1>🎉 VÍTEJTE!</h1>
        <p>Identita ověřena.</p>
        <div class="details">
            <div class="label">JMÉNO</div>
            <div class="value">{{ name }}</div>
            
            <div class="label">FIREMNÍ ID</div>
            <div class="value">{{ emp_id }}</div>
            
            <div class="label">EMAIL</div>
            <div class="value">{{ email }}</div>
        </div>
        <p style="color:#aaa; margin-top:20px; font-size:0.8em;">Data byla odeslána do systému.</p>
    </div>
</body>
</html>
"""

# --- ROUTES ---

@app.route('/hr')
def hr_index():
    employees = load_data(EMPLOYEES_FILE)
    link = session.pop('generated_link', None)
    return render_template_string(HTML_HR_ADMIN, new_link=link, employees=employees)

@app.route('/hr/generate', methods=['POST'])
def hr_generate():
    token = str(uuid.uuid4())
    invites = load_data(INVITES_FILE)
    invites[token] = {"created": time.time(), "used": False}
    save_data(INVITES_FILE, invites)
    full_link = url_for('onboard_start', token=token, _external=True)
    session['generated_link'] = full_link
    return redirect('/hr')

@app.route('/onboard/<token>')
def onboard_start(token):
    invites = load_data(INVITES_FILE)
    if token not in invites or invites[token]['used']:
        return "<h1>⛔ POZVÁNKA NEPLATNÁ</h1>"
    
    # FIX: Token vložíme přímo do parametru STATE (aby se neztratil)
    # Formát state: "náhodný_šum:TOKEN_POZVÁNKY"
    salt = ''.join(random.choices(string.ascii_letters, k=5))
    safe_state = f"{salt}:{token}"
    
    auth_url = (
        f"{MOJEID_CONFIG['AUTH_URI']}?client_id={MOJEID_CONFIG['CLIENT_ID']}&response_type=code&"
        f"scope={MOJEID_CONFIG['SCOPES']}&redirect_uri={MOJEID_CONFIG['REDIRECT_URI']}&"
        f"state={safe_state}&nonce={salt}"
    )
    return redirect(auth_url)

@app.route('/oidc/callback')
def callback():
    # 1. Přečtení tokenu ze STATE (místo ze session)
    state = request.args.get('state')
    if not state or ":" not in state:
        return "Security Error: Broken State Packet."
    
    # Rozbalení tokenu
    token = state.split(":")[1]
    
    # 2. Validace tokenu
    invites = load_data(INVITES_FILE)
    if token not in invites: return "Security Error: Invalid Token."
    if invites[token]['used']: return "<h1>⛔ TENTO ODKAZ UŽ BYL POUŽIT.</h1>"

    # 3. Stažení dat z MojeID
    code = request.args.get('code')
    try:
        token_resp = requests.post(MOJEID_CONFIG['TOKEN_URI'], auth=(MOJEID_CONFIG['CLIENT_ID'], MOJEID_CONFIG['CLIENT_SECRET']), data={'grant_type': 'authorization_code', 'code': code, 'redirect_uri': MOJEID_CONFIG['REDIRECT_URI']})
        if token_resp.status_code != 200: return f"MojeID Error: {token_resp.text}"
        
        user_data = requests.get(MOJEID_CONFIG['USERINFO_URI'], headers={'Authorization': f"Bearer {token_resp.json()['access_token']}"}).json()
        
        # 4. Zneplatnění pozvánky
        invites[token]['used'] = True
        save_data(INVITES_FILE, invites)
        
        # 5. Uložení zaměstnance
        emps = load_data(EMPLOYEES_FILE)
        emp_id = len(emps) + 101
        surname = user_data.get('family_name', 'user').lower()
        email = f"{user_data.get('given_name', 'new').lower()}.{surname}@omega-corp.com"
        emps.append({"id": emp_id, "company_email": email, "personal_data": user_data})
        save_data(EMPLOYEES_FILE, emps)
        
        return render_template_string(HTML_WELCOME, name=user_data.get('name'), emp_id=emp_id, email=email)
    except Exception as e: return f"CRITICAL ERROR: {e}"

if __name__ == '__main__':
    print(">>> OMEGA HR v3.0 (ROBUST) BĚŽÍ <<<")
    app.run(host='0.0.0.0', port=8080)
