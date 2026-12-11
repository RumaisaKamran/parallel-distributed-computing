import tkinter as tk
from tkinter import ttk, messagebox
from threading import Thread, Lock, Semaphore, Event
from queue import Queue, Empty
from time import perf_counter, sleep
import random

BG="#eef3f8"; NAVY="#142b4a"; BLUE="#2563a6"; TEAL="#0f8b8d"; WHITE="#ffffff"; MUTED="#64748b"

class App:
    def __init__(self, root):
        self.root=root; root.title("Chapter 2 | Smart Order Desk"); root.geometry("1120x760"); root.minsize(900,650); root.configure(bg=BG)
        self.lock=Lock(); self.stock=20; self.log_queue=Queue(); self.running=False
        self.style=ttk.Style(); self.style.theme_use("clam")
        self.style.configure("Treeview", rowheight=30, font=("Segoe UI",10)); self.style.configure("Treeview.Heading",font=("Segoe UI",10,"bold"))
        self.build(); self.poll()
    def build(self):
        header=tk.Frame(self.root,bg=NAVY,padx=26,pady=20); header.pack(fill="x")
        tk.Label(header,text="SMART ORDER DESK",font=("Segoe UI",21,"bold"),fg=WHITE,bg=NAVY).pack(anchor="w")
        tk.Label(header,text="Chapter 2 • Thread-based concepts in a retail order workflow",font=("Segoe UI",10),fg="#c9d9ec",bg=NAVY).pack(anchor="w",pady=(5,0))
        body=tk.Frame(self.root,bg=BG,padx=22,pady=18); body.pack(fill="both",expand=True)
        cards=tk.Frame(body,bg=BG); cards.pack(fill="x")
        self.stock_label=self.metric(cards,"Available stock",str(self.stock),BLUE); self.orders_label=self.metric(cards,"Orders processed","0",TEAL); self.state_label=self.metric(cards,"Worker state","READY","#8056a8")
        panel=tk.Frame(body,bg=WHITE,padx=18,pady=16); panel.pack(fill="x",pady=16)
        tk.Label(panel,text="Run a concurrent order batch",font=("Segoe UI",13,"bold"),bg=WHITE,fg=NAVY).grid(row=0,column=0,columnspan=3,sticky="w",pady=(0,12))
        tk.Label(panel,text="Number of customer orders",bg=WHITE,fg=MUTED).grid(row=1,column=0,sticky="w")
        self.count=tk.StringVar(value="12"); ttk.Entry(panel,textvariable=self.count,width=12).grid(row=2,column=0,sticky="w",pady=6)
        tk.Button(panel,text="Process orders with threads",command=self.start,bg=BLUE,fg=WHITE,relief="flat",padx=16,pady=10).grid(row=2,column=1,padx=12)
        tk.Button(panel,text="Reset stock & log",command=self.reset,bg="#e8eef5",fg=NAVY,relief="flat",padx=16,pady=10).grid(row=2,column=2)
        lower=tk.Frame(body,bg=BG); lower.pack(fill="both",expand=True)
        left=tk.Frame(lower,bg=WHITE,padx=14,pady=12); left.pack(side="left",fill="both",expand=True,padx=(0,10))
        tk.Label(left,text="Order activity",font=("Segoe UI",12,"bold"),bg=WHITE,fg=NAVY).pack(anchor="w",pady=(0,8))
        self.table=ttk.Treeview(left,columns=("order","worker","result"),show="headings")
        for c,w in [("order",100),("worker",150),("result",300)]: self.table.heading(c,text=c.title()); self.table.column(c,width=w,anchor="w")
        self.table.pack(fill="both",expand=True)
        right=tk.Frame(lower,bg=WHITE,padx=16,pady=12,width=280); right.pack(side="right",fill="y")
        tk.Label(right,text="Concepts in action",font=("Segoe UI",12,"bold"),bg=WHITE,fg=NAVY).pack(anchor="w")
        for title,desc in [
            ("Thread","A lightweight execution flow inside this application."),
            ("Lock","Protects the shared stock counter from race conditions."),
            ("Semaphore","Limits the number of workers entering the stock room."),
            ("Queue","Safely transfers worker messages to the GUI."),
            ("Event","Can be used to signal workers to stop or continue.")
        ]:
            tk.Label(right,text=title,font=("Segoe UI",10,"bold"),bg=WHITE,fg=BLUE).pack(anchor="w",pady=(10,0))
            tk.Label(right,text=desc,wraplength=245,justify="left",bg=WHITE,fg=MUTED).pack(anchor="w")
        self.status=tk.Label(body,text="Ready • Each order runs in a worker thread; stock updates are protected.",bg=BG,fg=MUTED,anchor="w"); self.status.pack(fill="x",pady=(10,0))
    def metric(self,parent,title,value,color):
        f=tk.Frame(parent,bg=WHITE,padx=18,pady=14); f.pack(side="left",fill="x",expand=True,padx=(0,10))
        tk.Label(f,text=title,bg=WHITE,fg=MUTED,font=("Segoe UI",9)).pack(anchor="w")
        v=tk.Label(f,text=value,bg=WHITE,fg=color,font=("Segoe UI",20,"bold")); v.pack(anchor="w")
        return v
    def start(self):
        if self.running: return
        try: n=int(self.count.get())
        except ValueError: messagebox.showerror("Invalid input","Enter a whole number."); return
        if not 1<=n<=100: messagebox.showerror("Invalid input","Choose between 1 and 100 orders."); return
        self.running=True; self.state_label.config(text="RUNNING"); self.status.config(text="Workers are processing orders concurrently…")
        def work(i):
            sleep(random.uniform(.15,.65))
            with self.lock:
                if self.stock>0: self.stock-=1; result="Accepted • 1 item reserved"
                else: result="Rejected • Out of stock"
                remaining=self.stock
            self.log_queue.put((i, "Order-Thread-"+str(i), result, remaining))
        def batch():
            threads=[Thread(target=work,args=(i,),name=f"Order-Thread-{i}") for i in range(1,n+1)]
            for t in threads:t.start()
            for t in threads:t.join()
            self.log_queue.put(("DONE","","",None))
        Thread(target=batch,daemon=True).start()
    def poll(self):
        try:
            while True:
                item=self.log_queue.get_nowait()
                if item[0]=="DONE":
                    self.running=False; self.state_label.config(text="READY"); self.status.config(text="Batch complete. Compare accepted and rejected orders in the table.")
                else:
                    i,worker,result,remaining=item; self.table.insert("","end",values=(i,worker,result))
                    self.stock_label.config(text=str(remaining))
                    accepted=sum(1 for row in self.table.get_children() if "Accepted" in self.table.item(row,"values")[2])
                    self.orders_label.config(text=str(len(self.table.get_children())))
        except Empty: pass
        self.root.after(100,self.poll)
    def reset(self):
        if self.running: messagebox.showinfo("Busy","Wait for the current batch to finish."); return
        self.stock=20; self.stock_label.config(text="20"); self.orders_label.config(text="0")
        for row in self.table.get_children(): self.table.delete(row)
        self.status.config(text="Reset complete.")
if __name__=="__main__":
    root=tk.Tk(); App(root); root.mainloop()
