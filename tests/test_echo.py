from __future__ import annotations
import asyncio,subprocess,sys,time,socket
from pathlib import Path
import pytest
ROOT=Path(__file__).parents[1]
def wait_port(port):
    for _ in range(60):
        try:
            with socket.create_connection(('127.0.0.1',port),timeout=.1): return
        except OSError: time.sleep(.05)
    raise RuntimeError(port)
@pytest.fixture(scope='module')
def servers():
    ps=[]
    for script,port in [('tcp/server_tcp.py',9876),('async_tcp/server_async.py',9877),('grpc_echo/server_grpc.py',9878)]:
        p=subprocess.Popen([sys.executable,str(ROOT/script),'--port',str(port)],cwd=ROOT,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL); ps.append(p); wait_port(port)
    yield ps
    for p in ps: p.terminate(); p.wait(timeout=3)
def test_tcp(servers):
    from tcp.client_tcp import measure
    assert measure('127.0.0.1',9876,10)['messages']==10
def test_async(servers):
    from async_tcp.client_async import measure
    assert asyncio.run(measure('127.0.0.1',9877,10))['messages']==10
def test_async_500_clients(servers):
    from async_tcp.client_async import measure_clients
    assert asyncio.run(measure_clients('127.0.0.1',9877,500))['clients']==500
def test_grpc_stream(servers):
    from grpc_echo.client_grpc import measure
    assert asyncio.run(measure('127.0.0.1',9878,100))['messages']==100
