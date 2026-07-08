"""The actual dashboard window. Deliberately plain tkinter + ttk - no GUI
framework to install, which matters a lot for "download one file and it just
runs" on a machine that may not have Python set up for anything fancier.
"""

import tkinter as tk
from tkinter import ttk

from .chart import LineChart
from .listener import TelemetryListener
from .recorder import SessionRecorder
from .sessions_view import SessionsView
from .settings import AppSettings
from .settings_view import SettingsView
from .setups_view import SetupsView
from .telemetry_tab import TelemetryTab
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
        self.settings = AppSettings()
        self.listener = TelemetryListener(port=self.settings.port)
        self.recorder = SessionRecorder()
        self._session_start_time = None
        self._current_track_name = ""
        # Motion/status packets arrive on their own schedule, separate from
        # car_telemetry - cached here and merged in whenever a telemetry
        # packet lands, so every recorded/charted sample carries the latest
        # known g-force and ERS reading instead of just the telemetry
        # packet's own fields.
        self._latest_gforce_lat = 0.0
        self._latest_gforce_lon = 0.0
        self._latest_ers = 0.0
        self._latest_x = 0.0
        self._latest_z = 0.0
        self._latest_lap_distance = 0.0
        self._latest_compound = None
        self._latest_fuel_remaining_laps = 0.0
        self._latest_tyres_age_laps = 0
        self._prev_lap_num = None
        self._prev_sector1 = 0.0
        self._prev_sector2 = 0.0
        self._build_ui()
        self.listener.start()
        self.root.after(50, self._poll)

    # MARK: UI construction

    def _build_ui(self):
        self.root.title("F1 Telemetry Dashboard")
        self.root.configure(bg=BG)
        self.root.geometry("1100x820")
        self.root.minsize(900, 700)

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
        style.configure("TNotebook", background=BG, borderwidth=0)
        style.configure("TNotebook.Tab", background=PANEL, foreground=FG, padding=(16, 8))
        style.map("TNotebook.Tab", background=[("selected", BG)], foreground=[("selected", ACCENT)])

        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True)

        live_tab = ttk.Frame(notebook, style="TFrame")
        notebook.add(live_tab, text="Live")
        self._build_live_tab(live_tab)

        self.telemetry_tab = TelemetryTab(notebook)
        notebook.add(self.telemetry_tab, text="Telemetry")

        self.sessions_view = SessionsView(notebook, sessions_dir=self.recorder.sessions_dir)
        notebook.add(self.sessions_view, text="Sessions")

        self.setups_view = SetupsView(notebook, self.settings)
        notebook.add(self.setups_view, text="Setups")

        self.settings_view = SettingsView(notebook, self.settings, on_port_changed=self._change_port)
        notebook.add(self.settings_view, text="Settings")

        notebook.bind("<<NotebookTabChanged>>", lambda e: self._on_tab_changed(notebook))

    def _on_tab_changed(self, notebook: ttk.Notebook):
        if notebook.tab(notebook.select(), "text") == "Sessions":
            self.sessions_view.refresh()

    def _filter_for_recording(self, sample: dict) -> dict:
        """Drops sample keys belonging to a channel the user turned off in
        Settings. The charts always get the full sample - this only affects
        what's written to disk / exported to CSV.
        """
        if not self.settings.disabled_channels:
            return sample
        return {
            key: value for key, value in sample.items()
            if not any(key.startswith(channel) for channel in self.settings.disabled_channels)
        }

    def _change_port(self, port: int):
        self.listener.stop()
        self.listener = TelemetryListener(port=port)
        self.listener.start()
        self.status_var.set(f"listening on UDP {port}...")

    def _build_live_tab(self, root_frame):
        header = ttk.Frame(root_frame, padding=(16, 12))
        header.pack(fill="x")
        self.status_var = tk.StringVar(value="listening on UDP 20777...")
        ttk.Label(header, textvariable=self.status_var, style="Header.TLabel").pack(side="left")
        self.track_var = tk.StringVar(value="")
        ttk.Label(header, textvariable=self.track_var, style="Header.TLabel").pack(side="right")

        body = ttk.Frame(root_frame, padding=(16, 0, 16, 16))
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=1)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=0)
        body.rowconfigure(1, weight=1)
        body.rowconfigure(2, weight=0)
        body.rowconfigure(3, weight=0)

        self._build_speed_panel(body).grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=(0, 8))
        self._build_lap_panel(body).grid(row=0, column=1, sticky="nsew", padx=(8, 0), pady=(0, 8))
        self._build_tyres_panel(body).grid(row=1, column=0, sticky="nsew", padx=(0, 8), pady=(0, 8))
        self._build_map_panel(body).grid(row=1, column=1, sticky="nsew", padx=(8, 0), pady=(0, 8))
        self._build_status_panel(body).grid(row=2, column=0, columnspan=2, sticky="nsew", pady=(0, 8))
        self._build_charts_panel(body).grid(row=3, column=0, columnspan=2, sticky="nsew")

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
        self.sector3_var = tk.StringVar(value="-:--.---")

        def row(r, label, var):
            ttk.Label(grid, text=label, style="Muted.TLabel").grid(row=r, column=0, sticky="w", pady=3)
            ttk.Label(grid, textvariable=var, style="Panel.TLabel").grid(row=r, column=1, sticky="e", pady=3)
            grid.columnconfigure(1, weight=1)

        row(0, "Current lap", self.current_lap_var)
        row(1, "Last lap", self.last_lap_var)
        row(2, "Sector 1", self.sector1_var)
        row(3, "Sector 2", self.sector2_var)
        row(4, "Sector 3", self.sector3_var)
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

    def _build_status_panel(self, parent):
        f = self._panel(parent)
        row = ttk.Frame(f, style="Panel.TFrame")
        row.pack(fill="x")
        self.fuel_var = tk.StringVar(value="-- laps left")
        self.tyre_age_var = tk.StringVar(value="tyres: -- laps old")
        self.wing_damage_var = tk.StringVar(value="wings FL --% / FR --% / R --%")
        self.body_damage_var = tk.StringVar(value="floor --% · diffuser --% · gearbox --% · engine --%")
        ttk.Label(row, text="Car status", style="Panel.TLabel", font=("SF Pro Display", 13, "bold")).pack(side="left")
        for var in (self.fuel_var, self.tyre_age_var):
            ttk.Label(row, textvariable=var, style="Muted.TLabel").pack(side="left", padx=(16, 0))
        damage = ttk.Frame(f, style="Panel.TFrame")
        damage.pack(fill="x", pady=(6, 0))
        ttk.Label(damage, textvariable=self.wing_damage_var, style="Muted.TLabel").pack(anchor="w")
        ttk.Label(damage, textvariable=self.body_damage_var, style="Muted.TLabel").pack(anchor="w")
        return f

    def _build_map_panel(self, parent):
        f = self._panel(parent)
        ttk.Label(f, text="Track (traced live from telemetry)", style="Muted.TLabel").pack(anchor="w")
        self.map_canvas = TrackMapCanvas(f)
        self.map_canvas.pack(fill="both", expand=True, pady=(8, 0))
        return f

    def _build_charts_panel(self, parent):
        f = self._panel(parent)
        row = ttk.Frame(f, style="Panel.TFrame")
        row.pack(fill="x")
        row.columnconfigure(0, weight=1)
        row.columnconfigure(1, weight=1)
        row.columnconfigure(2, weight=1)

        def column(c, title, chart):
            cell = ttk.Frame(row, style="Panel.TFrame")
            cell.grid(row=0, column=c, sticky="nsew", padx=(0 if c == 0 else 8, 0))
            ttk.Label(cell, text=title, style="Muted.TLabel").pack(anchor="w")
            chart_widget = chart(cell)
            chart_widget.pack(fill="x")
            return chart_widget

        self.speed_live_chart = column(0, "Speed (km/h)", lambda p: LineChart(p, color=ACCENT, y_min=0, y_max=360, height=90))
        self.throttle_live_chart = column(1, "Throttle", lambda p: LineChart(p, color=GOOD, y_min=0, y_max=1, height=90, fill=True))
        self.brake_live_chart = column(2, "Brake", lambda p: LineChart(p, color=BAD, y_min=0, y_max=1, height=90, fill=True))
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
            self._current_track_name = name
            self.track_var.set(f"{name}  ·  {SESSION_TYPES.get(session['session_type'], '')}")
            self.recorder.on_session(session, name)

        if "car_setup" in packet:
            self.setups_view.update_setup(packet["car_setup"], self._current_track_name)

        if "motion" in packet:
            m = packet["motion"]
            self.map_canvas.add_point(m["world_position_x"], m["world_position_z"])
            self._latest_gforce_lat = m["g_force_lateral"]
            self._latest_gforce_lon = m["g_force_longitudinal"]
            self._latest_x = m["world_position_x"]
            self._latest_z = m["world_position_z"]

        if "car_telemetry" in packet:
            t = packet["car_telemetry"]
            self.speed_var.set(str(t["speed_kph"]))
            gear = t["gear"]
            self.gear_var.set("R" if gear < 0 else ("N" if gear == 0 else str(gear)))
            self.rpm_bar["value"] = t["engine_rpm"]
            self.throttle_bar["value"] = t["throttle"] * 100
            self.brake_bar["value"] = t["brake"] * 100
            self.drs_var.set("DRS open" if t["drs"] else "DRS closed")

            self.speed_live_chart.push(t["speed_kph"])
            self.throttle_live_chart.push(t["throttle"])
            self.brake_live_chart.push(t["brake"])

            sample = {
                "t": header.get("session_time", 0),
                "distance": self._latest_lap_distance,
                "x": self._latest_x,
                "z": self._latest_z,
                "speed": t["speed_kph"],
                "throttle": t["throttle"],
                "brake": t["brake"],
                "steer": t["steer"],
                "gear": t["gear"],
                "rpm": t["engine_rpm"],
                "drs": t["drs"],
                "engine_temp": t["engine_temperature"],
                "gforce_lat": self._latest_gforce_lat,
                "gforce_lon": self._latest_gforce_lon,
                "ers": self._latest_ers,
                "compound": self._latest_compound,
                "fuel_remaining_laps": self._latest_fuel_remaining_laps,
                "tyres_age_laps": self._latest_tyres_age_laps,
            }
            for wheel in ("rear_left", "rear_right", "front_left", "front_right"):
                sample[f"tyre_surface_{wheel}"] = t["tyre_surface_temperatures"][wheel]
                sample[f"tyre_inner_{wheel}"] = t["tyre_inner_temperatures"][wheel]
                sample[f"brake_temp_{wheel}"] = t["brake_temperatures"][wheel]
                sample[f"tyre_pressure_{wheel}"] = t["tyre_pressures"][wheel]

            self.telemetry_tab.update_sample(sample)
            self.recorder.on_telemetry_sample(self._filter_for_recording(sample))

            wheel_map = {"FL": "front_left", "FR": "front_right", "RL": "rear_left", "RR": "rear_right"}
            for name, key in wheel_map.items():
                _, _, temp_var = self.tyre_labels[name]
                temp_var.set(f"{t['tyre_surface_temperatures'][key]} C")

        if "car_status" in packet:
            s = packet["car_status"]
            self.ers_bar["value"] = s["ers_store_energy"]
            self._latest_ers = s["ers_store_energy"]
            self._latest_compound = s["visual_tyre_compound"]
            self._latest_fuel_remaining_laps = s["fuel_remaining_laps"]
            self._latest_tyres_age_laps = s["tyres_age_laps"]
            letter, color = COMPOUND_COLORS.get(s["visual_tyre_compound"], ("?", MUTED))
            for name, (title, wear, temp) in self.tyre_labels.items():
                title.set(f"{name} {letter}")
            self.fuel_var.set(f"{s['fuel_remaining_laps']:.1f} laps left")
            self.tyre_age_var.set(f"tyres: {s['tyres_age_laps']} laps old")

        if "car_damage" in packet:
            d = packet["car_damage"]
            wheel_map = {"FL": "front_left", "FR": "front_right", "RL": "rear_left", "RR": "rear_right"}
            for name, key in wheel_map.items():
                _, wear_var, _ = self.tyre_labels[name]
                wear_var.set(f"wear {d['tyres_wear'][key]:.0f}%")
            self.wing_damage_var.set(
                f"wings FL {d['front_left_wing_damage']}% / FR {d['front_right_wing_damage']}% / R {d['rear_wing_damage']}%"
            )
            self.body_damage_var.set(
                f"floor {d['floor_damage']}% · diffuser {d['diffuser_damage']}% · gearbox {d['gearbox_damage']}% · engine {d['engine_damage']}%"
            )

        if "lap_data" in packet:
            lap = packet["lap_data"]
            self.position_var.set(f"P{lap['car_position']}")
            self.current_lap_var.set(fmt_time(lap["current_lap_time"]))
            self.last_lap_var.set(fmt_time(lap["last_lap_time"]))
            self.sector1_var.set(fmt_time(lap["sector1_time"]))
            self.sector2_var.set(fmt_time(lap["sector2_time"]))
            self._latest_lap_distance = lap["lap_distance"]

            # The UDP spec has no sector-3 field at all - the game only ever
            # reports sector1/sector2. The instant a lap completes,
            # lastLapTime updates to the lap that just finished, but
            # sector1Time/sector2Time have already reset to the NEW lap (0
            # initially) - so sector 3 has to be derived from the sector
            # times seen just BEFORE this flip, not the ones in this packet.
            just_completed = (
                self._prev_lap_num is not None
                and lap["current_lap_num"] != self._prev_lap_num
                and lap["last_lap_time"] > 0
            )
            s3 = 0.0
            if just_completed:
                s3 = lap["last_lap_time"] - self._prev_sector1 - self._prev_sector2
                self.sector3_var.set(fmt_time(s3) if s3 > 0 else "-:--.---")

            was_recording_lap = self.recorder.current_lap_num
            self.recorder.on_lap_data(lap, sector1=self._prev_sector1, sector2=self._prev_sector2, sector3=s3)

            self._prev_lap_num = lap["current_lap_num"]
            self._prev_sector1 = lap["sector1_time"]
            self._prev_sector2 = lap["sector2_time"]

            if was_recording_lap is not None and was_recording_lap != self.recorder.current_lap_num:
                # a lap just got flushed to disk - clear the live traces so
                # the next lap starts its chart from empty, same as the car
                # crossing the line resets sector timing
                self.speed_live_chart.clear()
                self.throttle_live_chart.clear()
                self.brake_live_chart.clear()
                self.telemetry_tab.reset()
                self.map_canvas.reset()


def main():
    root = tk.Tk()
    DashboardApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
