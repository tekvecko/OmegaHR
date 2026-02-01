import socket, select, hashlib, base64, struct, json, time, random, math, re, sys

HOST = '0.0.0.0'
PORT = 50000  # <--- BEZPEČNÝ PORT
GUID = "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"

# Hra
WIDTH=300; HEIGHT=500
game = {'state':'MENU', 'score':[0,0], 'turn':0, 'timer':10}
puck = {'x':WIDTH/2, 'y':HEIGHT/2, 'vx':0, 'vy':0, 'r':10}
red = [{'x':WIDTH*0.5, 'y':50, 'vx':0, 'vy':0, 'r':15}]
blue = [{'x':WIDTH*0.5, 'y':450, 'vx':0, 'vy':0, 'r':15}]

def physics():
    # Jednoduchá fyzika pro test
    objs = [puck] + red + blue
    for o in objs:
        o['x']+=o['vx']; o['y']+=o['vy']
        o['vx']*=0.95; o['vy']*=0.95
        if o['x']<10 or o['x']>290: o['vx']*=-1
        if o['y']<10 or o['y']>490: o['vy']*=-1

server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
server.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
try:
    server.bind((HOST, PORT))
except Exception as e:
    print(f"❌ CHYBA: Port {PORT} je obsazen! Restartuj Termux."); sys.exit(1)

server.listen(5); server.setblocking(0); inputs=[server]
print(f"✅ HERNÍ JÁDRO BĚŽÍ: Port {PORT}")

while True:
    time.sleep(0.03)
    physics()
    
    # Broadcast
    state = json.dumps({'p':[int(puck['x']),int(puck['y'])], 'r':[[int(r['x']),int(r['y'])] for r in red], 'b':[[int(b['x']),int(b['y'])] for b in blue]})
    
    # Send frame
    msg = state.encode(); l=len(msg)
    frame = bytearray([0x81])
    if l<126: frame.append(l)
    elif l<65536: frame.append(126); frame.extend(struct.pack("!H",l))
    else: frame.append(127); frame.extend(struct.pack("!Q",l))
    frame.extend(msg)

    # Clean inputs
    inputs = [s for s in inputs if s.fileno() != -1]
    
    r_list,_,_ = select.select(inputs,[],[],0)
    
    # Send to all clients
    for s in list(inputs):
        if s is not server:
            try: s.sendall(frame)
            except: 
                if s in inputs: inputs.remove(s)
                try: s.close()
                except: pass

    for s in r_list:
        if s is server:
            c,a = s.accept(); c.setblocking(0); inputs.append(c)
            print(f"[+] Klient: {a}")
        else:
            try:
                d = s.recv(4096)
                if not d: raise Exception()
                if b"Sec-WebSocket-Key" in d:
                    key = re.search(r'Sec-WebSocket-Key:\s*(.*?)[\r\n]', d.decode(errors='ignore'), re.I).group(1).strip()
                    acc = base64.b64encode(hashlib.sha1((key+GUID).encode()).digest()).decode()
                    s.sendall(f"HTTP/1.1 101 Switching Protocols\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: {acc}\r\n\r\n".encode())
                    print("[*] Handshake OK")
            except:
                if s in inputs: inputs.remove(s)
                s.close()
