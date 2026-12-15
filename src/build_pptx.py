#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Презентация НИР по плану: тема → введение → задачи → теория → модель → расчёт → применение → статьи."""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.oxml.ns import nsmap, qn
from pptx.util import Cm, Emu, Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
FIGS = ROOT / "docs" / "pptx_figs"
OUT = ROOT / "docs" / "Prezentatsiya_NIR.pptx"
FIGS.mkdir(parents=True, exist_ok=True)

NAVY = RGBColor(0x1A, 0x3A, 0x5C)
ACCENT = RGBColor(0xB7, 0x3A, 0x22)
GOLD = RGBColor(0xC4, 0xA3, 0x5A)
DARK = RGBColor(0x1C, 0x1A, 0x17)
GRAY = RGBColor(0x5B, 0x55, 0x4C)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
CREAM = RGBColor(0xF7, 0xF4, 0xEF)
LIGHT = RGBColor(0xE8, 0xE0, 0xD5)


def set_run(run, size=18, bold=False, color=DARK, font="Calibri"):
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = font


def add_textbox(slide, l, t, w, h, text, *, size=18, bold=False, color=DARK, align=PP_ALIGN.LEFT, font="Calibri"):
    box = slide.shapes.add_textbox(Cm(l), Cm(t), Cm(w), Cm(h))
    tf = box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    set_run(run, size=size, bold=bold, color=color, font=font)
    return box


def add_bullets(slide, l, t, w, h, items, *, size=18, color=DARK, spacing=8):
    box = slide.shapes.add_textbox(Cm(l), Cm(t), Cm(w), Cm(h))
    tf = box.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.space_after = Pt(spacing)
        p.level = 0
        run = p.add_run()
        run.text = "•  " + item
        set_run(run, size=size, color=color)
    return box


def bar(slide, l, t, w, h, fill):
    sh = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Cm(l), Cm(t), Cm(w), Cm(h))
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    sh.line.fill.background()
    return sh


def footer(slide, n, total=18):
    bar(slide, 0, 18.5, 33.867, 0.5, NAVY)
    add_textbox(slide, 0.6, 18.52, 22, 0.45, "НИР  •  Энергетический расчёт оптической системы", size=10, color=WHITE)
    add_textbox(slide, 28.5, 18.52, 4.8, 0.45, f"{n} / {total}", size=10, color=WHITE, align=PP_ALIGN.RIGHT)


def header(slide, title, subtitle=None):
    bar(slide, 0, 0, 33.867, 2.35, NAVY)
    bar(slide, 0, 2.35, 33.867, 0.12, GOLD)
    add_textbox(slide, 0.8, 0.35, 32, 1.2, title, size=26, bold=True, color=WHITE)
    if subtitle:
        add_textbox(slide, 0.8, 1.45, 32, 0.7, subtitle, size=14, color=GOLD)


def blank():
    prs = Presentation()
    prs.slide_width = Cm(33.867)
    prs.slide_height = Cm(19.05)
    layout = prs.slide_layouts[6]
    return prs, layout


def draw_scheme():
    fig, ax = plt.subplots(figsize=(16, 4.2), dpi=140)
    fig.patch.set_facecolor("#f7f4ef")
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 4.2)
    ax.axis("off")
    ax.plot([1.3, 13.4], [2.35, 2.35], color="#c24a2e", lw=4, solid_capstyle="round")
    ax.annotate("", xy=(13.55, 2.35), xytext=(13.35, 2.35),
                arrowprops=dict(arrowstyle="->", color="#c24a2e", lw=3))

    ax.add_patch(mpatches.FancyBboxPatch((0.35, 1.7), 1.5, 1.3, boxstyle="round,pad=0.04", fc="#1a1a1a", ec="none"))
    ax.add_patch(plt.Circle((1.55, 2.35), 0.16, fc="#e63b2e"))
    ax.text(1.1, 1.35, "Лазер\nCPS635R\n1.2 мВт, 635 нм", ha="center", va="top", fontsize=8)

    ell = mpatches.Ellipse((3.55, 2.35), 0.55, 1.55, fill=False, ec="#1d4e89", lw=3)
    ax.add_patch(ell)
    ax.plot([3.25, 3.85], [1.75, 2.95], color="#1d4e89", lw=2)
    ax.text(3.55, 1.35, "Поляризатор\nLPVISE100-A\nτp, θ", ha="center", va="top", fontsize=8)

    ax.add_patch(mpatches.FancyBboxPatch((5.55, 1.6), 0.45, 1.5, boxstyle="round,pad=0.02", fc="#9ec9e8", ec="#2a6ea8", lw=2))
    ax.text(5.78, 1.35, "Объект\nτobj = 0.85", ha="center", va="top", fontsize=8)

    ell2 = mpatches.Ellipse((8.0, 2.35), 0.55, 1.55, fill=False, ec="#7a2e8a", lw=3)
    ax.add_patch(ell2)
    ax.plot([7.6, 8.4], [2.15, 2.55], color="#7a2e8a", lw=2)
    ax.text(8.0, 1.35, "Анализатор\nLPVISE100-A\nτa, φ", ha="center", va="top", fontsize=8)

    ax.add_patch(mpatches.FancyBboxPatch((10.15, 1.65), 2.15, 1.4, boxstyle="round,pad=0.04", fc="#1f6b4a", ec="#0f3d2c"))
    ax.text(11.22, 2.35, "ФП  DET36A2", ha="center", va="center", color="white", fontsize=9, fontweight="bold")
    ax.text(11.22, 1.35, "S ≈ 0.45 А/Вт\nIφ, Uвых", ha="center", va="top", fontsize=8)

    for x, lab in [(2.2, "P0"), (4.5, "P1"), (6.7, "P2"), (9.2, "P3"), (12.7, "Pд")]:
        ax.text(x, 3.15, lab, ha="center", color="#b0251a", fontsize=10, fontweight="bold")

    ax.set_title("Лазер → поляризатор → объект → анализатор → фотоприёмник", fontsize=12, pad=6)
    fig.tight_layout()
    p = FIGS / "scheme.png"
    fig.savefig(p, dpi=140, bbox_inches="tight", facecolor=fig.get_facecolor())
    plt.close()
    return p


def draw_flow():
    fig, ax = plt.subplots(figsize=(7.2, 9.2), dpi=140)
    fig.patch.set_facecolor("white")
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 13)
    ax.axis("off")
    steps = [
        (11.6, "СТАРТ"),
        (10.3, "Ввод: P0, λ, θ, φ, τp, τobj, τa, ηg, S, RL"),
        (9.0, "P1 = P0 · τp · cos²θ"),
        (7.7, "P2 = P1 · τobj"),
        (6.4, "P3 = P2 · τa · cos²φ"),
        (5.1, "Pд = P3 · ηg"),
        (3.8, "Iφ = Pд · S(λ) + Id"),
        (2.5, "Uвых = Iφ · RL    K = Pд/P0"),
        (1.2, "Таблица каскадов, график, схема"),
        (0.15, "КОНЕЦ"),
    ]
    for y, txt in steps:
        ax.add_patch(FancyBboxPatch((1.1, y), 7.8, 0.95, boxstyle="round,pad=0.08",
                                     fc="#1a3a5c" if "СТАРТ" in txt or "КОНЕЦ" in txt else "#eef3f8",
                                     ec="#1a3a5c", lw=1.4))
        c = "white" if "СТАРТ" in txt or "КОНЕЦ" in txt else "#1a3a5c"
        ax.text(5, y + 0.47, txt, ha="center", va="center", fontsize=10, color=c, fontweight="medium")
    for i in range(len(steps) - 1):
        y1 = steps[i][0]
        y0 = steps[i + 1][0] + 0.95
        ax.annotate("", xy=(5, y0 + 0.02), xytext=(5, y1 - 0.02),
                    arrowprops=dict(arrowstyle="-|>", color="#b73a22", lw=1.6))
    p = FIGS / "flow.png"
    fig.tight_layout()
    fig.savefig(p, dpi=140, bbox_inches="tight", facecolor="white")
    plt.close()
    return p


def draw_budget():
    labels = ["P0", "P1", "P2", "P3 = Pд"]
    vals = [1.200, 0.960, 0.816, 0.6528]
    fig, ax = plt.subplots(figsize=(8.2, 4.4), dpi=140)
    bars = ax.bar(labels, vals, color="#c24a2e", edgecolor="#1a1a1a")
    ax.set_ylabel("Мощность, мВт")
    ax.set_title("Энергетический расчёт (φ = 0°)")
    ax.grid(axis="y", alpha=0.3)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 0.02, f"{v:.3f}", ha="center", fontsize=9)
    fig.tight_layout()
    p = FIGS / "budget.png"
    fig.savefig(p, dpi=140)
    plt.close()
    return p


def draw_malus():
    import math
    phis = list(range(0, 91))
    p0 = 1.2
    p2 = p0 * 0.8 * 0.85
    ys = [p2 * 0.8 * (math.cos(math.radians(ph)) ** 2) for ph in phis]
    fig, ax = plt.subplots(figsize=(8.2, 4.4), dpi=140)
    ax.plot(phis, ys, color="#1d4e89", lw=2.4)
    ax.set_xlabel("φ, град")
    ax.set_ylabel("Pд, мВт")
    ax.set_title("Закон Малюса: Pд(φ)")
    ax.grid(True, alpha=0.3)
    ax.scatter([0, 45, 90], [0.6528, 0.3264, 0], color="#b73a22", zorder=5)
    fig.tight_layout()
    p = FIGS / "malus.png"
    fig.savefig(p, dpi=140)
    plt.close()
    return p


def draw_code():
    code = """def calculate(inp: EnergyInput) -> EnergyResult:
    t1 = inp.tau_p * cos2_deg(inp.theta_deg)
    P1 = inp.P0_W * t1                 # поляризатор
    P2 = P1 * inp.tau_obj              # объект
    t3 = inp.tau_a * cos2_deg(inp.phi_deg)
    P3 = P2 * t3                       # анализатор
    Pd = P3 * inp.eta_g                # на ФП
    I  = Pd * inp.responsivity_A_per_W + inp.dark_current_A
    U  = I * inp.load_ohm
    K  = Pd / inp.P0_W
    return EnergyResult(..., Pd, I, U, K)"""
    fig, ax = plt.subplots(figsize=(10.5, 5.2), dpi=140)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")
    ax.add_patch(FancyBboxPatch((0.02, 0.04), 0.96, 0.92, boxstyle="round,pad=0.02",
                                 fc="#1e1e1e", ec="#333"))
    ax.text(0.06, 0.88, "src/energy_calc.py   •   Python 3.12", color="#c4a35a",
            fontsize=10, family="Consolas", va="top")
    ax.text(0.06, 0.78, code, color="#dcdcdc", fontsize=10.5, family="Consolas",
            va="top", linespacing=1.45)
    p = FIGS / "code.png"
    fig.savefig(p, dpi=140, bbox_inches="tight", facecolor="white")
    plt.close()
    return p


def pic(slide, path, l, t, w):
    slide.shapes.add_picture(str(path), Cm(l), Cm(t), width=Cm(w))


def table_slide(slide, left, top, width, height, headers, rows):
    tbl = slide.shapes.add_table(1 + len(rows), len(headers), Cm(left), Cm(top), Cm(width), Cm(height)).table
    for i, h in enumerate(headers):
        cell = tbl.cell(0, i)
        cell.text = h
        cell.fill.solid()
        cell.fill.fore_color.rgb = NAVY
        for p in cell.text_frame.paragraphs:
            p.alignment = PP_ALIGN.CENTER
            for r in p.runs:
                set_run(r, size=12, bold=True, color=WHITE)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = tbl.cell(ri + 1, ci)
            cell.text = str(val)
            if ri % 2 == 1:
                cell.fill.solid()
                cell.fill.fore_color.rgb = LIGHT
            for p in cell.text_frame.paragraphs:
                for r in p.runs:
                    set_run(r, size=12, color=DARK)
    return tbl


def build():
    scheme = draw_scheme()
    flow = draw_flow()
    budget = draw_budget()
    malus = draw_malus()
    code = draw_code()

    prs, layout = blank()
    slides = []

    def new():
        s = prs.slides.add_slide(layout)
        slides.append(s)
        return s

    total = 18

    # 0 title
    s = new()
    bar(s, 0, 0, 33.867, 19.05, NAVY)
    bar(s, 0, 0, 0.45, 19.05, GOLD)
    add_textbox(s, 1.4, 3.3, 30, 0.8, "НАУЧНО-ИССЛЕДОВАТЕЛЬСКАЯ РАБОТА", size=16, color=GOLD, bold=True)
    add_textbox(s, 1.4, 4.3, 30, 2.4,
                "Энергетический расчёт оптической системы",
                size=34, bold=True, color=WHITE)
    add_textbox(s, 1.4, 7.0, 30, 1.4,
                "Лазер → поляризатор → объект исследования → анализатор → фотоприёмник",
                size=18, color=RGBColor(0xD0, 0xC8, 0xB8))
    add_textbox(s, 1.4, 9.0, 30, 1.0, "λ = 635 нм   •   Python 3.12   •   Thorlabs CPS635R / LPVISE100-A / DET36A2",
                size=15, color=GOLD)
    add_textbox(s, 1.4, 15.8, 30, 1.2, "Программная реализация энергетического расчёта поляризационного канала",
                size=14, color=WHITE)

    # 1 theme
    s = new()
    header(s, "1. Тема", "Постановка работы")
    add_textbox(s, 1.0, 3.0, 31.5, 1.8,
                "Энергетический расчёт оптической системы «лазер – поляризатор – прозрачный объект исследования – анализатор – фотоприёмник»",
                size=22, bold=True, color=NAVY)
    add_bullets(s, 1.0, 5.2, 31.5, 11, [
        "Объект исследования — поляризационный канал пропускания на λ = 635 нм.",
        "Предмет — энергетический расчёт: мощности P0…Pд, фототок Iφ и напряжение Uвых.",
        "Средство решения — программа на Python (консоль + GUI + установочный exe).",
        "Результат — численный расчёт, согласованный с документацией на реальные элементы Thorlabs.",
    ], size=18)
    footer(s, 2, total)

    # 2 intro
    s = new()
    header(s, "2. Введение", "Цель и актуальность")
    add_textbox(s, 1.0, 2.8, 31, 0.6, "Цель работы", size=18, bold=True, color=ACCENT)
    add_textbox(s, 1.0, 3.4, 31.5, 1.8,
                "Рассчитать оптическую систему посредством программного обеспечения: подобрать элементы, выполнить энергетический расчёт и автоматизировать его в виде программы.",
                size=18)
    add_textbox(s, 1.0, 5.5, 31, 0.6, "Актуальность", size=18, bold=True, color=ACCENT)
    add_bullets(s, 1.0, 6.2, 31.5, 10, [
        "Необходимый аспект разработки ОС — заранее знать, какая доля мощности источника дойдёт до приёмника.",
        "Без энергетического расчёта нельзя обоснованно выбрать лазер, поляризаторы и фотодиод.",
        "Автоматизация расчёта снижает ошибки ручного счёта и позволяет быстро варьировать углы, τ и λ.",
        "Поляризационные схемы (закон Малюса) широко используются в измерениях, поляриметрии и контроле пропускания.",
    ], size=17)
    footer(s, 3, total)

    # 3 tasks
    s = new()
    header(s, "3. Задачи", "План выполнения НИР")
    tasks = [
        ("1", "Теоретическая проработка вопроса\n(законы, определения, оптический процесс)"),
        ("2", "Выбор и построение оптической системы\n(схема, модели элементов)"),
        ("3", "Расчёт по схеме ОС с использованием\nязыка программирования Python → создание ПО"),
        ("4", "Апробация ПО на тестовом примере\n(номинал, φ = 45° и 90°)"),
        ("5", "Применение: реальные источники,\nполяризаторы / оптическая схема"),
        ("6", "Выводы и сопоставление с целью"),
    ]
    for i, (n, txt) in enumerate(tasks):
        col = i % 2
        row = i // 2
        x = 1.0 + col * 16.2
        y = 3.0 + row * 4.7
        sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Cm(x), Cm(y), Cm(15.4), Cm(4.3))
        sh.fill.solid()
        sh.fill.fore_color.rgb = RGBColor(0xF4, 0xF0, 0xE8)
        sh.line.color.rgb = NAVY
        add_textbox(s, x + 0.4, y + 0.35, 2.0, 1.1, n, size=28, bold=True, color=ACCENT)
        add_textbox(s, x + 2.4, y + 0.7, 12.5, 3.2, txt, size=16, color=NAVY)
    footer(s, 4, total)

    # 4 theory overview
    s = new()
    header(s, "4. Теория", "Оптическая система и оптический процесс")
    add_textbox(s, 1.0, 2.8, 31, 1.2,
                "Оптическая система (ОС) — набор элементов, преобразующих световой поток от источника к приёмнику. В данной работе ОС — поляризационный канал пропускания.",
                size=17)
    items = [
        ("Описание ОС", "Источник, поляризатор, объект, анализатор, фотоприёмник. Поток ослабляется на каждом каскаде."),
        ("Оптический процесс", "Генерация → поляризация → поглощение/рассеяние в объекте → анализ поляризации → фотоэффект."),
        ("Функции / законы", "Малюс, Бугер–Ламберт, Френель (отражение), рассеяние; для ФП: I = P·S(λ)."),
    ]
    for i, (t, b) in enumerate(items):
        y = 4.3 + i * 4.3
        bar(s, 1.0, y, 0.25, 3.8, GOLD)
        add_textbox(s, 1.6, y, 30, 0.7, t, size=18, bold=True, color=NAVY)
        add_textbox(s, 1.6, y + 0.8, 30, 2.6, b, size=16)
    footer(s, 5, total)

    # 4.1 malus
    s = new()
    header(s, "4.1. Закон Малюса", "Поляризация и анализатор")
    add_textbox(s, 1.0, 2.9, 31.5, 1.4,
                "Интенсивность линейно поляризованного света после анализатора:  I = I0 · cos²φ,\nгде φ — угол между осями поляризатора и анализатора.",
                size=18)
    add_bullets(s, 1.0, 4.6, 16, 12, [
        "φ = 0° — оси параллельны, максимум пропускания.",
        "φ = 45° — cos² = 0.5, мощность вдвое меньше.",
        "φ = 90° — скрещены, в идеале I → 0.",
        "Для лазера с собственной поляризацией дополнительно: P1 = P0 · τp · cos²θ.",
        "Реальный поляризатор имеет τ < 1 и конечную экстинкцию.",
    ], size=16)
    pic(s, malus, 17.5, 4.5, 15.2)
    footer(s, 6, total)

    # 4.2 other laws
    s = new()
    header(s, "4.2. Законы ослабления", "Бугер–Ламберт, Френель, рассеяние")
    blocks = [
        ("Бугер–Ламберт–Беер",
         "I = I0 · e^(−kL) = I0 · τobj\nПропускание объекта τobj учитывает поглощение в толщине L. В расчёте τobj задаётся как коэффициент (пример 0.85)."),
        ("Отражение (Френель)",
         "На границе сред часть мощности отражается. Для нормального падения R = ((n−1)/(n+1))². В модели входит в τ элемента (поляризатор, окна, объект)."),
        ("Рассеяние",
         "Часть потока уходит из апертуры приёмника. Учитывается геометрическим коэффициентом ηg (доля мощности, попавшая на ФП)."),
        ("Фотоприёмник",
         "Iφ = Pд · S(λ) + Id\nUвых = Iφ · RL\nS(λ) — спектральная чувствительность, А/Вт."),
    ]
    for i, (t, b) in enumerate(blocks):
        col = i % 2
        row = i // 2
        x, y = 1.0 + col * 16.2, 2.85 + row * 7.4
        sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Cm(x), Cm(y), Cm(15.5), Cm(6.9))
        sh.fill.solid()
        sh.fill.fore_color.rgb = RGBColor(0xF4, 0xF0, 0xE8)
        sh.line.color.rgb = NAVY
        add_textbox(s, x + 0.5, y + 0.35, 14.5, 0.8, t, size=18, bold=True, color=ACCENT)
        add_textbox(s, x + 0.5, y + 1.3, 14.5, 5.2, b, size=15)
    footer(s, 7, total)

    # 5 model
    s = new()
    header(s, "5. Модель оптической системы", "Схема канала")
    pic(s, scheme, 0.6, 2.7, 32.5)
    add_textbox(s, 1.0, 12.3, 31.5, 5.5,
                "Модель: последовательное умножение коэффициентов пропускания.\n"
                "P1 = P0·τp·cos²θ    →    P2 = P1·τobj    →    P3 = P2·τa·cos²φ    →    Pд = P3·ηg\n"
                "Свет на фотоприёмнике поглощается и превращается в ток; оптический луч дальше не идёт.",
                size=16)
    footer(s, 8, total)

    # 5.1 components
    s = new()
    header(s, "5.1. Выбор элементов (λ = 635 нм)", "Почему именно эти модели")
    table_slide(s, 0.8, 2.8, 32.2, 8.6,
                ["Элемент", "Модель", "Ключевой параметр", "Почему не другое"],
                [
                    ["Лазер", "CPS635R", "1.2 мВт, круглый пучок", "CPS182 — 4.5 мВт, эллипс; избыточная мощность"],
                    ["Поляризатор", "LPVISE100-A ×2", "400–700 нм, ER >1000:1", "Wire grid дороже; Ø½\" — узкая апертура"],
                    ["Объект", "прозрачный образец", "τobj = 0.85", "задаётся исследованием"],
                    ["Фотоприёмник", "DET36A2", "Si, S≈0.45 А/Вт, 13 мм²", "DET10A2 — 0.8 мм² (промах пучка); InGaAs — для ИК"],
                ])
    add_textbox(s, 0.8, 12.0, 32, 5.5,
                "Комплект согласован: λ попадает в диапазон поляризаторов; пучок Ø2.9 мм собирается площадкой 3.6×3.6 мм; мощность ниже порога повреждения плёнки; крепёж SM1/Ø1\".",
                size=16)
    footer(s, 9, total)

    # 6 calc
    s = new()
    header(s, "6. Расчёт и обоснование ПО", "Уравнения с коэффициентами")
    add_textbox(s, 1.0, 2.8, 31, 0.6, "Последовательный энергетический расчёт", size=16, bold=True, color=NAVY)
    table_slide(s, 0.8, 3.5, 32.2, 9.2,
                ["Каскад", "Уравнение", "Коэффициенты"],
                [
                    ["После поляризатора", "P1 = P0 · τp · cos²θ", "τp — пропускание; θ — угол лазер–пол."],
                    ["После объекта", "P2 = P1 · τobj", "τobj — Бугер–Ламберт / пропускание образца"],
                    ["После анализатора", "P3 = P2 · τa · cos²φ", "τa; φ — закон Малюса"],
                    ["На фотоприёмнике", "Pд = P3 · ηg", "ηg — геометрия / рассеяние из апертуры"],
                    ["Фототок", "Iφ = Pд · S(λ) + Id", "S(λ) — чувствительность ФП"],
                    ["Напряжение", "Uвых = Iφ · RL", "RL — нагрузка"],
                    ["Передача системы", "K = Pд / P0", "полный коэффициент ОС"],
                ])
    add_textbox(s, 0.8, 13.2, 32, 4.5,
                "Обоснование ПО: формулы детерминированы, расчёт повторяемый, параметры берутся из документации. GUI позволяет менять коэффициенты и сразу видеть схему и график мощности.",
                size=16)
    footer(s, 10, total)

    # 6 algorithm
    s = new()
    header(s, "6.1. Алгоритм (блок-схема)", "Решение поставленной задачи")
    pic(s, flow, 8.5, 2.55, 16.5)
    footer(s, 11, total)

    # 6 code
    s = new()
    header(s, "6.2. Программный код", "Язык Python 3.12  •  оболочка Windows, tkinter")
    add_bullets(s, 0.8, 2.7, 32, 3.2, [
        "energy_calc.py — ядро расчёта; app_gui.py — интерактивная схема; OpticalEnergyCalc.exe — автономный запуск без Python.",
        "Среда: Windows 10/11, GUI tkinter; исходники открываются в Cursor / VS Code.",
    ], size=16)
    pic(s, code, 2.2, 6.0, 29)
    footer(s, 12, total)

    # 6 demo
    s = new()
    header(s, "6.3. Апробация на тестовом примере", "Номинальный режим и закон Малюса")
    table_slide(s, 0.8, 2.8, 16.2, 7.5,
                ["Режим", "Pд, мВт", "K, %", "Uвых, мВ"],
                [
                    ["φ = 0° (номинал)", "0.6528", "54.40", "14.688"],
                    ["φ = 45°", "0.3264", "27.20", "7.344"],
                    ["φ = 90° (скрещены)", "≈ 0", "0.00", "≈ 0"],
                ])
    pic(s, budget, 17.4, 2.8, 15.3)
    add_textbox(s, 0.8, 11.0, 32, 6.5,
                "Исходные данные теста: P0 = 1.2 мВт, θ = 0°, τp = τa = 0.80, τobj = 0.85, ηg = 1, S = 0.45 А/Вт, RL = 50 Ом.\n"
                "Ручной расчёт совпал с выводом программы. При φ = 45° мощность падает ровно в 2 раза (cos²45° = 1/2).",
                size=16)
    footer(s, 13, total)

    # 7 application
    s = new()
    header(s, "7. Применение", "Реальный источник, поляризаторы, оптическая схема")
    add_bullets(s, 0.9, 2.8, 32, 14, [
        "Реальный источник — Thorlabs CPS635R: коллимированный диод 635 нм, 1.2 мВт, Class 3R, поляризация ~20 дБ. Документация: thorlabs.com/item/CPS635R",
        "Поляризатор и анализатор — LPVISE100-A (плёнка 400–700 нм, ER >1000:1 на 500–700 нм, Ø1\"). Одна модель на оба каскада — симметричный закон Малюса.",
        "Фотоприёмник — DET36A2: Si, 350–1100 нм, 13 мм², S(635)≈0.45 А/Вт, BNC, встроенное смещение. Manual: DET36A2 User Guide.",
        "Схема применима к лабораторному контролю пропускания прозрачных образцов, учебным поляризационным установкам и оценке «хватит ли сигнала» до сборки стенда.",
        "ПО можно переносить на другой ПК установочным файлом OpticalEnergyCalc_Setup.exe (Python не требуется).",
    ], size=16)
    footer(s, 14, total)

    # 8 one article
    s = new()
    header(s, "8. Статья → проведение расчёта", "Measurement, 2025  •  DOI: 10.1016/j.measurement.2025.118190")
    add_textbox(s, 0.9, 2.65, 32, 1.3,
                "J. del Hoyo et al.  High accuracy and precision measurement method of the extinction coefficient and retardance of non-perfect linear polarizers.  Measurement, 256 (2025), 118190.",
                size=14, color=NAVY)
    add_textbox(s, 0.9, 4.05, 15.8, 0.5, "Как авторы формулируют проблему", size=16, bold=True, color=ACCENT)
    add_bullets(s, 0.9, 4.55, 15.8, 8.5, [
        "Даже хорошие линейные поляризаторы не идеальны: есть «утечка» в скрещенном положении и фазовая задержка (retardance).",
        "Классический закон Малюса даёт ненадёжное значение коэффициента экстинкции.",
        "Поляриметрия Мюллера–Стокса тоже плохо измеряет эти параметры — ещё менее достоверно.",
        "Фон подсветки и шум детектора портят обычные измерения интенсивности.",
    ], size=14, spacing=6)
    add_textbox(s, 17.0, 4.05, 15.8, 0.5, "Что берём в наш расчёт", size=16, bold=True, color=ACCENT)
    add_bullets(s, 17.0, 4.55, 15.8, 8.5, [
        "База расчёта — закон Малюса (cos²φ), как учебная модель канала.",
        "Неидеальность учитываем коэффициентами τp, τa < 1 (потери поляризаторов).",
        "При φ = 90° в идеале Pд → 0; у реального LPVISE100-A остаётся малая утечка (ER).",
        "Статья показывает: для точной метрологии Малюса мало — нам достаточно инженерного энергетического расчёта.",
    ], size=14, spacing=6)
    add_textbox(s, 0.9, 13.5, 32, 4.2,
                "Вывод для НИР: проблема статьи — не «как посчитать мощность по каскадам», а «как точно измерить неидеальный поляризатор». "
                "Авторы решают её новым методом (вспомогательный поляризатор + пластинка, разность интенсивностей). "
                "Мы используем статью как обоснование, почему в модели нужны τ и почему при скрещенных осях сигнал почти, но не всегда строго, равен нулю.",
                size=15)
    footer(s, 15, total)

    # results vs tasks
    s = new()
    header(s, "Результаты и задачи", "Параллель «поставили — получили»")
    table_slide(s, 0.8, 2.9, 32.2, 13.5,
                ["Задача", "Результат"],
                [
                    ["Теоретическая проработка", "Малюс, Бугер–Ламберт, Френель, рассеяние, I=P·S"],
                    ["Выбор и построение ОС", "Схема + CPS635R, LPVISE100-A×2, DET36A2"],
                    ["Расчёт на Python / создание ПО", "energy_calc.py, GUI, exe-установщик"],
                    ["Апробация", "Pд = 0.6528 мВт, K = 54.4 %, U = 14.7 мВ; Малюс подтверждён"],
                    ["Применение", "Документация Thorlabs, перенос на другой ПК"],
                    ["Статья (Measurement, 2025)", "Неидеальность поляризаторов → в модели τp, τa < 1"],
                ])
    footer(s, 16, total)

    # conclusions
    s = new()
    header(s, "Выводы", "Цель работы достигнута")
    add_bullets(s, 1.0, 3.0, 31.5, 14, [
        "Составлена и обоснована модель поляризационной ОС с реальными элементами на λ = 635 нм.",
        "Энергетический расчёт выполнен по каскадам с явными коэффициентами τ, cos²φ, ηg, S(λ).",
        "Разработано ПО на Python; тестовый пример совпал с ручным счётом (K = 54.4 %).",
        "Показано влияние анализатора: при 45° мощность вдвое меньше, при 90° сигнал обнуляется.",
        "Программа упакована в exe и может работать на другом устройстве без установки Python.",
        "Статья Measurement (2025) обосновывает: закон Малюса для реальных поляризаторов неточен — поэтому в расчёте введены τp и τa.",
    ], size=18)
    footer(s, 17, total)

    # thank you
    s = new()
    bar(s, 0, 0, 33.867, 19.05, NAVY)
    bar(s, 0, 0, 0.45, 19.05, GOLD)
    add_textbox(s, 1.4, 6.5, 30, 1.6, "Спасибо за внимание", size=36, bold=True, color=WHITE)
    add_textbox(s, 1.4, 8.6, 30, 1.4, "Готовы ответить на вопросы", size=18, color=GOLD)
    add_textbox(s, 1.4, 15.5, 30, 1.2, "Демонстрация: OpticalEnergyCalc.exe  •  расчёт: Pд = 0.6528 мВт при φ = 0°",
                size=14, color=WHITE)

    try:
        prs.save(str(OUT))
        print("SAVED", OUT)
    except PermissionError:
        out2 = ROOT / "docs" / "Prezentatsiya_NIR_raschet.pptx"
        prs.save(str(out2))
        print("SAVED", out2)
    alt = ROOT / "Prezentatsiya_NIR.pptx"
    try:
        prs.save(str(alt))
        print("SAVED", alt)
    except PermissionError:
        alt = ROOT / "Prezentatsiya_NIR_raschet.pptx"
        prs.save(str(alt))
        print("SAVED", alt)


if __name__ == "__main__":
    build()
