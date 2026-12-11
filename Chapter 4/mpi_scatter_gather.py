"""Actual MPI example: run with mpiexec -n 4 python mpi_scatter_gather.py"""
from mpi4py import MPI

comm = MPI.COMM_WORLD
rank = comm.Get_rank()
size = comm.Get_size()

if size != 4:
    if rank == 0:
        print("Please launch exactly 4 processes: mpiexec -n 4 python mpi_scatter_gather.py")
else:
    data = [10, 20, 30, 40] if rank == 0 else None
    received = comm.scatter(data, root=0)
    result = received * 2
    gathered = comm.gather(result, root=0)
    if rank == 0:
        print("Gathered results:", gathered)  # [20, 40, 60, 80]
