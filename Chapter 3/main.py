import tkinter as tk
from tkinter import ttk, messagebox
from multiprocessing import Pool, cpu_count, freeze_support
from time import perf_counter
import math, random

BG="#eef3f8"; NAVY="#142b4a"; BLUE="#2563a6"; TEAL="#0f8b8d"; WHITE="#ffffff"; MUTED="#64748b"

def score_order(order):
    order_id, amount, distance = order
    # Illustrative CPU work: estimating a delivery priority score.
    value=0.0
    for k in range(1,18000):
        value += math.sqrt(k + amount)
    priority=round((amount*0.7)+(max(0,20-distance)*2)+(value%17),2)
    return (order_id, amount, distance, priority, "EXPRESS" if priority>=100 else "STANDARD")

def sequential(jobs):
    return [score_order(j) for j in jobs]

def parallel(jobs, workers):
    with Pool(processes=workers) as pool:
        return pool.map(score_order,jobs)

class App:
    def __init__(self,root):
        self.root=root; root.title("Chapter 3 | E-commerce Process Lab"); root.geometry("1120x760"); root.minsize(900,650); root.configure(bg=BG)
        self.build()
    def build(self):
        h=tk.Frame(self.root,bg=NAVY,padx=26,pady=20); h.pack(fill="x")
        tk.Label(h,text="E-COMMERCE PROCESS LAB",font=("Segoe UI",21,"bold"),fg=WHITE,bg=NAVY).pack(anchor="w")
        tk.Label(h,text="Chapter 3 • Process-based parallelism and process pools",fg="#c9d9ec",bg=NAVY).pack(anchor="w",pady=(5,0))
        body=tk.Frame(self.root,bg=BG,padx=22,pady=18); body.pack(fill="both",expand=True)
        top=tk.Frame(body,bg=WHITE,padx=18,pady=16); top.pack(fill="x")
        tk.Label(top,text="Order workload",font=("Segoe UI",13,"bold"),bg=WHITE,fg=NAVY).grid(row=0,column=0,columnspan=4,sticky="w",pady=(0,10))
        tk.Label(top,text="Orders",bg=WHITE,fg=MUTED).grid(row=1,column=0,sticky="w")
        self.n=tk.StringVar(value="120"); ttk.Entry(top,textvariable=self.n,width=12).grid(row=2,column=0,pady=6,sticky="w")
        tk.Label(top,text="Worker processes",bg=WHITE,fg=MUTED).grid(row=1,column=1,sticky="w",padx=14)
        self.w=tk.StringVar(value=str(min(4,cpu_count()))); ttk.Entry(top,textvariable=self.w,width=12).grid(row=2,column=1,padx=14,pady=6)
        tk.Button(top,text="Run sequential + parallel",command=self.run,bg=BLUE,fg=WHITE,relief="flat",padx=18,pady=10).grid(row=2,column=2,padx=8)
        self.summary=tk.Label(body,text="Generate a workload to compare one process with a process pool.",bg=BG,fg=MUTED,font=("Segoe UI",10)); self.summary.pack(anchor="w",pady=12)
        mid=tk.Frame(body,bg=BG); mid.pack(fill="both",expand=True)
        left=tk.Frame(mid,bg=WHITE,padx=14,pady=12); left.pack(side="left",fill="both",expand=True,padx=(0,10))
        tk.Label(left,text="Processed orders",font=("Segoe UI",12,"bold"),bg=WHITE,fg=NAVY).pack(anchor="w",pady=(0,8))
        self.table=ttk.Treeview(left,columns=("id","amount","km","score","route"),show="headings")
        for c,wid in [("id",65),("amount",90),("km",70),("score",100),("route",110)]: self.table.heading(c,text=c.title()); self.table.column(c,width=wid,anchor="center")
        self.table.pack(fill="both",expand=True)
        right=tk.Frame(mid,bg=WHITE,padx=16,pady=14,width=290); right.pack(side="right",fill="y")
        tk.Label(right,text="Process concepts",font=("Segoe UI",12,"bold"),bg=WHITE,fg=NAVY).pack(anchor="w")
        for title,desc in [("Process()","Creates an independent process with its own memory space."),("start() / join()","Starts a child process; join() waits for it to finish."),("Pool + map()","Distributes many inputs across worker processes and waits for results."),("Queue / Pipe","IPC options for sending messages between processes."),("Shared Value + Lock","Shared counters need synchronization to avoid lost updates.")]:
            tk.Label(right,text=title,font=("Segoe UI",10,"bold"),bg=WHITE,fg=BLUE).pack(anchor="w",pady=(12,0))
            tk.Label(right,text=desc,wraplength=250,justify="left",bg=WHITE,fg=MUTED).pack(anchor="w")
    def run(self):
        try: n=int(self.n.get()); w=int(self.w.get())
        except ValueError: messagebox.showerror("Invalid input","Enter whole numbers."); return
        if not 1<=n<=3000 or not 1<=w<=cpu_count(): messagebox.showerror("Invalid input",f"Orders: 1–3000. Workers: 1–{cpu_count()}."); return
        jobs=[(i,random.randint(20,500),random.randint(1,35)) for i in range(1,n+1)]
        self.root.config(cursor="watch"); self.root.update_idletasks()
        t=perf_counter(); seq=sequential(jobs); st=perf_counter()-t
        t=perf_counter(); par=parallel(jobs,w); pt=perf_counter()-t
        self.root.config(cursor="")
        for row in self.table.get_children(): self.table.delete(row)
        for r in par[:250]: self.table.insert("","end",values=r)
        speed=st/pt if pt else 0
        self.summary.config(text=f"Sequential: {st:.4f}s     Process pool: {pt:.4f}s     Speedup: {speed:.2f}×     Workers: {w}     Showing up to 250 rows")
if __name__=="__main__":
    freeze_support()
    root=tk.Tk(); App(root); root.mainloop()
