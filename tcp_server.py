# tcp_server.py
import socket
import threading
from kv_store import create_app, put_key, get_key, delete_key, get_all_keys

app = create_app()

def handle_client(conn, addr):
    with app.app_context():
        while True:
            data = conn.recv(1024)
            if not data:
                break

            line = data.decode().strip()
            parts = line.split(" ", 3)  # tối đa 4 phần: version, cmd, key, value

            if len(parts) < 2:
                conn.sendall(b"400 BAD_REQUEST\n")
                continue

            version, cmd = parts[0], parts[1].upper()
            if version != "KV/1.0":
                conn.sendall(b"426 UPGRADE_REQUIRED\n")
                continue

            if cmd == "PUT" and len(parts) == 4:
                key, value = parts[2], parts[3]
                created = put_key(key, value)
                conn.sendall(b"201 CREATED\n" if created else b"200 OK\n")

            elif cmd == "GET" and len(parts) == 3:
                key = parts[2]
                val = get_key(key)
                if val:
                    conn.sendall(f"200 OK {val}\n".encode())
                else:
                    conn.sendall(b"404 NOT_FOUND\n")

            elif cmd == "DEL" and len(parts) == 3:
                key = parts[2]
                ok = delete_key(key)
                conn.sendall(b"204 NO_CONTENT\n" if ok else b"404 NOT_FOUND\n")

            elif cmd == "STATS":
                conn.sendall(f"200 OK {get_all_keys()}\n".encode())

            elif cmd == "QUIT":
                conn.sendall(b"200 OK Bye\n")
                break

            else:
                conn.sendall(b"400 BAD_REQUEST\n")
    conn.close()

def run_tcp_server(host="127.0.0.1", port=5050):
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.bind((host, port))
    s.listen()
    print(f"TCP server running on {host}:{port}")
    while True:
        conn, addr = s.accept()
        threading.Thread(target=handle_client, args=(conn, addr)).start()

if __name__ == "__main__":
    run_tcp_server()
