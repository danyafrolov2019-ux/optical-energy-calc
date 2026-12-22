#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Энергетический расчёт ОС: оптопары, отключаемые элементы, спектры."""

from __future__ import annotations

import json
import math
import sys
import tkinter as tk
import webbrowser
from pathlib import Path
from tkinter import ttk

def _app_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(getattr(sys, "_MEIPASS", Path(sys.executable).parent))
    return Path(__file__).resolve().parents[1]


ROOT = _app_root()
sys.path.insert(0, str(ROOT / "src"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

from energy_calc import EnergyInput, EnergyResult, calculate  # noqa: E402

BG = "#F5F5F7"
CARD = "#FFFFFF"
TEXT = "#1D1D1F"
MUTED = "#6E6E73"
LINE = "#E5E5EA"
BLUE = "#0071E3"
BLUE_SOFT = "#E8F1FD"
GREEN = "#248A3D"
RED = "#D70015"


def wavelength_to_hex(wavelength_nm: float) -> str:
    w = float(wavelength_nm)
    if w < 380:
        r, g, b = 0.45, 0.25, 0.95
    elif w > 780:
        r, g, b = 0.45, 0.08, 0.12
    else:
        if w < 440:
            t = (w - 380) / 60
            r, g, b = (1 - t), 0.0, 1.0
        elif w < 490:
            t = (w - 440) / 50
            r, g, b = 0.0, t, 1.0
        elif w < 510:
            t = (w - 490) / 20
            r, g, b = 0.0, 1.0, (1 - t)
        elif w < 580:
            t = (w - 510) / 70
            r, g, b = t, 1.0, 0.0
        elif w < 645:
            t = (w - 580) / 65
            r, g, b = 1.0, (1 - t), 0.0
        else:
            r, g, b = 1.0, 0.0, 0.0
        if w < 420:
            f = 0.35 + 0.65 * (w - 380) / 40
        elif w > 700:
            f = 0.35 + 0.65 * (780 - w) / 80
        else:
            f = 1.0
        r, g, b = r * f, g * f, b * f

    def clamp(x: float) -> int:
        return max(0, min(255, int(round(x * 255))))

    return f"#{clamp(r):02x}{clamp(g):02x}{clamp(b):02x}"


def mix_hex(color: str, factor: float, bg: str = "#F5F5F7") -> str:
    factor = max(0.0, min(1.0, factor))

    def parse(c: str) -> tuple[int, int, int]:
        c = c.lstrip("#")
        return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)

    r1, g1, b1 = parse(color)
    r0, g0, b0 = parse(bg)
    r = int(r0 + (r1 - r0) * factor)
    g = int(g0 + (g1 - g0) * factor)
    b = int(b0 + (b1 - b0) * factor)
    return f"#{r:02x}{g:02x}{b:02x}"


def interp(knots: list, x: float) -> float:
    if not knots or x < knots[0][0] or x > knots[-1][0]:
        return 0.0
    for i in range(len(knots) - 1):
        x0, y0 = knots[i]
        x1, y1 = knots[i + 1]
        if x0 <= x <= x1:
            if x1 == x0:
                return y0
            t = (x - x0) / (x1 - x0)
            return y0 + t * (y1 - y0)
    return 0.0


def load_catalog() -> dict:
    path = ROOT / "data" / "optopairs.json"
    if not path.exists():
        path = ROOT / "optopairs.json"
    return json.loads(path.read_text(encoding="utf-8"))


class TrackSlider(tk.Canvas):
    """Толстая дорожка и крупный бегунок: стандартный ползунок Windows почти не виден."""

    def __init__(self, parent, variable, vmin, vmax, command):
        super().__init__(parent, height=36, bg=CARD, highlightthickness=0)
        self.variable = variable
        self.vmin = float(vmin)
        self.vmax = float(vmax)
        self.command = command
        self.enabled = True
        self.bind("<Configure>", lambda _e: self.redraw())
        self.bind("<Button-1>", self._set_from_event)
        self.bind("<B1-Motion>", self._set_from_event)

    def set_enabled(self, on: bool) -> None:
        self.enabled = on
        self.redraw()

    def _set_from_event(self, event) -> None:
        if not self.enabled:
            return
        width = max(self.winfo_width(), 2)
        span = max(width - 32, 1)
        t = (event.x - 16) / span
        t = max(0.0, min(1.0, t))
        self.variable.set(self.vmin + t * (self.vmax - self.vmin))
        self.command()

    def redraw(self) -> None:
        self.delete("all")
        width = max(self.winfo_width(), 48)
        y = 18
        try:
            val = float(self.variable.get())
        except (tk.TclError, ValueError):
            val = self.vmin
        t = (val - self.vmin) / (self.vmax - self.vmin) if self.vmax > self.vmin else 0
        t = max(0.0, min(1.0, t))
        x = 16 + t * (width - 32)
        track = "#B0B0B6" if self.enabled else "#E5E5EA"
        fill = BLUE if self.enabled else "#C7C7CC"
        self.create_line(16, y, width - 16, y, fill=track, width=12, capstyle=tk.ROUND)
        self.create_line(16, y, x, y, fill=fill, width=12, capstyle=tk.ROUND)
        self.create_oval(x - 11, y - 11, x + 11, y + 11, fill=fill, outline="white", width=3)


class EnergyApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Энергетический расчёт оптической системы")
        self.geometry("1240x860")
        self.minsize(1080, 760)
        self.configure(bg=BG)

        self.catalog = load_catalog()
        self.lasers = {x["id"]: x for x in self.catalog["lasers"]}
        self.detectors = {x["id"]: x for x in self.catalog["detectors"]}
        self.pairs = self.catalog["pairs"]
        self._last_res: EnergyResult | None = None
        self._ready = False
        self._sliders: dict[str, tuple] = {}

        self._build_style()
        self._build_ui()
        self._ready = True
        self._apply_pair("p635r", set_power=True)

    def _build_style(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure("TFrame", background=BG)
        style.configure("Card.TFrame", background=CARD)
        style.configure("TLabel", background=BG, foreground=TEXT, font=("Segoe UI", 10))
        style.configure("Card.TLabel", background=CARD, foreground=TEXT, font=("Segoe UI", 10))
        style.configure("Muted.TLabel", background=CARD, foreground=MUTED, font=("Segoe UI", 9))
        style.configure("Title.TLabel", background=BG, foreground=TEXT, font=("Segoe UI", 22))
        style.configure("Sub.TLabel", background=BG, foreground=MUTED, font=("Segoe UI", 11))
        style.configure("H.TLabel", background=CARD, foreground=TEXT, font=("Segoe UI", 13))
        style.configure("KPI.TLabel", background=CARD, foreground=TEXT, font=("Segoe UI", 16))
        style.configure("Warn.TLabel", background=CARD, foreground=RED, font=("Segoe UI", 9))
        style.configure("TCombobox", font=("Segoe UI", 10))
        style.map("TCombobox", fieldbackground=[("readonly", CARD)])

    def _card(self, parent: tk.Widget) -> tk.Frame:
        outer = tk.Frame(parent, bg=BG)
        inner = tk.Frame(outer, bg=CARD, highlightthickness=1, highlightbackground=LINE)
        inner.pack(fill="both", expand=True)
        return outer

    def _inner(self, card: tk.Frame) -> tk.Frame:
        return card.winfo_children()[0]

    def _build_ui(self) -> None:
        root = tk.Frame(self, bg=BG)
        root.pack(fill="both", expand=True, padx=22, pady=16)

        tk.Label(root, text="Энергетический расчёт", bg=BG, fg=TEXT, font=("Segoe UI", 22)).pack(anchor="w")
        tk.Label(
            root,
            text="Оптопара задаёт лазер и приёмник. Элементы схемы можно убрать — мощность пойдёт дальше без потерь.",
            bg=BG, fg=MUTED, font=("Segoe UI", 11),
        ).pack(anchor="w", pady=(2, 14))

        body = tk.Frame(root, bg=BG)
        body.pack(fill="both", expand=True)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        left_card = self._card(body)
        left_card.grid(row=0, column=0, sticky="nsew", padx=(0, 14))
        left = self._inner(left_card)
        left.configure(width=440)
        self._build_left(left)

        right = tk.Frame(body, bg=BG)
        right.grid(row=0, column=1, sticky="nsew")
        right.rowconfigure(2, weight=1)
        right.columnconfigure(0, weight=1)
        self._build_right(right)

    def _build_left(self, parent: tk.Frame) -> None:
        pad = tk.Frame(parent, bg=CARD)
        pad.pack(fill="both", expand=True, padx=16, pady=14)

        tk.Label(pad, text="Оптопара", bg=CARD, fg=TEXT, font=("Segoe UI", 13)).pack(anchor="w")
        tk.Label(
            pad, text="Thorlabs, Ushio, Coherent, Newport и Hamamatsu. Поиск сужает списки лазера и приёмника.",
            bg=CARD, fg=MUTED, font=("Segoe UI", 9), wraplength=400, justify="left",
        ).pack(anchor="w", pady=(0, 6))

        self.laser_label = {
            i: f"{L['model']}   {L['wavelength_nm']:.0f} нм   {L['power_mW']:g} мВт"
            for i, L in self.lasers.items()
        }
        self.det_label = {
            i: f"{D['model']}   {D['material']}   {D['range_nm'][0]}–{D['range_nm'][1]} нм"
            for i, D in self.detectors.items()
        }
        self.laser_id = {v: k for k, v in self.laser_label.items()}
        self.det_id = {v: k for k, v in self.det_label.items()}
        self.laser_order = sorted(self.lasers, key=lambda i: (self.lasers[i]["wavelength_nm"], self.lasers[i]["model"]))
        self.det_order = sorted(self.detectors, key=lambda i: (self.detectors[i]["model"]))
        self.lbl_counts = tk.Label(pad, text="", bg=CARD, fg=MUTED, font=("Segoe UI", 9))
        self.lbl_counts.pack(anchor="w", pady=(6, 0))

        self.pair_labels = []
        for p in self.pairs:
            laser = self.lasers[p["laser"]]
            det = self.detectors[p["detector"]]
            self.pair_labels.append(
                f"{laser['id']}  +  {det['id']}    {laser['wavelength_nm']:.0f} нм, {laser['power_mW']:g} мВт"
            )
        self.var_pair = tk.StringVar()
        self.cmb_pair = ttk.Combobox(pad, textvariable=self.var_pair, values=self.pair_labels, state="readonly")
        self.cmb_pair.pack(fill="x")
        self.cmb_pair.bind("<<ComboboxSelected>>", lambda _e: self._on_pair_selected())

        tk.Label(
            pad, text="Поиск по названию, длине волны или фирме",
            bg=CARD, fg=MUTED, font=("Segoe UI", 9),
        ).pack(anchor="w", pady=(8, 2))
        self.var_find = tk.StringVar()
        find = tk.Entry(
            pad, textvariable=self.var_find, font=("Segoe UI", 11),
            bg="#F2F2F7", fg=TEXT, relief="flat", highlightthickness=1, highlightbackground=LINE,
        )
        find.pack(fill="x", ipady=4)
        find.bind("<KeyRelease>", lambda _e: self._filter_devices())

        row = tk.Frame(pad, bg=CARD)
        row.pack(fill="x", pady=(10, 0))
        tk.Label(row, text="Лазер", bg=CARD, fg=MUTED, font=("Segoe UI", 9)).grid(row=0, column=0, sticky="w")
        tk.Label(row, text="Приёмник", bg=CARD, fg=MUTED, font=("Segoe UI", 9)).grid(row=0, column=1, sticky="w", padx=(8, 0))
        self.var_laser = tk.StringVar()
        self.var_det = tk.StringVar()
        self.cmb_laser = ttk.Combobox(
            row, textvariable=self.var_laser, values=[self.laser_label[i] for i in self.laser_order], state="readonly", width=28,
        )
        self.cmb_det = ttk.Combobox(
            row, textvariable=self.var_det, values=[self.det_label[i] for i in self.det_order], state="readonly", width=28,
        )
        self.cmb_laser.grid(row=1, column=0, sticky="ew")
        self.cmb_det.grid(row=1, column=1, sticky="ew", padx=(8, 0))
        self.cmb_laser.bind("<<ComboboxSelected>>", lambda _e: self._on_manual_pair(set_power=True))
        self.cmb_det.bind("<<ComboboxSelected>>", lambda _e: self._on_manual_pair(set_power=False))
        row.columnconfigure(0, weight=1)
        row.columnconfigure(1, weight=1)
        self._filter_devices()

        self.lbl_pair_info = tk.Label(pad, text="", bg=CARD, fg=MUTED, font=("Segoe UI", 9), justify="left", wraplength=350)
        self.lbl_pair_info.pack(anchor="w", pady=(8, 4))
        docs = tk.Frame(pad, bg=CARD)
        docs.pack(fill="x", pady=(0, 4))
        self.btn_laser_pdf = tk.Button(
            docs, text="PDF лазера", command=lambda: self._open_datasheet("laser"),
            bg=BLUE_SOFT, fg=BLUE, relief="flat", font=("Segoe UI", 9), padx=8, pady=4, cursor="hand2",
        )
        self.btn_det_pdf = tk.Button(
            docs, text="PDF приёмника", command=lambda: self._open_datasheet("det"),
            bg=BLUE_SOFT, fg=BLUE, relief="flat", font=("Segoe UI", 9), padx=8, pady=4, cursor="hand2",
        )
        self.btn_laser_pdf.pack(side="left")
        self.btn_det_pdf.pack(side="left", padx=(8, 0))

        tk.Frame(pad, bg=LINE, height=1).pack(fill="x", pady=10)

        tk.Label(pad, text="Что стоит в схеме", bg=CARD, fg=TEXT, font=("Segoe UI", 13)).pack(anchor="w")
        self.var_use_p = tk.BooleanVar(value=True)
        self.var_use_o = tk.BooleanVar(value=True)
        self.var_use_a = tk.BooleanVar(value=True)
        self._toggles = []
        for text, var in (
            ("Поляризатор", self.var_use_p),
            ("Объект", self.var_use_o),
            ("Анализатор", self.var_use_a),
        ):
            self._make_toggle(pad, text, var)

        self.var_P0 = tk.DoubleVar(value=1.2)
        self.var_theta = tk.DoubleVar(value=0.0)
        self.var_phi = tk.DoubleVar(value=0.0)
        self.var_tau_p = tk.DoubleVar(value=0.80)
        self.var_tau_obj = tk.DoubleVar(value=0.85)
        self.var_tau_a = tk.DoubleVar(value=0.80)
        self.var_eta = tk.DoubleVar(value=1.0)
        self.var_rl = tk.DoubleVar(value=50.0)

        self._add_slider(pad, "p0", "Мощность лазера, мВт", self.var_P0, 0.05, 2500.0, False)
        self._add_slider(pad, "theta", "Угол лазер–поляризатор, °", self.var_theta, 0, 90, False, "p")
        self._add_slider(pad, "tp", "Пропускание поляризатора", self.var_tau_p, 0.05, 1.0, True, "p")
        self._add_slider(pad, "to", "Пропускание объекта", self.var_tau_obj, 0.05, 1.0, True, "o")
        self._add_slider(pad, "phi", "Угол поляризатор–анализатор, °", self.var_phi, 0, 90, False, "a")
        self._add_slider(pad, "ta", "Пропускание анализатора", self.var_tau_a, 0.05, 1.0, True, "a")
        self._add_slider(pad, "eta", "Геометрия сбора на приёмник", self.var_eta, 0.05, 1.0, True)
        self._add_slider(pad, "rl", "Нагрузка, Ом", self.var_rl, 10, 10000, False)

        self.lbl_warn = tk.Label(pad, text="", bg=CARD, fg=RED, font=("Segoe UI", 9), wraplength=350, justify="left")
        self.lbl_warn.pack(anchor="w", pady=(8, 0))

        tk.Button(
            pad, text="Сбросить углы и пропускания", command=self._reset_optics,
            bg=BLUE_SOFT, fg=BLUE, activebackground=BLUE_SOFT, activeforeground=BLUE,
            relief="flat", font=("Segoe UI", 10), padx=12, pady=6, cursor="hand2",
        ).pack(anchor="w", pady=(12, 0))

    def _make_toggle(self, parent, title, var) -> None:
        btn = tk.Button(
            parent, relief="flat", bd=0, padx=12, pady=8, cursor="hand2", anchor="w",
            font=("Segoe UI", 11),
        )
        btn.pack(fill="x", pady=3)

        def paint() -> None:
            on = bool(var.get())
            btn.configure(
                text=f"{title}     {'в схеме' if on else 'снят'}",
                bg=BLUE if on else "#E5E5EA",
                fg="white" if on else TEXT,
                activebackground="#005BB5" if on else "#D1D1D6",
                activeforeground="white" if on else TEXT,
            )

        def click() -> None:
            var.set(not bool(var.get()))
            self._recalc()

        btn.configure(command=click)
        self._toggles.append(paint)
        paint()

    def _add_slider(self, parent, key, title, var, vmin, vmax, fine, gate=None) -> None:
        box = tk.Frame(parent, bg=CARD)
        box.pack(fill="x", pady=(10, 0))
        lbl = tk.Label(box, text=title, bg=CARD, fg=TEXT, font=("Segoe UI", 11), anchor="w")
        lbl.pack(fill="x")
        slider = TrackSlider(box, var, vmin, vmax, self._recalc)
        slider.pack(fill="x")

        def fmt(val: float) -> str:
            if fine:
                return f"{val:.2f}"
            if vmax <= 90:
                return f"{val:.0f}"
            if val >= 100:
                return f"{val:.0f}"
            return f"{val:.2f}"

        self._sliders[key] = {"slider": slider, "lbl": lbl, "title": title, "var": var, "gate": gate, "fmt": fmt}

    def _build_right(self, parent: tk.Frame) -> None:
        scheme_card = self._card(parent)
        scheme_card.grid(row=0, column=0, sticky="ew", pady=(0, 12))
        sc = self._inner(scheme_card)
        head = tk.Frame(sc, bg=CARD)
        head.pack(fill="x", padx=16, pady=(12, 0))
        tk.Label(head, text="Схема", bg=CARD, fg=TEXT, font=("Segoe UI", 13)).pack(side="left")
        self.lbl_lam = tk.Label(head, text="", bg=CARD, fg=MUTED, font=("Segoe UI", 10))
        self.lbl_lam.pack(side="right")
        self.scheme = tk.Canvas(sc, height=210, bg=CARD, highlightthickness=0)
        self.scheme.pack(fill="x", padx=8, pady=(4, 8))
        self.scheme.bind("<Configure>", lambda _e: self._redraw_scheme_only())

        kpi_card = self._card(parent)
        kpi_card.grid(row=1, column=0, sticky="ew", pady=(0, 12))
        kpi = self._inner(kpi_card)
        grid = tk.Frame(kpi, bg=CARD)
        grid.pack(fill="x", padx=16, pady=12)
        for i in range(4):
            grid.columnconfigure(i, weight=1)
        self.out_Pd = self._kpi(grid, 0, "На приёмнике")
        self.out_K = self._kpi(grid, 1, "Доля мощности")
        self.out_I = self._kpi(grid, 2, "Фототок")
        self.out_U = self._kpi(grid, 3, "Напряжение")
        self.lbl_chain = tk.Label(kpi, text="", bg=CARD, fg=MUTED, font=("Segoe UI", 9), anchor="w")
        self.lbl_chain.pack(fill="x", padx=16, pady=(0, 12))

        spec_card = self._card(parent)
        spec_card.grid(row=2, column=0, sticky="nsew")
        sp = self._inner(spec_card)
        top = tk.Frame(sp, bg=CARD)
        top.pack(fill="x", padx=16, pady=(12, 0))
        tk.Label(top, text="Спектр", bg=CARD, fg=TEXT, font=("Segoe UI", 13)).pack(side="left")
        self.var_spec = tk.StringVar(value="laser")
        seg = tk.Frame(top, bg="#E5E5EA")
        seg.pack(side="right")
        self.btn_spec_laser = tk.Button(
            seg, text="Лазер", command=lambda: self._set_spec("laser"),
            relief="flat", bd=0, padx=14, pady=4, font=("Segoe UI", 10), cursor="hand2",
        )
        self.btn_spec_det = tk.Button(
            seg, text="Приёмник", command=lambda: self._set_spec("det"),
            relief="flat", bd=0, padx=14, pady=4, font=("Segoe UI", 10), cursor="hand2",
        )
        self.btn_spec_laser.pack(side="left")
        self.btn_spec_det.pack(side="left")
        self.lbl_spec = tk.Label(sp, text="", bg=CARD, fg=MUTED, font=("Segoe UI", 9), anchor="w", justify="left")
        self.lbl_spec.pack(fill="x", padx=16, pady=(6, 0))
        self.spectrum = tk.Canvas(sp, height=250, bg=CARD, highlightthickness=0)
        self.spectrum.pack(fill="both", expand=True, padx=8, pady=(0, 8))
        self.spectrum.bind("<Configure>", lambda _e: self._draw_spectrum())

    def _kpi(self, parent, col, caption) -> tk.Label:
        box = tk.Frame(parent, bg=CARD)
        box.grid(row=0, column=col, sticky="w")
        tk.Label(box, text=caption, bg=CARD, fg=MUTED, font=("Segoe UI", 9)).pack(anchor="w")
        val = tk.Label(box, text="—", bg=CARD, fg=TEXT, font=("Segoe UI", 18))
        val.pack(anchor="w")
        return val

    def _pair_by_index_label(self) -> dict | None:
        try:
            i = self.pair_labels.index(self.var_pair.get())
        except ValueError:
            return None
        return self.pairs[i]

    def _filter_devices(self) -> None:
        q = self.var_find.get().strip().lower()
        lasers = [self.laser_label[i] for i in self.laser_order if q in self.laser_label[i].lower()]
        dets = [self.det_label[i] for i in self.det_order if q in self.det_label[i].lower()]
        self.cmb_laser.configure(values=lasers)
        self.cmb_det.configure(values=dets)
        self.lbl_counts.configure(
            text=f"Источников {len(lasers)} из {len(self.lasers)}   ·   приёмников {len(dets)} из {len(self.detectors)}"
        )

    def _on_pair_selected(self) -> None:
        pair = self._pair_by_index_label()
        if pair:
            self._apply_pair(pair["id"], set_power=True)

    def _apply_pair(self, pair_id: str, set_power: bool) -> None:
        pair = next(p for p in self.pairs if p["id"] == pair_id)
        self.var_laser.set(self.laser_label[pair["laser"]])
        self.var_det.set(self.det_label[pair["detector"]])
        label = self.pair_labels[self.pairs.index(pair)]
        self.var_pair.set(label)
        if set_power:
            self.var_P0.set(self.lasers[pair["laser"]]["power_mW"])
        self._recalc()

    def _on_manual_pair(self, set_power: bool) -> None:
        laser_id = self.laser_id.get(self.var_laser.get(), "")
        det_id = self.det_id.get(self.var_det.get(), "")
        match = next((p for p in self.pairs if p["laser"] == laser_id and p["detector"] == det_id), None)
        if match:
            self.var_pair.set(self.pair_labels[self.pairs.index(match)])
        else:
            self.var_pair.set(f"Своя пара: {laser_id} + {det_id}")
        if set_power and laser_id in self.lasers:
            self.var_P0.set(self.lasers[laser_id]["power_mW"])
        self._recalc()

    def _reset_optics(self) -> None:
        self.var_theta.set(0)
        self.var_phi.set(0)
        self.var_tau_p.set(0.80)
        self.var_tau_obj.set(0.85)
        self.var_tau_a.set(0.80)
        self.var_eta.set(1.0)
        self.var_rl.set(50)
        self.var_use_p.set(True)
        self.var_use_o.set(True)
        self.var_use_a.set(True)
        self._recalc()

    def _set_spec(self, mode: str) -> None:
        self.var_spec.set(mode)
        self._style_spec_buttons()
        self._draw_spectrum()

    def _style_spec_buttons(self) -> None:
        laser = self.var_spec.get() == "laser"
        self.btn_spec_laser.configure(bg=CARD if laser else "#E5E5EA", fg=TEXT if laser else MUTED)
        self.btn_spec_det.configure(bg=CARD if not laser else "#E5E5EA", fg=TEXT if not laser else MUTED)

    def _safe(self, var: tk.Variable, default: float) -> float:
        try:
            return float(var.get())
        except (tk.TclError, ValueError):
            return default

    def _open_datasheet(self, which: str) -> None:
        item = self._current_laser() if which == "laser" else self._current_det()
        url = item.get("datasheet")
        if url:
            webbrowser.open(url)

    def _current_laser(self) -> dict:
        return self.lasers.get(self.laser_id.get(self.var_laser.get(), ""), self.lasers["CPS635R"])

    def _current_det(self) -> dict:
        return self.detectors.get(self.det_id.get(self.var_det.get(), ""), self.detectors["DET36A2"])

    def _sync_slider_state(self) -> None:
        gates = {"p": self.var_use_p.get(), "o": self.var_use_o.get(), "a": self.var_use_a.get()}
        for item in self._sliders.values():
            on = True if item["gate"] is None else gates[item["gate"]]
            item["slider"].set_enabled(on)
            try:
                val = float(item["var"].get())
            except (tk.TclError, ValueError):
                val = 0
            item["lbl"].configure(
                text=f"{item['title']}      {item['fmt'](val)}",
                fg=TEXT if on else "#8E8E93",
            )
        for paint in getattr(self, "_toggles", []):
            paint()

    def _recalc(self) -> None:
        if not self._ready:
            return
        laser = self._current_laser()
        det = self._current_det()
        lam = float(laser["wavelength_nm"])
        p0 = max(self._safe(self.var_P0, laser["power_mW"]), 0.0)
        s = interp(det["responsivity"], lam)
        self._sync_slider_state()
        self._style_spec_buttons()

        span = ""
        if "wavelength_min_nm" in laser:
            span = f"  ·  разброс экземпляров {laser['wavelength_min_nm']:.0f}–{laser['wavelength_max_nm']:.0f} нм"
        self.lbl_pair_info.configure(
            text=f"{laser['model']} · {laser['kind']} · линия около {laser['linewidth_nm']} нм{span}\n"
                 f"{det['model']} · {det['material']} · {det['range_nm'][0]}–{det['range_nm'][1]} нм · "
                 f"пик {det['peak_A_per_W']} А/Вт на {det['peak_nm']} нм · площадка {det['area']}"
        )
        self.lbl_lam.configure(text=f"{lam:.0f} нм   ·   S = {s:.3f} А/Вт")

        warns = []
        if not (det["range_nm"][0] <= lam <= det["range_nm"][1]) or s <= 0:
            warns.append("Длина волны лазера вне рабочей полосы приёмника: полезный фототок почти нулевой.")
        if (self.var_use_p.get() or self.var_use_a.get()) and not (400 <= lam <= 700):
            warns.append("Поляризатор LPVISE100-A рассчитан на 400–700 нм. На этой длине его пропускание другое.")
        self.lbl_warn.configure(text="\n".join(warns))

        use_p = bool(self.var_use_p.get())
        use_o = bool(self.var_use_o.get())
        use_a = bool(self.var_use_a.get())
        inp = EnergyInput(
            P0_W=p0 * 1e-3,
            theta_deg=self._safe(self.var_theta, 0) if use_p else 0,
            tau_p=min(max(self._safe(self.var_tau_p, 0.8), 0), 1) if use_p else 1,
            tau_obj=min(max(self._safe(self.var_tau_obj, 0.85), 0), 1) if use_o else 1,
            phi_deg=self._safe(self.var_phi, 0) if use_a else 0,
            tau_a=min(max(self._safe(self.var_tau_a, 0.8), 0), 1) if use_a else 1,
            eta_g=min(max(self._safe(self.var_eta, 1), 0), 1),
            responsivity_A_per_W=s,
            dark_current_A=det["dark_nA"] * 1e-9,
            load_ohm=max(self._safe(self.var_rl, 50), 1),
            wavelength_nm=lam,
            use_polarizer=use_p,
            use_object=use_o,
            use_analyzer=use_a,
        )
        res = calculate(inp)
        self._last_res = res
        self._last_inp = inp

        self.out_Pd.configure(text=f"{res.P_detector_W * 1e3:.4f} мВт")
        self.out_K.configure(text=f"{res.system_transmission * 100:.2f} %")
        self.out_I.configure(text=f"{res.photocurrent_A * 1e6:.2f} мкА")
        self.out_U.configure(text=f"{res.voltage_V * 1e3:.2f} мВ")
        chain = "  →  ".join(s.name.split("(")[0].strip() for s in res.stages)
        self.lbl_chain.configure(text=chain)
        self._draw_scheme(inp, res)
        self._draw_spectrum()

    def _redraw_scheme_only(self) -> None:
        if self._last_res is not None and hasattr(self, "_last_inp"):
            self._draw_scheme(self._last_inp, self._last_res)

    def _draw_scheme(self, inp: EnergyInput, res: EnergyResult) -> None:
        c = self.scheme
        c.delete("all")
        w = max(c.winfo_width(), 640)
        h = 210
        y = 88
        laser = self._current_laser()
        det = self._current_det()
        beam = wavelength_to_hex(inp.wavelength_nm)
        powers = [s.power_W for s in res.stages]
        p0 = max(powers[0], 1e-15)

        nodes = [("laser", laser["id"])]
        if inp.use_polarizer:
            nodes.append(("pol", "Поляризатор"))
        if inp.use_object:
            nodes.append(("obj", "Объект"))
        if inp.use_analyzer:
            nodes.append(("an", "Анализатор"))
        nodes.append(("det", det["id"]))

        margin = 70
        xs = [margin + i * (w - 2 * margin) / max(len(nodes) - 1, 1) for i in range(len(nodes))]
        p0_mw = inp.P0_W * 1e3
        base = 2 + min(8.0, p0_mw) * 0.55

        for i in range(len(nodes) - 1):
            f = min(1.0, max(0.12, powers[min(i, len(powers) - 1)] / p0))
            x0, x1 = xs[i] + 36, xs[i + 1] - 36
            if x1 <= x0:
                continue
            width = max(1.6, base * (0.4 + 0.6 * f))
            c.create_line(x0, y, x1, y, fill=mix_hex(beam, 0.25, CARD), width=width + 8, capstyle=tk.ROUND)
            c.create_line(x0, y, x1, y, fill=mix_hex(beam, 0.55 + 0.45 * f, CARD), width=width, capstyle=tk.ROUND)
            c.create_text((x0 + x1) / 2, y - 22, text=f"{powers[i] * 1e3:.3f} мВт", font=("Segoe UI", 8), fill=MUTED)

        for (kind, title), x in zip(nodes, xs):
            if kind == "laser":
                c.create_rectangle(x - 28, y - 26, x + 32, y + 26, fill="#1D1D1F", outline="")
                c.create_oval(x + 18, y - 7, x + 32, y + 7, fill=beam, outline="")
                c.create_text(x, y + 48, text="Лазер", font=("Segoe UI", 10), fill=TEXT)
                c.create_text(x, y + 66, text=f"{title}\n{p0_mw:.2f} мВт", font=("Segoe UI", 8), fill=MUTED)
            elif kind == "pol":
                self._plate(c, x, y, inp.theta_deg, BLUE, "Поляризатор", f"{inp.theta_deg:.0f}°")
            elif kind == "obj":
                fill = mix_hex(BLUE, 0.15 + 0.55 * (1 - inp.tau_obj), CARD)
                c.create_rectangle(x - 14, y - 30, x + 14, y + 30, fill=fill, outline=BLUE, width=2)
                c.create_text(x, y + 48, text="Объект", font=("Segoe UI", 10), fill=TEXT)
                c.create_text(x, y + 66, text=f"τ = {inp.tau_obj:.2f}", font=("Segoe UI", 8), fill=MUTED)
            elif kind == "an":
                self._plate(c, x, y, inp.theta_deg + inp.phi_deg, "#5E5CE6", "Анализатор", f"{inp.phi_deg:.0f}°")
            else:
                c.create_rectangle(x - 8, y - 28, x + 46, y + 28, fill="#1D1D1F", outline="")
                c.create_rectangle(x - 16, y - 16, x - 8, y + 16, fill="#D1D1D6", outline="")
                c.create_text(x + 18, y, text="ФП", font=("Segoe UI", 11), fill="white")
                c.create_text(x + 12, y + 48, text="Приёмник", font=("Segoe UI", 10), fill=TEXT)
                c.create_text(x + 12, y + 66, text=title, font=("Segoe UI", 8), fill=MUTED)

        removed = []
        if not inp.use_polarizer:
            removed.append("поляризатор")
        if not inp.use_object:
            removed.append("объект")
        if not inp.use_analyzer:
            removed.append("анализатор")
        note = "Снято: " + ", ".join(removed) if removed else "Все элементы в схеме"
        c.create_text(16, h - 14, anchor="w", text=note, font=("Segoe UI", 9), fill=MUTED)

    def _plate(self, c, x, y, angle, color, title, subtitle) -> None:
        c.create_oval(x - 14, y - 32, x + 14, y + 32, outline=color, width=2, fill=mix_hex(color, 0.12, CARD))
        rad = math.radians(angle)
        dx, dy = math.sin(rad) * 24, -math.cos(rad) * 24
        c.create_line(x - dx, y - dy, x + dx, y + dy, fill=color, width=2)
        c.create_text(x, y + 48, text=title, font=("Segoe UI", 10), fill=TEXT)
        c.create_text(x, y + 66, text=subtitle, font=("Segoe UI", 8), fill=MUTED)

    def _draw_spectrum(self) -> None:
        c = self.spectrum
        c.delete("all")
        if not hasattr(self, "var_laser"):
            return
        w = max(c.winfo_width(), 500)
        h = max(c.winfo_height(), 200)
        laser = self._current_laser()
        det = self._current_det()
        lam0 = float(laser["wavelength_nm"])
        pad_l, pad_r, pad_t, pad_b = 48, 16, 16, 28

        if self.var_spec.get() == "laser":
            half = max(6.0, float(laser.get("linewidth_nm", 1)) * 8)
            if "wavelength_min_nm" in laser:
                half = max(half, lam0 - laser["wavelength_min_nm"] + 2, laser["wavelength_max_nm"] - lam0 + 2)
            x0, x1 = lam0 - half, lam0 + half
            sigma = max(float(laser["linewidth_nm"]), 0.05) / 2.355
            pts = []
            n = 240
            for i in range(n):
                x = x0 + (x1 - x0) * i / (n - 1)
                yv = math.exp(-0.5 * ((x - lam0) / sigma) ** 2)
                pts.append((x, yv))
            self.lbl_spec.configure(
                text=f"{laser['model']}: узкая линия около {lam0:.0f} нм, типичная ширина порядка {laser['linewidth_nm']} нм. "
                     "Полоса min–max в паспорте — разброс между приборами, не ширина спектра одного лазера."
            )
            ylabel = "отн."
        else:
            knots = det["responsivity"]
            x0, x1 = knots[0][0], knots[-1][0]
            pts = []
            n = 280
            for i in range(n):
                x = x0 + (x1 - x0) * i / (n - 1)
                pts.append((x, interp(knots, x)))
            s_now = interp(knots, lam0)
            self.lbl_spec.configure(
                text=f"{det['model']} ({det['material']}): рабочая полоса {det['range_nm'][0]}–{det['range_nm'][1]} нм, "
                     f"пик {det['peak_A_per_W']} А/Вт на {det['peak_nm']} нм. На длине лазера S = {s_now:.3f} А/Вт. "
                     "Кривая типовая, по опорным точкам паспорта."
            )
            ylabel = "А/Вт"

        ymax = max(p[1] for p in pts) or 1
        plot_w = w - pad_l - pad_r
        plot_h = h - pad_t - pad_b

        def px(x):
            return pad_l + (x - x0) / (x1 - x0) * plot_w

        def py(y):
            return pad_t + (1 - y / (ymax * 1.08)) * plot_h

        c.create_line(pad_l, pad_t, pad_l, h - pad_b, fill=LINE)
        c.create_line(pad_l, h - pad_b, w - pad_r, h - pad_b, fill=LINE)
        c.create_text(8, pad_t + 8, text=ylabel, anchor="w", font=("Segoe UI", 8), fill=MUTED)

        if self.var_spec.get() == "laser" and "wavelength_min_nm" in laser:
            c.create_rectangle(px(laser["wavelength_min_nm"]), pad_t, px(laser["wavelength_max_nm"]), h - pad_b,
                               fill="#F2F2F7", outline="")

        coords = []
        for x, yv in pts:
            coords.extend((px(x), py(yv)))
        if len(coords) >= 4:
            c.create_line(*coords, fill=BLUE, width=2, smooth=True)
            base = h - pad_b
            poly = [px(pts[0][0]), base] + coords + [px(pts[-1][0]), base]
            c.create_polygon(poly, fill=mix_hex(BLUE, 0.12, CARD), outline="")
            c.tag_raise("line")
            c.create_line(*coords, fill=BLUE, width=2, smooth=True)

        if x0 <= lam0 <= x1:
            c.create_line(px(lam0), pad_t, px(lam0), h - pad_b, fill=RED, dash=(3, 3))
            c.create_text(px(lam0), pad_t + 2, text=f"{lam0:.0f} нм", font=("Segoe UI", 8), fill=RED, anchor="n")

        for i in range(5):
            x = x0 + (x1 - x0) * i / 4
            c.create_text(px(x), h - 12, text=f"{x:.0f}", font=("Segoe UI", 8), fill=MUTED)


def main() -> None:
    app = EnergyApp()
    app.mainloop()


if __name__ == "__main__":
    main()
