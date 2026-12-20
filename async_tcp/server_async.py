"""Event-loop based asynchronous Echo server."""
from __future__ import annotations
import argparse, asyncio, time
async def handle_client(reader: asyncio.StreamReader, writer: asyncio.StreamWriter) -> None:
    try:
        while raw := await reader.readline():
            message=raw.decode("utf-8").rstrip("\n")
            writer.write(f"ECHO: {message} [t={time.time():.6f}]\n".encode()); await writer.drain()
    except (ConnectionError, asyncio.IncompleteReadError): pass
    finally:
        writer.close(); await writer.wait_closed()
async def serve(host="127.0.0.1", port=9877):
    server=await asyncio.start_server(handle_client,host,port,limit=65536)
    print(f"asyncio server listening on {host}:{port}",flush=True)
    async with server: await server.serve_forever()
if __name__ == "__main__":
    p=argparse.ArgumentParser(); p.add_argument("--host",default="127.0.0.1"); p.add_argument("--port",type=int,default=9877); a=p.parse_args()
    try: asyncio.run(serve(a.host,a.port))
    except KeyboardInterrupt: pass
