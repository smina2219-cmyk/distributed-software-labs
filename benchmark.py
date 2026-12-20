"""Reproducible benchmark for the three required communication models."""
from __future__ import annotations
import asyncio,csv,json,subprocess,sys,time
from pathlib import Path
import matplotlib.pyplot as plt
from tcp.client_tcp import measure as tcp_measure
from async_tcp.client_async import measure as async_measure,measure_clients
from grpc_echo.client_grpc import measure as grpc_measure
ROOT=Path(__file__).parent; OUT=ROOT/'graphs'; COUNTS=[10,100,1000]
def start(script,port): return subprocess.Popen([sys.executable,str(ROOT/script),'--port',str(port)],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
def stop(p):
 p.terminate()
 try: p.wait(timeout=3)
 except subprocess.TimeoutExpired: p.kill()
async def main():
 OUT.mkdir(exist_ok=True); ps=[start('tcp/server_tcp.py',9876),start('async_tcp/server_async.py',9877),start('grpc_echo/server_grpc.py',9878)]; time.sleep(1)
 try:
  rows=[]
  for name,fn in [('TCP',lambda n:asyncio.to_thread(tcp_measure,'127.0.0.1',9876,n)),('asyncio',lambda n:async_measure('127.0.0.1',9877,n)),('gRPC',lambda n:grpc_measure('127.0.0.1',9878,n))]:
   for n in COUNTS:
    row=await fn(n); row.update(server=name,messages=n); rows.append(row); print(row,flush=True)
  c500=await measure_clients('127.0.0.1',9877,500); (OUT/'async_500_clients.json').write_text(json.dumps(c500,indent=2),encoding='utf-8'); print('async_500_clients',c500,flush=True)
  fields=['server','messages','avg_rtt_ms','min_rtt_ms','max_rtt_ms','p95_rtt_ms','throughput_msg_s','elapsed_ms']
  with (OUT/'results.csv').open('w',newline='',encoding='utf-8') as f: w=csv.DictWriter(f,fieldnames=fields); w.writeheader(); w.writerows(rows)
  for field,file,title,ylabel in [('avg_rtt_ms','rtt.png','Average RTT (lower is better)','ms'),('throughput_msg_s','throughput.png','Throughput (higher is better)','messages/s')]:
   plt.figure(figsize=(8,5))
   for name in ['TCP','asyncio','gRPC']:
    r=[x for x in rows if x['server']==name]; plt.plot([x['messages'] for x in r],[x[field] for x in r],marker='o',label=name)
   plt.xscale('log'); plt.xticks(COUNTS,COUNTS); plt.xlabel('Messages'); plt.ylabel(ylabel); plt.title(title); plt.grid(alpha=.3); plt.legend(); plt.tight_layout(); plt.savefig(OUT/file,dpi=160); plt.close()
 finally:
  for p in ps: stop(p)
if __name__=='__main__': asyncio.run(main())
