import os, sys, socket, subprocess, webbrowser, tkinter as tk, signal, json

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
APP_PY = os.path.join(SCRIPT_DIR, "app.py")

def get_lan_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

class DesktopApp:
    def __init__(self):
        self.server_proc = None
        self.root = tk.Tk()
        self.root.title("Shopping Rebate System")
        self.root.geometry("420x300")
        self.root.resizable(False, False)
        self._build_ui()
        self._start_server()
        self.root.after(1500, self._open_browser)

    def _build_ui(self):
        self.root.configure(bg="#1a1a2e")
        tk.Label(self.root, text="Shopping Rebate System", font=("Microsoft YaHei", 16, "bold"),
                 fg="#e94560", bg="#1a1a2e").pack(pady=(20, 5))
        tk.Label(self.root, text="Server Status", font=("Microsoft YaHei", 10),
                 fg="#888", bg="#1a1a2e").pack()

        sf = tk.Frame(self.root, bg="#1a1a2e"); sf.pack(pady=(10, 5))
        self.dot = tk.Canvas(sf, width=16, height=16, bg="#1a1a2e", highlightthickness=0)
        self.dot.pack(side=tk.LEFT, padx=(0, 8))
        self.dot_id = self.dot.create_oval(2, 2, 14, 14, fill="#ff8800", outline="")
        self.status_lbl = tk.Label(sf, text="STARTING...", font=("Consolas", 11),
                                   fg="#ff8800", bg="#1a1a2e")
        self.status_lbl.pack(side=tk.LEFT)

        uf = tk.Frame(self.root, bg="#16213e"); uf.pack(fill=tk.X, padx=20, pady=(10, 5))
        tk.Label(uf, text="DESKTOP", font=("Consolas", 9, "bold"), fg="#0f3460", bg="#16213e").pack(anchor=tk.W, padx=10, pady=(8,0))
        self.local_lbl = tk.Label(uf, text="http://localhost:5000", font=("Consolas", 10),
                                  fg="#00ff88", bg="#16213e", cursor="hand2")
        self.local_lbl.pack(anchor=tk.W, padx=10, pady=(0,2))
        self.local_lbl.bind("<Button-1>", lambda e: webbrowser.open("http://localhost:5000"))

        mf = tk.Frame(self.root, bg="#16213e"); mf.pack(fill=tk.X, padx=20, pady=(0, 5))
        tk.Label(mf, text="MOBILE", font=("Consolas", 9, "bold"), fg="#e94560", bg="#16213e").pack(anchor=tk.W, padx=10, pady=(8,0))
        self.mobile_lbl = tk.Label(mf, text="http://" + get_lan_ip() + ":5000", font=("Consolas", 10),
                                   fg="#ffaa00", bg="#16213e")
        self.mobile_lbl.pack(anchor=tk.W, padx=10, pady=(0,2))

        tk.Label(self.root, text="OPEN the URL above in phone browser", font=("Microsoft YaHei", 8),
                 fg="#555", bg="#1a1a2e").pack(pady=(2, 8))

        bf = tk.Frame(self.root, bg="#1a1a2e"); bf.pack(pady=(0, 10))
        self.open_btn = tk.Button(bf, text="OPEN IN BROWSER", command=self._open_browser,
                                  bg="#0f3460", fg="white", font=("Microsoft YaHei", 10, "bold"),
                                  relief=tk.FLAT, padx=20, pady=8, cursor="hand2", state=tk.DISABLED)
        self.open_btn.pack(side=tk.LEFT, padx=5)
        self.stop_btn = tk.Button(bf, text="STOP SERVER", command=self._stop_server,
                                  bg="#e94560", fg="white", font=("Microsoft YaHei", 10, "bold"),
                                  relief=tk.FLAT, padx=20, pady=8, cursor="hand2")
        self.stop_btn.pack(side=tk.LEFT, padx=5)

        tk.Label(self.root, text="v1.0", font=("Consolas", 7), fg="#333", bg="#1a1a2e").pack(side=tk.BOTTOM, pady=5)

    def _update_status(self, running):
        if running:
            self.dot.itemconfig(self.dot_id, fill="#00ff88")
            self.status_lbl.config(text="RUNNING", fg="#00ff88")
            self.open_btn.config(state=tk.NORMAL)
        else:
            self.dot.itemconfig(self.dot_id, fill="#e94560")
            self.status_lbl.config(text="STOPPED", fg="#e94560")
            self.open_btn.config(state=tk.DISABLED)

    def _start_server(self):
        self.server_proc = subprocess.Popen(
            [sys.executable, APP_PY],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            cwd=SCRIPT_DIR
        )
        self.root.after(1000, self._check_server)

    def _check_server(self):
        if self.server_proc and self.server_proc.poll() is None:
            self._update_status(True)
        else:
            self.root.after(1000, self._check_server)

    def _stop_server(self):
        if self.server_proc:
            self.server_proc.terminate()
            try:
                self.server_proc.wait(timeout=3)
            except:
                self.server_proc.kill()
            self.server_proc = None
        self._update_status(False)
        self.mobile_lbl.config(text="Server stopped")

    def _open_browser(self):
        webbrowser.open("http://localhost:5000")

    def run(self):
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        self.root.mainloop()

    def _on_close(self):
        self._stop_server()
        self.root.destroy()

if __name__ == "__main__":
    app = DesktopApp()
    app.run()