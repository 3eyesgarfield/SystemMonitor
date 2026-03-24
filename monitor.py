#!/usr/bin/env python3
"""
System Monitor Widget
Compact desktop overlay: CPU / RAM / GPU / VRAM
Install: pip install psutil pynvml
"""

import tkinter as tk
import psutil
import threading
import sys
import ctypes
import subprocess
import webbrowser
import urllib.request
import io
from PIL import Image, ImageTk, ImageDraw

# ─── DPI 感知 ─────────────────────────────────────────────────────────────────
if sys.platform == 'win32':
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(2)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass

# ─── DPI 倍率 ─────────────────────────────────────────────────────────────────
_SCALE = 1.0
if sys.platform == 'win32':
    try:
        hdc = ctypes.windll.user32.GetDC(0)
        dpi = ctypes.windll.gdi32.GetDeviceCaps(hdc, 88)
        ctypes.windll.user32.ReleaseDC(0, hdc)
        _SCALE = dpi / 96.0
    except Exception:
        pass

def sc(n: int) -> int:
    return max(1, round(n * _SCALE))

# ─── 抑制子进程控制台窗口 ──────────────────────────────────────────────────────
if sys.platform == 'win32':
    _orig_Popen_init = subprocess.Popen.__init__
    def _popen_no_window(self, *a, **kw):
        kw.setdefault('creationflags', subprocess.CREATE_NO_WINDOW)
        _orig_Popen_init(self, *a, **kw)
    subprocess.Popen.__init__ = _popen_no_window

# ─── GPU 支持检测 ─────────────────────────────────────────────────────────────
_GPU_LIB = None
_gputil  = None
_nvml    = None

try:
    import pynvml as _nvml
    _nvml.nvmlInit()
    _GPU_LIB = 'pynvml'
except Exception:
    try:
        import GPUtil as _gputil
        _GPU_LIB = 'gputil'
    except ImportError:
        pass

# ─── 多语言 ───────────────────────────────────────────────────────────────────
LANGS = {
    'en': {
        'toggle_top': 'Toggle Always on Top',
        'op100': 'Opacity 100%',
        'op85':  'Opacity 85%',
        'op60':  'Opacity 60%',
        'language': 'Language',
        'refresh': 'Refresh Rate',
        'exit':  'Exit',
        'about': 'About',
        'close': 'Close',
        'about_link': 'github.com/3eyesgarfield',
    },
    'zh': {
        'toggle_top': '切换置顶',
        'op100': '透明度 100%',
        'op85':  '透明度 85%',
        'op60':  '透明度 60%',
        'language': '语言',
        'refresh': '刷新速度',
        'exit':  '退出',
        'about': '关于',
        'close': '关闭',
        'about_link': 'github.com/3eyesgarfield',
    },
    'ja': {
        'toggle_top': '最前面に固定',
        'op100': '不透明度 100%',
        'op85':  '不透明度 85%',
        'op60':  '不透明度 60%',
        'language': '言語',
        'refresh': '更新速度',
        'exit':  '終了',
        'about': 'について',
        'close': '閉じる',
        'about_link': 'github.com/3eyesgarfield',
    },
}

REFRESH_OPTIONS = [
    ('0.5s',  500),
    ('1s',   1000),
    ('1.5s', 1500),
    ('2s',   2000),
    ('5s',   5000),
]

# ─── 颜色主题 ─────────────────────────────────────────────────────────────────
C = {
    'bg':      '#0d1117',
    'surface': '#161b22',
    'border':  '#30363d',
    'text':    '#e6edf3',
    'muted':   '#8b949e',
    'green':   '#3fb950',
    'yellow':  '#e3b341',
    'red':     '#f85149',
    'blue':    '#79c0ff',
    'track':   '#21262d',
    'purple':  '#bc8cff',
}

FONT      = 'Segoe UI'
FONT_SIZE = round(8 * max(1.0, _SCALE * 0.85))


def bar_color(pct: float, override: str = None) -> str:
    if override:
        return override
    if pct < 60:  return C['green']
    if pct < 85:  return C['yellow']
    return C['red']


def fmt_bytes(n: float) -> str:
    g = n / 1073741824
    if g >= 1:
        return f'{g:.1f}G'
    return f'{n / 1048576:.0f}M'


# ─── 横向进度条行 ─────────────────────────────────────────────────────────────
class BarRow(tk.Frame):

    def __init__(self, parent, label: str, color_override: str = None):
        super().__init__(parent, bg=C['bg'])
        self.color_override = color_override
        self._bar_h = sc(6)
        self._pct   = -1.0

        self.columnconfigure(1, weight=1)
        self.columnconfigure(2, minsize=sc(130))

        lbl = tk.Label(self, text=label, fg=C['muted'], bg=C['bg'],
                       font=(FONT, FONT_SIZE), width=5, anchor='w')
        lbl.grid(row=0, column=0, padx=(0, sc(6)))

        self._canvas = tk.Canvas(self, height=self._bar_h,
                                 bg=C['bg'], highlightthickness=0)
        self._canvas.grid(row=0, column=1, sticky='ew')

        self._val_lbl = tk.Label(self, text='', fg=C['muted'], bg=C['bg'],
                                 font=(FONT, FONT_SIZE), anchor='e')
        self._val_lbl.grid(row=0, column=2, padx=(sc(6), 0), sticky='ew')

        self._canvas.bind('<Configure>', self._on_resize)
        self._bar_w = 0

    def _on_resize(self, event):
        self._bar_w = event.width
        self._draw()

    def _draw(self):
        c = self._canvas
        w, h = self._bar_w, self._bar_h
        if w <= 0:
            return
        c.delete('all')
        c.create_rectangle(0, 0, w, h, fill=C['track'], outline='')
        filled = int(w * max(0.0, min(1.0, self._pct / 100)))
        if filled > 0:
            col = bar_color(self._pct, self.color_override)
            c.create_rectangle(0, 0, filled, h, fill=col, outline='')

    def set(self, pct: float, val_text: str = ''):
        pct = max(0.0, min(100.0, float(pct)))
        changed = (pct != self._pct)
        self._pct = pct

        if changed:
            self._draw()
            col = bar_color(pct, self.color_override) if pct > 0 else C['muted']
            self._val_lbl.config(fg=col)

        self._val_lbl.config(text=val_text if val_text else f'{pct:.0f}%')


# ─── About 弹窗 ───────────────────────────────────────────────────────────────
class AboutWindow(tk.Toplevel):
    GITHUB_USER = '3eyesgarfield'
    GITHUB_URL  = 'https://github.com/3eyesgarfield'
    AVATAR_URL  = 'https://github.com/3eyesgarfield.png?size=72'
    AVATAR_SIZE = 56

    def __init__(self, parent, lang: str):
        super().__init__(parent)
        t = LANGS[lang]

        self.overrideredirect(True)
        self.attributes('-topmost', True)
        self.configure(bg=C['bg'])
        self.resizable(False, False)
        self.grab_set()

        self._dx = self._dy = 0
        self._img_ref = None

        self._build(t)

        self.update_idletasks()
        pw = parent.winfo_x() + parent.winfo_width() // 2
        ph = parent.winfo_y() + parent.winfo_height() // 2
        w, h = self.winfo_reqwidth(), self.winfo_reqheight()
        self.geometry(f'+{pw - w // 2}+{ph - h // 2}')

    def _build(self, t):
        W = sc(220)

        # ── 标题栏 ──
        bar = tk.Frame(self, bg=C['surface'], height=sc(22))
        bar.pack(fill='x')
        bar.pack_propagate(False)
        tk.Label(bar, text=t['about'], fg=C['muted'], bg=C['surface'],
                 font=(FONT, FONT_SIZE, 'bold')).pack(side='left', padx=sc(8))
        x = tk.Label(bar, text=' ✕ ', fg=C['muted'], bg=C['surface'],
                     font=(FONT, FONT_SIZE), cursor='hand2')
        x.pack(side='right', padx=sc(2))
        x.bind('<Button-1>', lambda _: self.destroy())
        x.bind('<Enter>',    lambda _: x.config(fg=C['red']))
        x.bind('<Leave>',    lambda _: x.config(fg=C['muted']))
        for w in (bar,):
            w.bind('<Button-1>',  self._drag_start)
            w.bind('<B1-Motion>', self._drag_move)

        tk.Frame(self, bg=C['border'], height=1).pack(fill='x')

        # ── 内容区 ──
        body = tk.Frame(self, bg=C['bg'], width=W)
        body.pack(padx=0, pady=0)

        # 头像
        av_size = sc(self.AVATAR_SIZE)
        av_canvas = tk.Canvas(body, width=av_size, height=av_size,
                              bg=C['bg'], highlightthickness=0)
        av_canvas.pack(pady=(sc(18), sc(10)))

        def load_avatar():
            try:
                with urllib.request.urlopen(self.AVATAR_URL, timeout=5) as r:
                    data = r.read()
                img = Image.open(io.BytesIO(data)).resize(
                    (av_size, av_size), Image.LANCZOS).convert('RGBA')
                mask = Image.new('L', (av_size, av_size), 0)
                ImageDraw.Draw(mask).ellipse((0, 0, av_size - 1, av_size - 1), fill=255)
                result = Image.new('RGBA', (av_size, av_size), (0, 0, 0, 0))
                result.paste(img, mask=mask)
                border_img = Image.new('RGBA', (av_size, av_size), (0, 0, 0, 0))
                ImageDraw.Draw(border_img).ellipse(
                    (1, 1, av_size - 2, av_size - 2),
                    outline=(121, 192, 255, 200), width=sc(2))
                result = Image.alpha_composite(result, border_img)
                photo = ImageTk.PhotoImage(result)
                self._img_ref = photo
                av_canvas.after(0, lambda: av_canvas.create_image(
                    av_size // 2, av_size // 2, image=photo))
            except Exception:
                av_canvas.after(0, lambda: av_canvas.create_text(
                    av_size // 2, av_size // 2,
                    text='?', fill=C['muted'], font=(FONT, av_size // 2)))

        threading.Thread(target=load_avatar, daemon=True).start()

        # 用户名
        tk.Label(body, text=self.GITHUB_USER,
                 font=(FONT, FONT_SIZE + 3, 'bold'),
                 fg=C['text'], bg=C['bg']).pack()

        # 分隔线
        tk.Frame(body, bg=C['border'], height=1).pack(
            fill='x', padx=sc(24), pady=sc(10))

        # GitHub 链接
        link = tk.Label(body, text='github.com/' + self.GITHUB_USER,
                        font=(FONT, FONT_SIZE),
                        fg=C['blue'], bg=C['bg'], cursor='hand2')
        link.pack()
        link.bind('<Button-1>', lambda _: webbrowser.open(self.GITHUB_URL))
        link.bind('<Enter>', lambda _: link.config(
            font=(FONT, FONT_SIZE, 'underline')))
        link.bind('<Leave>', lambda _: link.config(font=(FONT, FONT_SIZE)))

        # 关闭按钮
        btn_frame = tk.Frame(body, bg=C['bg'])
        btn_frame.pack(pady=sc(16))
        btn = tk.Label(btn_frame, text=t['close'],
                       font=(FONT, FONT_SIZE),
                       fg=C['muted'], bg=C['surface'],
                       padx=sc(20), pady=sc(5),
                       cursor='hand2', relief='flat')
        btn.pack()
        btn.bind('<Button-1>', lambda _: self.destroy())
        btn.bind('<Enter>', lambda _: btn.config(fg=C['text'], bg=C['border']))
        btn.bind('<Leave>', lambda _: btn.config(fg=C['muted'], bg=C['surface']))

    def _drag_start(self, e):
        self._dx = e.x_root - self.winfo_x()
        self._dy = e.y_root - self.winfo_y()

    def _drag_move(self, e):
        self.geometry(f'+{e.x_root - self._dx}+{e.y_root - self._dy}')


# ─── 主窗口 ───────────────────────────────────────────────────────────────────
class MonitorApp(tk.Tk):
    REFRESH_MS = 1500

    def __init__(self):
        super().__init__()

        self._W = sc(320)
        self._H = sc(152)
        self._lang        = 'en'
        self._refresh_ms  = 1500

        self.withdraw()
        self.overrideredirect(True)
        self.attributes('-topmost', True)
        self.attributes('-alpha', 0.93)
        self.configure(bg=C['bg'])

        sw = self.winfo_screenwidth()
        self.geometry(f'{self._W}x{self._H}+{sw - self._W - sc(20)}+{sc(20)}')

        self._dx = self._dy = 0
        self._topmost = True

        self._build_ui()
        self.deiconify()
        self.after(200, self._set_no_activate)
        self._refresh()

    def _t(self, key: str) -> str:
        return LANGS[self._lang][key]

    # ── 界面构建 ──────────────────────────────────────────────────────────────

    def _build_ui(self):
        bar_h = sc(22)
        bar = tk.Frame(self, bg=C['surface'], height=bar_h)
        bar.pack(fill='x')
        bar.pack_propagate(False)

        dot = tk.Label(bar, text='●', fg=C['blue'], bg=C['surface'],
                       font=(FONT, FONT_SIZE))
        dot.pack(side='left', padx=(sc(7), sc(2)), pady=sc(2))

        title_lbl = tk.Label(bar, text='System Monitor',
                             fg=C['muted'], bg=C['surface'],
                             font=(FONT, FONT_SIZE, 'bold'))
        title_lbl.pack(side='left')

        gpu_name = self._get_gpu_name()
        if gpu_name:
            tk.Label(bar, text=f'  {gpu_name}',
                     fg=C['border'], bg=C['surface'],
                     font=(FONT, max(6, FONT_SIZE - 1))).pack(side='left')

        self._pin_lbl = tk.Label(bar, text='📌', fg=C['blue'], bg=C['surface'],
                                  font=(FONT, FONT_SIZE), cursor='hand2')
        self._pin_lbl.pack(side='right', padx=sc(2))
        self._pin_lbl.bind('<Button-1>', self._toggle_topmost)
        self._pin_lbl.bind('<Enter>', lambda _: self._pin_lbl.config(fg=C['text']))
        self._pin_lbl.bind('<Leave>', lambda _: self._pin_lbl.config(
            fg=C['blue'] if self._topmost else C['muted']))

        x_btn = tk.Label(bar, text=' ✕ ', fg=C['muted'], bg=C['surface'],
                         font=(FONT, FONT_SIZE + 1), cursor='hand2')
        x_btn.pack(side='right', padx=sc(2))
        x_btn.bind('<Button-1>', lambda _: self.quit())
        x_btn.bind('<Enter>',    lambda _: x_btn.config(fg=C['red']))
        x_btn.bind('<Leave>',    lambda _: x_btn.config(fg=C['muted']))

        for w in (bar, dot, title_lbl):
            w.bind('<Button-1>',  self._drag_start)
            w.bind('<B1-Motion>', self._drag_move)

        tk.Frame(self, bg=C['border'], height=1).pack(fill='x')

        body = tk.Frame(self, bg=C['bg'])
        body.pack(fill='both', expand=True, padx=sc(10), pady=sc(6))

        self.r_cpu  = BarRow(body, 'CPU')
        self.r_ram  = BarRow(body, 'RAM',  color_override=C['blue'])
        self.r_gpu  = BarRow(body, 'GPU')
        self.r_vram = BarRow(body, 'VRAM', color_override=C['purple'])

        for row in (self.r_cpu, self.r_ram, self.r_gpu, self.r_vram):
            row.pack(fill='x', pady=sc(2))

        self._menu = tk.Menu(self, tearoff=False,
                             bg=C['surface'], fg=C['text'],
                             activebackground=C['border'],
                             activeforeground=C['text'],
                             bd=1, relief='solid')
        self._build_menu()
        self.bind('<Button-3>',
                  lambda e: self._menu.tk_popup(e.x_root, e.y_root))

    def _build_menu(self):
        self._menu.delete(0, 'end')
        t = LANGS[self._lang]

        self._menu.add_command(label=t['toggle_top'], command=self._toggle_topmost)
        self._menu.add_separator()
        self._menu.add_command(label=t['op100'],
                               command=lambda: self.attributes('-alpha', 1.0))
        self._menu.add_command(label=t['op85'],
                               command=lambda: self.attributes('-alpha', 0.85))
        self._menu.add_command(label=t['op60'],
                               command=lambda: self.attributes('-alpha', 0.60))
        self._menu.add_separator()

        lang_menu = tk.Menu(self._menu, tearoff=False,
                            bg=C['surface'], fg=C['text'],
                            activebackground=C['border'],
                            activeforeground=C['text'])
        lang_menu.add_command(label='English',  command=lambda: self._set_lang('en'))
        lang_menu.add_command(label='中文',      command=lambda: self._set_lang('zh'))
        lang_menu.add_command(label='日本語',    command=lambda: self._set_lang('ja'))
        self._menu.add_cascade(label=t['language'], menu=lang_menu)

        refresh_menu = tk.Menu(self._menu, tearoff=False,
                               bg=C['surface'], fg=C['text'],
                               activebackground=C['border'],
                               activeforeground=C['text'])
        for label, ms in REFRESH_OPTIONS:
            marker = '✓ ' if ms == self._refresh_ms else '   '
            refresh_menu.add_command(
                label=f'{marker}{label}',
                command=lambda m=ms: self._set_refresh(m))
        self._menu.add_cascade(label=t['refresh'], menu=refresh_menu)

        self._menu.add_separator()
        self._menu.add_command(label=t['about'], command=self._show_about)
        self._menu.add_command(label=t['exit'],  command=self.quit)

    def _set_lang(self, lang: str):
        self._lang = lang
        self._build_menu()

    def _set_refresh(self, ms: int):
        self._refresh_ms = ms
        self._build_menu()

    def _show_about(self):
        AboutWindow(self, self._lang)

    # ── 拖拽 ──────────────────────────────────────────────────────────────────

    def _drag_start(self, e):
        self._dx = e.x_root - self.winfo_x()
        self._dy = e.y_root - self.winfo_y()

    def _drag_move(self, e):
        self.geometry(f'+{e.x_root - self._dx}+{e.y_root - self._dy}')

    def _set_no_activate(self):
        if sys.platform != 'win32':
            return
        GWL_EXSTYLE      = -20
        WS_EX_NOACTIVATE = 0x08000000
        try:
            hwnd  = ctypes.windll.user32.GetParent(self.winfo_id())
            if hwnd == 0:
                hwnd = self.winfo_id()
            style = ctypes.windll.user32.GetWindowLongW(hwnd, GWL_EXSTYLE)
            ctypes.windll.user32.SetWindowLongW(hwnd, GWL_EXSTYLE,
                                                style | WS_EX_NOACTIVATE)
        except Exception:
            pass

    def _toggle_topmost(self, _event=None):
        self._topmost = not self._topmost
        self.attributes('-topmost', self._topmost)
        self._pin_lbl.config(fg=C['blue'] if self._topmost else C['muted'])

    # ── GPU 名称 ──────────────────────────────────────────────────────────────

    @staticmethod
    def _get_gpu_name() -> str:
        try:
            if _GPU_LIB == 'gputil' and _gputil:
                gs = _gputil.getGPUs()
                if gs:
                    n = gs[0].name
                    return n.replace('NVIDIA ', '').replace('GeForce ', '')[:22]
            elif _GPU_LIB == 'pynvml' and _nvml:
                h = _nvml.nvmlDeviceGetHandleByIndex(0)
                n = _nvml.nvmlDeviceGetName(h)
                if isinstance(n, bytes):
                    n = n.decode()
                return n.replace('NVIDIA ', '').replace('GeForce ', '')[:22]
        except Exception:
            pass
        return ''

    # ── 数据采集 ──────────────────────────────────────────────────────────────

    @staticmethod
    def _gather():
        cpu = psutil.cpu_percent(interval=0.5)

        m       = psutil.virtual_memory()
        ram     = m.percent
        ram_sub = f'{fmt_bytes(m.used)}/{fmt_bytes(m.total)}  {ram:.0f}%'

        gpu = vram = 0.0
        gpu_sub  = 'N/A' if _GPU_LIB is None else '0%'
        vram_sub = 'N/A' if _GPU_LIB is None else ''

        try:
            if _GPU_LIB == 'gputil' and _gputil:
                gs = _gputil.getGPUs()
                if gs:
                    g        = gs[0]
                    gpu      = g.load * 100
                    vram     = g.memoryUsed / g.memoryTotal * 100
                    gpu_sub  = f'{gpu:.0f}%'
                    vram_sub = f'{g.memoryUsed/1024:.1f}/{g.memoryTotal/1024:.0f}G  {vram:.0f}%'
            elif _GPU_LIB == 'pynvml' and _nvml:
                h        = _nvml.nvmlDeviceGetHandleByIndex(0)
                ut       = _nvml.nvmlDeviceGetUtilizationRates(h)
                mi       = _nvml.nvmlDeviceGetMemoryInfo(h)
                gpu      = float(ut.gpu)
                vram     = mi.used / mi.total * 100
                gpu_sub  = f'{gpu:.0f}%'
                vram_sub = f'{fmt_bytes(mi.used)}/{fmt_bytes(mi.total)}  {vram:.0f}%'
        except Exception:
            pass

        cpu_sub = f'{cpu:.0f}%'
        return cpu, cpu_sub, ram, ram_sub, gpu, gpu_sub, vram, vram_sub

    # ── 刷新循环 ──────────────────────────────────────────────────────────────

    def _refresh(self):
        def worker():
            data = self._gather()
            try:
                self.after(0, self._apply, data)
            except tk.TclError:
                pass

        threading.Thread(target=worker, daemon=True).start()
        self.after(self._refresh_ms, self._refresh)

    def _apply(self, data):
        cpu, cpu_sub, ram, ram_sub, gpu, gpu_sub, vram, vram_sub = data
        self.r_cpu.set(cpu,  cpu_sub)
        self.r_ram.set(ram,  ram_sub)
        self.r_gpu.set(gpu,  gpu_sub)
        self.r_vram.set(vram, vram_sub)


# ─── 入口 ─────────────────────────────────────────────────────────────────────
if __name__ == '__main__':
    MonitorApp().mainloop()
