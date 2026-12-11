# Chapter 5 — Async Service Monitor

## Real-world problem
A service dashboard needs to track many client requests that spend time waiting for database or network responses. Blocking one request at a time wastes the application's waiting time.

## Concepts demonstrated
- Sequential, parallel, and asynchronous execution models.
- Blocking vs non-blocking request flow.
- Coroutines using `async` / `await`.
- Event-loop scheduling and cooperative concurrency.
- `asyncio.create_task()` and gathering results.
- TaskGroup as a structured way to manage related tasks.
- Futures as placeholders for results not ready yet.
- `concurrent.futures`: ThreadPoolExecutor for I/O-bound work and ProcessPoolExecutor for CPU-bound work.

## Run
```powershell
python main.py
```
Uses only the Python standard library. A background thread runs the asyncio event loop so Tkinter's GUI event loop stays responsive.

## Experiment
Run 5, 12, and 30 requests. Their simulated wait periods overlap, so the total duration is closer to the longest wait than the sum of all waits.

## Important distinction
Async concurrency is not the same as CPU parallelism. This example models I/O-bound waiting and does not claim that one Python coroutine executes CPU work on multiple cores.
