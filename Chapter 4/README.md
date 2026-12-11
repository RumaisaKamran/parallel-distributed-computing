# Chapter 4 — University Result Distribution

## Real-world problem
A university divides independent result-processing values among worker processes, computes each value, and collects the results at a coordinator.

## Concepts demonstrated
- MPI and the distributed-memory model.
- `COMM_WORLD`, communicator size, and process rank.
- Point-to-point communication: `send()` / `recv()` concepts.
- Collective communication: broadcast, scatter, gather, all-to-all, reduce, and barrier.
- SPMD: all ranks execute the same program while rank-based logic can differ.
- Deadlock awareness and communication overhead.

## GUI simulator
```powershell
python main.py
```
The Tkinter GUI demonstrates scatter → local computation → gather and broadcast. It is explicitly a simulator, not an MPI runtime.

## Actual MPI program (optional)
The folder also includes `mpi_scatter_gather.py`.
1. Install a compatible MPI implementation for Windows (for example, Microsoft MPI) and `mpi4py`.
2. Install the Python package:
```powershell
python -m pip install mpi4py
```
3. Launch exactly four processes:
```powershell
mpiexec -n 4 python mpi_scatter_gather.py
```
Expected root output: `[20, 40, 60, 80]`.

If MPI is not installed/configured, the GUI simulator still runs without extra packages.
