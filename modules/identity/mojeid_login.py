import requests, random, string
from flask import Flask, redirect, request, session, url_for
from mojeid_config import MOJEID_CONFIG

app = Flask(__name__)
app.secret_key = 'omega_secret_key_dev'

@app.route('/')
def home():
    # 1. Vygenerujeme přihlašovací odkaz
    state = ''.join(random.choices(string.ascii_letters + string.digits, k=16))
    session['oauth_state'] = state
    
    auth_url = (
        f"{MOJEID_CONFIG['AUTH_URI']}?"
        f"client_id={MOJEID_CONFIG['CLIENT_ID']}&"
        f"response_type=code&"
        f"scope=openid profile email phone&"
        f"redirect_uri={MOJEID_CONFIG['REDIRECT_URI']}&"
        f"state={state}&"
        f"nonce={state}"
    )
    return f'''
    <h1>OMEGA x MojeID</h1>
    <p>Testovací brána pro Generaci 2 (Basic Auth Fix).</p>
    <a href="{auth_url}"><button style="font-size:20px;padding:10px;">PŘIHLÁSIT SE PŘES MOJEID</button></a>
    '''

@app.route('/oidc/callback')
def callback():
    # 2. Zpracujeme návrat z MojeID
    code = request.args.get('code')
    if not code: return "CHYBA: MojeID nevrátilo kód."
    
    print(f"DEBUG: Kód přijat: {code[:10]}...")

    # 3. Výměna KÓDU za TOKEN (Oprava: Basic Auth)
    # MojeID vyžaduje credentials v hlavičce (auth=...), ne v těle.
    try:
        token_resp = requests.post(
            MOJEID_CONFIG['TOKEN_URI'],
            auth=(MOJEID_CONFIG['CLIENT_ID'], MOJEID_CONFIG['CLIENT_SECRET']),
            data={
                'grant_type': 'authorization_code',
                'code': code,
                'redirect_uri': MOJEID_CONFIG['REDIRECT_URI']
            }
        )
        # Výpis pro debugování chyb
        print(f"DEBUG: Token Status: {token_resp.status_code}")
        print(f"DEBUG: Token Body: {token_resp.text}")
        
        tokens = token_resp.json()
    except Exception as e:
        return f"CRITICAL ERROR při spojení: {e}"

    if 'error' in tokens:
        return f"CHYBA MOJEID: {tokens}"
    
    if 'access_token' not in tokens:
        return f"NEZNÁMÁ ODPOVĚĎ: {tokens}"
        
    # 4. Stažení dat o uživateli
    user_resp = requests.get(
        MOJEID_CONFIG['USERINFO_URI'],
        headers={'Authorization': f"Bearer {tokens['access_token']}"}
    )
    user_data = user_resp.json()
    
    return f'''
    <h1 style="color:green">✅ MISSION SUCCESS</h1>
    <h3>Identita ověřena (Basic Auth OK):</h3>
    <pre>{user_data}</pre>
    <p><a href="/">Zpět</a></p>
    '''

if __name__ == '__main__':
    print(">>> OMEGA LOGIN SERVER (REPAIRED) BĚŽÍ NA http://localhost:8080 <<<")
    app.run(host='0.0.0.0', port=8080)
