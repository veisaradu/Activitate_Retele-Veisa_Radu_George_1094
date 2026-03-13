import socket
import threading

HOST = "127.0.0.1"
PORT = 3333
BUFFER_SIZE = 1024

class State:
    def __init__(self):
        self.data = {}
        self.lock = threading.Lock()

    def add(self, key, value):
        with self.lock:
            self.data[key] = value
        return "OK - record added"

    def get(self, key):
        with self.lock:
            if key in self.data:
                return f"DATA {self.data[key]}"
            return "ERROR invalid key"

    def remove(self, key):
        with self.lock:
            if key in self.data:
                del self.data[key]
                return "OK - value deleted"
            return "ERROR invalid key"

    def list_all(self):
        with self.lock:
            if not self.data:
                return "DATA empty"
            return "DATA " + ",".join(f"{k}={v}" for k, v in self.data.items())

    def count(self):
        with self.lock:
            return f"DATA {len(self.data)}"

    def clear(self):
        with self.lock:
            self.data.clear()
        return "OK - all data deleted"

    def update(self, key, value):
        with self.lock:
            if key in self.data:
                self.data[key] = value
                return "OK - data updated"
            return "ERROR invalid key"

    def pop(self, key):
        with self.lock:
            if key in self.data:
                value = self.data.pop(key)
                return f"DATA {value}"
            return "ERROR invalid key"

state = State()

def process_command(command):
    parts = command.split()
    if not parts:
        return "ERROR empty command"

    cmd = parts[0]

    if cmd == "add" and len(parts) >= 3:
        key = parts[1]
        value = ' '.join(parts[2:])
        return state.add(key, value)
    elif cmd == "get" and len(parts) == 2:
        return state.get(parts[1])
    elif cmd == "remove" and len(parts) == 2:
        return state.remove(parts[1])
    elif cmd == "list" and len(parts) == 1:
        return state.list_all()
    elif cmd == "count" and len(parts) == 1:
        return state.count()
    elif cmd == "clear" and len(parts) == 1:
        return state.clear()
    elif cmd == "update" and len(parts) >= 3:
        key = parts[1]
        value = ' '.join(parts[2:])
        return state.update(key, value)
    elif cmd == "pop" and len(parts) == 2:
        return state.pop(parts[1])
    elif cmd == "quit":
        return "QUIT"
    else:
        return "ERROR unknown command or invalid format"

def handle_client(client_socket):
    with client_socket:
        while True:
            try:
                data = client_socket.recv(BUFFER_SIZE)
                if not data:
                    break

                command = data.decode('utf-8').strip()
                response = process_command(command)
                
                if response == "QUIT":
                    client_socket.sendall("OK - connection closed".encode('utf-8'))
                    break

                response_data = f"{len(response)} {response}".encode('utf-8')
                client_socket.sendall(response_data)

            except Exception as e:
                client_socket.sendall(f"ERROR: {str(e)}".encode('utf-8'))
                break

def start_server():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_socket:
        server_socket.bind((HOST, PORT))
        server_socket.listen()
        print(f"[SERVER] Listening on {HOST}:{PORT}")

        while True:
            client_socket, addr = server_socket.accept()
            print(f"[SERVER] Connection from {addr}")
            threading.Thread(target=handle_client, args=(client_socket,)).start()

if __name__ == "__main__":
    start_server()