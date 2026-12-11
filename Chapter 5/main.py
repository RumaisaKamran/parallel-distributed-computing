import tkinter as tk
from tkinter import ttk
import asyncio, time, random, threading
from queue import Queue, Empty

BG="#eef3f8"; NAVY="#142b4a"; BLUE="#2563a6"; TEAL="#0f8b8d"; WHITE="#ffffff"; MUTED="#64748b"

async def service_request(request_id, delay):
    await asyncio.sleep(delay)  # simulates network/database waiting
    return (request_id, round(delay,2), "Completed")

async def run_batch(count):
    tasks=[asyncio.create_task(service_request(i,random.uniform(.3,1.8))) for i in range(1,count+1)]
    return await asyncio.gather(*tasks)

class App:
    def __init__(self,root):
        self.root=root; root.title("Chapter 5 | Async Service Monitor"); root.geometry("1080x730"); root.minsize(880,620); root.configure(bg=BG); self.q=Queue(); self.busy=False; self.build(); self.poll()
    def build(self):
        h=tk.Frame(self.root,bg=NAVY,padx=26,pady=20); h.pack(fill="x")
        tk.Label(h,text="ASYNC SERVICE MONITOR",font=("Segoe UI",21,"bold"),fg=WHITE,bg=NAVY).pack(anchor="w")
        tk.Label(h,text="Chapter 5 • asyncio, coroutines, tasks and futures",fg="#c9d9ec",bg=NAVY).pack(anchor="w",pady=(5,0))
        body=tk.Frame(self.root,bg=BG,padx=22,pady=18); body.pack(fill="both",expand=True)
        top=tk.Frame(body,bg=WHITE,padx=18,pady=16); top.pack(fill="x")
        tk.Label(top,text="Simulate simultaneous client requests",font=("Segoe UI",13,"bold"),bg=WHITE,fg=NAVY).grid(row=0,column=0,columnspan=3,sticky="w",pady=(0,10))
        tk.Label(top,text="Requests",bg=WHITE,fg=MUTED).grid(row=1,column=0,sticky="w")
        self.n=tk.StringVar(value="12"); ttk.Entry(top,textvariable=self.n,width=10).grid(row=2,column=0,pady=6)
        self.go=tk.Button(top,text="Start async batch",command=self.start,bg=BLUE,fg=WHITE,relief="flat",padx=18,pady=10); self.go.grid(row=2,column=1,padx=12)
        self.state=tk.Label(top,text="READY",bg=WHITE,fg=TEAL,font=("Segoe UI",11,"bold")); self.state.grid(row=2,column=2,padx=15)
        self.summary=tk.Label(body,text="Requests wait on simulated I/O without blocking the event loop.",bg=BG,fg=MUTED); self.summary.pack(anchor="w",pady=12)
        mid=tk.Frame(body,bg=BG); mid.pack(fill="both",expand=True)
        left=tk.Frame(mid,bg=WHITE,padx=14,pady=12); left.pack(side="left",fill="both",expand=True,padx=(0,10))
        tk.Label(left,text="Request completion",font=("Segoe UI",12,"bold"),bg=WHITE,fg=NAVY).pack(anchor="w",pady=(0,8))
        self.table=ttk.Treeview(left,columns=("id","wait","status"),show="headings")
        for c,w in [("id",100),("wait",130),("status",180)]: self.table.heading(c,text=c.title()); self.table.column(c,width=w,anchor="center")
        self.table.pack(fill="both",expand=True)
        right=tk.Frame(mid,bg=WHITE,padx=16,pady=14,width=300); right.pack(side="right",fill="y")
        tk.Label(right,text="Key concepts",font=("Segoe UI",12,"bold"),bg=WHITE,fg=NAVY).pack(anchor="w")
        for title,desc in [("Coroutine","An async function that can pause at await and resume later."),("Event loop","Schedules and coordinates asynchronous operations."),("Task","A scheduled coroutine that can run concurrently with others."),("Future","Represents a result that will become available later."),("TaskGroup","Groups related tasks and manages their completion and errors."),("Executor","ThreadPoolExecutor suits I/O tasks; ProcessPoolExecutor suits CPU-heavy work.")]:
            tk.Label(right,text=title,font=("Segoe UI",10,"bold"),bg=WHITE,fg=BLUE).pack(anchor="w",pady=(10,0))
            tk.Label(right,text=desc,wraplength=260,justify="left",bg=WHITE,fg=MUTED).pack(anchor="w")
        tk.Label(body,text="This app uses a background thread to run asyncio so Tkinter's own event loop remains responsive.",bg=BG,fg=MUTED).pack(anchor="w",pady=(10,0))
    def start(self):
        if self.busy:return
        try:n=int(self.n.get())
        except ValueError:self.summary.config(text="Enter a whole number.");return
        if not 1<=n<=100:self.summary.config(text="Choose between 1 and 100 requests.");return
        self.busy=True; self.go.config(state="disabled"); self.state.config(text="RUNNING",fg=BLUE); self.summary.config(text="Async requests are waiting concurrently…")
        def worker():
            start=time.perf_counter()
            results=asyncio.run(run_batch(n))
            self.q.put((results,time.perf_counter()-start))
        threading.Thread(target=worker,daemon=True).start()
    def poll(self):
        try:
            results,elapsed=self.q.get_nowait()
            for row in self.table.get_children():self.table.delete(row)
            for r in sorted(results):self.table.insert("","end",values=r)
            self.summary.config(text=f"{len(results)} requests completed in {elapsed:.2f}s. Async waiting overlaps; it does not make CPU-heavy code parallel.")
            self.state.config(text="COMPLETE",fg=TEAL); self.go.config(state="normal"); self.busy=False
        except Empty:pass
        self.root.after(100,self.poll)
if __name__=="__main__":
    root=tk.Tk(); App(root); root.mainloop()
