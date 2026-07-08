"""The actual dashboard window. Deliberately plain tkinter + ttk - no GUI
framework to install, which matters a lot for "download one file and it just
runs" on a machine that may not have Python set up for anything fancier.
"""

import tkinter as tk
from tkinter import ttk

from .listener import TelemetryListener
from .tracks import track_name
from .trackmap import TrackMapCanvas

BG = "#15171c"
PANEL = "#1e2129"
FG = "#e8e9ec"
MUTED = "#8a8f9c"
ACCENT = "#3ea6ff"
GOOD = "#33d17a"
WARN = "#ffb833"
BAD = "#ff5c5c"

COMPOUND_COLORS = {
    16: ("S", "#ff3b30"), 17: ("M", "#ffcc00"), 18: ("H", "#f2f2f2"),
    7: ("I", "#33cc66"), 8: ("W", "#3399ff"),
}

SESSION_TYPES = {
    0: "Unknown", 1: "P1", 2: "P2", 3: "P3", 4: "Short P", 5: "Q1", 6: "Q2",
    7: "Q3", 8: "Short Q", 9: "OSQ", 10: "Race", 11: "Race 2", 12: "Race 3",
    13: "Time Trial",
}


def fmt_time(seconds: float) -> str:
    if seconds <= 0:
        return "-:--.---"
    minutes = int(seconds // 60)
    rest = seconds - minutes * 60
    return f"{minutes}:{rest:06.3f}"


class DashboardApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.listener = TelemetryListener(port=20777)
        self._build_ui()
        self.listener.start()
        self.root.after(50, self._poll)

    # MARK: UI construction

    def _build_ui(self):
        self.root.title("F1 Telemetry Dashboard")
        self.root.configure(bg=BG)
        self.root.geometry("1040x640")
        self.root.minsize(860, 560)

        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TFrame", background=BG)
        style.configure("Panel.TFrame", background=PANEL)
        style.configure("TLabel", background=BG, foreground=FG)
        style.configure("Panel.TLabel", background=PANEL, foreground=FG)
        style.configure("Muted.TLabel", background=PANEL, foreground=MUTED)
        style.configure(
            "Speed.TLabel", background=PANEL, foreground=FG,
            font=("SF Pro Display", 46, "bold"),
        )
        style.configure("Big.TLabel", background=PANEL, foreground=FG, font=("SF Pro Display", 20, "bold"))
        style.configure("Header.TLabel", background=BG, foreground=FG, font=("SF Pro Display", 14, "bold"))
        style.configure("TButton", padding=6)
        style.configure("Bar.Horizontal.TProgressbar", troughcolor=PANEL, background=ACCENT)

        header = ttk.Frame(self.root, padding=(16, 12))
        header.pack(fill="x")
        self.status_var = tk.StringVar(value="listening on UDP 20777...")
        ttk.Label(header, textvariable=self.status_var, style="Header.TLabel").pack(side="left")
        self.track_var = tk.StringVar(value="")
        ttk.Label(header, textvariable=self.track_var, style="Header.TLabel").pack(side="right")

        body = ttk.Frame(self.root, padding=(16, 0, 16, 16))
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=0)
        body.rowconfigure(1, weight=1)

        self._build_speed_panel(body).grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=(0, 8))
        self._build_lap_panel(body).grid(row=0, column=1, sticky="nsew", padx=(8, 0), pady=(0, 8))
        self._build_tyres_panel(body).grid(row=1, column=0, sticky="nsew", padx=(0, 8))
        self._build_map_panel(body).grid(row=1, column=1, sticky="nsew", padx=(8, 0))

    def _panel(self, parent):
        f = ttk.Frame(parent, style="Panel.TFrame", padding=14)
        return f

    def _build_speed_panel(self, parent):
        f = self._panel(parent)
        top = ttk.Frame(f, style="Panel.TFrame")
        top.pack(fill="x")
        self.speed_var = tk.StringVar(value="0")
        ttk.Label(top, textvariable=self.speed_var, style="Speed.TLabel").pack(side="left")
        ttk.Label(top, text=" km/h", style="Muted.TLabel").pack(side="left", anchor="s", pady=(0, 10))

        self.gear_var = tk.StringVar(value="N")
        ttk.Label(top, textvariable=self.gear_var, style="Big.TLabel").pack(side="right", anchor="e")

        ttk.Label(f, text="RPM", style="Muted.TLabel").pack(anchor="w", pady=(10, 0))
        self.rpm_bar = ttk.Progressbar(f, style="Bar.Horizontal.TProgressbar", maximum=15000)
        self.rpm_bar.pack(fill="x", pady=(2, 10))

        pedals = ttk.Frame(f, style="Panel.TFrame")
        pedals.pack(fill="x")
        pedals.columnconfigure(0, weight=1)
        pedals.columnconfigure(1, weight=1)
        ttk.Label(pedals, text="Throttle", style="Muted.TLabel").grid(row=0, column=0, sticky="w")
        ttk.Label(pedals, text="Brake", style="Muted.TLabel").grid(row=0, column=1, sticky="w")
        self.throttle_bar = ttk.Progressbar(pedals, style="Bar.Horizontal.TProgressbar", maximum=100)
        self.throttle_bar.grid(row=1, column=0, sticky="ew", padx=(0, 6))
        self.brake_bar = ttk.Progressbar(pedals, style="Bar.Horizontal.TProgressbar", maximum=100)
        self.brake_bar.grid(row=1, column=1, sticky="ew", padx=(6, 0))

        self.drs_var = tk.StringVar(value="DRS closed")
        ttk.Label(f, textvariable=self.drs_var, style="Muted.TLabel").pack(anchor="w", pady=(10, 0))

        ttk.Label(f, text="ERS", style="Muted.TLabel").pack(anchor="w", pady=(10, 0))
        self.ers_bar = ttk.Progressbar(f, style="Bar.Horizontal.TProgressbar", maximum=4_000_000)
        self.ers_bar.pack(fill="x", pady=(2, 0))
        return f

    def _build_lap_panel(self, parent):
        f = self._panel(parent)
        self.position_var = tk.StringVar(value="P-")
        ttk.Label(f, textvariable=self.position_var, style="Speed.TLabel").pack(anchor="w")

        grid = ttk.Frame(f, style="Panel.TFrame")
        grid.pack(fill="x", pady=(10, 0))
        self.current_lap_var = tk.StringVar(value="-:--.---")
        self.last_lap_var = tk.StringVar(value="-:--.---")
        self.sector1_var = tk.StringVar(value="-:--.---")
        self.sector2_var = tk.StringVar(value="-:--.---")

        def row(r, label, var):
            ttk.Label(grid, text=label, style="Muted.TLabel").grid(row=r, column=0, sticky="w", pady=3)
            ttk.Label(grid, textvariable=var, style="Panel.TLabel").grid(row=r, column=1, sticky="e", pady=3)
            grid.columnconfigure(1, weight=1)

        row(0, "Current lap", self.current_lap_var)
        row(1, "Last lap", self.last_lap_var)
        row(2, "Sector 1", self.sector1_var)
        row(3, "Sector 2", self.sector2_var)
        return f

    def _build_tyres_panel(self, parent):
        f = self._panel(parent)
        ttk.Label(f, text="Tyres", style="Big.TLabel").pack(anchor="w")
        grid = ttk.Frame(f, style="Panel.TFrame")
        grid.pack(fill="both", expand=True, pady=(10, 0))
        for i in range(2):
            grid.columnconfigure(i, weight=1)
        self.tyre_labels = {}
        positions = [("FL", 0, 0), ("FR", 0, 1), ("RL", 1, 0), ("RR", 1, 1)]
        for name, r, c in positions:
            cell = ttk.Frame(grid, style="Panel.TFrame")
            cell.grid(row=r, column=c, sticky="nsew", padx=6, pady=6)
            title = tk.StringVar(value=f"{name} —")
            wear = tk.StringVar(value="wear --%")
            temp = tk.StringVar(value="-- C")
            ttk.Label(cell, textvariable=title, style="Panel.TLabel").pack(anchor="w")
            ttk.Label(cell, textvariable=wear, style="Muted.TLabel").pack(anchor="w")
            ttk.Label(cell, textvariable=temp, style="Muted.TLabel").pack(anchor="w")
            self.tyre_labels[name] = (title, wear, temp)
        return f

    def _build_map_panel(self, parent):
        f = self._panel(parent)
        ttk.Label(f, text="Track (traced live from telemetry)", style="Muted.TLabel").pack(anchor="w")
        self.map_canvas = TrackMapCanvas(f)
        self.map_canvas.pack(fill="both", expand=True, pady=(8, 0))
        return f

    # MARK: telemetry updates

    def _poll(self):
        drained = 0
        while drained < 200:
            try:
                packet = self.listener.queue.get_nowait()
            except Exception:
                break
            drained += 1
            self._apply(packet)
        self.root.after(33, self._poll)

    def _apply(self, packet: dict):
        if "error" in packet:
            self.status_var.set(packet["error"])
            return

        header = packet.get("header", {})
        self.status_var.set(f"connected - F1 {header.get('packet_format', '?')}")

        if "session" in packet:
            session = packet["session"]
            name = track_name(session["track_id"])
            self.track_var.set(f"{name}  ·  {SESSION_TYPES.get(session['session_type'], '')}")

        if "motion" in packet:
            m = packet["motion"]
            self.map_canvas.add_point(m["world_position_x"], m["world_position_z"])

        if "car_telemetry" in packet:
            t = packet["car_telemetry"]
            self.speed_var.set(str(t["speed_kph"]))
            gear = t["gear"]
            self.gear_var.set("R" if gear < 0 else ("N" if gear == 0 else str(gear)))
            self.rpm_bar["value"] = t["engine_rpm"]
            self.throttle_bar["value"] = t["throttle"] * 100
            self.brake_bar["value"] = t["brake"] * 100
            self.drs_var.set("DRS open" if t["drs"] else "DRS closed")

        if "car_status" in packet:
            s = packet["car_status"]
            self.ers_bar["value"] = s["ers_store_energy"]
            letter, color = COMPOUND_COLORS.get(s["visual_tyre_compound"], ("?", MUTED))
            for name, (title, wear, temp) in self.tyre_labels.items():
                title.set(f"{name} {letter}")

        if "car_damage" in packet:
            d = packet["car_damage"]
            wheel_map = {"FL": "front_left", "FR": "front_right", "RL": "rear_left", "RR": "rear_right"}
            for name, key in wheel_map.items():
                _, wear_var, _ = self.tyre_labels[name]
                wear_var.set(f"wear {d['tyres_wear'][key]:.0f}%")

        if "car_telemetry" in packet:
            t = packet["car_telemetry"]
            wheel_map = {"FL": "front_left", "FR": "front_right", "RL": "rear_left", "RR": "rear_right"}
            for name, key in wheel_map.items():
                _, _, temp_var = self.tyre_labels[name]
                temp_var.set(f"{t['tyre_surface_temperatures'][key]} C")

        if "lap_data" in packet:
            lap = packet["lap_data"]
            self.position_var.set(f"P{lap['car_position']}")
            self.current_lap_var.set(fmt_time(lap["current_lap_time"]))
            self.last_lap_var.set(fmt_time(lap["last_lap_time"]))
            self.sector1_var.set(fmt_time(lap["sector1_time"]))
            self.sector2_var.set(fmt_time(lap["sector2_time"]))


def main():
    root = tk.Tk()
    DashboardApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
