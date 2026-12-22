import base64
import socket
import ssl


def interact(conn, payload):
    buf = b""
    while b"file (base64):" not in buf:
        chunk = conn.recv(4096)
        if not chunk:
            break
        buf += chunk
    print(buf.decode(errors="replace"), end="")

    conn.sendall(payload)

    while True:
        chunk = conn.recv(4096)
        if not chunk:
            break
        print(chunk.decode(errors="replace"), end="")


def main():
    host = input("Ingresar Host: ").strip()
    port = int(input("Ingresar Port: ").strip())

    polyglot = (
        "'\\'\\\n"
        "; read t; echo ${#t}; exit; #\\\n"
        "';\n"
        r'''eval(["console.log(require('fs').readFileSync(0,'utf8').trim().toUpperCase())","","\"\"\"\n\"\nputs gets.chomp*2#\"\"\" and print(input()[::-1])"][(-1)%2+1])'''
        "\n"
    ).encode("utf-8")

    payload = base64.b64encode(polyglot) + b"\n"
    use_ssl = port == 443

    print(f"\nConectando a {host}:{port}\n")

    with socket.create_connection((host, port), timeout=10) as sock:
        if use_ssl:
            ctx = ssl.create_default_context()
            with ctx.wrap_socket(sock, server_hostname=host) as ssock:
                interact(ssock, payload)
        else:
            interact(sock, payload)


if __name__ == "__main__":
    main()