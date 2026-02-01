
import time, requests, os
LOG = os.path.expanduser("~/OmegaCore/price.csv")
print("MERCURY: Sleduji trh...")
while True:
    try:
        p = requests.get("https://api.coingecko.com/api/v3/simple/price?ids=bitcoin&vs_currencies=usd").json()['bitcoin']['usd']
        with open(LOG, 'a') as f: f.write(f"{time.time()},{p}\n")
    except: pass
    time.sleep(60)
