#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Добавляет в существующую презентацию слайд расчёта и слайд применения в жизни."""

from __future__ import annotations

import sys
from copy import deepcopy
from pathlib import Path

from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Cm, Pt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_pptx import (  # noqa: E402
    ACCENT,
    DARK,
    GOLD,
    LIGHT,
    NAVY,
    WHITE,
    add_bullets,
    add_textbox,
    bar,
    header,
    set_run,
    table_slide,
)

SRC = Path(r"C:\Users\frytisss\optical-energy-calc\Prezentatsiya_NIR.pptx")
OUT = Path(r"C:\Users\frytisss\optical-energy-calc\Prezentatsiya_NIR.pptx")
OUT_ALT = Path(r"C:\Users\frytisss\optical-energy-calc\docs\Prezentatsiya_NIR.pptx")


def move_slide(prs: Presentation, old_index: int, new_index: int) -> None:
    sld_id_lst = prs.slides._sldIdLst  # noqa: SLF001
    slides = list(sld_id_lst)
    el = slides[old_index]
    sld_id_lst.remove(el)
    sld_id_lst.insert(new_index, el)


def add_calc_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(slide, "Численный расчёт", "Исходные данные и пошаговый счёт (номинал φ = 0°)")
    add_textbox(
        slide, 0.8, 2.7, 32, 1.1,
        "P0 = 1.2 мВт,  θ = 0°,  φ = 0°,  τp = τa = 0.80,  τobj = 0.85,  ηg = 1,  S = 0.45 А/Вт,  RL = 50 Ом",
        size=15, bold=True, color=NAVY,
    )
    table_slide(
        slide, 0.8, 4.0, 32.2, 9.6,
        ["Шаг", "Формула", "Подстановка", "Результат"],
        [
            ["1. Поляризатор", "P1 = P0 · τp · cos²θ", "1.2 · 0.80 · 1", "0.960 мВт"],
            ["2. Объект", "P2 = P1 · τobj", "0.960 · 0.85", "0.816 мВт"],
            ["3. Анализатор", "P3 = P2 · τa · cos²φ", "0.816 · 0.80 · 1", "0.6528 мВт"],
            ["4. На ФП", "Pд = P3 · ηg", "0.6528 · 1", "0.6528 мВт"],
            ["5. Фототок", "Iφ = Pд · S(λ)", "0.6528·10⁻³ · 0.45", "293.76 мкА"],
            ["6. Напряжение", "Uвых = Iφ · RL", "293.76·10⁻⁶ · 50", "14.688 мВ"],
            ["7. Передача", "K = Pд / P0", "0.6528 / 1.2", "54.40 %"],
        ],
    )
    add_textbox(
        slide, 0.8, 14.0, 32, 4.0,
        "Проверка закона Малюса: при φ = 45°  cos² = 0.5  →  Pд = 0.3264 мВт, Uвых = 7.34 мВ.\n"
        "При φ = 90°  cos² = 0  →  Pд ≈ 0. Ручной счёт совпадает с программой.",
        size=15,
    )
    # no footer numbers — user file has mixed numbering


def add_life_slide(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(slide, "Где это нужно в жизни", "Практическое применение энергетического расчёта ОС")
    cards = [
        ("Лаборатория и вуз",
         "Лабораторные работы по поляризации: заранее видно, будет ли сигнал на фотодиоде, какие углы φ давать измеримый Uвых."),
        ("Контроль материалов",
         "Стекло, пластик, плёнки, жидкости в кювете: по падению мощности оценивают пропускание τobj без сложной аппаратуры."),
        ("Сборка оптики",
         "До покупки деталей считают: хватит ли 1.2 мВт лазера для ФП, не «съедят» ли поляризаторы весь свет."),
        ("Поляриметрия",
         "Медицина, контроль напряжений в стекле, LCD и 3D-очки: канал поляризатор–образец–анализатор — базовая схема."),
        ("Связь и лазерные системы",
         "Тот же принцип link budget: сколько мощности дойдёт до приёмника после потерь в тракте."),
        ("Наша программа",
         "Инженер быстро меняет λ, P0, углы и τ и сразу видит Pд, Iφ, Uвых — без ручного пересчёта каждый раз."),
    ]
    for i, (title, body) in enumerate(cards):
        col, row = i % 3, i // 3
        x = 0.8 + col * 10.9
        y = 2.8 + row * 7.4
        sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Cm(x), Cm(y), Cm(10.4), Cm(6.9))
        sh.fill.solid()
        sh.fill.fore_color.rgb = LIGHT
        sh.line.color.rgb = NAVY
        add_textbox(slide, x + 0.4, y + 0.35, 9.6, 1.2, title, size=16, bold=True, color=ACCENT)
        add_textbox(slide, x + 0.4, y + 1.7, 9.6, 4.8, body, size=14)


def main() -> None:
    prs = Presentation(str(SRC))
    n0 = len(prs.slides)

    add_calc_slide(prs)
    add_life_slide(prs)

    # calc was appended at n0, life at n0+1
    # put calc after "6. Расчёт" which is slide 10 → index 9, insert at 10
    move_slide(prs, n0, 10)
    # after that, life is still last
    # application "7. Применение" was index 12, after insert became 13
    # put life after it → index 14
    move_slide(prs, len(prs.slides) - 1, 14)

    try:
        prs.save(str(OUT))
        print("SAVED", OUT, "slides", len(prs.slides))
    except PermissionError:
        alt = SRC.with_name("Prezentatsiya_NIR_new.pptx")
        prs.save(str(alt))
        print("LOCKED, SAVED", alt, "slides", len(prs.slides))
    try:
        prs.save(str(OUT_ALT))
        print("SAVED", OUT_ALT)
    except PermissionError:
        print("docs copy locked")


if __name__ == "__main__":
    main()
