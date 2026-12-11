# Chapter 6 — Distributed Service Console

## Real-world problem
A central service receives requests from clients. The project demonstrates the basic client-server pattern using a local TCP socket server and a test client.

## Concepts from the lecture
- Parallel vs distributed computing: one powerful system versus multiple independent systems communicating over a network.
- Benefits and costs: shared data, load distribution, concurrent usage, and communication complexity.
- Client-server and multi-tier applications.
- TCP/IP: machine address and application port; TCP connection setup and reliable byte-stream delivery.
- Python `socket` API: `socket()`, `bind()`, `listen()`, `accept()`, `connect()`, `sendall()`, `recv()`, and `close()`.
- Stream (TCP) versus datagram (UDP) sockets.
- Distributed task management with Celery and remote method invocation with Pyro4 are explained as further lecture technologies.

## Run
```powershell
python main.py
```
Uses only the Python standard library. Click **Start server**, then **Send test request**. The GUI shows the client request and server response.

## Architecture
- Presentation tier: Tkinter dashboard.
- Application tier: request handling and response creation.
- Communication tier: TCP socket messages encoded as JSON.

## Safety and scope
The demo binds only to `127.0.0.1` (loopback), so it is for same-computer learning. It is not hardened for public networks and does not implement authentication, encryption, or production-grade message framing. Celery and Pyro4 are discussed but not required to run the app.
