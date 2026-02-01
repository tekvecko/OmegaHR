
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <arpa/inet.h>
#include <stdint.h>

#define PORT 8080
#define BUFFER_SIZE 4096
#define GUID "258EAFA5-E914-47DA-95CA-C5AB0DC85B11"

// --- CRYPTO UTILS (SHA1 & Base64) ---
// Simplified for brevity/portability in Termux

void sha1(const char *input, int len, unsigned char *hash) {
    // Basic SHA1 implementation or wrapper needed here.
    // Since implementing full SHA1 in a short string is complex,
    // we will use a trick: standard library typically doesn't have SHA1.
    // For this specific HARDCORE DEMO, we will implement a tiny SHA1.
    
    uint32_t h0 = 0x67452301, h1 = 0xEFCDAB89, h2 = 0x98BADCFE, h3 = 0x10325476, h4 = 0xC3D2E1F0;
    uint8_t *msg = (uint8_t *)malloc(len + 64);
    memcpy(msg, input, len);
    msg[len] = 0x80;
    int padded_len = len + 1;
    while (padded_len % 64 != 56) msg[padded_len++] = 0;
    uint64_t bit_len = (uint64_t)len * 8;
    for (int i = 0; i < 8; i++) msg[padded_len + i] = (bit_len >> (56 - 8 * i)) & 0xFF;
    
    for (int i = 0; i < padded_len; i += 64) {
        uint32_t w[80], a = h0, b = h1, c = h2, d = h3, e = h4;
        for (int j = 0; j < 16; j++) 
            w[j] = (msg[i + j * 4] << 24) | (msg[i + j * 4 + 1] << 16) | (msg[i + j * 4 + 2] << 8) | msg[i + j * 4 + 3];
        for (int j = 16; j < 80; j++) w[j] = (w[j-3] ^ w[j-8] ^ w[j-14] ^ w[j-16]) << 1 | (w[j-3] ^ w[j-8] ^ w[j-14] ^ w[j-16]) >> 31;
        
        for (int j = 0; j < 80; j++) {
            uint32_t f, k;
            if (j < 20) { f = (b & c) | (~b & d); k = 0x5A827999; }
            else if (j < 40) { f = b ^ c ^ d; k = 0x6ED9EBA1; }
            else if (j < 60) { f = (b & c) | (b & d) | (c & d); k = 0x8F1BBCDC; }
            else { f = b ^ c ^ d; k = 0xCA62C1D6; }
            uint32_t temp = (a << 5 | a >> 27) + f + e + k + w[j];
            e = d; d = c; c = (b << 30 | b >> 2); b = a; a = temp;
        }
        h0 += a; h1 += b; h2 += c; h3 += d; h4 += e;
    }
    free(msg);
    hash[0] = h0 >> 24; hash[1] = h0 >> 16; hash[2] = h0 >> 8; hash[3] = h0;
    hash[4] = h1 >> 24; hash[5] = h1 >> 16; hash[6] = h1 >> 8; hash[7] = h1;
    hash[8] = h2 >> 24; hash[9] = h2 >> 16; hash[10] = h2 >> 8; hash[11] = h2;
    hash[12] = h3 >> 24; hash[13] = h3 >> 16; hash[14] = h3 >> 8; hash[15] = h3;
    hash[16] = h4 >> 24; hash[17] = h4 >> 16; hash[18] = h4 >> 8; hash[19] = h4;
}

void base64_encode(const unsigned char *input, int len, char *output) {
    const char table[] = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/";
    int i, j, v;
    for (i = 0, j = 0; i < len; i += 3, j += 4) {
        v = input[i];
        v = i + 1 < len ? v << 8 | input[i + 1] : v << 8;
        v = i + 2 < len ? v << 8 | input[i + 2] : v << 8;
        output[j] = table[(v >> 18) & 0x3F];
        output[j + 1] = table[(v >> 12) & 0x3F];
        output[j + 2] = i + 1 < len ? table[(v >> 6) & 0x3F] : '=';
        output[j + 3] = i + 2 < len ? table[v & 0x3F] : '=';
    }
    output[j] = '\0';
}

// --- SERVER LOGIC ---

int main() {
    int server_fd, client_fd;
    struct sockaddr_in address;
    int addrlen = sizeof(address);
    char buffer[BUFFER_SIZE];

    // 1. Setup Socket
    if ((server_fd = socket(AF_INET, SOCK_STREAM, 0)) == 0) { perror("Socket failed"); exit(1); }
    int opt = 1;
    setsockopt(server_fd, SOL_SOCKET, SO_REUSEADDR, &opt, sizeof(opt));
    
    address.sin_family = AF_INET;
    address.sin_addr.s_addr = INADDR_ANY;
    address.sin_port = htons(PORT);

    if (bind(server_fd, (struct sockaddr *)&address, sizeof(address)) < 0) { perror("Bind failed"); exit(1); }
    if (listen(server_fd, 5) < 0) { perror("Listen failed"); exit(1); }

    printf("🔥 OMEGA PRIME: WebSocket Node Active on Port %d\n", PORT);

    // 2. Infinite Loop
    while(1) {
        printf("\n[*] Waiting for connection...\n");
        if ((client_fd = accept(server_fd, (struct sockaddr *)&address, (socklen_t*)&addrlen)) < 0) {
            continue;
        }

        // Read HTTP Request
        memset(buffer, 0, BUFFER_SIZE);
        read(client_fd, buffer, BUFFER_SIZE);

        // 3. Handshake Logic
        char *key_start = strstr(buffer, "Sec-WebSocket-Key: ");
        if (key_start) {
            key_start += 19;
            char *key_end = strchr(key_start, '\r');
            if (key_end) *key_end = '\0';

            char combined[256];
            sprintf(combined, "%s%s", key_start, GUID);
            
            unsigned char hash[20];
            sha1(combined, strlen(combined), hash);
            
            char b64_output[50];
            base64_encode(hash, 20, b64_output);

            char response[512];
            sprintf(response, 
                "HTTP/1.1 101 Switching Protocols\r\n"
                "Upgrade: websocket\r\n"
                "Connection: Upgrade\r\n"
                "Sec-WebSocket-Accept: %s\r\n\r\n", b64_output);
            
            write(client_fd, response, strlen(response));
            printf("✅ Handshake Success! Client upgraded to WebSocket.\n");

            // 4. WebSocket Frame Decoding Loop (Basic)
            while(1) {
                unsigned char frame[BUFFER_SIZE];
                int bytes_read = read(client_fd, frame, BUFFER_SIZE);
                if (bytes_read <= 0) break; // Client disconnected

                // Parse Frame (Simplified for text frames)
                // Byte 0: FIN + Opcode | Byte 1: Mask + Len
                int payload_len = frame[1] & 127;
                int mask_offset = 2;
                if (payload_len == 126) mask_offset = 4; 
                else if (payload_len == 127) mask_offset = 10;

                unsigned char masks[4];
                masks[0] = frame[mask_offset];
                masks[1] = frame[mask_offset+1];
                masks[2] = frame[mask_offset+2];
                masks[3] = frame[mask_offset+3];

                printf("📩 Received Payload: ");
                int data_offset = mask_offset + 4;
                for (int i = 0; i < payload_len; i++) {
                    char c = frame[data_offset + i] ^ masks[i % 4]; // Unmask
                    printf("%c", c);
                }
                printf("\n");
            }
        } else {
            // Fallback for normal browser visit
            char *http_msg = "HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\n\r\nOmega Prime: WebSocket Endpoint Active. Use a WS client.\n";
            write(client_fd, http_msg, strlen(http_msg));
        }
        close(client_fd);
        printf("[*] Connection closed.\n");
    }
    return 0;
}
