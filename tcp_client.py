# tcp_kv_client.py
import socket

HOST = "127.0.0.1"
PORT = 5050
VERSION = "KV/1.0"

def interact(host=HOST, port=PORT):
    with socket.create_connection((host, port)) as sock:
        print(f"Kết nối {host}:{port}. Gõ lệnh: PUT key value, GET key, DEL key, STATS, QUIT")
        while True:
            raw = input("> ").strip()
            if not raw:
                continue
            line = f"{VERSION} {raw}\n"
            sock.sendall(line.encode("utf-8"))
            data = b""
            while b"\n" not in data:
                chunk = sock.recv(4096)
                if not chunk:
                    print("Server đóng kết nối.")
                    return
                data += chunk
            line, _ = data.split(b"\n", 1)
            print(line.decode("utf-8"))
            if raw.upper().startswith("QUIT"):
                print("Đóng client.")
                return

if __name__ == "__main__":
    interact()
