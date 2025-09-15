import tkinter as tk
from tkinter import ttk
import threading
import time
import os
import cv2
import mss
import numpy as np
from PIL import Image

class ScreenRecorder:
    def __init__(self, root):
        self.root = root
        self.root.title("Screen Recorder")
        self.root.geometry("300x150")

        self.is_recording = False
        self.recording_thread = None
        self.output_dir = "C:/in"
        self.fps = 30
        self.frame_time = 1 / self.fps

        # Create output directory if it doesn't exist
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)

        # GUI Elements
        self.style = ttk.Style()
        self.style.configure("TButton", padding=6, relief="flat", font=('Helvetica', 10))

        self.main_frame = ttk.Frame(self.root, padding="20")
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        self.status_label = ttk.Label(self.main_frame, text="Status: Idle", font=('Helvetica', 10))
        self.status_label.pack(pady=5)

        self.toggle_button = ttk.Button(self.main_frame, text="Start Recording", command=self.toggle_recording)
        self.toggle_button.pack(pady=10)

        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def get_next_filename(self):
        i = 1
        while True:
            filename = os.path.join(self.output_dir, f"rec_{i:03d}.mp4")
            if not os.path.exists(filename):
                return filename
            i += 1

    def toggle_recording(self):
        if self.is_recording:
            self.stop_recording()
        else:
            self.start_recording()

    def start_recording(self):
        self.is_recording = True
        self.toggle_button.config(text="Stop Recording")
        self.status_label.config(text="Status: Recording...")

        self.recording_thread = threading.Thread(target=self.record_screen)
        self.recording_thread.start()

    def stop_recording(self):
        self.is_recording = False
        if self.recording_thread:
            self.recording_thread.join() # Wait for the thread to finish
        self.toggle_button.config(text="Start Recording")
        self.status_label.config(text="Status: Stopped")

    def record_screen(self):
        filename = self.get_next_filename()

        with mss.mss() as sct:
            # Get information of monitor 1
            monitor = sct.monitors[1]
            width, height = monitor["width"], monitor["height"]

            fourcc = cv2.VideoWriter_fourcc(*"mp4v")
            out = cv2.VideoWriter(filename, fourcc, self.fps, (width, height))

            while self.is_recording:
                start_time = time.perf_counter()

                # Grab the data
                img = sct.grab(monitor)

                # Convert to numpy array
                frame = np.array(img)

                # Convert from BGRA to BGR
                frame_bgr = cv2.cvtColor(frame, cv2.COLOR_BGRA2BGR)

                out.write(frame_bgr)

                end_time = time.perf_counter()
                elapsed_time = end_time - start_time

                sleep_time = self.frame_time - elapsed_time
                if sleep_time > 0:
                    time.sleep(sleep_time)

            out.release()
            self.status_label.config(text=f"Status: Saved to {filename}")

    def on_closing(self):
        if self.is_recording:
            self.stop_recording()
        self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = ScreenRecorder(root)
    root.mainloop()
