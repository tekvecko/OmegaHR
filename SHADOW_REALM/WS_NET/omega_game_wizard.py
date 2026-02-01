import os
import subprocess
import sys

# CONFIGURATION
BASE_DIR = os.path.expanduser("~/OmegaCore/SHADOW_REALM/GAME_CORE")
C_FILE = os.path.join(BASE_DIR, "game_server.c")
EXE_FILE = os.path.join(BASE_DIR, "game_server")
HTML_FILE = os.path.join(BASE_DIR, "index.html")

def ensure_dir():
    if not os.path.exists(BASE_DIR):
        os.makedirs(BASE_DIR)
        print(f"[*] Created Game Core: {BASE_DIR}")

def setup_game_core():
    print("--- 🎮 Omega Prime: Multiplayer C-Core Wizard ---")
    ensure_dir()

    # 1. C Server Code (Multiplexing + Game Logic)
    c_code = r"""
#include <stdio.h>
#include <string.h>
#include <stdlib.h>
#include <errno.h>
#include <unistd.h>
#include <arpa/inet.h>
#include <sys/types.h>
#include <sys/socket.h>
#include <netinet/in.h>
#include <sys/time.h>
#include <stdint.h>

#define PORT 8080
#define MAX_CLIENTS 10
#define BUFFER_SIZE 1024
#define GUID "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"

// Game State: Simple X,Y for each client socket
int player_x[MAX_CLIENTS + 50] = {0};
int player_y[MAX_CLIENTS + 50] = {0};
int active_players[MAX_CLIENTS + 50] = {0};

// --- CRYPTO HELPERS (SHA1 & Base64 same as before) ---
void sha1(const char *input, int len, unsigned char *hash) {
    uint32_t h0=0x67452301, h1=0xEFCDAB89, h2=0x98BADCFE, h3=0x10325476, h4=0xC3D2E1F0;
    uint8_t *msg = (uint8_t *)malloc(len + 64);
    memcpy(msg, input, len);
    msg[len] = 0x80;
    int padded_len = len + 1;
    while (padded_len % 64 != 56) msg[padded_len++] = 0;
    uint64_t bit_len = (uint64_t)len * 8;
    for (int i=0; i<8; i++) msg[padded_len+i] = (bit_len >> (56-8*i)) & 0xFF;
    for (int i=0; i<padded_len; i+=64) {
        uint32_t w[80], a=h0, b=h1, c=h2, d=h3, e=h4;
        for (int j=0; j<16; j++) w[j]=(msg[i+j*4]<<24)|(msg[i+j*4+1]<<16)|(msg[i+j*4+2]<<8)|msg[i+j*4+3];
        for (int j=16; j<80; j++) w[j]=(w[j-3]^w[j-8]^w[j-14]^w[j-16])<<1|(w[j-3]^w[j-8]^w[j-14]^w[j-16])>>31;
        for (int j=0; j<80; j++) {
            uint32_t f, k;
            if(j<20){f=(b&c)|(~b&d);k=0x5A827999;} else if(j<40){f=b^c^d;k=0x6ED9EBA1;}
            else if(j<60){f=(b&c)|(b&d)|(c&d);k=0x8F1BBCDC;} else{f=b^c^d;k=0xCA62C1D6;}
            uint32_t temp=(a<<5|a>>27)+f+e+k+w[j]; e=d; d=c; c=(b<<30|b>>2); b=a; a=temp;
        }
        h0+=a; h1+=b; h2+=c; h3+=d; h4+=e;
    }
    free(msg);
    hash[0]=h0>>24; hash[1]=h0>>16; hash[2]=h0>>8; hash[3]=h0;
    hash[4]=h1>>24; hash[5]=h1>>16; hash[6]=h1>>8; hash[7]=h1;
    hash[8]=h2>>24; hash[9]=h2>>16; hash[10]=h2>>8; hash[11]=h2;
    hash[12]=h3>>24; hash[13]=h3>>16; hash[14]=h3>>8; hash[15]=h3;
    hash[16]=h4>>24; hash[17]=h4>>16; hash[18]=h4>>8; hash[19]=h4;
}
void base64_encode(const unsigned char *input, int len, char *output) {
    const char t[] = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    int i, j, v;
    for (i=0, j=0; i<len; i+=3, j+=4) {
        v = input[i];
        v = i+1<len ? v<<8|input[i+1] : v<<8;
        v = i+2<len ? v<<8|input[i+2] : v<<8;
        output[j] = t[(v>>18)&0x3F]; output[j+1] = t[(v>>12)&0x3F];
        output[j+2] = i+1<len ? t[(v>>6)&0x3F] : '='; output[j+3] = i+2<len ? t[v&0x3F] : '=';
    }
    output[j] = '\0';
}

// --- WS ENCODING ---
void send_ws_frame(int socket, char *msg) {
    unsigned char frame[BUFFER_SIZE];
    int len = strlen(msg);
    frame[0] = 0x81; // FIN + Text
    frame[1] = len;  // Assume len < 126 for this demo
    memcpy(frame + 2, msg, len);
    write(socket, frame, len + 2);
}

// --- MAIN LOOP ---
int main() {
    int opt = 1;
    int master_socket, addrlen, new_socket, client_socket[MAX_CLIENTS], max_sd, sd, activity;
    int i, valread;
    struct sockaddr_in address;
    char buffer[BUFFER_SIZE];
    fd_set readfds;

    // Initialize client sockets
    for (i = 0; i < MAX_CLIENTS; i++) {
        client_socket[i] = 0;
    }

    // Create Master Socket
    if ((master_socket = socket(AF_INET, SOCK_STREAM, 0)) == 0) { perror("Socket"); exit(1); }
    if (setsockopt(master_socket, SOL_SOCKET, SO_REUSEADDR, (char *)&opt, sizeof(opt)) < 0) { perror("Setsockopt"); exit(1); }
    
    address.sin_family = AF_INET;
    address.sin_addr.s_addr = INADDR_ANY;
    address.sin_port = htons(PORT);

    if (bind(master_socket, (struct sockaddr *)&address, sizeof(address))<0) { perror("Bind"); exit(1); }
    if (listen(master_socket, 3) < 0) { perror("Listen"); exit(1); }

    printf("🚀 GAME SERVER RUNNING ON PORT %d\n", PORT);
    printf("Waiting for players...\n");

    while(1) {
        // Clear socket set
        FD_ZERO(&readfds);
        FD_SET(master_socket, &readfds);
        max_sd = master_socket;

        // Add child sockets to set
        for (i = 0; i < MAX_CLIENTS; i++) {
            sd = client_socket[i];
            if(sd > 0) FD_SET(sd, &readfds);
            if(sd > max_sd) max_sd = sd;
        }

        // Wait for activity
        activity = select(max_sd + 1, &readfds, NULL, NULL, NULL);

        if ((activity < 0) && (errno != EINTR)) printf("Select error\n");

        // 1. NEW CONNECTION
        if (FD_ISSET(master_socket, &readfds)) {
            addrlen = sizeof(address);
            if ((new_socket = accept(master_socket, (struct sockaddr *)&address, (socklen_t*)&addrlen))<0) {
                perror("accept"); exit(1);
            }
            
            // Add to list
            for (i = 0; i < MAX_CLIENTS; i++) {
                if(client_socket[i] == 0) {
                    client_socket[i] = new_socket;
                    // Init Player Position
                    player_x[new_socket] = (i * 50) + 20; // Spread them out
                    player_y[new_socket] = 20;
                    active_players[new_socket] = 1;
                    printf("New player connected, FD: %d\n", new_socket);
                    break;
                }
            }
        }

        // 2. IO OPERATION ON CLIENTS
        for (i = 0; i < MAX_CLIENTS; i++) {
            sd = client_socket[i];
            if (FD_ISSET(sd, &readfds)) {
                memset(buffer, 0, BUFFER_SIZE);
                valread = read(sd, buffer, BUFFER_SIZE);

                if (valread == 0) {
                    // Disconnect
                    close(sd);
                    client_socket[i] = 0;
                    active_players[sd] = 0;
                    printf("Player FD %d disconnected.\n", sd);
                } else {
                    // HANDSHAKE CHECK
                    if (strstr(buffer, "Sec-WebSocket-Key")) {
                        char *key = strstr(buffer, "Key: ") + 5;
                        strchr(key, '\r')[0] = 0;
                        char combined[128]; sprintf(combined, "%s%s", key, GUID);
                        unsigned char hash[20]; sha1(combined, strlen(combined), hash);
                        char b64[50]; base64_encode(hash, 20, b64);
                        char resp[256]; sprintf(resp, "HTTP/1.1 101 Switch\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Accept: %s\r\n\r\n", b64);
                        write(sd, resp, strlen(resp));
                    } 
                    // GAME LOGIC (Frame Decoding)
                    else if ((unsigned char)buffer[0] == 0x81) {
                        // Simple Unmasking
                        unsigned char *frame = (unsigned char*)buffer;
                        int len = frame[1] & 127;
                        int mask_offset = 2; // Assuming small msg
                        char msg[128];
                        for(int k=0; k<len; k++) {
                            msg[k] = frame[mask_offset+4+k] ^ frame[mask_offset+k%4];
                        }
                        msg[len] = '\0';

                        // PROCESS MOVE
                        if(msg[0] == 'W') player_y[sd] -= 5;
                        if(msg[0] == 'S') player_y[sd] += 5;
                        if(msg[0] == 'A') player_x[sd] -= 5;
                        if(msg[0] == 'D') player_x[sd] += 5;

                        // BROADCAST STATE
                        char state_json[512] = "{";
                        int first = 1;
                        for(int j=0; j<MAX_CLIENTS; j++) {
                            int psd = client_socket[j];
                            if(psd != 0 && active_players[psd]) {
                                char pentry[64];
                                if(!first) strcat(state_json, ",");
                                sprintf(pentry, "\"%d\":[%d,%d]", psd, player_x[psd], player_y[psd]);
                                strcat(state_json, pentry);
                                first = 0;
                            }
                        }
                        strcat(state_json, "}");
                        
                        // Send to ALL
                        for(int j=0; j<MAX_CLIENTS; j++) {
                            if(client_socket[j]!=0) send_ws_frame(client_socket[j], state_json);
                        }
                    }
                }
            }
        }
    }
    return 0;
}
"""
    with open(C_FILE, "w") as f:
        f.write(c_code)

    # 2. HTML Client (Canvas + WASD)
    html_code = """
<!DOCTYPE html>
<html>
<head>
<title>Omega Game</title>
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<style>
    body { background: #111; color: #0f0; display: flex; flex-direction: column; align-items: center; margin: 0; touch-action: none; }
    canvas { border: 2px solid #0f0; background: #000; margin-top: 20px; }
    #controls { display: grid; grid-template-columns: 60px 60px 60px; gap: 10px; margin-top: 20px; }
    button { background: #333; color: #fff; border: 1px solid #0f0; padding: 15px; font-size: 20px; border-radius: 5px; }
    button:active { background: #0f0; color: #000; }
</style>
</head>
<body>
    <h3>👾 ASM/C Multiplayer Core</h3>
    <canvas id="game" width="300" height="300"></canvas>
    
    <div id="controls">
        <div></div><button onclick="move('W')">W</button><div></div>
        <button onclick="move('A')">A</button><button onclick="move('S')">S</button><button onclick="move('D')">D</button>
    </div>

    <script>
        const canvas = document.getElementById('game');
        const ctx = canvas.getContext('2d');
        const ws = new WebSocket("ws://" + location.hostname + ":8080");
        
        ws.onopen = () => console.log("Connected");
        
        ws.onmessage = (event) => {
            const players = JSON.parse(event.data);
            ctx.clearRect(0, 0, canvas.width, canvas.height);
            
            // Draw Grid
            ctx.strokeStyle = "#222";
            ctx.beginPath();
            for(let i=0; i<300; i+=20) { ctx.moveTo(i,0); ctx.lineTo(i,300); ctx.moveTo(0,i); ctx.lineTo(300,i); }
            ctx.stroke();

            // Draw Players
            for (let id in players) {
                let p = players[id]; // [x, y]
                ctx.fillStyle = "#0f0";
                ctx.fillRect(p[0], p[1], 15, 15);
                
                // Draw ID
                ctx.fillStyle = "#fff";
                ctx.font = "10px monospace";
                ctx.fillText(id, p[0], p[1]-5);
            }
        };

        function move(dir) {
            if(ws.readyState === 1) ws.send(dir);
        }

        // Keyboard support
        document.addEventListener('keydown', (e) => {
            let key = e.key.toUpperCase();
            if(['W','A','S','D'].includes(key)) move(key);
        });
    </script>
</body>
</html>
"""
    with open(HTML_FILE, "w") as f:
        f.write(html_code)

    # 3. Compile
    print("[*] Compiling Game Server...")
    os.system(f"clang -o {EXE_FILE} {C_FILE}")
    
    print("\n" + "="*50)
    print("👾 MULTIPLAYER SERVER READY")
    print(f"1. Spusť server: {EXE_FILE}")
    print(f"2. Otevři v prohlížeči: http://localhost:9000/index.html")
    print(f"   (Nezapomeň spustit 'python -m http.server 9000' vedle!)")
    print("="*50)

if __name__ == "__main__":
    setup_game_core()
