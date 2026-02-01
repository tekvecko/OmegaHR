from flask import Flask, redirect, request, session, render_template_string
import requests, random, string, json, os
from datetime import datetime
# Importujeme naši existující konfiguraci
from mojeid_config import MOJEID_CONFIG

app = Flask(__name__)
app.secret_key = 'omega_shop_secret'

# --- HTML ŠABLONA (MODERNÍ DESIGN) ---
HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>OMEGA SHOP 2026</title>
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <style>
        body { font-family: 'Segoe UI', sans-serif; background: #f0f2f5; display: flex; justify-content: center; align-items: center; height: 100vh; margin: 0; }
        .card { background: white; padding: 2rem; border-radius: 12px; box-shadow: 0 4px 12px rgba(0,0,0,0.1); width: 350px; text-align: center; }
        .btn { display: inline-block; padding: 12px 24px; background: #007bff; color: white; text-decoration: none; border-radius: 6px; font-weight: bold; margin-top: 20px; border: none; cursor: pointer; }
        .btn-mojeid { background: #f8c400; color: #000; }
        .field { background: #f9f9f9; padding: 10px; margin: 10px 0; border-radius: 6px; text-align: left; }
        .label { font-size: 0.8em; color: #666; font-weight: bold; }
        .value { font-size: 1.1em; color: #333; }
        .verified { color: green; font-weight: bold; }
        .alert { color: #d9534f; font-weight: bold; }
        h2 { color: #333; }
    </style>
</head>
<body>
    <div class="card">
        {% if not user %}
            <h2>🛒 OMEGA SHOP</h2>
            <p>Vítejte v testovacím obchodě.</p>
            <p>Pro nákup se prosím přihlaste.</p>
            <a href="/login" class="btn btn-mojeid">PŘIHLÁSIT PŘES MOJEID</a>
        {% else %}
            <h2>✅ OBJEDNÁVKA</h2>
            <div class="field">
                <div class="label">ZÁKAZNÍK (Ověřeno)</div>
                <div class="value">{{ user.name }} <span class="verified">✔</span></div>
            </div>
            
            <div class="field">
                <div class="label">DORUČOVACÍ ADRESA (Získáno z MojeID)</div>
                <div class="value">{{ user.address.street_address }}</div>
                <div class="value">{{ user.address.postal_code }} {{ user.address.locality }}</div>
            </div>

            <div class="field">
                <div class="label">KONTROLA VĚKU (18+)</div>
                {% if user.age >= 18 %}
                    <div class="value" style="color:green">Schváleno ({{ user.age }} let)</div>
                {% else %}
                    <div class="value alert">ZAMÍTNUTO ({{ user.age }} let)</div>
                {% endif %}
            </div>

            <button class="btn" onclick="alert('Zboží odesláno na adresu: {{ user.address.locality }}!')">DOKONČIT NÁKUP</button>
            <br><br>
            <a href="/logout" style="color:#999;font-size:0.8em">Odhlásit se</a>
        {% endif %}
    </div>
</body>
</html>
"""

@app.route('/')
def home():
    user = session.get('user')
    return render_template_string(HTML_TEMPLATE, user=user)

@app.route('/login')
def login():
    state = ''.join(random.choices(string.ascii_letters + string.digits, k=16))
    session['oauth_state'] = state
    auth_url = (
        f"{MOJEID_CONFIG['AUTH_URI']}?"
        f"client_id={MOJEID_CONFIG['CLIENT_ID']}&"
        f"response_type=code&"
        f"scope={MOJEID_CONFIG['SCOPES']}&" # Žádáme o všechna data
        f"redirect_uri={MOJEID_CONFIG['REDIRECT_URI']}&"
        f"state={state}&nonce={state}"
    )
    return redirect(auth_url)

@app.route('/oidc/callback')
def callback():
    code = request.args.get('code')
    if not code: return "Login failed."
    
    # 1. Výměna kódu za Token
    token_resp = requests.post(
        MOJEID_CONFIG['TOKEN_URI'],
        auth=(MOJEID_CONFIG['CLIENT_ID'], MOJEID_CONFIG['CLIENT_SECRET']),
        data={'grant_type': 'authorization_code', 'code': code, 'redirect_uri': MOJEID_CONFIG['REDIRECT_URI']}
    )
    tokens = token_resp.json()
    
    # 2. Stažení dat
    user_resp = requests.get(
        MOJEID_CONFIG['USERINFO_URI'],
        headers={'Authorization': f"Bearer {tokens['access_token']}"}
    )
    data = user_resp.json()
    
    # 3. Výpočet věku
    age = 0
    if 'birthdate' in data:
        b_year = int(data['birthdate'].split('-')[0])
        age = datetime.now().year - b_year

    # 4. Uložení do session (zjednodušeně)
    session['user'] = {
        'name': data.get('name'),
        'address': data.get('address', {'street_address': 'Neznámá', 'locality': 'Neznámá', 'postal_code': ''}),
        'age': age
    }
    return redirect('/')

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect('/')

if __name__ == '__main__':
    print(">>> OMEGA SHOP BĚŽÍ NA http://localhost:8080 <<<")
    app.run(host='0.0.0.0', port=8080)
