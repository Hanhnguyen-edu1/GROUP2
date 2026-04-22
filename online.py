import json
import queue
import socket
import threading


DEFAULT_PORT = 5050


def get_local_ip():
    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        sock.connect(("8.8.8.8", 80))
        return sock.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        sock.close()


class OnlineConnection:
    def __init__(self):
        self.listener = None
        self.sock = None
        self.running = False
        self.connected = False
        self.is_host = False
        self.player_index = None
        self.error = ""
        self._incoming = queue.Queue()
        self._accept_thread = None
        self._recv_thread = None

    def host_game(self, port=DEFAULT_PORT):
        self.close()
        self.is_host = True
        self.player_index = 0
        self.error = ""

        try:
            self.listener = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            self.listener.bind(("0.0.0.0", port))
            self.listener.listen(1)
        except OSError as exc:
            self.error = str(exc)
            self.close()
            return False

        self.running = True
        self._accept_thread = threading.Thread(target=self._accept_loop, daemon=True)
        self._accept_thread.start()
        return True

    def join_game(self, host, port=DEFAULT_PORT):
        self.close()
        self.is_host = False
        self.player_index = 1
        self.error = ""

        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.settimeout(5)
            self.sock.connect((host, port))
            self.sock.settimeout(None)
        except OSError as exc:
            self.error = str(exc)
            self.close()
            return False

        self.connected = True
        self.running = True
        self.send({"type": "hello", "player": self.player_index})
        self._start_receiver()
        self._incoming.put({"type": "connected"})
        return True

    def _accept_loop(self):
        try:
            conn, _addr = self.listener.accept()
        except OSError as exc:
            if self.running:
                self.error = str(exc)
            return

        self.sock = conn
        self.connected = True
        self.send({"type": "hello", "player": self.player_index})
        self._start_receiver()
        self._incoming.put({"type": "connected"})

    def _start_receiver(self):
        self._recv_thread = threading.Thread(target=self._recv_loop, daemon=True)
        self._recv_thread.start()

    def _recv_loop(self):
        buffer = ""
        while self.running and self.sock:
            try:
                data = self.sock.recv(4096)
            except OSError as exc:
                if self.running:
                    self.error = str(exc)
                break

            if not data:
                break

            buffer += data.decode("utf-8")
            while "\n" in buffer:
                line, buffer = buffer.split("\n", 1)
                line = line.strip()
                if not line:
                    continue
                try:
                    self._incoming.put(json.loads(line))
                except json.JSONDecodeError:
                    continue

        if self.running:
            self.error = self.error or "Mat ket noi"
            self._incoming.put({"type": "disconnect"})
        self.connected = False
        self.running = False

    def send(self, payload):
        if not self.sock or not self.connected:
            return False
        try:
            message = (json.dumps(payload) + "\n").encode("utf-8")
            self.sock.sendall(message)
            return True
        except OSError as exc:
            self.error = str(exc)
            self.connected = False
            self.running = False
            return False

    def poll_messages(self):
        messages = []
        while True:
            try:
                messages.append(self._incoming.get_nowait())
            except queue.Empty:
                return messages

    def close(self):
        self.running = False
        self.connected = False
        self.player_index = None

        for sock in (self.sock, self.listener):
            if not sock:
                continue
            try:
                sock.close()
            except OSError:
                pass

        self.sock = None
        self.listener = None
