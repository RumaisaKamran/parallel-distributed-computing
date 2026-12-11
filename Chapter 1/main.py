"""
Hospital Analytics Dashboard — Chapter 1
A polished Tkinter desktop GUI demonstrating:
- Sequential vs parallel processing
- Execution time, speedup and efficiency
- Scalability experiments
- Amdahl's Law
- Simulated distributed hospital branches
- HPC vs HTC

Run with: python main.py
No third-party packages required.
Educational simulation using fictional data only. Not for clinical decisions.
"""

import math
import random
import multiprocessing
import tkinter as tk
from tkinter import ttk, messagebox
from concurrent.futures import ProcessPoolExecutor
from threading import Thread
from queue import Queue, Empty
from time import perf_counter


# --------------------------- Processing logic ---------------------------

def create_patient_records(number_of_patients, seed=42):
    rng = random.Random(seed)
    records = []
    for patient_id in range(1, number_of_patients + 1):
        records.append({
            "patient_id": patient_id,
            "age": rng.randint(1, 95),
            "temperature": round(rng.uniform(35.5, 40.0), 1),
            "heart_rate": rng.randint(50, 140),
            "systolic_bp": rng.randint(85, 190),
        })
    return records


def analyze_patient(patient):
    """Illustrative CPU workload and threshold flags; not a diagnosis."""
    calculation = 0.0
    for i in range(1, 3500):
        calculation += math.sqrt(i * patient["heart_rate"] + patient["age"])

    alerts = []
    if patient["temperature"] >= 38.0:
        alerts.append("High temperature")
    if patient["heart_rate"] > 100:
        alerts.append("High heart rate")
    if patient["systolic_bp"] >= 140:
        alerts.append("High systolic BP")

    return {
        "patient_id": patient["patient_id"],
        "age": patient["age"],
        "temperature": patient["temperature"],
        "heart_rate": patient["heart_rate"],
        "systolic_bp": patient["systolic_bp"],
        "risk_score": round(calculation, 2),
        "alerts": alerts or ["No threshold alert"],
    }


def process_sequential(records):
    return [analyze_patient(record) for record in records]


def process_parallel(records, workers):
    with ProcessPoolExecutor(max_workers=workers) as executor:
        return list(executor.map(analyze_patient, records, chunksize=10))


def summarize(results):
    flagged = sum(1 for result in results
                  if result["alerts"] != ["No threshold alert"])
    return len(results), flagged, len(results) - flagged


def amdahl_speedup(serial_fraction, processors):
    return 1 / (serial_fraction + (1 - serial_fraction) / processors)


# ------------------------------- GUI ------------------------------------

class HospitalDashboard:
    COLORS = {
        "navy": "#142B4A",
        "navy2": "#1C3D63",
        "blue": "#3478F6",
        "blue_light": "#EAF1FF",
        "teal": "#12A89D",
        "teal_light": "#E5F7F5",
        "purple": "#8067D8",
        "purple_light": "#F0EDFF",
        "orange": "#E89A3C",
        "orange_light": "#FFF4E5",
        "bg": "#F3F6FB",
        "white": "#FFFFFF",
        "text": "#1D2A3A",
        "muted": "#718096",
        "border": "#E2E8F0",
        "green": "#15966B",
        "red": "#D9534F",
    }

    def __init__(self, root):
        self.root = root
        self.root.title("MediCompute | Hospital Analytics")
        self.root.geometry("1280x820")
        self.root.minsize(1050, 700)
        self.root.configure(bg=self.COLORS["bg"])

        self.events = Queue()
        self.latest_results = []
        self.latest_metrics = None
        self.is_running = False
        self.cpu_total = multiprocessing.cpu_count() or 2

        self._configure_styles()
        self._build_shell()
        self._show_page("Overview")
        self._poll_events()

    def _configure_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure(
            "Treeview", background=self.COLORS["white"],
            foreground=self.COLORS["text"], fieldbackground=self.COLORS["white"],
            rowheight=34, font=("Segoe UI", 9), borderwidth=0
        )
        style.configure(
            "Treeview.Heading", background="#EDF2F8",
            foreground=self.COLORS["navy"], font=("Segoe UI", 9, "bold"),
            padding=(10, 10), relief="flat"
        )
        style.map("Treeview", background=[("selected", "#DCE9FF")],
                  foreground=[("selected", self.COLORS["navy"])])
        style.configure("TCombobox", padding=7, font=("Segoe UI", 10))
        style.configure("Horizontal.TProgressbar", troughcolor="#E7EDF5",
                        background=self.COLORS["teal"], thickness=8)

    def _build_shell(self):
        C = self.COLORS
        shell = tk.Frame(self.root, bg=C["bg"])
        shell.pack(fill="both", expand=True)

        self.sidebar = tk.Frame(shell, bg=C["navy"], width=225)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        brand = tk.Frame(self.sidebar, bg=C["navy"], padx=20, pady=24)
        brand.pack(fill="x")
        tk.Label(brand, text="✚  MEDICOMPUTE", bg=C["navy"], fg="white",
                 font=("Segoe UI", 15, "bold")).pack(anchor="w")
        tk.Label(brand, text="HOSPITAL ANALYTICS SUITE", bg=C["navy"],
                 fg="#AFC4DF", font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(6, 0))

        tk.Label(self.sidebar, text="WORKSPACE", bg=C["navy"], fg="#8099B8",
                 font=("Segoe UI", 8, "bold"), padx=20).pack(anchor="w", pady=(22, 10))

        self.nav_buttons = {}
        pages = [
            ("Overview", "▦", "Overview"),
            ("Patient Explorer", "▤", "Patients"),
            ("Performance", "◷", "Performance"),
            ("Scalability", "⌁", "Scalability"),
            ("Concepts", "◇", "Concepts"),
            ("Full Report", "☰", "Report"),
        ]
        for label, symbol, key in pages:
            button = tk.Button(
                self.sidebar, text=f"   {symbol}    {label}", anchor="w",
                command=lambda p=key: self._show_page(p),
                bg=C["navy"], fg="#D7E3F2", activebackground=C["navy2"],
                activeforeground="white", relief="flat", bd=0,
                font=("Segoe UI", 10), padx=14, pady=13, cursor="hand2"
            )
            button.pack(fill="x", padx=10, pady=2)
            self.nav_buttons[key] = button

        spacer = tk.Frame(self.sidebar, bg=C["navy"])
        spacer.pack(fill="both", expand=True)
        tk.Frame(self.sidebar, bg="#2B4668", height=1).pack(fill="x", padx=18, pady=12)
        tk.Label(self.sidebar, text="CHAPTER 01  •  PARALLEL COMPUTING",
                 bg=C["navy"], fg="#AFC4DF", font=("Segoe UI", 7, "bold"),
                 wraplength=180, justify="left", padx=20, pady=12).pack(anchor="w")
        tk.Label(self.sidebar, text="Educational simulation only",
                 bg=C["navy"], fg="#8099B8", font=("Segoe UI", 8),
                 padx=20, pady=8).pack(anchor="w")

        main = tk.Frame(shell, bg=C["bg"])
        main.pack(side="left", fill="both", expand=True)

        topbar = tk.Frame(main, bg=C["white"], height=72,
                          highlightbackground=C["border"], highlightthickness=1)
        topbar.pack(fill="x")
        topbar.pack_propagate(False)
        self.page_title = tk.Label(topbar, text="Overview", bg=C["white"],
                                   fg=C["navy"], font=("Segoe UI", 17, "bold"))
        self.page_title.pack(side="left", padx=28)
        right = tk.Frame(topbar, bg=C["white"])
        right.pack(side="right", padx=28)
        tk.Label(right, text="●", fg=C["teal"], bg=C["white"],
                 font=("Segoe UI", 10)).pack(side="left", padx=(0, 7))
        tk.Label(right, text="SYSTEM READY", fg=C["muted"], bg=C["white"],
                 font=("Segoe UI", 8, "bold")).pack(side="left")

        self.page_area = tk.Frame(main, bg=C["bg"], padx=26, pady=22)
        self.page_area.pack(fill="both", expand=True)

        self._build_pages()

    def _card(self, parent, padx=18, pady=16):
        return tk.Frame(parent, bg=self.COLORS["white"], padx=padx, pady=pady,
                        highlightbackground=self.COLORS["border"], highlightthickness=1)

    def _section_title(self, parent, title, subtitle=None):
        tk.Label(parent, text=title, bg=self.COLORS["bg"], fg=self.COLORS["navy"],
                 font=("Segoe UI", 16, "bold")).pack(anchor="w")
        if subtitle:
            tk.Label(parent, text=subtitle, bg=self.COLORS["bg"], fg=self.COLORS["muted"],
                     font=("Segoe UI", 9)).pack(anchor="w", pady=(4, 14))
        else:
            tk.Frame(parent, bg=self.COLORS["bg"], height=14).pack()

    def _build_pages(self):
        self.pages = {}
        for key in ["Overview", "Patients", "Performance", "Scalability", "Concepts", "Report"]:
            frame = tk.Frame(self.page_area, bg=self.COLORS["bg"])
            self.pages[key] = frame

        self._build_overview()
        self._build_patients()
        self._build_performance()
        self._build_scalability()
        self._build_concepts()
        self._build_report()

    def _show_page(self, key):
        for page in self.pages.values():
            page.pack_forget()
        self.pages[key].pack(fill="both", expand=True)
        self.page_title.config(text=key if key != "Patients" else "Patient Explorer")
        for nav_key, button in self.nav_buttons.items():
            active = nav_key == key
            button.config(bg=self.COLORS["navy2"] if active else self.COLORS["navy"],
                          fg="white" if active else "#D7E3F2",
                          font=("Segoe UI", 10, "bold" if active else "normal"))

    def _build_overview(self):
        page = self.pages["Overview"]
        self._section_title(page, "Hospital Processing Overview",
                            "Compare serial and parallel computing using a realistic, fictional hospital workload.")

        settings = self._card(page, 18, 15)
        settings.pack(fill="x", pady=(0, 16))
        top = tk.Frame(settings, bg="white")
        top.pack(fill="x")
        tk.Label(top, text="RUN A NEW EXPERIMENT", bg="white", fg=self.COLORS["muted"],
                 font=("Segoe UI", 8, "bold")).pack(side="left")
        tk.Label(top, text=f"Available CPU cores: {self.cpu_total}", bg="white",
                 fg=self.COLORS["muted"], font=("Segoe UI", 8)).pack(side="right")

        controls = tk.Frame(settings, bg="white")
        controls.pack(fill="x", pady=(13, 0))
        self.records_var = tk.StringVar(value="300")
        self.workers_var = tk.StringVar(value=str(max(1, min(4, self.cpu_total))))
        self._field(controls, "Patient records", self.records_var, 15).pack(side="left", padx=(0, 20))
        self._field(controls, "Worker processes", self.workers_var, 12).pack(side="left", padx=(0, 20))

        actions = tk.Frame(controls, bg="white")
        actions.pack(side="left", padx=(5, 0), pady=(17, 0))
        self.run_button = self._button(actions, "▶  Run Analysis", self.start_analysis, "blue")
        self.run_button.pack(side="left", padx=(0, 9))
        self.clear_button = self._button(actions, "↺  Clear", self.clear_results, "light")
        self.clear_button.pack(side="left")

        self.status_var = tk.StringVar(value="Ready — configure your experiment and select Run Analysis.")
        tk.Label(page, textvariable=self.status_var, bg=self.COLORS["bg"],
                 fg=self.COLORS["muted"], font=("Segoe UI", 9)).pack(anchor="w", pady=(0, 12))

        metrics = tk.Frame(page, bg=self.COLORS["bg"])
        metrics.pack(fill="x", pady=(0, 16))
        self.metric_values = {}
        for key, label, color, light in [
            ("records", "PATIENT RECORDS", self.COLORS["blue"], self.COLORS["blue_light"]),
            ("serial", "SEQUENTIAL TIME", self.COLORS["purple"], self.COLORS["purple_light"]),
            ("parallel", "PARALLEL TIME", self.COLORS["teal"], self.COLORS["teal_light"]),
            ("speedup", "SPEEDUP", self.COLORS["orange"], self.COLORS["orange_light"]),
        ]:
            card = tk.Frame(metrics, bg="white", padx=16, pady=14,
                            highlightbackground=self.COLORS["border"], highlightthickness=1)
            card.pack(side="left", fill="both", expand=True, padx=(0, 10))
            tk.Label(card, text=label, bg="white", fg=self.COLORS["muted"],
                     font=("Segoe UI", 8, "bold")).pack(anchor="w")
            value = tk.Label(card, text="—", bg="white", fg=color,
                             font=("Segoe UI", 21, "bold"))
            value.pack(anchor="w", pady=(8, 0))
            self.metric_values[key] = value

        lower = tk.Frame(page, bg=self.COLORS["bg"])
        lower.pack(fill="both", expand=True)
        chart_card = self._card(lower)
        chart_card.pack(side="left", fill="both", expand=True, padx=(0, 12))
        tk.Label(chart_card, text="Processing time comparison", bg="white",
                 fg=self.COLORS["navy"], font=("Segoe UI", 11, "bold")).pack(anchor="w")
        self.overview_chart = tk.Canvas(chart_card, bg="white", height=205,
                                        highlightthickness=0)
        self.overview_chart.pack(fill="both", expand=True, pady=(8, 0))
        info_card = self._card(lower)
        info_card.pack(side="left", fill="both", expand=True)
        tk.Label(info_card, text="Experiment summary", bg="white", fg=self.COLORS["navy"],
                 font=("Segoe UI", 11, "bold")).pack(anchor="w")
        self.summary_text = tk.Text(info_card, height=10, wrap="word", bg="white",
                                    fg=self.COLORS["text"], relief="flat",
                                    font=("Segoe UI", 9), padx=0, pady=10)
        self.summary_text.pack(fill="both", expand=True)
        self.summary_text.insert("end", "Your experiment summary will appear here.\n\n"
                                  "The application will compare identical patient records "
                                  "processed sequentially and using multiple worker processes.")
        self.summary_text.config(state="disabled")

    def _field(self, parent, label, variable, width):
        holder = tk.Frame(parent, bg="white")
        tk.Label(holder, text=label, bg="white", fg=self.COLORS["text"],
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 6))
        entry = tk.Entry(holder, textvariable=variable, width=width, relief="flat",
                         bg="#F5F8FC", fg=self.COLORS["text"],
                         insertbackground=self.COLORS["text"],
                         font=("Segoe UI", 10), highlightthickness=1,
                         highlightbackground=self.COLORS["border"],
                         highlightcolor=self.COLORS["blue"])
        entry.pack(ipady=8, ipadx=7)
        return holder

    def _button(self, parent, text, command, kind="blue"):
        if kind == "blue":
            bg, fg, active = self.COLORS["blue"], "white", "#2866D6"
        else:
            bg, fg, active = "#EDF2F8", self.COLORS["navy"], "#DFE8F3"
        return tk.Button(parent, text=text, command=command, bg=bg, fg=fg,
                         activebackground=active, activeforeground=fg,
                         relief="flat", bd=0, padx=18, pady=10,
                         font=("Segoe UI", 9, "bold"), cursor="hand2")

    def _build_patients(self):
        page = self.pages["Patients"]
        self._section_title(page, "Patient Explorer",
                            "Browse the latest processed sample. All records are generated and fictional.")
        card = self._card(page, 10, 12)
        card.pack(fill="both", expand=True)
        bar = tk.Frame(card, bg="white")
        bar.pack(fill="x", padx=8, pady=(0, 10))
        self.patient_count_label = tk.Label(bar, text="No records processed yet",
                                            bg="white", fg=self.COLORS["muted"],
                                            font=("Segoe UI", 9))
        self.patient_count_label.pack(side="left")
        columns = ("id", "age", "temp", "heart", "bp", "alerts")
        self.patient_tree = ttk.Treeview(card, columns=columns, show="headings")
        headings = [("id", "Patient ID", 95), ("age", "Age", 75),
                    ("temp", "Temperature °C", 125), ("heart", "Heart Rate", 110),
                    ("bp", "Systolic BP", 110), ("alerts", "Illustrative threshold flags", 300)]
        for col, title, width in headings:
            self.patient_tree.heading(col, text=title)
            self.patient_tree.column(col, width=width, anchor="w")
        scroll = ttk.Scrollbar(card, orient="vertical", command=self.patient_tree.yview)
        self.patient_tree.configure(yscrollcommand=scroll.set)
        self.patient_tree.pack(side="left", fill="both", expand=True, padx=(8, 0))
        scroll.pack(side="right", fill="y", padx=(0, 8))

    def _build_performance(self):
        page = self.pages["Performance"]
        self._section_title(page, "Performance Analysis",
                            "Execution measurements from the most recent run.")
        row = tk.Frame(page, bg=self.COLORS["bg"])
        row.pack(fill="both", expand=True)
        left = self._card(row)
        left.pack(side="left", fill="both", expand=True, padx=(0, 12))
        tk.Label(left, text="Sequential vs parallel", bg="white", fg=self.COLORS["navy"],
                 font=("Segoe UI", 12, "bold")).pack(anchor="w")
        self.performance_chart = tk.Canvas(left, bg="white", height=330, highlightthickness=0)
        self.performance_chart.pack(fill="both", expand=True, pady=12)
        right = self._card(row)
        right.pack(side="left", fill="both", expand=True)
        tk.Label(right, text="Key measures", bg="white", fg=self.COLORS["navy"],
                 font=("Segoe UI", 12, "bold")).pack(anchor="w")
        self.performance_text = tk.Text(right, bg="white", fg=self.COLORS["text"],
                                         relief="flat", wrap="word", font=("Segoe UI", 10))
        self.performance_text.pack(fill="both", expand=True, pady=10)
        self.performance_text.insert("end", "Run an experiment to calculate execution time, speedup and approximate efficiency.")
        self.performance_text.config(state="disabled")

    def _build_scalability(self):
        page = self.pages["Scalability"]
        self._section_title(page, "Scalability & Amdahl's Law",
                            "Observe how workload size and the serial fraction affect theoretical performance.")
        card = self._card(page)
        card.pack(fill="both", expand=True)
        tk.Label(card, text="Scalability experiment", bg="white", fg=self.COLORS["navy"],
                 font=("Segoe UI", 12, "bold")).pack(anchor="w")
        self.scale_chart = tk.Canvas(card, bg="white", height=260, highlightthickness=0)
        self.scale_chart.pack(fill="x", pady=10)
        self.scale_text = tk.Text(card, height=8, bg="white", fg=self.COLORS["text"],
                                  relief="flat", font=("Consolas", 9), wrap="word")
        self.scale_text.pack(fill="both", expand=True)
        self.scale_text.insert("end", "The 100, 300 and 600 record measurements will appear after analysis.")
        self.scale_text.config(state="disabled")

    def _build_concepts(self):
        page = self.pages["Concepts"]
        self._section_title(page, "Chapter 1 Concepts",
                            "How the hospital scenario connects to core parallel and distributed computing ideas.")
        cards = [
            ("01  SERIAL PROCESSING", "A single processing flow handles one patient report at a time. "
             "This is straightforward, but total completion time can grow as the workload increases.", self.COLORS["blue_light"]),
            ("02  PARALLEL PROCESSING", "The workload is divided among worker processes. Independent records can be "
             "analyzed concurrently, although process startup and coordination add overhead.", self.COLORS["teal_light"]),
            ("03  SCALABILITY", "Scalability describes how a system responds as workload or computing resources grow. "
             "The experiment repeats measurements with larger record sets.", self.COLORS["purple_light"]),
            ("04  AMDAHL'S LAW", "The serial portion limits the maximum theoretical speedup. "
             "S(N) = 1 / (Fs + Fp/N), where Fs is the serial fraction.", self.COLORS["orange_light"]),
            ("05  DISTRIBUTED COMPUTING", "Records are assigned to three simulated hospital branches. "
             "These are logical nodes on one computer, not real networked machines.", "#EAF2F8"),
            ("06  HPC VS HTC", "HPC focuses on completing a large computation quickly. HTC focuses on completing "
             "many independent jobs over time. Both are useful in different workloads.", "#F4EDFA"),
        ]
        for title, body, color in cards:
            card = self._card(page, 16, 13)
            card.pack(fill="x", pady=(0, 10))
            tk.Label(card, text=title, bg="white", fg=self.COLORS["navy"],
                     font=("Segoe UI", 9, "bold")).pack(anchor="w")
            tk.Label(card, text=body, bg="white", fg=self.COLORS["muted"],
                     font=("Segoe UI", 9), wraplength=900, justify="left").pack(anchor="w", pady=(6, 0))

    def _build_report(self):
        page = self.pages["Report"]
        self._section_title(page, "Full Performance Report",
                            "Readable, copyable output from the most recent experiment.")
        card = self._card(page, 12, 12)
        card.pack(fill="both", expand=True)
        toolbar = tk.Frame(card, bg="white")
        toolbar.pack(fill="x", pady=(0, 8))
        self.report_status = tk.Label(toolbar, text="Waiting for first experiment",
                                      bg="white", fg=self.COLORS["muted"],
                                      font=("Segoe UI", 9))
        self.report_status.pack(side="left")
        self._button(toolbar, "Select all: Ctrl+A", self._select_report, "light").pack(side="right")
        self.report = tk.Text(card, wrap="word", bg="#F8FAFD", fg=self.COLORS["text"],
                              relief="flat", font=("Consolas", 9), padx=14, pady=12)
        scroll = ttk.Scrollbar(card, orient="vertical", command=self.report.yview)
        self.report.configure(yscrollcommand=scroll.set)
        self.report.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")

    def _select_report(self):
        self.report.tag_add("sel", "1.0", "end")

    # -------------------------- User actions ---------------------------

    def start_analysis(self):
        if self.is_running:
            return
        try:
            count = int(self.records_var.get())
            workers = int(self.workers_var.get())
            if not 1 <= count <= 5000:
                raise ValueError("Patient records must be between 1 and 5000.")
            if not 1 <= workers <= self.cpu_total:
                raise ValueError(f"Worker processes must be between 1 and {self.cpu_total}.")
        except ValueError as error:
            messagebox.showerror("Check your settings", str(error))
            return

        self.is_running = True
        self.run_button.config(state="disabled", text="Processing…")
        self.status_var.set("Processing records — please wait…")
        self.report.delete("1.0", "end")
        self.report.insert("end", "HOSPITAL PATIENT REPORT ANALYSIS\n" + "=" * 68 + "\n")
        self.report.insert("end", f"Patient records: {count} | Worker processes: {workers}\n\n")
        Thread(target=self._worker, args=(count, workers), daemon=True).start()

    def _worker(self, count, workers):
        try:
            records = create_patient_records(count)
            start = perf_counter()
            serial_results = process_sequential(records)
            serial_time = perf_counter() - start

            start = perf_counter()
            parallel_results = process_parallel(records, workers)
            parallel_time = perf_counter() - start

            same = sorted(serial_results, key=lambda x: x["patient_id"]) == \
                   sorted(parallel_results, key=lambda x: x["patient_id"])
            speedup = serial_time / parallel_time if parallel_time > 0 else 0
            efficiency = speedup / workers * 100
            total, flagged, clear = summarize(parallel_results)

            scale_rows = []
            for size in (100, 300, 600):
                sample = create_patient_records(size, seed=42)
                t0 = perf_counter()
                process_sequential(sample)
                st = perf_counter() - t0
                t0 = perf_counter()
                process_parallel(sample, workers)
                pt = perf_counter() - t0
                scale_rows.append((size, st, pt, st / pt if pt > 0 else 0))

            branch_counts = [0, 0, 0]
            for index, _ in enumerate(records):
                branch_counts[index % 3] += 1

            report = []
            report.append("1) SERIAL / SEQUENTIAL PROCESSING")
            report.append(f"Processed {len(serial_results)} records in {serial_time:.4f} seconds.")
            report.append("\n2) PARALLEL PROCESSING")
            report.append(f"Processed {len(parallel_results)} records in {parallel_time:.4f} seconds.")
            report.append("\n3) PERFORMANCE COMPARISON")
            report.append(f"Sequential time       : {serial_time:.4f} seconds")
            report.append(f"Parallel time         : {parallel_time:.4f} seconds")
            report.append(f"Speedup               : {speedup:.2f}x")
            report.append(f"Approx. efficiency    : {efficiency:.1f}%")
            report.append("Observation: " + ("Parallel was faster in this run." if parallel_time < serial_time
                          else "Parallel was not faster in this run; overhead may dominate this workload."))
            report.append("\n4) RESULT VALIDATION")
            report.append(f"Sequential and parallel results identical: {same}")
            report.append(f"Total records: {total} | With threshold flags: {flagged} | No threshold flag: {clear}")
            report.append("\nFirst five illustrative results:")
            for result in parallel_results[:5]:
                report.append(f"Patient {result['patient_id']:>3} | Age {result['age']:>2} | "
                              f"Temp {result['temperature']} C | HR {result['heart_rate']} | "
                              f"BP {result['systolic_bp']} | {', '.join(result['alerts'])}")
            report.append("\n5) SCALABILITY EXPERIMENT")
            for size, st, pt, ratio in scale_rows:
                report.append(f"{size:>4} records | serial={st:.4f}s | parallel={pt:.4f}s | speedup={ratio:.2f}x")
            report.append("\n6) AMDAHL'S LAW")
            report.append("Assumption: 20% serial work, 80% parallelizable work.")
            report.append(f"For {workers} workers, theoretical speedup = {amdahl_speedup(0.20, workers):.2f}x")
            report.append("Formula: S(N) = 1 / (Fs + Fp/N)")
            report.append("\n7) DISTRIBUTED COMPUTING CONCEPT (SIMULATED BRANCHES)")
            for i, amount in enumerate(branch_counts, 1):
                report.append(f"Hospital Node {i}: assigned {amount} patient records")
            report.append("These are simulated nodes on one computer, not networked computers.")
            report.append("\n8) HPC VS HTC")
            report.append("HPC: complete one large, computation-heavy task quickly.")
            report.append("HTC: complete many independent jobs over time.")
            report.append("\n" + "=" * 68)
            report.append("Educational simulation only. Threshold flags are not medical advice.")

            metrics = {
                "count": count, "workers": workers, "serial": serial_time,
                "parallel": parallel_time, "speedup": speedup,
                "efficiency": efficiency, "same": same,
                "results": parallel_results, "scale": scale_rows,
                "flagged": flagged, "clear": clear,
                "report": "\n".join(report),
            }
            self.events.put(("success", metrics))
        except Exception as error:
            self.events.put(("error", str(error)))

    def _poll_events(self):
        try:
            while True:
                kind, payload = self.events.get_nowait()
                if kind == "success":
                    self._display_results(payload)
                else:
                    self.is_running = False
                    self.run_button.config(state="normal", text="▶  Run Analysis")
                    self.status_var.set("An error occurred.")
                    messagebox.showerror("Processing error", payload)
        except Empty:
            pass
        self.root.after(120, self._poll_events)

    def _display_results(self, data):
        self.is_running = False
        self.latest_metrics = data
        self.latest_results = data["results"]
        self.run_button.config(state="normal", text="▶  Run Analysis")
        self.status_var.set("Analysis completed successfully.")
        self.report_status.config(text=f"Latest run: {data['count']} records • {data['workers']} workers")

        self.metric_values["records"].config(text=f"{data['count']:,}")
        self.metric_values["serial"].config(text=f"{data['serial']:.3f}s")
        self.metric_values["parallel"].config(text=f"{data['parallel']:.3f}s")
        self.metric_values["speedup"].config(text=f"{data['speedup']:.2f}x")

        self.report.delete("1.0", "end")
        self.report.insert("end", data["report"])

        self.summary_text.config(state="normal")
        self.summary_text.delete("1.0", "end")
        observation = ("Parallel processing was faster in this run."
                       if data["parallel"] < data["serial"]
                       else "Parallel processing was not faster in this run. Process overhead can outweigh benefits for smaller tasks.")
        self.summary_text.insert("end",
            f"Records processed: {data['count']:,}\n"
            f"Worker processes: {data['workers']}\n\n"
            f"Speedup: {data['speedup']:.2f}x\n"
            f"Approx. efficiency: {data['efficiency']:.1f}%\n\n"
            f"Validation: {'PASS' if data['same'] else 'CHECK'}\n"
            f"Threshold flags: {data['flagged']}\n"
            f"No threshold flags: {data['clear']}\n\n"
            f"{observation}\n\n"
            "Note: Measurements vary by computer, workload size and process overhead.")
        self.summary_text.config(state="disabled")

        self.performance_text.config(state="normal")
        self.performance_text.delete("1.0", "end")
        self.performance_text.insert("end",
            f"SEQUENTIAL EXECUTION\n{data['serial']:.5f} seconds\n\n"
            f"PARALLEL EXECUTION\n{data['parallel']:.5f} seconds\n\n"
            f"SPEEDUP\n{data['speedup']:.3f}x\n\n"
            f"APPROXIMATE EFFICIENCY\n{data['efficiency']:.1f}%\n\n"
            f"WORKERS\n{data['workers']}\n\n"
            f"VALIDATION\n{'Results match' if data['same'] else 'Results differ'}\n\n"
            "Efficiency is calculated as speedup divided by worker count, multiplied by 100.")
        self.performance_text.config(state="disabled")

        for item in self.patient_tree.get_children():
            self.patient_tree.delete(item)
        for result in self.latest_results:
            self.patient_tree.insert("", "end", values=(
                result["patient_id"], result["age"], result["temperature"],
                result["heart_rate"], result["systolic_bp"],
                ", ".join(result["alerts"])
            ))
        self.patient_count_label.config(text=f"Showing {len(self.latest_results):,} processed records")

        self.scale_text.config(state="normal")
        self.scale_text.delete("1.0", "end")
        self.scale_text.insert("end", "RECORDS       SEQUENTIAL       PARALLEL       SPEEDUP\n")
        self.scale_text.insert("end", "-" * 58 + "\n")
        for size, st, pt, ratio in data["scale"]:
            self.scale_text.insert("end", f"{size:<13}{st:<17.4f}{pt:<15.4f}{ratio:.2f}x\n")
        self.scale_text.insert("end",
            f"\nAmdahl's Law (20% serial fraction, {data['workers']} workers): "
            f"{amdahl_speedup(0.20, data['workers']):.2f}x theoretical speedup.")
        self.scale_text.config(state="disabled")

        self._draw_comparison(self.overview_chart, data["serial"], data["parallel"])
        self._draw_comparison(self.performance_chart, data["serial"], data["parallel"])
        self._draw_scale(data["scale"])

    def _draw_comparison(self, canvas, serial, parallel):
        canvas.delete("all")
        canvas.update_idletasks()
        width = max(canvas.winfo_width(), 420)
        height = max(canvas.winfo_height(), 190)
        max_value = max(serial, parallel, 0.0001)
        left, right = 115, width - 30
        bar_width = right - left
        for y, label, value, color in [
            (height * 0.36, "Sequential", serial, self.COLORS["purple"]),
            (height * 0.68, "Parallel", parallel, self.COLORS["teal"]),
        ]:
            canvas.create_text(5, y, text=label, anchor="w",
                               fill=self.COLORS["muted"], font=("Segoe UI", 9))
            canvas.create_rectangle(left, y - 13, left + bar_width, y + 13,
                                    fill="#F0F3F8", outline="")
            canvas.create_rectangle(left, y - 13, left + bar_width * value / max_value,
                                    y + 13, fill=color, outline="")
            canvas.create_text(min(left + bar_width * value / max_value + 8, width - 8),
                               y, text=f"{value:.3f}s", anchor="w",
                               fill=self.COLORS["text"], font=("Segoe UI", 9, "bold"))
        canvas.create_text(left, height - 15, text="Lower time is better",
                           anchor="w", fill=self.COLORS["muted"], font=("Segoe UI", 8))

    def _draw_scale(self, rows):
        canvas = self.scale_chart
        canvas.delete("all")
        canvas.update_idletasks()
        width = max(canvas.winfo_width(), 500)
        height = max(canvas.winfo_height(), 240)
        left, right, top, bottom = 65, width - 30, 25, height - 40
        max_value = max([max(row[1], row[2]) for row in rows] + [0.001])
        canvas.create_line(left, top, left, bottom, fill=self.COLORS["border"])
        canvas.create_line(left, bottom, right, bottom, fill=self.COLORS["border"])
        for index, (size, st, pt, ratio) in enumerate(rows):
            group_x = left + (index + 0.5) * (right - left) / len(rows)
            for offset, value, color in [(-13, st, self.COLORS["purple"]),
                                         (13, pt, self.COLORS["teal"])]:
                bar_h = (bottom - top - 15) * value / max_value
                canvas.create_rectangle(group_x + offset - 8, bottom - bar_h,
                                        group_x + offset + 8, bottom,
                                        fill=color, outline="")
            canvas.create_text(group_x, bottom + 17, text=str(size),
                               fill=self.COLORS["muted"], font=("Segoe UI", 9))
        canvas.create_text(left, 10, text="Execution time (seconds)",
                           anchor="w", fill=self.COLORS["muted"], font=("Segoe UI", 8))
        canvas.create_rectangle(right - 150, 5, right - 138, 17,
                                fill=self.COLORS["purple"], outline="")
        canvas.create_text(right - 132, 11, text="Sequential", anchor="w",
                           fill=self.COLORS["muted"], font=("Segoe UI", 8))
        canvas.create_rectangle(right - 65, 5, right - 53, 17,
                                fill=self.COLORS["teal"], outline="")
        canvas.create_text(right - 47, 11, text="Parallel", anchor="w",
                           fill=self.COLORS["muted"], font=("Segoe UI", 8))

    def clear_results(self):
        if self.is_running:
            return
        self.latest_results = []
        self.latest_metrics = None
        for value in self.metric_values.values():
            value.config(text="—")
        for item in self.patient_tree.get_children():
            self.patient_tree.delete(item)
        self.patient_count_label.config(text="No records processed yet")
        self.status_var.set("Results cleared. Ready for a new experiment.")
        self.report_status.config(text="Waiting for first experiment")
        self.report.delete("1.0", "end")
        self.report.insert("end", "Run an experiment to generate a full report.")
        for canvas in (self.overview_chart, self.performance_chart, self.scale_chart):
            canvas.delete("all")
        self.summary_text.config(state="normal")
        self.summary_text.delete("1.0", "end")
        self.summary_text.insert("end", "Your experiment summary will appear here.")
        self.summary_text.config(state="disabled")
        self.performance_text.config(state="normal")
        self.performance_text.delete("1.0", "end")
        self.performance_text.insert("end", "Run an experiment to calculate performance measures.")
        self.performance_text.config(state="disabled")
        self.scale_text.config(state="normal")
        self.scale_text.delete("1.0", "end")
        self.scale_text.insert("end", "Scalability measurements will appear after analysis.")
        self.scale_text.config(state="disabled")


def main():
    multiprocessing.freeze_support()
    root = tk.Tk()
    HospitalDashboard(root)
    root.mainloop()


if __name__ == "__main__":
    main()
