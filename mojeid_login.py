import requests, random, string, json, os
from flask import Flask, redirect, request, session
from mojeid_config import MOJEID_CONFIG

app = Flask(__name__)
app.secret_key = 'omega_secret_key_prod'
IDENTITY_FILE = "omega_identity.json"

@app.route('/')
def home():
    state = ''.join(random.choices(string.ascii_letters + string.digits, k=16))
    session['oauth_state'] = state
    
    # Použití rozšířených SCOPES
    auth_url = (
        f"{MOJEID_CONFIG['AUTH_URI']}?"
        f"client_id={MOJEID_CONFIG['CLIENT_ID']}&"
        f"response_type=code&"
        f"scope={MOJEID_CONFIG['SCOPES']}&"  # <--- TADY SE TO MĚNÍ
        f"redirect_uri={MOJEID_CONFIG['REDIRECT_URI']}&"
        f"state={state}&"
        f"nonce={state}"
    )
    return redirect(auth_url)

@app.route('/oidc/callback')
def callback():
    code = request.args.get('code')
    if not code: return "CHYBA: Žádný kód."
    
    try:
        # Výměna kódu za token
        token_resp = requests.post(
            MOJEID_CONFIG['TOKEN_URI'],
            auth=(MOJEID_CONFIG['CLIENT_ID'], MOJEID_CONFIG['CLIENT_SECRET']),
            data={'grant_type': 'authorization_code', 'code': code, 'redirect_uri': MOJEID_CONFIG['REDIRECT_URI']}
        )
        tokens = token_resp.json()
        if 'access_token' not in tokens: return f"CHYBA TOKENU: {tokens}"

        # Stažení KOMPLETNÍCH DAT
        user_resp = requests.get(
            MOJEID_CONFIG['USERINFO_URI'],
            headers={'Authorization': f"Bearer {tokens['access_token']}"}
        )
        user_data = user_resp.json()
        
        # Uložení
        with open(IDENTITY_FILE, 'w') as f:
            json.dump(user_data, f, indent=4)
            
        return f'''
        <h1 style="color:green;font-family:monospace;">FULL IDENTITY DOWNLOADED</h1>
        <pre>{json.dumps(user_data, indent=2)}</pre>
        <p>Data uložena. Můžete zavřít okno.</p>
        '''
        
    except Exception as e:
        return f"CRITICAL ERROR: {e}"

if __name__ == '__main__':
    print(">>> OMEGA FULL-DATA SERVER BĚŽÍ (Port 8080) <<<")
    app.run(host='0.0.0.0', port=8080)
