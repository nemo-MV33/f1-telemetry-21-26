"""Background UDP listener. Runs on its own thread so the GUI never blocks
waiting on a socket read; decoded packets get pushed onto a queue the GUI
polls on its own schedule via Tk's `.after()`.
"""

from __future__ import annotations

import queue
import socket
import threading

from f1_telemetry import decode_packet


class TelemetryListener:
    def __init__(self, port: int = 20777):
        self.port = port
        self.queue: "queue.Queue[dict]" = queue.Queue(maxsize=500)
        self._sock: socket.socket | None = None
        self._thread: threading.Thread | None = None
        self._running = False

    def start(self):
        if self._running:
            return
        self._running = True
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def stop(self):
        self._running = False
        if self._sock is not None:
            self._sock.close()

    def _run(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        sock.settimeout(1.0)
        try:
            sock.bind(("0.0.0.0", self.port))
        except OSError:
            # Port already in use (another instance, or the game's own
            # listener) - surface as a decode-less packet the GUI can show
            # as a connection error instead of crashing the thread silently.
            self.queue.put({"error": f"could not bind UDP port {self.port}"})
            self._running = False
            return
        self._sock = sock

        while self._running:
            try:
                data, _ = sock.recvfrom(2048)
            except socket.timeout:
                continue
            except OSError:
                break
            result = decode_packet(data)
            if result is None:
                continue
            try:
                self.queue.put_nowait(result)
            except queue.Full:
                # GUI is falling behind - drop the packet rather than block
                # the socket thread and start dropping actual UDP datagrams.
                pass
        sock.close()
