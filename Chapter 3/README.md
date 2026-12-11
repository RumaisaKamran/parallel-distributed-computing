# Chapter 3 — E-commerce Process Lab

## Real-world problem
An online store needs to calculate delivery priority scores for many orders. This CPU-oriented workload is compared using sequential execution and multiple worker processes.

## Concepts demonstrated
- Independent processes and their separate memory spaces.
- `Process`, `start()` and `join()` lifecycle concepts.
- Process pools and `Pool.map()` for data parallelism.
- IPC concepts: `multiprocessing.Queue` and `Pipe`.
- Shared values and locks for safe shared-counter updates.
- Worker count, process-creation overhead, and measured speedup.

## Run
```powershell
python main.py
```
Uses only the Python standard library. On Windows, the `if __name__ == "__main__"` guard and `freeze_support()` are included.

## Experiment
Try 20, 120, 600, and 1200 orders. Compare sequential time, process-pool time, and speedup. Small jobs may be slower in parallel because process startup and communication have overhead.

## Notes
The delivery priority formula and records are synthetic teaching data. The GUI displays up to 250 rows while processing the selected workload.
