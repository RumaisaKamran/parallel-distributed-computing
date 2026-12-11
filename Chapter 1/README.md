# MediCompute — Hospital Analytics Dashboard (Chapter 1)

A desktop GUI project demonstrating serial, parallel and distributed computing concepts through a fictional hospital patient-report workload.

## Features
- Modern sidebar dashboard with Overview, Patient Explorer, Performance, Scalability, Concepts and Full Report pages.
- Sequential vs parallel processing using `ProcessPoolExecutor`.
- Execution time, speedup and approximate efficiency.
- Scalability experiment using 100, 300 and 600 records.
- Amdahl's Law calculation.
- Three simulated hospital branch nodes.
- HPC vs HTC explanation.
- Fictional patient records and illustrative threshold flags.

## Requirements
- Windows 10/11
- Python 3.10 or newer (Python 3.14 should also work)
- Tkinter (normally included with the standard Windows Python installer)
- No third-party packages required.

## Run in VS Code
1. Extract the ZIP file.
2. Open the extracted `Hospital_Analytics_Premium` folder in VS Code.
3. Open **Terminal → New Terminal**.
4. Confirm Python is available:
   ```powershell
   python --version
   ```
5. Run:
   ```powershell
   python main.py
   ```

If `python` is not recognized but the Python launcher is installed, use:
```powershell
py main.py
```

## Notes
- Run the program from the terminal, not by selecting individual code lines.
- On Windows, the `if __name__ == "__main__"` guard and `multiprocessing.freeze_support()` are included for multiprocessing startup.
- Parallel processing may be slower for small workloads because creating and coordinating worker processes has overhead. This is a valid experimental result.
- Hospital nodes are simulated partitions on one computer, not actual networked machines.
- Patient data and threshold flags are fictional and are not medical diagnosis, treatment guidance or clinical decision support.
