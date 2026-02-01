
/* * Omega Prime ASM Server (ARM64)
 * Protocol: TCP / IPv4
 * Port: 8080
 */

.equ SYS_SOCKET, 198
.equ SYS_BIND, 200
.equ SYS_LISTEN, 201
.equ SYS_ACCEPT, 202
.equ SYS_WRITE, 64
.equ SYS_CLOSE, 57
.equ SYS_EXIT, 93

.equ AF_INET, 2
.equ SOCK_STREAM, 1
.equ PROTOCOL, 0

.section .data
sockaddr:
    .hword 2            // sin_family (AF_INET)
    .hword 0x901F       // sin_port (8080 in Big Endian -> 0x1F90)
    .word 0             // sin_addr (INADDR_ANY)
    .quad 0             // padding

http_response:
    .ascii "HTTP/1.1 200 OK\r\nContent-Type: text/plain\r\n\r\nOmega Prime: ASM Node Online\n"
len_response = . - http_response

.section .text
.global _start

_start:
    // 1. Create Socket
    // x0 = socket(AF_INET, SOCK_STREAM, 0)
    mov x0, #AF_INET
    mov x1, #SOCK_STREAM
    mov x2, #PROTOCOL
    mov x8, #SYS_SOCKET
    svc #0
    
    // Check for error (negative result)
    cmp x0, #0
    b.lt _exit_fail
    mov x12, x0         // Save server FD to x12

    // 2. Bind
    // bind(server_fd, &sockaddr, 16)
    mov x0, x12
    adr x1, sockaddr
    mov x2, #16
    mov x8, #SYS_BIND
    svc #0
    
    cmp x0, #0
    b.lt _exit_fail

    // 3. Listen
    // listen(server_fd, backlog=5)
    mov x0, x12
    mov x1, #5
    mov x8, #SYS_LISTEN
    svc #0

_accept_loop:
    // 4. Accept Connection
    // x0 = accept(server_fd, NULL, NULL)
    mov x0, x12
    mov x1, #0
    mov x2, #0
    mov x8, #SYS_ACCEPT
    svc #0
    
    mov x13, x0         // Save client FD to x13
    
    // 5. Write Response
    // write(client_fd, buffer, length)
    mov x0, x13
    adr x1, http_response
    mov x2, len_response
    mov x8, #SYS_WRITE
    svc #0

    // 6. Close Client Connection
    // close(client_fd)
    mov x0, x13
    mov x8, #SYS_CLOSE
    svc #0

    // For this demo, we exit after one request to be safe.
    // In a real loop, we would jump back to _accept_loop.
    
    // Close Server Socket
    mov x0, x12
    mov x8, #SYS_CLOSE
    svc #0

    // Exit Success
    mov x0, #0
    mov x8, #SYS_EXIT
    svc #0

_exit_fail:
    mov x0, #1          // Return 1
    mov x8, #SYS_EXIT
    svc #0
