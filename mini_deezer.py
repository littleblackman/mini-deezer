#!/usr/bin/env python3
import sys
import subprocess
import tkinter as tk
from tkinter import ttk
from pathlib import Path
from io import BytesIO
from urllib.request import urlopen
from urllib.parse import urlparse
import tempfile
import os

try:
    from PIL import Image
    PIL_OK = True
except Exception:
    PIL_OK = False

PREFERRED_PLAYERS = ["deezer", "chromium", "chrome", "google-chrome", "firefox", "brave", "vivaldi", "opera"]

def sh(args, text=True, timeout=1.5):
    try:
        return subprocess.check_output(args, text=text, timeout=timeout).strip()
    except Exception:
        return ""

def has(cmd):
    return bool(sh(["which", cmd]))

def list_players():
    out = sh(["playerctl", "-l"])
    return [p for p in out.splitlines() if p]

def clean_player_name(name: str):
    return name.split(".")[0] if "." in name else name

def pick_player():
    players = list_players()
    if not players:
        return None
    for p in players:
        if "deezer" in p.lower():
            return p
    for pref in PREFERRED_PLAYERS:
        for p in players:
            if pref in p.lower():
                return p
    return players[0]

class MiniDeezer(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("My Mini Deezer")
        try:
            self.wm_class("MiniDeezer", "MiniDeezer")
        except Exception:
            pass

        self.protocol("WM_DELETE_WINDOW", self.on_close)
        self.resizable(False, False)
        self.attributes("-topmost", True)
        self.geometry("210x400+20+900")  # largeur réduite

        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except Exception:
            pass

        self.player = pick_player()
        self.players_cache = list_players()
        self.last_art_url = None
        self.art_img = None
        self.temp_art_path = None

        self.player_var = tk.StringVar(value=clean_player_name(self.player or "aucun"))
        self.title_var = tk.StringVar(value="")
        self.artist_var = tk.StringVar(value="")
        self.album_var = tk.StringVar(value="")
        self.volume_var = tk.StringVar(value="")

        root = ttk.Frame(self, padding=6)
        root.pack(fill="both", expand=True)

        # Titre
        self.title_lbl = ttk.Label(
            root, textvariable=self.title_var,
            font=("TkDefaultFont", 10, "bold"),
            anchor="center", wraplength=200, justify="center"
        )
        self.title_lbl.pack(fill="x", pady=(0,4))

        # Artiste
        ttk.Label(root, textvariable=self.artist_var, font=("TkDefaultFont", 9, "italic"),
                  anchor="center", foreground="#444").pack(fill="x", pady=(0,8))
        ttk.Label(root, textvariable=self.album_var, font=("TkDefaultFont", 9),
          anchor="center", foreground="#666").pack(fill="x", pady=(0,8))

        # Boutons en deux lignes
        controls = ttk.Frame(root)
        controls.pack(pady=(0,6))

        row1 = ttk.Frame(controls)
        row1.pack(pady=(0,4))
        ttk.Button(row1, text="⏮", width=3, command=self.previous).pack(side="left", padx=4)
        ttk.Button(row1, text="⏯", width=3, command=self.playpause).pack(side="left", padx=4)
        ttk.Button(row1, text="⏭", width=3, command=self.next).pack(side="left", padx=4)

        row2 = ttk.Frame(controls)
        row2.pack()
        ttk.Button(row2, text="🔉", width=3, command=lambda: self.vol_change(-0.05)).pack(side="left", padx=4)
        ttk.Button(row2, text="🔊", width=3, command=lambda: self.vol_change(+0.05)).pack(side="left", padx=4)
        ttk.Button(row2, text="🔇", width=3, command=self.mute_toggle).pack(side="left", padx=4)

        # Jaquette
        self.art_label = ttk.Label(root, anchor="center")
        self.art_label.pack(pady=(8,8))

        # Footer
        footer = ttk.Frame(root)
        footer.pack(fill="x")
        self.player_btn = ttk.Button(footer, textvariable=self.player_var, command=self.open_player_picker)
        self.player_btn.pack(side="left")
        ttk.Button(footer, text="⟳", width=3, command=self.refresh_player_list).pack(side="left", padx=(4,0))
        #ttk.Label(footer, textvariable=self.volume_var, anchor="e").pack(side="right")

        self.update_volume_label()
        self.poll_metadata()

    # --- Volume ---
    def wpctl_get(self):
        if not has("wpctl"):
            return None
        out = sh(["wpctl", "get-volume", "@DEFAULT_AUDIO_SINK@"])
        if out.startswith("Volume:"):
            try:
                return float(out.split()[1])
            except Exception:
                return None
        return None

    def pactl_get(self):
        if not has("pactl"):
            return None
        out = sh(["pactl", "get-sink-volume", "@DEFAULT_SINK@"])
        for tok in out.split():
            if tok.endswith("%"):
                return int(tok[:-1]) / 100.0
        return None

    def update_volume_label(self):
        vol = self.wpctl_get()
        if vol is None:
            vol = self.pactl_get()
        self.volume_var.set(f"Vol: {int(round(vol*100))}%" if vol is not None else "")

    def vol_change(self, delta):
        if has("wpctl"):
            sh(["wpctl", "set-volume", "@DEFAULT_AUDIO_SINK@", f"{round(abs(delta*100))}%{'+' if delta>0 else '-'}"])
        elif has("pactl"):
            sh(["pactl", "set-sink-volume", "@DEFAULT_SINK@", f"{'+' if delta>0 else '-'}{int(abs(delta*100))}%"])
        self.update_volume_label()

    def mute_toggle(self):
        if has("wpctl"):
            sh(["wpctl", "set-mute", "@DEFAULT_AUDIO_SINK@", "toggle"])
        elif has("pactl"):
            sh(["pactl", "set-sink-mute", "@DEFAULT_SINK@", "toggle"])
        self.update_volume_label()

    # --- Player ---
    def refresh_player_list(self):
        self.players_cache = list_players()
        if self.player not in self.players_cache:
            self.player = pick_player()
            self.player_var.set(clean_player_name(self.player or "aucun"))

    def open_player_picker(self):
        self.refresh_player_list()
        win = tk.Toplevel(self)
        win.title("Choisir un player")
        lb = tk.Listbox(win)
        for p in self.players_cache:
            lb.insert("end", clean_player_name(p))
        lb.pack(fill="both", expand=True, padx=8, pady=8)

        def select_and_close():
            sel = lb.curselection()
            if sel:
                self.player = self.players_cache[sel[0]]
                self.player_var.set(clean_player_name(self.player))
                self.poll_metadata(force=True)
            win.destroy()

        lb.bind("<Double-Button-1>", lambda e: select_and_close())
        ttk.Button(win, text="OK", command=select_and_close).pack(pady=(0,8))

    # --- Transport ---
    def run_playerctl(self, *cmd):
        if not self.player:
            return ""
        return sh(["playerctl", "--player", self.player, *cmd])

    def previous(self):
        self.run_playerctl("previous")
        self.poll_metadata(force=True)

    def playpause(self):
        self.run_playerctl("play-pause")
        self.poll_metadata(force=True)

    def next(self):
        self.run_playerctl("next")
        self.poll_metadata(force=True)

    # --- Jaquette ---
    def load_art(self, url, size=150):
        self.art_img = None
        self.art_label.configure(image="", text="")
        try:
            parsed = urlparse(url)
            if parsed.scheme in ("http", "https"):
                data = urlopen(url, timeout=3).read()
                if PIL_OK:
                    im = Image.open(BytesIO(data)).convert("RGBA")
                    im.thumbnail((size, size))
                    buf = BytesIO()
                    im.save(buf, "PNG")
                    self.art_img = tk.PhotoImage(data=buf.getvalue())
                    self.art_label.configure(image=self.art_img)
                else:
                    tmp = tempfile.mktemp(suffix=".png")
                    with open(tmp, "wb") as f:
                        f.write(data)
                    self.art_img = tk.PhotoImage(file=tmp)
                    self.art_label.configure(image=self.art_img)
            elif parsed.scheme == "file":
                self.art_img = tk.PhotoImage(file=parsed.path)
                self.art_label.configure(image=self.art_img)
        except Exception:
            self.art_label.configure(text="(aucune jaquette)", foreground="#777")

    # --- Metadata ---
    def poll_metadata(self, force=False):

        if not self.player:
            self.player = pick_player()
            if not self.player:
                self.after(2000, self.poll_metadata)
                return

        title = sh(["playerctl", "--player", self.player, "metadata", "--format", "{{xesam:title}}"])
        artist = sh(["playerctl", "--player", self.player, "metadata", "--format", "{{xesam:artist}}"])
        album = sh(["playerctl", "--player", self.player, "metadata", "--format", "{{xesam:album}}"])
        art_url = sh(["playerctl", "--player", self.player, "metadata", "--format", "{{mpris:artUrl}}"])

        if title:
            self.title_var.set(title)
        if artist:
            self.artist_var.set(artist)
        if art_url and art_url != self.last_art_url:
            self.last_art_url = art_url
            self.load_art(art_url)
        if album:
            self.album_var.set(f"Album: {album}")
        if not force:
            self.after(2000, self.poll_metadata)

    def on_close(self):
        self.destroy()
        sys.exit(0)

if __name__ == "__main__":
    app = MiniDeezer()
    app.mainloop()
