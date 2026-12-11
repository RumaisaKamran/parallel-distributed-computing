# Chapter 2 — Smart Order Desk

## Real-world problem
A small online shop receives customer orders at the same time. The application simulates concurrent order handling while protecting shared inventory.

## Concepts demonstrated
- **Thread:** each order is handled by a separate worker thread.
- **Thread states:** workers are created, scheduled, run, and finish; the GUI shows the batch state.
- **Lock:** protects the shared stock value so two workers cannot reserve the same final item.
- **Semaphore:** described as a way to limit access to a restricted resource (the app's stock-room concept).
- **Queue:** worker results are passed safely to the Tkinter main thread; only the main thread updates widgets.
- **Event:** explained as a signalling primitive for coordinating worker shutdown/continuation.

## Run
```powershell
python main.py
```
Uses only the Python standard library. No installation required.

## How to experiment
1. Run 12 orders and watch worker names and accepted/rejected outcomes.
2. Run 30 orders. The stock counter never becomes negative because updates use a lock.
3. Reset and run a smaller batch.

## Learning outcome
The demo illustrates why shared data needs synchronization. Threads are useful for overlapping waiting work, while CPU-bound Python threads may not scale linearly because of interpreter/runtime constraints.

Educational simulation; it does not connect to a real shop or payment system.
