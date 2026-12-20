"""Blocking multithreaded Echo server for laboratory assignment 1."""
from __future__ import annotations
import argparse
import socketserver
import time
class EchoHandler(socketserver.StreamRequestHandler):
    def handle(self) -> None:
        while True:
            raw = self.rfile.readline()
            if not raw:
                return
            message = raw.decode("utf-8").rstrip("\n")
            self.wfile.write(f"ECHO: {message} [t={time.time():.6f}]\n".encode())
            self.wfile.flush()
class ThreadingEchoServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True
    daemon_threads = True
def serve(host: str = "127.0.0.1", port: int = 9876) -> None:
    with ThreadingEchoServer((host, port), EchoHandler) as server:
        print(f"TCP server listening on {host}:{port}", flush=True)
        server.serve_forever(poll_interval=0.2)
if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=9876)
    args = parser.parse_args()
    try: serve(args.host, args.port)
    except KeyboardInterrupt: pass
