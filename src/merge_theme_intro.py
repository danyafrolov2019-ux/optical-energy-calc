#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Объединяет слайды Тема+Введение и убирает нумерацию N / 18."""

from __future__ import annotations

import re
import sys
from pathlib import Path

from pptx import Presentation
from pptx.enum.text import PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Cm, Pt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_pptx import (  # noqa: E402
    ACCENT,
    DARK,
    NAVY,
    WHITE,
    add_bullets,
    add_textbox,
    header,
)

SRC = Path(r"C:\Users\frytisss\optical-energy-calc\Prezentatsiya_NIR.pptx")
NUM_RE = re.compile(r"^\s*\d+\s*/\s*\d+\s*$")


def delete_slide(prs: Presentation, index: int) -> None:
    sld_id_lst = prs.slides._sldIdLst  # noqa: SLF001
    sld_id = sld_id_lst[index]
    r_id = sld_id.get(qn("r:id"))
    prs.part.drop_rel(r_id)
    sld_id_lst.remove(sld_id)


def move_slide(prs: Presentation, old_index: int, new_index: int) -> None:
    sld_id_lst = prs.slides._sldIdLst  # noqa: SLF001
    slides = list(sld_id_lst)
    el = slides[old_index]
    sld_id_lst.remove(el)
    sld_id_lst.insert(new_index, el)


def remove_page_numbers(prs: Presentation) -> int:
    n = 0
    for slide in prs.slides:
        to_drop = []
        for sh in slide.shapes:
            if not sh.has_text_frame:
                continue
            t = sh.text_frame.text.strip()
            if NUM_RE.match(t):
                to_drop.append(sh)
        for sh in to_drop:
            el = sh._element
            el.getparent().remove(el)
            n += 1
    return n


def add_combined(prs: Presentation) -> None:
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(slide, "1. Тема и введение", "Постановка, цель и актуальность")

    add_textbox(
        slide, 0.9, 2.65, 32, 1.35,
        "Энергетический расчёт оптической системы «лазер – поляризатор – прозрачный объект исследования – анализатор – фотоприёмник»",
        size=18, bold=True, color=NAVY,
    )

    add_textbox(slide, 0.9, 4.1, 15.8, 0.5, "Объект и предмет", size=16, bold=True, color=ACCENT)
    add_bullets(
        slide, 0.9, 4.6, 15.8, 5.2,
        [
            "Объект — оптическая система: лазер, поляризатор, прозрачный образец, анализатор, фотоприёмник.",
            "Предмет — энергетический расчёт: мощности P0…Pд, фототок Iφ, напряжение Uвых.",
            "Средство — программа на Python (GUI + exe).",
        ],
        size=14, spacing=6,
    )

    add_textbox(slide, 17.0, 4.1, 15.6, 0.5, "Цель работы", size=16, bold=True, color=ACCENT)
    add_textbox(
        slide, 17.0, 4.65, 15.6, 2.4,
        "Рассчитать оптическую систему посредством ПО: подобрать элементы, выполнить энергетический расчёт и автоматизировать его программой.",
        size=14,
    )

    add_textbox(slide, 0.9, 10.0, 31.8, 0.5, "Актуальность", size=16, bold=True, color=ACCENT)
    add_bullets(
        slide, 0.9, 10.5, 31.8, 7.0,
        [
            "При разработке ОС нужно заранее знать, какая доля мощности источника дойдёт до приёмника.",
            "Без энергетического расчёта нельзя обоснованно выбрать лазер, поляризаторы и фотодиод.",
            "Автоматизация снижает ошибки ручного счёта и позволяет быстро менять углы, τ и λ.",
            "Поляризационные схемы (закон Малюса) используются в измерениях, поляриметрии и контроле пропускания.",
        ],
        size=15, spacing=5,
    )


def main() -> None:
    prs = Presentation(str(SRC))
    n0 = len(prs.slides)

    add_combined(prs)
    # new slide is last → put after title (index 1)
    move_slide(prs, n0, 1)
    # old «Тема» is now 2, old «Введение» is 3
    delete_slide(prs, 3)
    delete_slide(prs, 2)

    removed = remove_page_numbers(prs)

    try:
        prs.save(str(SRC))
        print("SAVED", SRC, "slides", len(prs.slides), "removed numbers", removed)
    except PermissionError:
        alt = SRC.with_name("Prezentatsiya_NIR_merged.pptx")
        prs.save(str(alt))
        print("LOCKED, SAVED", alt, "slides", len(prs.slides), "removed numbers", removed)

    docs = Path(r"C:\Users\frytisss\optical-energy-calc\docs\Prezentatsiya_NIR.pptx")
    try:
        prs.save(str(docs))
    except PermissionError:
        pass


if __name__ == "__main__":
    main()
