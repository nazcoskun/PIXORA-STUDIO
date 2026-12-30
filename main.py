import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog, colorchooser
from PIL import Image, ImageTk, ImageEnhance, ImageFilter, ImageOps, ImageDraw, ImageFont
import os, json, base64, io, copy, math

# ============================================================
# PIXORA STUDIO 7.0 - PINK KITTEN EDITION
# ============================================================

BG = "#FFF8F6"
PANEL = "#F8E9ED"
WHITE = "#FFFFFF"
CREAM = "#FFFDFC"
PINK = "#E8B8C3"
PINK_DARK = "#C98296"
PINK_DEEP = "#A85F77"
SOFT = "#F5E0E5"
TEXT = "#60434D"
MUTED = "#A1848C"
BORDER = "#EBD5DB"

RESAMPLE = Image.Resampling.LANCZOS


def pil_to_base64(image):
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return base64.b64encode(buffer.getvalue()).decode("utf-8")


def base64_to_pil(data):
    return Image.open(io.BytesIO(base64.b64decode(data))).convert("RGBA")


def get_font(size, bold=False):
    candidates = [
        "C:/Windows/Fonts/arialbd.ttf" if bold else "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/calibri.ttf",
        "DejaVuSans.ttf"
    ]
    for path in candidates:
        try:
            if os.path.exists(path):
                return ImageFont.truetype(path, int(size))
        except Exception:
            pass
    try:
        return ImageFont.load_default(size=int(size))
    except TypeError:
        return ImageFont.load_default()


class PixoraStudio:

    def __init__(self, root):
        self.root = root
        self.root.title("PIXORA STUDIO 7.0 | Pink Kitten Edition")
        self.root.geometry("1500x950")
        self.root.minsize(1120, 720)
        self.root.configure(bg=BG)

        self.image = None
        self.original_image = None
        self.tk_image = None
        self.preview_job = None
        self.resize_job = None

        self.photo_pool = []
        self.photo_names = []
        self.selected_photo = 0

        self.layers = []
        self.selected_layer = None

        self.history = []
        self.history_index = -1
        self.max_history = 35

        self.active_tool = "select"
        self.display_bounds = None
        self.display_scale = 1
        self.dragging_layer = False
        self.drag_offset = (0, 0)

        self.crop_start = None
        self.crop_box = None

        self.adjust_base = None
        self.adjustment_dirty = False
        self.brightness = tk.DoubleVar(value=1)
        self.contrast = tk.DoubleVar(value=1)
        self.saturation = tk.DoubleVar(value=1)
        self.sharpness = tk.DoubleVar(value=1)

        self.frame_color = None
        self.collage_mode = False
        self.collage_cells = []
        self.collage_photos = []
        self.collage_canvas = None
        self.collage_window = None

        self.build_ui()
        self.bind_shortcuts()
        self.show_home()

    # --------------------------------------------------------
    # GENEL ARAYÜZ
    # --------------------------------------------------------

    def build_ui(self):
        self.build_header()

        self.main = tk.Frame(self.root, bg=BG)
        self.main.pack(fill="both", expand=True, padx=12, pady=10)

        self.build_sidebar()

        self.center = tk.Frame(self.main, bg=BG)
        self.center.pack(side="left", fill="both", expand=True, padx=10)

        self.build_workspace()
        self.build_canvas()
        self.build_status()

    def build_header(self):
        header = tk.Frame(
            self.root, bg=CREAM, height=76,
            highlightbackground=BORDER, highlightthickness=1
        )
        header.pack(fill="x")
        header.pack_propagate(False)

        brand = tk.Frame(header, bg=CREAM)
        brand.pack(side="left", padx=20, fill="y")

        cat = tk.Canvas(brand, width=48, height=48,
                        bg=CREAM, highlightthickness=0)
        cat.pack(side="left", pady=12)
        self.draw_cat(cat, 24, 25, 0.9)

        names = tk.Frame(brand, bg=CREAM)
        names.pack(side="left", padx=8)

        tk.Label(
            names, text="PIXORA",
            bg=CREAM, fg=PINK_DEEP,
            font=("Segoe UI", 20, "bold")
        ).pack(anchor="w")

        tk.Label(
            names, text="PHOTO STUDIO  •  PINK KITTEN EDITION",
            bg=CREAM, fg=MUTED,
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w")

        actions = tk.Frame(header, bg=CREAM)
        actions.pack(side="right", padx=15, pady=15)

        self.header_button(actions, "↶  Geri Al", self.undo, PINK_DARK, WHITE)
        self.header_button(actions, "↷  Yinele", self.redo, SOFT, PINK_DEEP)
        self.header_button(actions, "🐾  Proje Aç", self.open_project, PANEL, TEXT)
        self.header_button(actions, "🐾  Proje Kaydet", self.save_project, PANEL, TEXT)
        self.header_button(actions, "＋ Fotoğraf", self.add_photos, PINK_DEEP, WHITE)
        self.header_button(actions, "↓ Dışa Aktar", self.export_image, PINK, TEXT)

    def header_button(self, parent, label, command, bg, fg):
        button = tk.Button(
            parent, text=label, command=command,
            bg=bg, fg=fg, activebackground=PINK_DARK,
            activeforeground=WHITE, relief="flat", bd=0,
            padx=11, pady=9, font=("Segoe UI", 9, "bold"),
            cursor="hand2"
        )
        button.pack(side="left", padx=3)
        return button

    def draw_cat(self, canvas, x, y, scale=1):
        s = scale
        fur = "#FFFFFF"
        outline = "#D8B8C1"
        inner = "#EFBBC9"

        canvas.create_polygon(
            x-15*s, y-5*s, x-18*s, y-23*s, x-3*s, y-13*s,
            fill=fur, outline=outline, width=1.3
        )
        canvas.create_polygon(
            x+15*s, y-5*s, x+18*s, y-23*s, x+3*s, y-13*s,
            fill=fur, outline=outline, width=1.3
        )
        canvas.create_polygon(
            x-13*s, y-9*s, x-15*s, y-19*s, x-6*s, y-13*s,
            fill=inner, outline=""
        )
        canvas.create_polygon(
            x+13*s, y-9*s, x+15*s, y-19*s, x+6*s, y-13*s,
            fill=inner, outline=""
        )
        canvas.create_oval(
            x-17*s, y-15*s, x+17*s, y+19*s,
            fill=fur, outline=outline, width=1.4
        )
        canvas.create_oval(x-9*s, y-2*s, x-5*s, y+3*s, fill=TEXT, outline="")
        canvas.create_oval(x+5*s, y-2*s, x+9*s, y+3*s, fill=TEXT, outline="")
        canvas.create_polygon(
            x-3*s, y+5*s, x+3*s, y+5*s, x, y+8*s,
            fill="#E8A5B5", outline=""
        )
        canvas.create_line(x, y+8*s, x, y+11*s, fill=TEXT, width=1)
        canvas.create_arc(
            x-5*s, y+8*s, x, y+14*s,
            start=270, extent=90, style="arc", outline=TEXT
        )
        canvas.create_arc(
            x, y+8*s, x+5*s, y+14*s,
            start=180, extent=90, style="arc", outline=TEXT
        )
        canvas.create_line(x-9*s, y+6*s, x-17*s, y+4*s, fill=outline)
        canvas.create_line(x-9*s, y+10*s, x-17*s, y+11*s, fill=outline)
        canvas.create_line(x+9*s, y+6*s, x+17*s, y+4*s, fill=outline)
        canvas.create_line(x+9*s, y+10*s, x+17*s, y+11*s, fill=outline)

    def build_sidebar(self):
        self.sidebar = tk.Frame(
            self.main, bg=PANEL, width=205,
            highlightbackground=BORDER, highlightthickness=1
        )
        self.sidebar.pack(side="left", fill="y")
        self.sidebar.pack_propagate(False)

        cat_area = tk.Canvas(
            self.sidebar, width=100, height=90,
            bg=PANEL, highlightthickness=0
        )
        cat_area.pack(pady=(15, 0))
        self.draw_cat(cat_area, 50, 42, 1.5)

        tk.Label(
            self.sidebar, text="Merhaba, tasarımcı!",
            bg=PANEL, fg=PINK_DEEP,
            font=("Segoe UI", 11, "bold")
        ).pack(pady=(0, 14))

        self.side_button("🐾  Ana Çalışma Alanı", self.show_home)
        self.side_button("🐾  Fotoğraf Ekle", self.add_photos)
        self.side_button("🐾  Kolaj Oluştur", self.open_collage)
        self.side_button("🐾  Görüntü Ayarları", self.go_workspace)
        self.side_button("🐾  Filtreler", self.go_workspace)
        self.side_button("🐾  Kırpma", self.start_crop)
        self.side_button("🐾  Yazı Ekle", self.add_text)
        self.side_button("🐾  Çıkartmalar", self.add_sticker)
        self.side_button("🐾  Katmanlar", self.show_layers)

        tk.Frame(self.sidebar, bg=BORDER, height=1).pack(
            fill="x", padx=15, pady=12
        )

        tk.Label(
            self.sidebar, text="PINK KITTEN CLUB",
            bg=PANEL, fg=MUTED,
            font=("Segoe UI", 8, "bold")
        ).pack(pady=4)

        tk.Label(
            self.sidebar, text="♡  made with love",
            bg=PANEL, fg=PINK_DARK,
            font=("Segoe UI", 9, "italic")
        ).pack(side="bottom", pady=18)

    def side_button(self, text, command):
        btn = tk.Button(
            self.sidebar, text=text, command=command,
            bg=PANEL, fg=TEXT, activebackground=SOFT,
            activeforeground=PINK_DEEP, relief="flat",
            bd=0, anchor="w", padx=13, pady=11,
            font=("Segoe UI", 9), cursor="hand2"
        )
        btn.pack(fill="x", padx=8, pady=2)
        return btn

    # --------------------------------------------------------
    # KAYDIRILABİLİR WORKSPACE
    # --------------------------------------------------------

    def build_workspace(self):
        outer = tk.Frame(
            self.center, bg=CREAM,
            highlightbackground=BORDER, highlightthickness=1
        )
        outer.pack(side="bottom", fill="x", pady=(9, 0))

        titlebar = tk.Frame(outer, bg=CREAM, height=38)
        titlebar.pack(fill="x")
        titlebar.pack_propagate(False)

        tk.Label(
            titlebar, text="🐾  WORKSPACE  |  DÜZENLEME ARAÇLARI",
            bg=CREAM, fg=PINK_DEEP,
            font=("Segoe UI", 10, "bold")
        ).pack(side="left", padx=14, pady=8)

        tk.Label(
            titlebar, text="Kaydırarak tüm araçlara ulaş",
            bg=CREAM, fg=MUTED,
            font=("Segoe UI", 8)
        ).pack(side="right", padx=14)

        body = tk.Frame(outer, bg=CREAM)
        body.pack(fill="x")

        self.workspace_canvas = tk.Canvas(
            body, bg=CREAM, height=225,
            highlightthickness=0, bd=0
        )
        self.workspace_canvas.pack(side="left", fill="both", expand=True)

        self.workspace_scroll = ttk.Scrollbar(
            body, orient="vertical",
            command=self.workspace_canvas.yview
        )
        self.workspace_scroll.pack(side="right", fill="y")

        self.workspace_canvas.configure(
            yscrollcommand=self.workspace_scroll.set
        )

        self.workspace_inner = tk.Frame(self.workspace_canvas, bg=CREAM)
        self.workspace_window = self.workspace_canvas.create_window(
            (0, 0), window=self.workspace_inner, anchor="nw"
        )

        self.workspace_inner.bind("<Configure>", self.update_scroll_region)
        self.workspace_canvas.bind("<Configure>", self.resize_workspace)
        self.workspace_canvas.bind("<Enter>", self.bind_wheel)
        self.workspace_canvas.bind("<Leave>", self.unbind_wheel)

        self.populate_workspace()

    def update_scroll_region(self, event=None):
        self.workspace_canvas.configure(
            scrollregion=self.workspace_canvas.bbox("all")
        )

    def resize_workspace(self, event):
        self.workspace_canvas.itemconfigure(
            self.workspace_window, width=event.width
        )

    def bind_wheel(self, event=None):
        self.root.bind_all("<MouseWheel>", self.mousewheel)
        self.root.bind_all("<Button-4>", self.wheel_up)
        self.root.bind_all("<Button-5>", self.wheel_down)

    def unbind_wheel(self, event=None):
        self.root.unbind_all("<MouseWheel>")
        self.root.unbind_all("<Button-4>")
        self.root.unbind_all("<Button-5>")

    def mousewheel(self, event):
        self.workspace_canvas.yview_scroll(
            -1 * int(event.delta / 120), "units"
        )

    def wheel_up(self, event):
        self.workspace_canvas.yview_scroll(-1, "units")

    def wheel_down(self, event):
        self.workspace_canvas.yview_scroll(1, "units")

    def go_workspace(self):
        self.workspace_canvas.yview_moveto(0)

    def populate_workspace(self):
        self.section("🐾  GÖRÜNTÜ AYARLARI")
        row = self.tool_row()
        self.slider(row, "Parlaklık", self.brightness, 0, 2)
        self.slider(row, "Kontrast", self.contrast, 0, 2)
        self.slider(row, "Doygunluk", self.saturation, 0, 2)
        self.slider(row, "Keskinlik", self.sharpness, 0, 3)
        self.tool_button(row, "Ayarları Uygula", self.commit_adjustments, True)

        self.section("🐾  FİLTRELER")
        row = self.tool_row()
        for label, key in [
            ("Normal", "normal"), ("Siyah Beyaz", "bw"),
            ("Sepya", "sepia"), ("Vintage", "vintage"),
            ("Sıcak", "warm"), ("Soğuk", "cool"),
            ("Yumuşak", "soft"), ("Dramatik", "dramatic"),
            ("Bulanık", "blur"), ("Keskin", "sharp"),
            ("Negatif", "negative"), ("Pembe", "pink")
        ]:
            self.tool_button(row, label, lambda k=key: self.apply_filter(k))

        self.section("🐾  KIRPMA VE DÖNDÜRME")
        row = self.tool_row()
        self.tool_button(row, "Kırpma Modu", self.start_crop)
        self.tool_button(row, "Kırpmayı Uygula", self.apply_crop, True)
        self.tool_button(row, "Kırpmayı İptal", self.cancel_crop)
        self.tool_button(row, "90° Sağ", lambda: self.transform("right"))
        self.tool_button(row, "90° Sol", lambda: self.transform("left"))
        self.tool_button(row, "180°", lambda: self.transform("180"))
        self.tool_button(row, "Yatay Çevir", lambda: self.transform("horizontal"))
        self.tool_button(row, "Dikey Çevir", lambda: self.transform("vertical"))

        self.section("🐾  YAZI VE ÇIKARTMALAR")
        row = self.tool_row()
        self.tool_button(row, "＋ Yazı Ekle", self.add_text, True)
        self.tool_button(row, "♡ Kalp", lambda: self.add_sticker("♡"))
        self.tool_button(row, "☆ Yıldız", lambda: self.add_sticker("☆"))
        self.tool_button(row, "🐾 Pati", lambda: self.add_sticker("🐾"))
        self.tool_button(row, "✿ Çiçek", lambda: self.add_sticker("✿"))
        self.tool_button(row, "Renk Değiştir", self.change_layer_color)
        self.tool_button(row, "Katmanı Sil", self.delete_layer)

        self.section("🐾  ÇERÇEVELER")
        row = self.tool_row()
        self.tool_button(row, "Pudra", lambda: self.add_frame("#E8B8C3"))
        self.tool_button(row, "Krem", lambda: self.add_frame("#FFF1E8"))
        self.tool_button(row, "Beyaz", lambda: self.add_frame("#FFFFFF"))
        self.tool_button(row, "Pembe", lambda: self.add_frame("#F4DDE3"))
        self.tool_button(row, "Çerçeveyi Kaldır", self.remove_frame)

        self.section("🐾  FOTOĞRAF VE PROJE")
        row = self.tool_row()
        self.tool_button(row, "Fotoğraf Ekle", self.add_photos, True)
        self.tool_button(row, "Kolaj Oluştur", self.open_collage, True)
        self.tool_button(row, "Katmanlar", self.show_layers)
        self.tool_button(row, "Orijinale Dön", self.reset_image)
        self.tool_button(row, "Proje Kaydet", self.save_project)
        self.tool_button(row, "Proje Aç", self.open_project)

    def section(self, title):
        tk.Label(
            self.workspace_inner, text=title,
            bg=CREAM, fg=PINK_DEEP,
            font=("Segoe UI", 9, "bold")
        ).pack(anchor="w", padx=15, pady=(10, 3))
        tk.Frame(
            self.workspace_inner, bg=BORDER, height=1
        ).pack(fill="x", padx=14)

    def tool_row(self):
        row = tk.Frame(self.workspace_inner, bg=CREAM)
        row.pack(fill="x", padx=10, pady=3)
        return row

    def tool_button(self, parent, text, command, primary=False):
        bg = PINK_DARK if primary else SOFT
        fg = WHITE if primary else TEXT
        b = tk.Button(
            parent, text="🐾 " + text, command=command,
            bg=bg, fg=fg, activebackground=PINK,
            activeforeground=WHITE, relief="flat", bd=0,
            padx=10, pady=7, font=("Segoe UI", 8, "bold"),
            cursor="hand2"
        )
        b.pack(side="left", padx=3, pady=3)
        return b

    def slider(self, parent, label, variable, low, high):
        box = tk.Frame(parent, bg=CREAM)
        box.pack(side="left", padx=5, pady=2)

        tk.Label(
            box, text="🐾 " + label,
            bg=CREAM, fg=TEXT,
            font=("Segoe UI", 8, "bold")
        ).pack(anchor="w")

        tk.Scale(
            box, from_=low, to=high, resolution=0.05,
            orient="horizontal", variable=variable,
            length=125, bg=CREAM, fg=TEXT,
            troughcolor=SOFT, activebackground=PINK_DARK,
            highlightthickness=0, showvalue=True,
            command=lambda v: self.schedule_adjust_preview()
        ).pack()

    # --------------------------------------------------------
    # ANA ÇALIŞMA ALANI
    # --------------------------------------------------------

    def build_canvas(self):
        frame = tk.Frame(
            self.center, bg="#F5EAED",
            highlightbackground=BORDER, highlightthickness=1
        )
        frame.pack(fill="both", expand=True)

        top = tk.Frame(frame, bg="#F5EAED")
        top.pack(fill="x")

        tk.Label(
            top, text="🐾  CANVAS",
            bg="#F5EAED", fg=PINK_DEEP,
            font=("Segoe UI", 10, "bold")
        ).pack(side="left", padx=12, pady=9)

        self.canvas_info = tk.Label(
            top, text="Henüz fotoğraf eklenmedi",
            bg="#F5EAED", fg=MUTED,
            font=("Segoe UI", 8)
        )
        self.canvas_info.pack(side="right", padx=12)

        self.canvas = tk.Canvas(
            frame, bg="#F1E5E8",
            highlightthickness=0, cursor="crosshair"
        )
        self.canvas.pack(fill="both", expand=True, padx=9, pady=(0, 9))

        self.canvas.bind("<Configure>", self.on_canvas_resize)
        self.canvas.bind("<Button-1>", self.canvas_down)
        self.canvas.bind("<B1-Motion>", self.canvas_move)
        self.canvas.bind("<ButtonRelease-1>", self.canvas_up)

    def on_canvas_resize(self, event=None):
        if self.resize_job:
            self.root.after_cancel(self.resize_job)
        self.resize_job = self.root.after(70, self.display_image)

    def show_home(self):
        if self.image is not None:
            self.display_image()
            return

        self.canvas.delete("all")
        w = max(300, self.canvas.winfo_width())
        h = max(250, self.canvas.winfo_height())

        self.canvas.create_text(
            w/2, h/2-85, text="PIXORA STUDIO",
            font=("Segoe UI", 28, "bold"), fill=PINK_DEEP
        )
        self.canvas.create_text(
            w/2, h/2-42,
            text="Fotoğrafını ekle, hayalindeki tasarımı oluştur.",
            font=("Segoe UI", 11), fill=MUTED
        )

        self.draw_cat(self.canvas, w/2, h/2+30, 2.1)

        self.canvas.create_text(
            w/2, h/2+100, text="🐾  PHOTO • COLLAGE • CREATIVE",
            font=("Segoe UI", 10, "bold"), fill=PINK_DARK
        )

        self.canvas.create_text(
            w/2, h/2+135, text="＋ Fotoğraf eklemek için üstteki düğmeyi kullan",
            font=("Segoe UI", 9), fill=MUTED
        )

    # --------------------------------------------------------
    # FOTOĞRAF EKLEME VE FOTOĞRAF HAVUZU
    # --------------------------------------------------------

    def add_photos(self):
        paths = filedialog.askopenfilenames(
            title="Fotoğraf seç",
            filetypes=[
                ("Fotoğraflar", "*.png *.jpg *.jpeg *.bmp *.webp"),
                ("Tüm dosyalar", "*.*")
            ]
        )
        if not paths:
            return

        added = 0
        for path in paths:
            try:
                img = Image.open(path).convert("RGBA")
                self.photo_pool.append(img.copy())
                self.photo_names.append(os.path.basename(path))
                added += 1
            except Exception as e:
                messagebox.showwarning("Fotoğraf", f"{path}\n{e}")

        if self.image is None and self.photo_pool:
            self.selected_photo = len(self.photo_pool) - added
            self.set_main_photo(self.photo_pool[self.selected_photo])

        self.refresh_photo_pool()
        self.set_status(f"{added} fotoğraf eklendi.")

    def set_main_photo(self, img):
        self.image = img.copy()
        self.original_image = img.copy()
        self.layers = []
        self.selected_layer = None
        self.frame_color = None
        self.reset_adjustment_values()
        self.history = []
        self.history_index = -1
        self.push_history()
        self.display_image()

    def reset_adjustment_values(self):
        self.brightness.set(1)
        self.contrast.set(1)
        self.saturation.set(1)
        self.sharpness.set(1)
        self.adjust_base = self.image.copy() if self.image else None
        self.adjustment_dirty = False

    def refresh_photo_pool(self):
        if not hasattr(self, "photo_list"):
            return
        self.photo_list.delete(0, "end")
        for i, name in enumerate(self.photo_names):
            self.photo_list.insert("end", f"🐾 {i+1}. {name}")
        if self.photo_names:
            self.photo_list.selection_clear(0, "end")
            self.photo_list.selection_set(self.selected_photo)

    def select_pool_photo(self, event=None):
        if not self.photo_pool:
            return
        selection = self.photo_list.curselection()
        if selection:
            self.selected_photo = selection[0]
            self.set_main_photo(self.photo_pool[self.selected_photo])

    # --------------------------------------------------------
    # GÖRÜNTÜ RENDER VE ÖNİZLEME
    # --------------------------------------------------------

    def render_image(self):
        if self.image is None:
            return None

        result = self.image.convert("RGBA").copy()
        draw = ImageDraw.Draw(result)

        for layer in self.layers:
            if not layer.get("visible", True):
                continue

            x, y = int(layer["x"]), int(layer["y"])
            size = int(layer.get("size", 50))
            font = get_font(size, layer.get("bold", False))

            if layer["type"] == "text":
                draw.text(
                    (x, y), layer["text"], font=font,
                    fill=layer.get("color", "#FFFFFF"),
                    stroke_width=int(layer.get("stroke_width", 0)),
                    stroke_fill=layer.get("stroke_color", "#000000")
                )
            elif layer["type"] == "sticker":
                draw.text(
                    (x, y), layer["text"], font=font,
                    fill=layer.get("color", "#E8A5B5")
                )

        return result

    def display_image(self):
        if self.image is None:
            self.show_home()
            return

        self.canvas.delete("all")

        cw = max(100, self.canvas.winfo_width())
        ch = max(100, self.canvas.winfo_height())

        # Önizleme için sınırlandırılmış boyut; orijinal dosya değiştirilmez.
        rendered = self.render_image()
        max_preview = 1800
        if max(rendered.size) > max_preview:
            ratio = max_preview / max(rendered.size)
            rendered = rendered.resize(
                (int(rendered.width * ratio), int(rendered.height * ratio)),
                RESAMPLE
            )

        scale = min((cw - 45) / rendered.width, (ch - 45) / rendered.height)
        scale = max(0.01, scale)

        nw = max(1, int(rendered.width * scale))
        nh = max(1, int(rendered.height * scale))

        preview = rendered.resize((nw, nh), RESAMPLE)
        self.tk_image = ImageTk.PhotoImage(preview)

        x = (cw - nw) // 2
        y = (ch - nh) // 2

        self.display_bounds = (x, y, x + nw, y + nh)
        self.display_scale = scale * (
            rendered.width / self.image.width
        )

        self.canvas.create_image(x, y, anchor="nw", image=self.tk_image)
        self.draw_layer_selection()

        if self.crop_box:
            self.draw_crop_selection()

        self.canvas_info.config(
            text=f"{self.image.width} × {self.image.height} px"
        )

    # --------------------------------------------------------
    # GERİ AL / YİNELE
    # --------------------------------------------------------

    def push_history(self):
        if self.image is None:
            return

        if self.history_index < len(self.history) - 1:
            self.history = self.history[:self.history_index + 1]

        self.history.append({
            "image": self.image.copy(),
            "layers": copy.deepcopy(self.layers)
        })

        if len(self.history) > self.max_history:
            self.history.pop(0)

        self.history_index = len(self.history) - 1

    def undo(self):
        if self.history_index <= 0:
            self.set_status("Geri alınacak işlem bulunmuyor.")
            return
        self.history_index -= 1
        self.restore_history()
        self.set_status("Son işlem geri alındı.")

    def redo(self):
        if self.history_index >= len(self.history) - 1:
            self.set_status("Yinelenecek işlem bulunmuyor.")
            return
        self.history_index += 1
        self.restore_history()
        self.set_status("İşlem yinelendi.")

    def restore_history(self):
        state = self.history[self.history_index]
        self.image = state["image"].copy()
        self.layers = copy.deepcopy(state["layers"])
        self.selected_layer = None
        self.reset_adjustment_values()
        self.display_image()

    # --------------------------------------------------------
    # GÖRÜNTÜ AYARLARI
    # --------------------------------------------------------

    def schedule_adjust_preview(self):
        if self.image is None:
            return
        if self.preview_job:
            self.root.after_cancel(self.preview_job)
        self.preview_job = self.root.after(180, self.preview_adjustments)

    def preview_adjustments(self):
        self.preview_job = None
        if self.image is None:
            return

        if self.adjust_base is None:
            self.adjust_base = self.image.copy()

        base = self.adjust_base.copy()
        preview = self.apply_adjustments(base)
        self.image = preview
        self.display_image()
        self.image = base

    def apply_adjustments(self, image):
        result = ImageEnhance.Brightness(image).enhance(self.brightness.get())
        result = ImageEnhance.Contrast(result).enhance(self.contrast.get())
        result = ImageEnhance.Color(result).enhance(self.saturation.get())
        result = ImageEnhance.Sharpness(result).enhance(self.sharpness.get())
        return result

    def commit_adjustments(self):
        if self.image is None:
            return

        if self.preview_job:
            self.root.after_cancel(self.preview_job)
            self.preview_job = None

        if self.adjust_base is None:
            self.adjust_base = self.image.copy()

        self.image = self.apply_adjustments(self.adjust_base.copy())
        self.adjust_base = self.image.copy()
        self.reset_adjustment_values()
        self.push_history()
        self.display_image()
        self.set_status("Görüntü ayarları uygulandı.")

    # --------------------------------------------------------
    # FİLTRELER
    # --------------------------------------------------------

    def apply_filter(self, name):
        if self.image is None:
            messagebox.showinfo("PIXORA", "Önce fotoğraf ekle.")
            return

        img = self.image.copy().convert("RGBA")
        rgb = img.convert("RGB")

        if name == "bw":
            rgb = ImageOps.grayscale(rgb).convert("RGB")
        elif name == "sepia":
            rgb = ImageOps.colorize(
                ImageOps.grayscale(rgb), "#38251C", "#E7C49B"
            ).convert("RGB")
        elif name == "vintage":
            rgb = ImageOps.colorize(
                ImageOps.grayscale(rgb), "#4A3435", "#E8C6A6"
            ).convert("RGB")
        elif name == "warm":
            r, g, b = rgb.split()
            r = r.point(lambda p: min(255, int(p * 1.10)))
            b = b.point(lambda p: int(p * 0.90))
            rgb = Image.merge("RGB", (r, g, b))
        elif name == "cool":
            r, g, b = rgb.split()
            r = r.point(lambda p: int(p * 0.90))
            b = b.point(lambda p: min(255, int(p * 1.10)))
            rgb = Image.merge("RGB", (r, g, b))
        elif name == "soft":
            rgb = rgb.filter(ImageFilter.GaussianBlur(1.1))
        elif name == "dramatic":
            rgb = ImageEnhance.Contrast(rgb).enhance(1.45)
            rgb = ImageEnhance.Color(rgb).enhance(1.2)
        elif name == "blur":
            rgb = rgb.filter(ImageFilter.GaussianBlur(3))
        elif name == "sharp":
            rgb = rgb.filter(ImageFilter.UnsharpMask(radius=2, percent=150))
        elif name == "negative":
            rgb = ImageOps.invert(rgb)
        elif name == "pink":
            r, g, b = rgb.split()
            r = r.point(lambda p: min(255, int(p * 1.08 + 7)))
            b = b.point(lambda p: min(255, int(p * 1.04 + 8)))
            rgb = Image.merge("RGB", (r, g, b))
        elif name == "normal":
            if self.original_image:
                self.image = self.original_image.copy()
                self.layers = []
                self.reset_adjustment_values()
                self.push_history()
                self.display_image()
                return

        result = rgb.convert("RGBA")
        result.putalpha(img.getchannel("A"))
        self.image = result
        self.reset_adjustment_values()
        self.push_history()
        self.display_image()
        self.set_status(f"{name} filtresi uygulandı.")

    # --------------------------------------------------------
    # DÖNDÜRME VE ÇEVİRME
    # --------------------------------------------------------

    def transform(self, action):
        if self.image is None:
            return

        if action == "right":
            self.image = self.image.rotate(-90, expand=True)
        elif action == "left":
            self.image = self.image.rotate(90, expand=True)
        elif action == "180":
            self.image = self.image.rotate(180, expand=True)
        elif action == "horizontal":
            self.image = ImageOps.mirror(self.image)
        elif action == "vertical":
            self.image = ImageOps.flip(self.image)

        self.reset_adjustment_values()
        self.push_history()
        self.display_image()

    # --------------------------------------------------------
    # KIRPMA
    # --------------------------------------------------------

    def start_crop(self):
        if self.image is None:
            messagebox.showinfo("PIXORA", "Önce fotoğraf ekle.")
            return
        self.active_tool = "crop"
        self.crop_box = None
        self.set_status("Fotoğraf üzerinde sürükleyerek kırpma alanını seç.")

    def canvas_down(self, event):
        if self.image is None or self.display_bounds is None:
            return

        x1, y1, x2, y2 = self.display_bounds
        if not (x1 <= event.x <= x2 and y1 <= event.y <= y2):
            return

        if self.active_tool == "crop":
            self.crop_start = (event.x, event.y)
            self.crop_box = (event.x, event.y, event.x, event.y)
            return

        if self.active_tool == "select":
            layer = self.find_layer_at(event.x, event.y)
            if layer:
                self.selected_layer = layer
                self.dragging_layer = True
                ix = (event.x - x1) / self.display_scale
                iy = (event.y - y1) / self.display_scale
                self.drag_offset = (ix - layer["x"], iy - layer["y"])
                self.display_image()
            else:
                self.selected_layer = None
                self.display_image()

    def canvas_move(self, event):
        if self.image is None or self.display_bounds is None:
            return

        x1, y1, x2, y2 = self.display_bounds

        if self.active_tool == "crop" and self.crop_start:
            sx, sy = self.crop_start
            self.crop_box = (sx, sy, event.x, event.y)
            self.display_image()
            return

        if self.dragging_layer and self.selected_layer:
            ix = (event.x - x1) / self.display_scale
            iy = (event.y - y1) / self.display_scale
            self.selected_layer["x"] = max(
                0, min(self.image.width, ix - self.drag_offset[0])
            )
            self.selected_layer["y"] = max(
                0, min(self.image.height, iy - self.drag_offset[1])
            )
            self.display_image()

    def canvas_up(self, event):
        if self.active_tool == "crop":
            self.crop_start = None
            return

        if self.dragging_layer:
            self.dragging_layer = False
            self.push_history()

    def draw_crop_selection(self):
        if not self.crop_box:
            return
        self.canvas.create_rectangle(
            *self.crop_box, outline=PINK_DEEP,
            width=2, dash=(5, 3)
        )

    def apply_crop(self):
        if self.image is None or not self.crop_box or not self.display_bounds:
            return

        bx1, by1, bx2, by2 = self.display_bounds
        x1, y1, x2, y2 = self.crop_box

        left = int((min(x1, x2) - bx1) / self.display_scale)
        top = int((min(y1, y2) - by1) / self.display_scale)
        right = int((max(x1, x2) - bx1) / self.display_scale)
        bottom = int((max(y1, y2) - by1) / self.display_scale)

        left = max(0, min(self.image.width, left))
        right = max(0, min(self.image.width, right))
        top = max(0, min(self.image.height, top))
        bottom = max(0, min(self.image.height, bottom))

        if right - left < 5 or bottom - top < 5:
            messagebox.showwarning("Kırpma", "Daha büyük bir alan seç.")
            return

        self.image = self.image.crop((left, top, right, bottom))
        self.crop_box = None
        self.active_tool = "select"
        self.reset_adjustment_values()
        self.push_history()
        self.display_image()
        self.set_status("Kırpma tamamlandı.")

    def cancel_crop(self):
        self.crop_box = None
        self.crop_start = None
        self.active_tool = "select"
        self.display_image()

    # --------------------------------------------------------
    # YAZI VE ÇIKARTMALAR
    # --------------------------------------------------------

    def add_text(self):
        if self.image is None:
            messagebox.showinfo("PIXORA", "Önce fotoğraf ekle.")
            return

        text = simpledialog.askstring("🐾 Yazı Ekle", "Yazılacak metin:")
        if not text:
            return

        size = simpledialog.askinteger(
            "Yazı Boyutu", "Yazı boyutu:",
            initialvalue=55, minvalue=10, maxvalue=300
        )
        if not size:
            size = 55

        color = colorchooser.askcolor(
            initialcolor="#FFFFFF", title="Yazı rengi"
        )[1] or "#FFFFFF"

        layer = {
            "type": "text", "text": text,
            "x": int(self.image.width * 0.1),
            "y": int(self.image.height * 0.1),
            "size": size, "color": color,
            "bold": False, "visible": True
        }
        self.layers.append(layer)
        self.selected_layer = layer
        self.active_tool = "select"
        self.push_history()
        self.display_image()
        self.set_status("Yazı eklendi. Sürükleyerek taşıyabilirsin.")

    def add_sticker(self, symbol="♡"):
        if self.image is None:
            messagebox.showinfo("PIXORA", "Önce fotoğraf ekle.")
            return

        layer = {
            "type": "sticker", "text": symbol,
            "x": int(self.image.width * 0.4),
            "y": int(self.image.height * 0.4),
            "size": 100, "color": "#E8A5B5",
            "visible": True
        }
        self.layers.append(layer)
        self.selected_layer = layer
        self.active_tool = "select"
        self.push_history()
        self.display_image()

    def find_layer_at(self, cx, cy):
        if not self.display_bounds:
            return None

        bx, by, _, _ = self.display_bounds
        ix = (cx - bx) / self.display_scale
        iy = (cy - by) / self.display_scale

        for layer in reversed(self.layers):
            if not layer.get("visible", True):
                continue
            size = layer.get("size", 45)
            width = max(size * 4, len(layer["text"]) * size * 0.7)
            if (layer["x"] - 10 <= ix <= layer["x"] + width and
                    layer["y"] - size <= iy <= layer["y"] + size * 1.5):
                return layer
        return None

    def draw_layer_selection(self):
        if self.selected_layer is None or self.display_bounds is None:
            return

        layer = self.selected_layer
        bx, by, _, _ = self.display_bounds
        x = bx + layer["x"] * self.display_scale
        y = by + layer["y"] * self.display_scale
        size = layer.get("size", 45) * self.display_scale
        width = max(size * 3, len(layer["text"]) * size * 0.7)

        self.canvas.create_rectangle(
            x-5, y-size, x+width, y+size*1.3,
            outline=PINK_DEEP, dash=(4, 3), width=1
        )

    def change_layer_color(self):
        if self.selected_layer is None:
            messagebox.showinfo("Katman", "Önce bir yazı veya çıkartma seç.")
            return
        color = colorchooser.askcolor(title="Renk seç")[1]
        if color:
            self.selected_layer["color"] = color
            self.push_history()
            self.display_image()

    def delete_layer(self):
        if self.selected_layer is None:
            return
        if self.selected_layer in self.layers:
            self.layers.remove(self.selected_layer)
        self.selected_layer = None
        self.push_history()
        self.display_image()

    # --------------------------------------------------------
    # KATMAN YÖNETİMİ
    # --------------------------------------------------------

    def show_layers(self):
        if self.image is None:
            messagebox.showinfo("Katmanlar", "Önce fotoğraf ekle.")
            return

        win = tk.Toplevel(self.root)
        win.title("PIXORA | Katmanlar")
        win.geometry("390x470")
        win.configure(bg=BG)

        tk.Label(
            win, text="🐾 KATMAN YÖNETİMİ",
            bg=BG, fg=PINK_DEEP,
            font=("Segoe UI", 13, "bold")
        ).pack(pady=12)

        listing = tk.Listbox(
            win, bg=WHITE, fg=TEXT,
            selectbackground=PINK,
            font=("Segoe UI", 10), relief="flat",
            height=14
        )
        listing.pack(fill="both", expand=True, padx=15, pady=8)

        def refresh():
            listing.delete(0, "end")
            for i, layer in enumerate(self.layers):
                state = "Gösteriliyor" if layer.get("visible", True) else "Gizli"
                listing.insert(
                    "end", f"{i+1}. {layer['type']} | {layer['text']} | {state}"
                )

        def select_item(event=None):
            selected = listing.curselection()
            if selected:
                self.selected_layer = self.layers[selected[0]]
                self.display_image()

        def delete_selected():
            selected = listing.curselection()
            if selected:
                self.selected_layer = self.layers[selected[0]]
                self.delete_layer()
                refresh()

        def toggle_visibility():
            selected = listing.curselection()
            if selected:
                layer = self.layers[selected[0]]
                layer["visible"] = not layer.get("visible", True)
                self.push_history()
                self.display_image()
                refresh()

        def move_layer(direction):
            selected = listing.curselection()
            if not selected:
                return
            i = selected[0]
            j = i + direction
            if 0 <= j < len(self.layers):
                self.layers[i], self.layers[j] = self.layers[j], self.layers[i]
                self.push_history()
                refresh()
                listing.selection_set(j)

        listing.bind("<<ListboxSelect>>", select_item)

        buttons = tk.Frame(win, bg=BG)
        buttons.pack(fill="x", padx=10, pady=10)

        self.tool_button(buttons, "Sil", delete_selected)
        self.tool_button(buttons, "Göster/Gizle", toggle_visibility)
        self.tool_button(buttons, "Öne", lambda: move_layer(1))
        self.tool_button(buttons, "Arkaya", lambda: move_layer(-1))

        refresh()

    # --------------------------------------------------------
    # ÇERÇEVELER
    # --------------------------------------------------------

    def add_frame(self, color):
        if self.image is None:
            return
        border = max(15, int(min(self.image.size) * 0.04))
        self.image = ImageOps.expand(
            self.image.convert("RGBA"), border=border, fill=color
        )
        self.frame_color = color
        self.reset_adjustment_values()
        self.push_history()
        self.display_image()

    def remove_frame(self):
        if self.original_image is None:
            return
        self.image = self.original_image.copy()
        self.layers = []
        self.frame_color = None
        self.reset_adjustment_values()
        self.push_history()
        self.display_image()

    def reset_image(self):
        if self.original_image is None:
            return
        if messagebox.askyesno("Orijinale Dön", "Fotoğrafı ilk hâline döndürmek istiyor musun?"):
            self.image = self.original_image.copy()
            self.layers = []
            self.selected_layer = None
            self.reset_adjustment_values()
            self.push_history()
            self.display_image()

    # --------------------------------------------------------
    # KOLAJ OLUŞTURUCU
    # --------------------------------------------------------

    def open_collage(self):
        if len(self.photo_pool) < 2:
            messagebox.showinfo(
                "Kolaj", "Kolaj oluşturmak için önce en az 2 fotoğraf ekle."
            )
            return

        win = tk.Toplevel(self.root)
        win.title("PIXORA | Kolaj Atölyesi")
        win.geometry("900x700")
        win.configure(bg=BG)
        self.collage_window = win

        tk.Label(
            win, text="🐾 KOLAJ ATÖLYESİ",
            bg=BG, fg=PINK_DEEP,
            font=("Segoe UI", 16, "bold")
        ).pack(pady=12)

        options = tk.Frame(win, bg=BG)
        options.pack(fill="x", padx=15)

        tk.Label(
            options, text="Şablon:",
            bg=BG, fg=TEXT, font=("Segoe UI", 9, "bold")
        ).pack(side="left", padx=5)

        self.collage_count = tk.IntVar(value=4)
        for count in [2, 3, 4, 6, 9]:
            tk.Radiobutton(
                options, text=f"{count} Fotoğraf",
                variable=self.collage_count, value=count,
                bg=BG, fg=TEXT, selectcolor=SOFT,
                activebackground=BG,
                command=self.draw_collage_preview
            ).pack(side="left", padx=5)

        tk.Label(
            win, text="Önce aşağıdaki listeden fotoğraf seç, sonra kolaj hücresine tıkla.",
            bg=BG, fg=MUTED, font=("Segoe UI", 9)
        ).pack(pady=5)

        content = tk.Frame(win, bg=BG)
        content.pack(fill="both", expand=True, padx=15, pady=10)

        left = tk.Frame(content, bg=PANEL, width=220)
        left.pack(side="left", fill="y", padx=(0, 10))
        left.pack_propagate(False)

        tk.Label(
            left, text="🐾 FOTOĞRAFLAR",
            bg=PANEL, fg=PINK_DEEP,
            font=("Segoe UI", 9, "bold")
        ).pack(pady=10)

        self.collage_list = tk.Listbox(
            left, bg=WHITE, fg=TEXT,
            selectbackground=PINK,
            relief="flat", font=("Segoe UI", 9)
        )
        self.collage_list.pack(fill="both", expand=True, padx=8, pady=8)

        for i, name in enumerate(self.photo_names):
            self.collage_list.insert("end", f"{i+1}. {name}")

        self.collage_canvas = tk.Canvas(
            content, bg="#F1E5E8",
            highlightthickness=0
        )
        self.collage_canvas.pack(side="left", fill="both", expand=True)
        self.collage_canvas.bind("<Button-1>", self.collage_click)
        self.collage_canvas.bind("<Configure>", lambda e: self.draw_collage_preview())

        bottom = tk.Frame(win, bg=BG)
        bottom.pack(fill="x", padx=15, pady=12)

        tk.Button(
            bottom, text="🐾  Kolajı Oluştur",
            command=self.finish_collage,
            bg=PINK_DEEP, fg=WHITE, relief="flat",
            padx=20, pady=10, font=("Segoe UI", 10, "bold")
        ).pack(side="right")

        tk.Button(
            bottom, text="Kapat", command=win.destroy,
            bg=SOFT, fg=TEXT, relief="flat",
            padx=20, pady=10, font=("Segoe UI", 9, "bold")
        ).pack(side="right", padx=8)

        self.collage_photos = {}
        self.draw_collage_preview()

    def collage_layout(self, count, width, height):
        gap = 10
        if count == 2:
            return [(0, 0, width/2-gap/2, height),
                    (width/2+gap/2, 0, width, height)]
        if count == 3:
            return [(0, 0, width/2-gap/2, height),
                    (width/2+gap/2, 0, width, height/2-gap/2),
                    (width/2+gap/2, height/2+gap/2, width, height)]
        cols = 2 if count in (4, 6) else 3
        rows = math.ceil(count / cols)
        cells = []
        cw = width / cols
        ch = height / rows
        for i in range(count):
            r, c = divmod(i, cols)
            cells.append((
                c*cw+gap/2, r*ch+gap/2,
                (c+1)*cw-gap/2, (r+1)*ch-gap/2
            ))
        return cells

    def draw_collage_preview(self):
        if not self.collage_canvas or not self.collage_window:
            return
        if not self.collage_window.winfo_exists():
            return

        self.collage_canvas.delete("all")
        w = max(200, self.collage_canvas.winfo_width())
        h = max(200, self.collage_canvas.winfo_height())
        margin = 20
        count = self.collage_count.get()
        cells = self.collage_layout(count, w-2*margin, h-2*margin)
        self.collage_cells = []

        for i, cell in enumerate(cells):
            x1, y1, x2, y2 = cell
            x1 += margin
            y1 += margin
            x2 += margin
            y2 += margin
            self.collage_cells.append((x1, y1, x2, y2))

            self.collage_canvas.create_rectangle(
                x1, y1, x2, y2,
                fill=WHITE, outline=PINK, width=2
            )

            if i in self.collage_photos:
                img = self.photo_pool[self.collage_photos[i]]
                thumb = ImageOps.fit(
                    img.convert("RGB"),
                    (max(1, int(x2-x1)), max(1, int(y2-y1))),
                    method=RESAMPLE
                )
                photo = ImageTk.PhotoImage(thumb)
                if not hasattr(self, "collage_thumbs"):
                    self.collage_thumbs = []
                if i == 0:
                    self.collage_thumbs = []
                self.collage_thumbs.append(photo)
                self.collage_canvas.create_image(
                    x1, y1, image=photo, anchor="nw"
                )
                self.collage_canvas.create_rectangle(
                    x1, y1, x2, y2, outline=PINK, width=2
                )
            else:
                self.collage_canvas.create_text(
                    (x1+x2)/2, (y1+y2)/2,
                    text=f"🐾\nFotoğraf {i+1}",
                    fill=PINK_DARK,
                    font=("Segoe UI", 12, "bold"),
                    justify="center"
                )

    def collage_click(self, event):
        selected = self.collage_list.curselection()
        if not selected:
            messagebox.showinfo("Kolaj", "Önce fotoğraf listesinden bir fotoğraf seç.")
            return

        for i, (x1, y1, x2, y2) in enumerate(self.collage_cells):
            if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                self.collage_photos[i] = selected[0]
                self.draw_collage_preview()
                return

    def finish_collage(self):
        count = self.collage_count.get()
        if len(self.collage_photos) < count:
            messagebox.showwarning(
                "Kolaj", f"Devam etmek için {count} hücrenin tamamını doldur."
            )
            return

        width, height = 1800, 1200
        gap = 18
        background = Image.new("RGBA", (width, height), "#FFF8F6")
        cells = self.collage_layout(count, width-2*gap, height-2*gap)

        for i, (x1, y1, x2, y2) in enumerate(cells):
            photo = self.photo_pool[self.collage_photos[i]].convert("RGBA")
            target_w = int(x2-x1)
            target_h = int(y2-y1)
            fitted = ImageOps.fit(
                photo, (target_w, target_h), method=RESAMPLE
            )
            background.alpha_composite(
                fitted, (int(x1+gap), int(y1+gap))
            )

        self.image = background
        self.original_image = background.copy()
        self.layers = []
        self.reset_adjustment_values()
        self.history = []
        self.history_index = -1
        self.push_history()
        self.display_image()

        if self.collage_window and self.collage_window.winfo_exists():
            self.collage_window.destroy()

        self.set_status("Kolaj oluşturuldu. Düzenlemeye devam edebilirsin.")

    # --------------------------------------------------------
    # PROJE KAYDETME VE AÇMA
    # --------------------------------------------------------

    def save_project(self):
        if self.image is None:
            messagebox.showinfo("PIXORA", "Kaydedilecek proje bulunmuyor.")
            return

        path = filedialog.asksaveasfilename(
            title="PIXORA projesini kaydet",
            defaultextension=".pixora",
            filetypes=[("PIXORA Projesi", "*.pixora")]
        )
        if not path:
            return

        try:
            data = {
                "version": 7,
                "image": pil_to_base64(self.image),
                "original_image": pil_to_base64(self.original_image or self.image),
                "layers": self.layers,
                "photo_pool": [pil_to_base64(p) for p in self.photo_pool],
                "photo_names": self.photo_names
            }
            with open(path, "w", encoding="utf-8") as file:
                json.dump(data, file)

            self.set_status("Proje kaydedildi.")
            messagebox.showinfo("PIXORA", "Proje başarıyla kaydedildi.")
        except Exception as e:
            messagebox.showerror("Proje Kaydetme", str(e))

    def open_project(self):
        path = filedialog.askopenfilename(
            title="PIXORA projesi aç",
            filetypes=[("PIXORA Projesi", "*.pixora")]
        )
        if not path:
            return

        try:
            with open(path, "r", encoding="utf-8") as file:
                data = json.load(file)

            self.image = base64_to_pil(data["image"])
            self.original_image = base64_to_pil(
                data.get("original_image", data["image"])
            )
            self.layers = data.get("layers", [])
            self.photo_pool = [
                base64_to_pil(p) for p in data.get("photo_pool", [])
            ]
            self.photo_names = data.get("photo_names", [])
            self.selected_layer = None
            self.reset_adjustment_values()
            self.history = []
            self.history_index = -1
            self.push_history()
            self.refresh_photo_pool()
            self.display_image()
            self.set_status("Proje açıldı.")
        except Exception as e:
            messagebox.showerror("Proje Açma", f"Proje açılamadı:\n{e}")

    # --------------------------------------------------------
    # DIŞA AKTARMA - TAM ÇÖZÜNÜRLÜK
    # --------------------------------------------------------

    def export_image(self):
        if self.image is None:
            messagebox.showinfo("PIXORA", "Dışa aktarılacak fotoğraf yok.")
            return

        path = filedialog.asksaveasfilename(
            title="Görseli dışa aktar",
            defaultextension=".png",
            filetypes=[
                ("PNG", "*.png"),
                ("JPEG", "*.jpg"),
                ("WEBP", "*.webp")
            ]
        )
        if not path:
            return

        try:
            # Önizleme değil, tam çözünürlüklü kaynak ve katmanlar kullanılır.
            result = self.render_image()

            if path.lower().endswith((".jpg", ".jpeg")):
                result.convert("RGB").save(
                    path, quality=98, subsampling=0, optimize=True
                )
            elif path.lower().endswith(".webp"):
                result.save(path, quality=98, method=6)
            else:
                result.save(path, format="PNG", optimize=True)

            self.set_status("Tam çözünürlüklü görsel dışa aktarıldı.")
            messagebox.showinfo(
                "PIXORA", "Görsel başarıyla kaydedildi."
            )
        except Exception as e:
            messagebox.showerror("Dışa Aktarma Hatası", str(e))

    # --------------------------------------------------------
    # KLAVYE KISAYOLLARI
    # --------------------------------------------------------

    def bind_shortcuts(self):
        self.root.bind("<Control-z>", lambda e: self.undo())
        self.root.bind("<Control-y>", lambda e: self.redo())
        self.root.bind("<Control-o>", lambda e: self.add_photos())
        self.root.bind("<Control-s>", lambda e: self.export_image())
        self.root.bind("<Control-Shift-S>", lambda e: self.save_project())
        self.root.bind("<Delete>", lambda e: self.delete_layer())

    # --------------------------------------------------------
    # DURUM ÇUBUĞU
    # --------------------------------------------------------

    def build_status(self):
        bar = tk.Frame(self.root, bg=CREAM, height=28)
        bar.pack(fill="x", side="bottom")

        self.status = tk.Label(
            bar, text="PIXORA STUDIO 7.0  •  Hazır",
            bg=CREAM, fg=MUTED,
            font=("Segoe UI", 8)
        )
        self.status.pack(side="left", padx=14, pady=5)

        tk.Label(
            bar, text="🐾  PINK KITTEN EDITION",
            bg=CREAM, fg=PINK_DARK,
            font=("Segoe UI", 8, "bold")
        ).pack(side="right", padx=14)

    def set_status(self, message):
        self.status.config(text="PIXORA STUDIO 7.0  •  " + message)


# ============================================================
# UYGULAMAYI BAŞLAT
# ============================================================

if __name__ == "__main__":
    root = tk.Tk()

    style = ttk.Style()
    try:
        style.theme_use("clam")
        style.configure(
            "Vertical.TScrollbar",
            background=PINK,
            troughcolor="#F8E9EC",
            bordercolor=BORDER,
            arrowcolor=PINK_DEEP
        )
    except Exception:
        pass

    app = PixoraStudio(root)
    root.mainloop()
    