import tkinter as tk
from tkinter import ttk, messagebox
import random, time, threading, json, urllib.request, urllib.error
from datetime import datetime

APP_NAME = "RubUp Helper"
BG = "#10121b"
PANEL = "#191d2b"
PANEL2 = "#202638"
TEXT = "#f3f4fa"
MUTED = "#9ba3b8"
ACCENT = "#9a72ff"
GREEN = "#42d6a0"
RED = "#ff6b82"

THEMES = {
    "Neon Purple": {"bg":"#10121b","panel":"#191d2b","panel2":"#202638","text":"#f3f4fa","muted":"#9ba3b8","accent":"#9a72ff"},
    "Cyber Blue": {"bg":"#0d1520","panel":"#142337","panel2":"#1b3048","text":"#edf6ff","muted":"#9bb1c8","accent":"#39a9ff"},
    "Emerald Green": {"bg":"#0e1715","panel":"#172721","panel2":"#20382f","text":"#effaf4","muted":"#9eb9aa","accent":"#35c98a"},
}

class RubUpHelper:
    def __init__(self, root):
        self.root = root
        self.root.title(APP_NAME)
        self.root.geometry("1120x720")
        self.root.minsize(900, 600)
        self.theme_name = "Neon Purple"
        self.theme = THEMES[self.theme_name]
        self.score = random.randint(35, 92)
        self.score_display = self.score
        self.score_animation_id = None
        self.page = "Главная"
        self.api_url = ""
        self.nft_items = []
        self.loading = False
        self._build()
        self.show_page("Главная")
        self._tick_score()

    def _build(self):
        self.root.configure(bg=self.theme["bg"])
        self.sidebar = tk.Frame(self.root, bg=self.theme["panel"], width=220)
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        brand = tk.Frame(self.sidebar, bg=self.theme["panel"])
        brand.pack(fill="x", padx=20, pady=(24, 30))
        tk.Label(brand, text="RUBUP", bg=self.theme["panel"], fg=self.theme["text"],
                 font=("Segoe UI", 18, "bold")).pack(anchor="w")
        tk.Label(brand, text="HELPER", bg=self.theme["panel"], fg=self.theme["accent"],
                 font=("Segoe UI", 10, "bold")).pack(anchor="w")

        self.nav_buttons = {}
        for name, symbol in [("Главная","◈"),("Настройки","⚙"),("Курс NFT","◆")]:
            btn = tk.Button(self.sidebar, text=f"   {symbol}   {name}", anchor="w",
                            relief="flat", bd=0, padx=14, pady=13,
                            font=("Segoe UI", 11), command=lambda n=name: self.show_page(n))
            btn.pack(fill="x", padx=12, pady=4)
            self.nav_buttons[name] = btn

        footer = tk.Frame(self.sidebar, bg=self.theme["panel"])
        footer.pack(side="bottom", fill="x", padx=18, pady=20)
        tk.Label(footer, text="PLATFORM", bg=self.theme["panel"], fg=self.theme["muted"],
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(footer, text="RubUp", bg=self.theme["panel"], fg=self.theme["text"],
                 font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(4,0))

        self.main = tk.Frame(self.root, bg=self.theme["bg"])
        self.main.pack(side="right", fill="both", expand=True)

    def _style(self):
        t = self.theme
        self.root.configure(bg=t["bg"])
        self.sidebar.configure(bg=t["panel"])
        for child in self.sidebar.winfo_children():
            try:
                child.configure(bg=t["panel"])
                for sub in child.winfo_children():
                    if isinstance(sub, tk.Label):
                        sub.configure(bg=t["panel"])
            except tk.TclError:
                pass
        for name, btn in self.nav_buttons.items():
            btn.configure(bg=t["panel2"] if name == self.page else t["panel"],
                          fg=t["text"] if name == self.page else t["muted"],
                          activebackground=t["panel2"], activeforeground=t["text"])
        self.main.configure(bg=t["bg"])

    def clear_main(self):
        for w in self.main.winfo_children():
            w.destroy()

    def show_page(self, name):
        self.page = name
        self._style()
        self.clear_main()
        if name == "Главная":
            self._home()
        elif name == "Настройки":
            self._settings()
        else:
            self._nft_page()

    def header(self, title, subtitle):
        t = self.theme
        top = tk.Frame(self.main, bg=t["bg"])
        top.pack(fill="x", padx=34, pady=(28, 18))
        tk.Label(top, text=title, bg=t["bg"], fg=t["text"],
                 font=("Segoe UI", 22, "bold")).pack(anchor="w")
        tk.Label(top, text=subtitle, bg=t["bg"], fg=t["muted"],
                 font=("Segoe UI", 10)).pack(anchor="w", pady=(5,0))

    def _home(self):
        t = self.theme
        self.header("Главная", "Панель RubUp Helper")
        wrap = tk.Frame(self.main, bg=t["bg"])
        wrap.pack(fill="both", expand=True, padx=34, pady=8)
        card = tk.Frame(wrap, bg=t["panel"], highlightthickness=1, highlightbackground=t["panel2"])
        card.pack(fill="x", pady=(0,18))
        tk.Label(card, text="RUBUP SCORE", bg=t["panel"], fg=t["muted"],
                 font=("Segoe UI", 10, "bold")).pack(pady=(24,8))
        self.score_canvas = tk.Canvas(card, width=320, height=320, bg=t["panel"], highlightthickness=0)
        self.score_canvas.pack(pady=(0,22))
        self._draw_score()

        lower = tk.Frame(wrap, bg=t["bg"])
        lower.pack(fill="x")
        self.info_card(lower, "ПЛАТФОРМА", "RubUp", "Выбранная платформа", 0)
        self.info_card(lower, "ТЕМА", self.theme_name, "Оформление приложения", 1)
        self.info_card(lower, "NFT КУРС", "Открыть раздел →", "Просмотр рыночных данных", 2,
                       command=lambda: self.show_page("Курс NFT"))

    def info_card(self, parent, label, value, hint, col, command=None):
        t = self.theme
        c = tk.Frame(parent, bg=t["panel"], padx=18, pady=16)
        c.grid(row=0, column=col, sticky="nsew", padx=(0 if col == 0 else 10, 0))
        parent.grid_columnconfigure(col, weight=1)
        tk.Label(c, text=label, bg=t["panel"], fg=t["muted"],
                 font=("Segoe UI", 8, "bold")).pack(anchor="w")
        v = tk.Label(c, text=value, bg=t["panel"], fg=t["text"],
                     font=("Segoe UI", 13, "bold"), cursor="hand2" if command else "")
        v.pack(anchor="w", pady=(8,4))
        tk.Label(c, text=hint, bg=t["panel"], fg=t["muted"],
                 font=("Segoe UI", 9)).pack(anchor="w")
        if command:
            v.bind("<Button-1>", lambda e: command())

    def _draw_score(self):
        if not hasattr(self, "score_canvas") or not self.score_canvas.winfo_exists():
            return
        t = self.theme
        c = self.score_canvas
        c.delete("all")
        cx = cy = 160
        outer = 132
        inner = 91
        value = max(0, min(100, self.score_display))
        extent = int(359 * value / 100)

        # Subtle outer neon frame and dark progress track.
        c.create_oval(cx-outer, cy-outer, cx+outer, cy+outer,
                      outline=t["panel2"], width=2)
        c.create_arc(cx-outer+15, cy-outer+15, cx+outer-15, cy+outer-15,
                     start=90, extent=-359, style="arc",
                     outline=t["panel2"], width=13)

        # Multiple strokes create a neon glow around the active progress arc.
        glow = self._neon_glow_colors(t["accent"])
        for width, color in ((25, glow[0]), (19, glow[1]), (13, t["accent"])):
            c.create_arc(cx-outer+15, cy-outer+15, cx+outer-15, cy+outer-15,
                         start=90, extent=-extent, style="arc",
                         outline=color, width=width)

        c.create_oval(cx-inner, cy-inner, cx+inner, cy+inner,
                      outline=t["panel2"], width=2)
        c.create_oval(cx-inner+9, cy-inner+9, cx+inner-9, cy+inner-9,
                      outline=t["bg"], width=1)
        c.create_text(cx, cy-8, text=str(int(round(value))), fill=t["text"],
                      font=("Segoe UI", 48, "bold"))
        c.create_text(cx, cy+39, text="S C O R E", fill=t["muted"],
                      font=("Segoe UI", 9, "bold"))

        # Bright endpoint marker follows the current score.
        import math
        angle = math.radians(90 - 359 * value / 100)
        radius = outer - 15
        px = cx + radius * math.cos(angle)
        py = cy - radius * math.sin(angle)
        c.create_oval(px-5, py-5, px+5, py+5,
                      fill=t["text"], outline=t["accent"], width=3)

    def _neon_glow_colors(self, color):
        palettes = {
            "#9a72ff": ("#39265f", "#6845b8"),
            "#39a9ff": ("#123b62", "#226da8"),
            "#35c98a": ("#164b36", "#23845b"),
        }
        return palettes.get(color, (color, color))

    def _animate_score_to(self, target):
        if self.score_animation_id is not None:
            try:
                self.root.after_cancel(self.score_animation_id)
            except tk.TclError:
                pass
            self.score_animation_id = None

        start_value = self.score_display
        steps = 24
        state = {"step": 0}

        def animate():
            state["step"] += 1
            progress = state["step"] / steps
            eased = 1 - (1 - progress) ** 3
            self.score_display = start_value + (target - start_value) * eased
            if self.page == "Главная":
                self._draw_score()
            if state["step"] < steps:
                self.score_animation_id = self.root.after(25, animate)
            else:
                self.score_display = target
                self.score_animation_id = None
                if self.page == "Главная":
                    self._draw_score()

        animate()

    def _tick_score(self):
        # New independent Score value every 2–3 seconds, like Galbrex Helper.
        self.score = random.randint(0, 100)
        self._animate_score_to(self.score)
        self.root.after(random.randint(2000, 3000), self._tick_score)

    def _settings(self):
        t = self.theme
        self.header("Настройки", "Персонализация RubUp Helper")
        content = tk.Frame(self.main, bg=t["bg"])
        content.pack(fill="x", padx=34, pady=8)
        self.setting_card(content, "Оформление", "Выбери одну из трёх цветовых тем.")
        theme_var = tk.StringVar(value=self.theme_name)
        for name in THEMES:
            rb = tk.Radiobutton(content, text=name, variable=theme_var, value=name,
                                command=lambda: self.change_theme(theme_var.get()),
                                bg=t["panel"], fg=t["text"], selectcolor=t["panel2"],
                                activebackground=t["panel"], activeforeground=t["text"],
                                font=("Segoe UI", 10), padx=14, pady=10)
            rb.pack(anchor="w", padx=22)
        self.setting_card(content, "Платформа", "Выбранная платформа для интерфейса.")
        tk.Label(content, text="RubUp", bg=t["panel"], fg=t["accent"],
                 font=("Segoe UI", 12, "bold")).pack(anchor="w", padx=22, pady=(0,18))
        self.setting_card(content, "Источник данных NFT", "Укажи URL совместимого JSON-источника, если он у тебя есть.")
        self.api_entry = tk.Entry(content, bg=t["panel2"], fg=t["text"], insertbackground=t["text"],
                                  relief="flat", font=("Segoe UI", 10))
        self.api_entry.pack(fill="x", padx=22, pady=(0,8), ipady=9)
        self.api_entry.insert(0, self.api_url)
        tk.Button(content, text="Сохранить источник", command=self.save_api,
                  bg=t["accent"], fg="#ffffff", relief="flat", padx=16, pady=8,
                  font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=22, pady=(0,18))

    def setting_card(self, parent, title, subtitle):
        t = self.theme
        f = tk.Frame(parent, bg=t["panel"], padx=18, pady=12)
        f.pack(fill="x", pady=(0,12))
        tk.Label(f, text=title, bg=t["panel"], fg=t["text"],
                 font=("Segoe UI", 12, "bold")).pack(anchor="w")
        tk.Label(f, text=subtitle, bg=t["panel"], fg=t["muted"],
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(4,8))

    def change_theme(self, name):
        self.theme_name = name
        self.theme = THEMES[name]
        self.show_page("Настройки")

    def save_api(self):
        self.api_url = self.api_entry.get().strip()
        messagebox.showinfo("RubUp Helper", "Адрес источника сохранён для текущего запуска.")

    def _nft_page(self):
        t = self.theme
        self.header("Курс NFT", "Рыночные данные Telegram Collectibles")
        area = tk.Frame(self.main, bg=t["bg"])
        area.pack(fill="both", expand=True, padx=34, pady=8)
        note = tk.Frame(area, bg=t["panel"], padx=18, pady=14)
        note.pack(fill="x", pady=(0,14))
        tk.Label(note, text="Подключение реальных котировок", bg=t["panel"], fg=t["text"],
                 font=("Segoe UI", 12, "bold")).pack(anchor="w")
        tk.Label(note, text="Для достоверных цен нужен поддерживаемый API маркетплейса. Приложение не подставляет вымышленные котировки.",
                 bg=t["panel"], fg=t["muted"], wraplength=760, justify="left",
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(5,10))
        tk.Button(note, text="Обновить данные", command=self.load_nft_data,
                  bg=t["accent"], fg="#ffffff", relief="flat", padx=16, pady=8,
                  font=("Segoe UI", 9, "bold")).pack(anchor="w")
        self.nft_status = tk.Label(area, text="Источник не подключён." if not self.api_url else "Источник задан. Нажми «Обновить данные».",
                                   bg=t["bg"], fg=t["muted"], font=("Segoe UI", 9))
        self.nft_status.pack(anchor="w", pady=(0,10))
        self.nft_table = tk.Frame(area, bg=t["panel"])
        self.nft_table.pack(fill="both", expand=True)
        self.render_nft_rows([])

    def render_nft_rows(self, rows):
        for w in self.nft_table.winfo_children():
            w.destroy()
        t = self.theme
        headers = ["NFT / ПРЕДМЕТ", "ЦЕНА", "ИЗМЕНЕНИЕ", "ОБНОВЛЕНО"]
        for i, h in enumerate(headers):
            tk.Label(self.nft_table, text=h, bg=t["panel2"], fg=t["muted"],
                     font=("Segoe UI", 8, "bold"), padx=12, pady=12,
                     anchor="w").grid(row=0, column=i, sticky="ew")
            self.nft_table.grid_columnconfigure(i, weight=[3,1,1,2][i])
        if not rows:
            tk.Label(self.nft_table, text="Нет данных для отображения",
                     bg=t["panel"], fg=t["muted"], font=("Segoe UI", 10),
                     pady=35).grid(row=1, column=0, columnspan=4)
            return
        for r, item in enumerate(rows, 1):
            vals = [str(item.get("name","—")), str(item.get("price","—")),
                    str(item.get("change","—")), str(item.get("updated","—"))]
            for i, val in enumerate(vals):
                tk.Label(self.nft_table, text=val, bg=t["panel"], fg=t["text"],
                         font=("Segoe UI", 9), padx=12, pady=12,
                         anchor="w").grid(row=r, column=i, sticky="ew")

    def load_nft_data(self):
        if not self.api_url:
            messagebox.showwarning("Источник не подключён",
                "Сначала укажи URL API в Настройки → Источник данных NFT. Нужен JSON-массив объектов с полями name, price, change и updated.")
            return
        if self.loading:
            return
        self.loading = True
        self.nft_status.configure(text="Загрузка данных…")
        threading.Thread(target=self._fetch_data, daemon=True).start()

    def _fetch_data(self):
        try:
            req = urllib.request.Request(self.api_url, headers={"User-Agent":"RubUpHelper/1.0"})
            with urllib.request.urlopen(req, timeout=12) as response:
                data = json.loads(response.read().decode("utf-8"))
            if isinstance(data, dict):
                data = data.get("items", [])
            if not isinstance(data, list):
                raise ValueError("Ожидался JSON-массив или объект с массивом items.")
            rows = []
            for item in data:
                if isinstance(item, dict):
                    rows.append({k:item.get(k,"—") for k in ("name","price","change","updated")})
            self.root.after(0, lambda: self._show_data(rows))
        except Exception as e:
            msg = str(e)
            self.root.after(0, lambda: self._show_error(msg))

    def _show_data(self, rows):
        self.loading = False
        self.render_nft_rows(rows)
        self.nft_status.configure(text=f"Получено записей: {len(rows)} · {datetime.now().strftime('%H:%M:%S')}")

    def _show_error(self, msg):
        self.loading = False
        self.nft_status.configure(text="Не удалось загрузить данные.")
        messagebox.showerror("Ошибка источника", msg)

if __name__ == "__main__":
    root = tk.Tk()
    app = RubUpHelper(root)
    root.mainloop()
