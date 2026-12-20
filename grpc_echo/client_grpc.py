"""Bidirectional streaming gRPC client."""
from __future__ import annotations
import argparse,asyncio,time,grpc
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
from statistics import mean
from typing import Any
from tcp.client_tcp import percentile
import echo_pb2,echo_pb2_grpc
async def measure(host,port,count)->dict[str,Any]:
    async with grpc.aio.insecure_channel(f"{host}:{port}") as channel:
        stream=echo_pb2_grpc.EchoServiceStub(channel).Echo(); rtts=[]; started=time.perf_counter()
        for sequence in range(count):
            sent=time.perf_counter(); await stream.write(echo_pb2.EchoRequest(sequence=sequence,message=f"Hello {sequence}")); response=await stream.read(); received=time.perf_counter()
            if response.sequence!=sequence or response.message!=f"ECHO: Hello {sequence}": raise AssertionError(response)
            rtts.append((received-sent)*1000)
        await stream.done_writing(); elapsed=time.perf_counter()-started
    return {"avg_rtt_ms":mean(rtts),"min_rtt_ms":min(rtts),"max_rtt_ms":max(rtts),"p95_rtt_ms":percentile(rtts),"throughput_msg_s":count/elapsed,"elapsed_ms":elapsed*1000,"messages":count}
if __name__ == "__main__":
    p=argparse.ArgumentParser(); p.add_argument("-n","--messages",type=int,default=100); p.add_argument("--host",default="127.0.0.1"); p.add_argument("--port",type=int,default=9878); a=p.parse_args(); print(asyncio.run(measure(a.host,a.port,a.messages)))
