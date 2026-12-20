# LAB 1 — Лабораторная работа №1 — Echo Server

Проект реализует систему Echo тремя способами: блокирующий многопоточный TCP, асинхронный TCP на `asyncio` и двунаправленный потоковый gRPC с Protobuf.

## Установка

```bash
python -m venv .venv
. .venv/bin/activate
pip install -e .
python -m grpc_tools.protoc -I grpc_echo --python_out=grpc_echo --grpc_python_out=grpc_echo grpc_echo/echo.proto
```

## Запуск и проверка

```bash
pytest -q
python benchmark.py
```

`benchmark.py` запускает серверы сам, измеряет 10, 100 и 1000 сообщений для каждого подхода, выполняет отдельный тест на 500 одновременных asyncio-клиентов и сохраняет `graphs/results.csv`, `graphs/async_500_clients.json`, `graphs/rtt.png` и `graphs/throughput.png`.

Порты по умолчанию: TCP — 9876, asyncio — 9877, gRPC — 9878. Серверы можно запускать отдельно:

```bash
python tcp/server_tcp.py
python async_tcp/server_async.py
python grpc_echo/server_grpc.py
```

## Структура проекта

- `tcp/` — blocking multithreaded TCP.
- `async_tcp/` — event-loop TCP и клиент для конкурентного теста.
- `grpc_echo/` — `.proto`, сгенерированный код и bidirectional streaming.
- `tests/` — интеграционные тесты.
- `benchmark.py` — измерения, CSV и графики.
