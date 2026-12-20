"""TCP client and reusable measurement helpers."""
from __future__ import annotations
import argparse, math, socket, time
from statistics import mean
from typing import Any
def percentile(values: list[float], q: float = 0.95) -> float:
    ordered = sorted(values)
    return ordered[max(0, math.ceil(q * len(ordered)) - 1)]
def measure(host: str, port: int, count: int) -> dict[str, Any]:
    rtts=[]; started=time.perf_counter()
    with socket.create_connection((host, port), timeout=5) as sock:
        reader=sock.makefile("rb")
        for index in range(count):
            sent=time.perf_counter(); sock.sendall(f"Hello {index}\n".encode())
            response=reader.readline().decode("utf-8"); received=time.perf_counter()
            if not response.startswith(f"ECHO: Hello {index} "): raise AssertionError(response)
            rtts.append((received-sent)*1000)
    elapsed=time.perf_counter()-started
    return {"avg_rtt_ms":mean(rtts),"min_rtt_ms":min(rtts),"max_rtt_ms":max(rtts),"p95_rtt_ms":percentile(rtts),"throughput_msg_s":count/elapsed,"elapsed_ms":elapsed*1000,"messages":count}
if __name__ == "__main__":
    p=argparse.ArgumentParser(); p.add_argument("-n","--messages",type=int,default=100); p.add_argument("--host",default="127.0.0.1"); p.add_argument("--port",type=int,default=9876); a=p.parse_args(); print(measure(a.host,a.port,a.messages))
