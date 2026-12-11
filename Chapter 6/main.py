import tkinter as tk
from tkinter import ttk, messagebox
import socket, threading, json, time
from queue import Queue, Empty

BG="#eef3f8"; NAVY="#142b4a"; BLUE="#2563a6"; TEAL="#0f8b8d"; WHITE="#ffffff"; MUTED="#64748b"

class App:
    def __init__(self,root):
        self.root=root; root.title("Chapter 6 | Distributed Service Console"); root.geometry("1120x760"); root.minsize(900,650); root.configure(bg=BG)
        self.server=None; self.server_thread=None; self.clients=0; self.q=Queue(); self.build(); self.poll()
    def build(self):
        h=tk.Frame(self.root,bg=NAVY,padx=26,pady=20); h.pack(fill="x")
        tk.Label(h,text="DISTRIBUTED SERVICE CONSOLE",font=("Segoe UI",21,"bold"),fg=WHITE,bg=NAVY).pack(anchor="w")
        tk.Label(h,text="Chapter 6 • Client-server systems, TCP sockets and distributed Python",fg="#c9d9ec",bg=NAVY).pack(anchor="w",pady=(5,0))
        body=tk.Frame(self.root,bg=BG,padx=22,pady=18); body.pack(fill="both",expand=True)
        top=tk.Frame(body,bg=WHITE,padx=18,pady=16); top.pack(fill="x")
        tk.Label(top,text="Local TCP server",font=("Segoe UI",13,"bold"),bg=WHITE,fg=NAVY).grid(row=0,column=0,columnspan=4,sticky="w",pady=(0,10))
        tk.Label(top,text="Host",bg=WHITE,fg=MUTED).grid(row=1,column=0,sticky="w")
        self.host=tk.StringVar(value="127.0.0.1"); ttk.Entry(top,textvariable=self.host,width=18).grid(row=2,column=0,pady=6)
        tk.Label(top,text="Port",bg=WHITE,fg=MUTED).grid(row=1,column=1,sticky="w",padx=12)
        self.port=tk.StringVar(value="5055"); ttk.Entry(top,textvariable=self.port,width=9).grid(row=2,column=1,padx=12)
        tk.Button(top,text="Start server",command=self.start_server,bg=BLUE,fg=WHITE,relief="flat",padx=18,pady=10).grid(row=2,column=2,padx=6)
        tk.Button(top,text="Send test request",command=self.send_test,bg=TEAL,fg=WHITE,relief="flat",padx=18,pady=10).grid(row=2,column=3,padx=6)
        self.state=tk.Label(body,text="Server stopped",bg=BG,fg=MUTED); self.state.pack(anchor="w",pady=10)
        mid=tk.Frame(body,bg=BG); mid.pack(fill="both",expand=True)
        left=tk.Frame(mid,bg=WHITE,padx=14,pady=12); left.pack(side="left",fill="both",expand=True,padx=(0,10))
        tk.Label(left,text="Server activity",font=("Segoe UI",12,"bold"),bg=WHITE,fg=NAVY).pack(anchor="w",pady=(0,8))
        self.log=tk.Text(left,height=18,wrap="word",font=("Consolas",10),bg="#f8fafc",fg=NAVY,relief="flat"); self.log.pack(fill="both",expand=True)
        right=tk.Frame(mid,bg=WHITE,padx=16,pady=14,width=300); right.pack(side="right",fill="y")
        tk.Label(right,text="Distributed concepts",font=("Segoe UI",12,"bold"),bg=WHITE,fg=NAVY).pack(anchor="w")
        for title,desc in [("Distributed system","Independent computers/processes cooperate by exchanging messages."),("Client-server","Client initiates a request; server listens and responds."),("TCP/IP","IP routes packets; TCP provides reliable, ordered byte-stream delivery."),("Address + port","IP/hostname identifies the machine; port identifies the application endpoint."),("Multi-tier design","Presentation, business logic, and data layers separate responsibilities."),("Celery / Pyro4","Lecture frameworks: distributed task queues and remote method invocation.")]:
            tk.Label(right,text=title,font=("Segoe UI",10,"bold"),bg=WHITE,fg=BLUE).pack(anchor="w",pady=(10,0))
            tk.Label(right,text=desc,wraplength=260,justify="left",bg=WHITE,fg=MUTED).pack(anchor="w")
        tk.Label(body,text="The demo binds to loopback (127.0.0.1) and is intended for local learning, not public network deployment.",bg=BG,fg=MUTED).pack(anchor="w",pady=(10,0))
    def logline(self,msg): self.q.put(msg)
    def start_server(self):
        if self.server:return
        try: port=int(self.port.get())
        except ValueError:messagebox.showerror("Invalid port","Enter a valid port number.");return
        if not 1024<=port<=65535:messagebox.showerror("Invalid port","Choose a port from 1024 to 65535.");return
        host=self.host.get().strip()
        if host not in ("127.0.0.1","localhost"):messagebox.showerror("Safety","For this teaching demo, use 127.0.0.1 only.");return
        try:
            s=socket.socket(socket.AF_INET,socket.SOCK_STREAM); s.setsockopt(socket.SOL_SOCKET,socket.SO_REUSEADDR,1); s.bind((host,port)); s.listen(5); s.settimeout(.5); self.server=s
        except OSError as e:messagebox.showerror("Server error",str(e));return
        self.state.config(text=f"Listening on {host}:{port}",fg=TEAL); self.logline(f"SERVER listening on {host}:{port}")
        self.server_thread=threading.Thread(target=self.accept_loop,daemon=True); self.server_thread.start()
    def accept_loop(self):
        while self.server:
            try: conn,addr=self.server.accept()
            except socket.timeout:continue
            except OSError:break
            threading.Thread(target=self.handle_client,args=(conn,addr),daemon=True).start()
    def handle_client(self,conn,addr):
        with conn:
            try:
                raw=conn.recv(4096)
                request=json.loads(raw.decode("utf-8"))
                self.logline(f"REQUEST from {addr}: {request}")
                response={"ok":True,"server_time":time.strftime("%Y-%m-%d %H:%M:%S"),"message":f"Request received: {request.get('task','(no task)')}"}
                conn.sendall(json.dumps(response).encode("utf-8"))
                self.logline(f"RESPONSE to {addr}: {response}")
            except Exception as e:self.logline(f"CLIENT ERROR: {e}")
    def send_test(self):
        if not self.server:messagebox.showinfo("Start server","Start the local server first.");return
        try:
            with socket.create_connection((self.host.get(),int(self.port.get())),timeout=3) as c:
                c.sendall(json.dumps({"task":"calculate-demo-status","client":"GUI test client"}).encode("utf-8"))
                response=c.recv(4096).decode("utf-8")
            self.logline("CLIENT received: "+response)
        except OSError as e:messagebox.showerror("Client error",str(e))
    def poll(self):
        try:
            while True:self.log.insert("end",self.q.get_nowait()+"\n"); self.log.see("end")
        except Empty:pass
        self.root.after(100,self.poll)
    def close(self):
        if self.server:
            try:self.server.close()
            except OSError:pass
            self.server=None
        self.root.destroy()
if __name__=="__main__":
    root=tk.Tk(); app=App(root); root.protocol("WM_DELETE_WINDOW",app.close); root.mainloop()
