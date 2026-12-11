import tkinter as tk
from tkinter import ttk, messagebox
import random

BG="#eef3f8"; NAVY="#142b4a"; BLUE="#2563a6"; TEAL="#0f8b8d"; WHITE="#ffffff"; MUTED="#64748b"

class App:
    def __init__(self,root):
        self.root=root; root.title("Chapter 4 | MPI Result Distribution"); root.geometry("1080x730"); root.minsize(880,620); root.configure(bg=BG); self.build()
    def build(self):
        h=tk.Frame(self.root,bg=NAVY,padx=26,pady=20); h.pack(fill="x")
        tk.Label(h,text="UNIVERSITY RESULT DISTRIBUTION",font=("Segoe UI",20,"bold"),fg=WHITE,bg=NAVY).pack(anchor="w")
        tk.Label(h,text="Chapter 4 • Message Passing Interface (MPI)",fg="#c9d9ec",bg=NAVY).pack(anchor="w",pady=(5,0))
        body=tk.Frame(self.root,bg=BG,padx=22,pady=18); body.pack(fill="both",expand=True)
        controls=tk.Frame(body,bg=WHITE,padx=18,pady=16); controls.pack(fill="x")
        tk.Label(controls,text="Collective communication simulator",font=("Segoe UI",13,"bold"),bg=WHITE,fg=NAVY).grid(row=0,column=0,columnspan=4,sticky="w",pady=(0,10))
        tk.Label(controls,text="Input values (comma separated)",bg=WHITE,fg=MUTED).grid(row=1,column=0,sticky="w")
        self.values=tk.StringVar(value="10, 20, 30, 40"); ttk.Entry(controls,textvariable=self.values,width=32).grid(row=2,column=0,pady=6)
        tk.Label(controls,text="Processes",bg=WHITE,fg=MUTED).grid(row=1,column=1,sticky="w",padx=12)
        self.count=tk.StringVar(value="4"); ttk.Entry(controls,textvariable=self.count,width=8).grid(row=2,column=1,padx=12)
        tk.Button(controls,text="Run scatter → compute → gather",command=self.run,bg=BLUE,fg=WHITE,relief="flat",padx=15,pady=10).grid(row=2,column=2,padx=8)
        tk.Button(controls,text="Broadcast demo",command=self.broadcast,bg=TEAL,fg=WHITE,relief="flat",padx=15,pady=10).grid(row=2,column=3,padx=8)
        self.banner=tk.Label(body,text="Choose a dataset and process count.",bg=BG,fg=MUTED,font=("Segoe UI",10)); self.banner.pack(anchor="w",pady=12)
        mid=tk.Frame(body,bg=BG); mid.pack(fill="both",expand=True)
        left=tk.Frame(mid,bg=WHITE,padx=14,pady=12); left.pack(side="left",fill="both",expand=True,padx=(0,10))
        tk.Label(left,text="Process ranks and results",font=("Segoe UI",12,"bold"),bg=WHITE,fg=NAVY).pack(anchor="w",pady=(0,8))
        self.table=ttk.Treeview(left,columns=("rank","received","operation","result"),show="headings")
        for c,w in [("rank",70),("received",110),("operation",130),("result",110)]: self.table.heading(c,text=c.title()); self.table.column(c,width=w,anchor="center")
        self.table.pack(fill="both",expand=True)
        right=tk.Frame(mid,bg=WHITE,padx=16,pady=14,width=300); right.pack(side="right",fill="y")
        tk.Label(right,text="MPI concepts",font=("Segoe UI",12,"bold"),bg=WHITE,fg=NAVY).pack(anchor="w")
        for title,desc in [("Rank / Size","Rank identifies a process; size is the number of processes in a communicator."),("Send / Recv","Point-to-point communication between a sender and receiver."),("Bcast","Root sends the same value to all processes."),("Scatter / Gather","Scatter distributes different chunks; gather collects results at the root."),("Reduce / Barrier","Reduce combines values; barrier synchronizes progress.")]:
            tk.Label(right,text=title,font=("Segoe UI",10,"bold"),bg=WHITE,fg=BLUE).pack(anchor="w",pady=(11,0))
            tk.Label(right,text=desc,wraplength=260,justify="left",bg=WHITE,fg=MUTED).pack(anchor="w")
        tk.Label(body,text="This GUI is a local MPI-behaviour simulator. Actual multi-process MPI code is supplied as mpi_scatter_gather.py.",bg=BG,fg=MUTED).pack(anchor="w",pady=(10,0))
    def run(self):
        try:
            vals=[int(x.strip()) for x in self.values.get().split(",") if x.strip()]
            n=int(self.count.get())
        except ValueError: messagebox.showerror("Invalid input","Use comma-separated integers and a whole process count."); return
        if n<1 or n>16 or len(vals)!=n: messagebox.showerror("Input mismatch",f"Enter exactly {n} values (process count 1–16)."); return
        for row in self.table.get_children(): self.table.delete(row)
        result=[]
        for rank,value in enumerate(vals):
            doubled=value*2; result.append(doubled); self.table.insert("","end",values=(rank,value,"multiply × 2",doubled))
        self.banner.config(text=f"Scatter sent one value to each rank. Gather at root (rank 0): {result}")
    def broadcast(self):
        try: value=int(self.values.get().split(",")[0].strip()); n=int(self.count.get())
        except ValueError: messagebox.showerror("Invalid input","Enter a valid first integer and process count."); return
        for row in self.table.get_children(): self.table.delete(row)
        for rank in range(n): self.table.insert("","end",values=(rank,value,"broadcast",value))
        self.banner.config(text=f"Root broadcast {value}; all {n} ranks received the same value.")
if __name__=="__main__":
    root=tk.Tk(); App(root); root.mainloop()
