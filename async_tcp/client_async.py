"""Asyncio clients for sequential and concurrent measurements."""
from __future__ import annotations
import asyncio,time
from statistics import mean
from typing import Any
from tcp.client_tcp import percentile
async def measure(host,port,count)->dict[str,Any]:
    reader,writer=await asyncio.open_connection(host,port); rtts=[]; started=time.perf_counter()
    try:
        for index in range(count):
            sent=time.perf_counter(); writer.write(f"Hello {index}\n".encode()); await writer.drain(); response=(await reader.readline()).decode(); received=time.perf_counter()
            if not response.startswith(f"ECHO: Hello {index} "): raise AssertionError(response)
            rtts.append((received-sent)*1000)
    finally: writer.close(); await writer.wait_closed()
    elapsed=time.perf_counter()-started
    return {"avg_rtt_ms":mean(rtts),"min_rtt_ms":min(rtts),"max_rtt_ms":max(rtts),"p95_rtt_ms":percentile(rtts),"throughput_msg_s":count/elapsed,"elapsed_ms":elapsed*1000,"messages":count}
async def measure_clients(host,port,clients)->dict[str,Any]:
    barrier=asyncio.Barrier(clients); started=time.perf_counter(); rtts=[]
    async def worker(index):
        reader,writer=await asyncio.open_connection(host,port)
        try:
            await barrier.wait(); sent=time.perf_counter(); writer.write(f"Hello {index}\n".encode()); await writer.drain(); response=(await reader.readline()).decode(); received=time.perf_counter()
            if not response.startswith(f"ECHO: Hello {index} "): raise AssertionError(response)
            rtts.append((received-sent)*1000)
        finally: writer.close(); await writer.wait_closed()
    await asyncio.gather(*(worker(i) for i in range(clients))); elapsed=time.perf_counter()-started
    return {"clients":clients,"avg_rtt_ms":mean(rtts),"min_rtt_ms":min(rtts),"max_rtt_ms":max(rtts),"p95_rtt_ms":percentile(rtts),"elapsed_ms":elapsed*1000,"throughput_msg_s":clients/elapsed}
