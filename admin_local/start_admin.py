"""
Spotpuls API Admin & Telemetriakonsoli (Local SSH Tunnel).

Ajetaan VAIN omalla tietokoneellasi osoitteessa http://127.0.0.1:8788/:
  * tarjoilee tiedoston admin_local/admin.html
  * välittää /admin/* ja /health -kutsut suojatun SSH-tunnelin yli palvelimen (127.0.0.1:3010) erilliseen Spotpuls-telemetriakantaan
  * lukee SSH-yhteystiedot automaattisesti .spotpuls_admin_secrets.json -tiedostosta (tai fallback Adomatic/.deploy_secrets.json)

Käyttö:
  Tuplaklikkaa Käynnistä_Spotpuls_Admin.bat tai aja: python admin_local/start_admin.py
"""
import getpass
import json
import logging
import os
import socket
import sys
import threading
import time
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

import paramiko

logging.getLogger("paramiko").setLevel(logging.CRITICAL)

ROOT_DIR = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
SPOTPULS_SECRETS = os.path.join(ROOT_DIR, ".spotpuls_admin_secrets.json")
ADOMATIC_SECRETS = os.path.abspath(os.path.join(ROOT_DIR, "..", "Adomatic", ".deploy_secrets.json"))
ADMIN_HTML = os.path.join(os.path.dirname(os.path.abspath(__file__)), "admin.html")
LOCAL_PORT = int(os.environ.get("SPOTPULS_ADMIN_PORT", "8788"))
REMOTE_API_PORT = 3010
ALLOWED_HOSTS = {f"127.0.0.1:{LOCAL_PORT}", f"localhost:{LOCAL_PORT}"}
NO_BROWSER = "--no-browser" in sys.argv

ssh_client = None
transport = None
transport_lock = threading.Lock()
last_connect_attempt = 0.0
httpd_instance = None
shutdown_requested = threading.Event()


def load_local_secrets():
    merged = {}
    for path in (ADOMATIC_SECRETS, SPOTPULS_SECRETS):
        try:
            with open(path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
                if isinstance(data, dict):
                    merged.update({k: v for k, v in data.items() if v not in (None, "")})
        except Exception:
            pass
    return merged


LOCAL_SECRETS = load_local_secrets()
SERVER_IP = os.environ.get("SPOTPULS_SERVER_IP") or LOCAL_SECRETS.get("server_ip") or LOCAL_SECRETS.get("ssh_host") or "2.29.104.72"
SSH_PORT = int(os.environ.get("SPOTPULS_SSH_PORT") or LOCAL_SECRETS.get("ssh_port") or 22)
SSH_USER = os.environ.get("SPOTPULS_SSH_USER") or LOCAL_SECRETS.get("ssh_user") or "root"
SSH_KEY_PATH = os.environ.get("SPOTPULS_SSH_KEY_PATH") or LOCAL_SECRETS.get("ssh_key_path") or ""
SSH_PASS = os.environ.get("SPOTPULS_SSH_PASS") or LOCAL_SECRETS.get("ssh_pass") or ""


def close_current_ssh():
    global ssh_client, transport
    try:
        if transport is not None:
            transport.close()
    except Exception:
        pass
    try:
        if ssh_client is not None:
            ssh_client.close()
    except Exception:
        pass
    transport = None
    ssh_client = None


def connect():
    global ssh_client, transport, last_connect_attempt
    close_current_ssh()
    sec = load_local_secrets()
    key_path = os.environ.get("SPOTPULS_SSH_KEY_PATH") or sec.get("ssh_key_path") or SSH_KEY_PATH
    password = os.environ.get("SPOTPULS_SSH_PASS") or sec.get("ssh_pass") or SSH_PASS
    if not key_path and not password:
        password = getpass.getpass(f"SSH password for {SSH_USER}@{SERVER_IP}: ")

    last_err = None
    for attempt in range(1, 5):
        now = time.time()
        elapsed = now - last_connect_attempt
        if elapsed < 2.0 and last_connect_attempt > 0:
            time.sleep(2.0 - elapsed)
        last_connect_attempt = time.time()

        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        kwargs = {
            "hostname": SERVER_IP,
            "port": SSH_PORT,
            "username": SSH_USER,
            "timeout": 15,
            "banner_timeout": 20,
            "auth_timeout": 20,
        }
        if key_path and os.path.exists(key_path):
            kwargs["key_filename"] = key_path
        else:
            kwargs["password"] = password
        try:
            client.connect(**kwargs)
            ssh_client = client
            transport = client.get_transport()
            if transport:
                transport.set_keepalive(25)
            return client
        except Exception as exc:
            last_err = exc
            try:
                client.close()
            except Exception:
                pass
            if attempt < 4:
                time.sleep(2 * attempt)
    raise RuntimeError(f"SSH connection failed: {last_err}")


def open_api_channel():
    global transport
    with transport_lock:
        if transport is None or not transport.is_active():
            connect()
        try:
            return transport.open_channel("direct-tcpip", ("127.0.0.1", REMOTE_API_PORT), ("127.0.0.1", 0))
        except Exception:
            connect()
            return transport.open_channel("direct-tcpip", ("127.0.0.1", REMOTE_API_PORT), ("127.0.0.1", 0))


def forward_to_api(raw_request: bytes) -> bytes:
    chan = open_api_channel()
    chan.settimeout(30)
    chan.sendall(raw_request)
    chunks = []
    while True:
        try:
            data = chan.recv(65536)
        except socket.timeout:
            break
        if not data:
            break
        chunks.append(data)
    try:
        chan.close()
    except Exception:
        pass
    return b"".join(chunks)


class ReusableThreadingHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True


class Handler(BaseHTTPRequestHandler):
    server_version = "SpotpulsApiAdmin/1.0"

    def log_message(self, fmt, *args):
        try:
            if sys.stderr is not None:
                sys.stderr.write("[spotpuls-admin] " + (fmt % args) + "\n")
                sys.stderr.flush()
        except Exception:
            pass

    def _host_ok(self):
        return (self.headers.get("Host") or "").lower() in ALLOWED_HOSTS

    def _send_text(self, code, body, ctype="text/plain; charset=utf-8"):
        data = body.encode("utf-8") if isinstance(body, str) else body
        try:
            self.send_response(code)
            self.send_header("Content-Type", ctype)
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)
        except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
            pass

    def _proxy(self):
        clean_path = self.path.split("?", 1)[0]
        if not (clean_path == "/health" or clean_path.startswith("/admin/")):
            return self._send_text(404, "Not found")
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length else b""
        lines = [
            f"{self.command} {self.path} HTTP/1.1",
            f"Host: 127.0.0.1:{REMOTE_API_PORT}",
            "Connection: close",
        ]
        for name in ("Content-Type", "Accept"):
            val = self.headers.get(name)
            if val:
                lines.append(f"{name}: {val}")
        if body:
            lines.append(f"Content-Length: {len(body)}")
        raw = ("\r\n".join(lines) + "\r\n\r\n").encode("utf-8") + body
        try:
            resp = forward_to_api(raw)
        except Exception as exc:
            return self._send_text(502, json.dumps({"error": f"Tunnel error: {exc}"}), "application/json; charset=utf-8")
        self.close_connection = True
        try:
            self.wfile.write(resp)
        except (BrokenPipeError, ConnectionAbortedError, ConnectionResetError):
            pass

    def do_GET(self):
        if not self._host_ok():
            return self._send_text(403, "Forbidden")
        clean_path = self.path.split("?", 1)[0]
        if clean_path in ("/", "/admin.html", "/index.html"):
            try:
                with open(ADMIN_HTML, "rb") as fh:
                    return self._send_text(200, fh.read(), "text/html; charset=utf-8")
            except OSError:
                return self._send_text(500, "admin.html not found")
        if clean_path == "/__local_shutdown":
            shutdown_requested.set()
            self._send_text(200, '{"shutdown":true}', "application/json; charset=utf-8")
            if httpd_instance is not None:
                threading.Thread(target=httpd_instance.shutdown, daemon=True).start()
            return
        self._proxy()

    def do_POST(self):
        if not self._host_ok():
            return self._send_text(403, "Forbidden")
        self._proxy()


def main():
    global httpd_instance
    print(f"Yhdistetaan SSH-tunnelilla palvelimeen {SERVER_IP}:3010...")
    connect()
    print("SSH-tunneli valmis.")

    httpd_instance = ReusableThreadingHTTPServer(("127.0.0.1", LOCAL_PORT), Handler)
    url = f"http://127.0.0.1:{LOCAL_PORT}/"
    print(f"Spotpuls API Admin kaynnissa: {url} (Ctrl+C sulkee)")
    if not NO_BROWSER:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()

    try:
        httpd_instance.serve_forever()
    except KeyboardInterrupt:
        print("\nSuljetaan Spotpuls API Admin...")
    finally:
        try:
            httpd_instance.server_close()
        except Exception:
            pass
        close_current_ssh()


if __name__ == "__main__":
    main()
