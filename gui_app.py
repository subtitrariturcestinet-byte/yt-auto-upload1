"""
gui_app.py
Poora YouTube automation tool ek GUI window mein — har feature ka apna button.

Chalane ka tareeka:
    python gui_app.py
"""

import os
import shutil
import threading
import queue
import tkinter as tk
from tkinter import ttk, filedialog, simpledialog, messagebox, scrolledtext

import config_manager
import paths
from channels_config import CHANNELS

config_manager.load_env()

log_queue = queue.Queue()


def log(msg: str):
    log_queue.put(str(msg))


class RedirectPrint:
    """print() ke output ko bhi log panel mein bhejta hai."""
    def write(self, text):
        if text.strip():
            log_queue.put(text.strip())

    def flush(self):
        pass


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("YouTube Auto Upload Agent — 4 Channels")
        self.geometry("880x720")

        notebook = ttk.Notebook(self)
        notebook.pack(fill="both", expand=True, padx=10, pady=(10, 5))

        self.setup_tab = ttk.Frame(notebook)
        self.t2v_tab = ttk.Frame(notebook)
        self.upload_tab = ttk.Frame(notebook)

        notebook.add(self.setup_tab, text="1. Setup")
        notebook.add(self.t2v_tab, text="2. Text-to-Video")
        notebook.add(self.upload_tab, text="3. Upload Existing Video")

        self._build_setup_tab()
        self._build_t2v_tab()
        self._build_upload_tab()

        # Log panel (sab tabs ke neeche, common)
        log_frame = ttk.LabelFrame(self, text="Log")
        log_frame.pack(fill="both", expand=False, padx=10, pady=(0, 10))
        self.log_box = scrolledtext.ScrolledText(log_frame, height=12, state="disabled", bg="#111", fg="#0f0")
        self.log_box.pack(fill="both", expand=True)

        self.after(200, self._poll_log)

    # ---------- shared helpers ----------

    def _poll_log(self):
        while not log_queue.empty():
            msg = log_queue.get_nowait()
            self.log_box.configure(state="normal")
            self.log_box.insert("end", msg + "\n")
            self.log_box.see("end")
            self.log_box.configure(state="disabled")
        self.after(200, self._poll_log)

    def _run_bg(self, func, *args):
        """Kisi bhi lambe kaam ko background thread mein chalata hai taake GUI freeze na ho."""
        def wrapper():
            try:
                func(*args)
                log(">>> Done.")
            except Exception as e:
                log(f">>> ERROR: {e}")
        threading.Thread(target=wrapper, daemon=True).start()

    # ---------- Tab 1: Setup ----------

    def _build_setup_tab(self):
        f = self.setup_tab

        keys_frame = ttk.LabelFrame(f, text="API Keys")
        keys_frame.pack(fill="x", padx=10, pady=10)

        ttk.Button(keys_frame, text="Set Anthropic API Key",
                   command=lambda: self._set_key("ANTHROPIC_API_KEY")).grid(row=0, column=0, padx=8, pady=8)
        ttk.Button(keys_frame, text="Set xAI (Grok) API Key",
                   command=lambda: self._set_key("XAI_API_KEY")).grid(row=0, column=1, padx=8, pady=8)
        ttk.Button(keys_frame, text="Select client_secret.json (Google)",
                   command=self._select_client_secret).grid(row=0, column=2, padx=8, pady=8)

        self.key_status = ttk.Label(keys_frame, text=self._key_status_text())
        self.key_status.grid(row=1, column=0, columnspan=3, padx=8, pady=(0, 8), sticky="w")

        channels_frame = ttk.LabelFrame(f, text="Channel Login (har channel ek baar login karo)")
        channels_frame.pack(fill="x", padx=10, pady=10)

        for i, ch_key in enumerate(CHANNELS.keys()):
            ttk.Button(
                channels_frame, text=f"Login: {ch_key}",
                command=lambda c=ch_key: self._run_bg(self._login_channel, c),
            ).grid(row=0, column=i, padx=8, pady=8)

        info = ttk.Label(
            f, wraplength=800, justify="left",
            text=("Setup order: (1) Anthropic key (2) xAI key agar Text-to-Video use karna hai "
                  "(3) client_secret.json Google Cloud Console se download karke select karo "
                  "(4) har channel ke liye Login button dabao — browser khulega, us channel wale "
                  "account se login karo.")
        )
        info.pack(fill="x", padx=10, pady=10)

    def _key_status_text(self):
        a = "SET" if config_manager.get_key("ANTHROPIC_API_KEY") else "NOT SET"
        x = "SET" if config_manager.get_key("XAI_API_KEY") else "NOT SET"
        c = "SET" if os.path.exists(paths.path("client_secret.json")) else "NOT SET"
        return f"Anthropic key: {a}   |   xAI key: {x}   |   client_secret.json: {c}"

    def _set_key(self, env_name: str):
        val = simpledialog.askstring(f"{env_name}", f"{env_name} yahan paste karo:", show="*")
        if val:
            config_manager.save_key(env_name, val)
            log(f"{env_name} save ho gayi.")
            self.key_status.configure(text=self._key_status_text())

    def _select_client_secret(self):
        path = filedialog.askopenfilename(title="client_secret.json select karo", filetypes=[("JSON", "*.json")])
        if path:
            shutil.copy(path, paths.path("client_secret.json"))
            log("client_secret.json save ho gayi.")
            self.key_status.configure(text=self._key_status_text())

    def _login_channel(self, channel_key):
        from auth import get_youtube_client
        log(f"{channel_key} ke liye browser khul raha hai...")
        get_youtube_client(channel_key)
        log(f"{channel_key} login successful, token save ho gaya.")

    # ---------- Tab 2: Text-to-Video ----------

    def _build_t2v_tab(self):
        f = self.t2v_tab

        ttk.Label(f, text="Apna video script/text yahan likho:").pack(anchor="w", padx=10, pady=(10, 0))
        self.script_box = scrolledtext.ScrolledText(f, height=12)
        self.script_box.pack(fill="both", expand=False, padx=10, pady=5)

        btn_row = ttk.Frame(f)
        btn_row.pack(fill="x", padx=10)
        ttk.Button(btn_row, text="Load script from file", command=self._load_script_file).pack(side="left", padx=4)
        ttk.Button(btn_row, text="Save script to file", command=self._save_script_file).pack(side="left", padx=4)

        self.t2v_publish_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(f, text="Seedha Public karo (default: Private, review ke liye)",
                         variable=self.t2v_publish_var).pack(anchor="w", padx=10, pady=8)

        gen_frame = ttk.LabelFrame(f, text="Generate Video + Upload — channel chuno")
        gen_frame.pack(fill="x", padx=10, pady=10)

        for i, ch_key in enumerate(CHANNELS.keys()):
            ttk.Button(
                gen_frame, text=f"Generate & Upload: {ch_key}",
                command=lambda c=ch_key: self._start_generate_upload(c),
            ).grid(row=0, column=i, padx=8, pady=8)

        cost_note = ttk.Label(
            f, wraplength=800, justify="left",
            foreground="#a33",
            text=("Yaad rahe: Grok video generation paid hai (~$0.07/second). Script jitna lamba, "
                  "utne zyada scenes/clips banenge aur cost badhegi.")
        )
        cost_note.pack(fill="x", padx=10, pady=5)

    def _load_script_file(self):
        path = filedialog.askopenfilename(title="Script file select karo", filetypes=[("Text", "*.txt")])
        if path:
            with open(path, "r", encoding="utf-8") as fh:
                content = fh.read()
            self.script_box.delete("1.0", "end")
            self.script_box.insert("1.0", content)

    def _save_script_file(self):
        path = filedialog.asksaveasfilename(defaultextension=".txt", initialfile="script.txt")
        if path:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(self.script_box.get("1.0", "end").strip())
            log(f"Script save ho gaya: {path}")

    def _start_generate_upload(self, channel_key):
        script_text = self.script_box.get("1.0", "end").strip()
        if not script_text:
            messagebox.showwarning("Script khali hai", "Pehle script box mein apna text likho.")
            return
        if not config_manager.get_key("ANTHROPIC_API_KEY"):
            messagebox.showwarning("API Key missing", "Pehle Setup tab mein Anthropic API key set karo.")
            return
        if not config_manager.get_key("XAI_API_KEY"):
            messagebox.showwarning("API Key missing", "Pehle Setup tab mein xAI API key set karo.")
            return

        with open(paths.path("script.txt"), "w", encoding="utf-8") as fh:
            fh.write(script_text)

        publish = self.t2v_publish_var.get()
        log(f"=== {channel_key}: Text-to-Video pipeline shuru ===")
        self._run_bg(self._run_generate_upload, channel_key, publish)

    def _run_generate_upload(self, channel_key, publish):
        import generate_and_upload
        generate_and_upload.run(channel_key, paths.path("script.txt"), publish)

    # ---------- Tab 3: Upload Existing Video ----------

    def _build_upload_tab(self):
        f = self.upload_tab

        ttk.Label(f, text="Video file select karo:").pack(anchor="w", padx=10, pady=(10, 0))
        pick_row = ttk.Frame(f)
        pick_row.pack(fill="x", padx=10, pady=5)
        self.video_path_var = tk.StringVar(value="(koi file select nahi hui)")
        ttk.Label(pick_row, textvariable=self.video_path_var).pack(side="left", padx=(0, 8))
        ttk.Button(pick_row, text="Browse...", command=self._browse_video).pack(side="left")

        self.upload_publish_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(f, text="Seedha Public karo (default: Private, review ke liye)",
                         variable=self.upload_publish_var).pack(anchor="w", padx=10, pady=8)

        up_frame = ttk.LabelFrame(f, text="Upload — channel chuno")
        up_frame.pack(fill="x", padx=10, pady=10)

        for i, ch_key in enumerate(CHANNELS.keys()):
            ttk.Button(
                up_frame, text=f"Upload: {ch_key}",
                command=lambda c=ch_key: self._start_upload(c),
            ).grid(row=0, column=i, padx=8, pady=8)

    def _browse_video(self):
        path = filedialog.askopenfilename(
            title="Video file select karo",
            filetypes=[("Video files", "*.mp4 *.mov *.mkv *.avi"), ("All files", "*.*")],
        )
        if path:
            self.video_path_var.set(path)

    def _start_upload(self, channel_key):
        path = self.video_path_var.get()
        if not path or not os.path.exists(path):
            messagebox.showwarning("Video missing", "Pehle koi valid video file select karo.")
            return
        if not config_manager.get_key("ANTHROPIC_API_KEY"):
            messagebox.showwarning("API Key missing", "Pehle Setup tab mein Anthropic API key set karo.")
            return

        publish = self.upload_publish_var.get()
        log(f"=== {channel_key}: Upload shuru ===")
        self._run_bg(self._run_upload, path, channel_key, publish)

    def _run_upload(self, video_path, channel_key, publish):
        import main as upload_main
        upload_main.run(video_path, channel_key, publish)


if __name__ == "__main__":
    import sys
    sys.stdout = RedirectPrint()
    app = App()
    app.mainloop()
