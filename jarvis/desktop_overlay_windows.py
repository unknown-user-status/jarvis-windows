"""JARVIS Windows Desktop Overlay - Simple floating status window."""
import asyncio
import logging
import platform
import threading
import tkinter as tk
from tkinter import ttk
from typing import Optional
import websockets
import json

logger = logging.getLogger("jarvis.desktop_overlay")

IS_WINDOWS = platform.system() == "Windows"


class JarvisDesktopOverlay:
    """Floating desktop overlay for JARVIS status on Windows."""

    def __init__(self, host: str = "localhost", port: int = 8741):
        self.host = host
        self.port = port
        self.root = None
        self.status_label = None
        self.message_label = None
        self.ws_task = None
        self.running = False

    def create_window(self):
        """Create the overlay window."""
        self.root = tk.Tk()
        self.root.title("JARVIS")
        self.root.geometry("300x150")
        self.root.attributes("-topmost", True)  # Always on top
        self.root.attributes("-alpha", 0.9)  # Semi-transparent

        # Position in bottom-right corner
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = screen_width - 320
        y = screen_height - 170
        self.root.geometry(f"+{x}+{y}")

        # Style
        style = ttk.Style()
        style.theme_use('clam')

        # Status indicator
        status_frame = ttk.Frame(self.root)
        status_frame.pack(fill=tk.X, padx=10, pady=5)

        self.status_canvas = tk.Canvas(status_frame, width=20, height=20, bg="black", highlightthickness=0)
        self.status_canvas.pack(side=tk.LEFT, padx=5)
        self.status_indicator = self.status_canvas.create_oval(5, 5, 15, 15, fill="gray")

        self.status_label = ttk.Label(status_frame, text="Standing By", font=("Arial", 10, "bold"))
        self.status_label.pack(side=tk.LEFT)

        # Message display
        message_frame = ttk.Frame(self.root)
        message_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.message_label = ttk.Label(
            message_frame,
            text="JARVIS Ready",
            wraplength=280,
            font=("Arial", 9),
            justify=tk.CENTER
        )
        self.message_label.pack(expand=True)

        # Close button
        close_btn = ttk.Button(self.root, text="Hide", command=self.hide_window)
        close_btn.pack(pady=5)

        # Make window draggable
        self.root.bind("<Button-1>", self.start_move)
        self.root.bind("<B1-Motion>", self.do_move)

    def start_move(self, event):
        """Start moving window."""
        self._drag_data = {"x": event.x, "y": event.y}

    def do_move(self, event):
        """Move window."""
        x = self.root.winfo_x() + (event.x - self._drag_data["x"])
        y = self.root.winfo_y() + (event.y - self._drag_data["y"])
        self.root.geometry(f"+{x}+{y}")

    def hide_window(self):
        """Hide the window (don't destroy)."""
        if self.root:
            self.root.withdraw()

    def show_window(self):
        """Show the window."""
        if self.root:
            self.root.deiconify()

    def set_status(self, status: str, color: str = "gray"):
        """Update status indicator and label."""
        if self.status_canvas and self.status_label:
            self.status_canvas.itemconfig(self.status_indicator, fill=color)
            self.status_label.config(text=status)

    def set_message(self, message: str):
        """Update message display."""
        if self.message_label:
            self.message_label.config(text=message)

    async def websocket_client(self):
        """Connect to JARVIS WebSocket for status updates."""
        uri = f"ws://{self.host}:{self.port}/ws"
        logger.info(f"Connecting to WebSocket: {uri}")

        try:
            async with websockets.connect(uri) as websocket:
                logger.info("WebSocket connected")
                self.set_status("Connected", "green")
                self.set_message("JARVIS Online")

                while self.running:
                    try:
                        message = await websocket.recv()
                        data = json.loads(message)

                        if data.get("type") == "voice_state":
                            is_speaking = data.get("speaking", False)
                            if is_speaking:
                                self.set_status("Speaking", "blue")
                                user_text = data.get("user_text", "")
                                if user_text:
                                    self.set_message(f"You: {user_text}")
                            else:
                                self.set_status("Listening", "yellow")
                                self.set_message("Listening...")

                        elif data.get("type") == "overlay_state":
                            state = data.get("state", "idle")
                            text = data.get("text", "")

                            if state == "listening":
                                self.set_status("Listening", "yellow")
                                self.set_message("Listening...")
                            elif state == "thinking":
                                self.set_status("Processing", "orange")
                                self.set_message("Thinking...")
                            elif state == "speaking":
                                self.set_status("Speaking", "blue")
                                self.set_message(text)
                            else:  # idle
                                self.set_status("Standing By", "gray")
                                self.set_message("JARVIS Ready")

                    except Exception as e:
                        logger.error("WebSocket message error: %s", e)
                        break

        except Exception as e:
            logger.error("WebSocket connection error: %s", e)
            self.set_status("Disconnected", "red")
            self.set_message("Connection Lost")

    def run(self):
        """Run the overlay window."""
        if not IS_WINDOWS:
            logger.warning("Desktop overlay is Windows-only")
            return

        self.create_window()
        self.running = True

        # Start WebSocket client in separate thread
        def run_websocket():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            loop.run_until_complete(self.websocket_client())

        ws_thread = threading.Thread(target=run_websocket, daemon=True)
        ws_thread.start()

        # Run Tkinter main loop
        try:
            self.root.mainloop()
        finally:
            self.running = False
            logger.info("Desktop overlay closed")


def start_overlay(host: str = "localhost", port: int = 8741):
    """Start the desktop overlay."""
    overlay = JarvisDesktopOverlay(host, port)
    overlay.run()


if __name__ == "__main__":
    # Test the overlay
    print("Starting JARVIS Desktop Overlay...")
    start_overlay()
