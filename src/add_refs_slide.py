#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Предпоследний слайд: ссылки на документацию приборов и статью."""

from __future__ import annotations

import sys
from pathlib import Path

from pptx import Presentation
from pptx.enum.text import PP_ALIGN
from pptx.util import Cm, Pt

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_pptx import ACCENT, DARK, NAVY, add_textbox, header, set_run  # noqa: E402

SRC = Path(r"C:\Users\frytisss\optical-energy-calc\Prezentatsiya_NIR.pptx")


def move_slide(prs: Presentation, old_index: int, new_index: int) -> None:
    sld_id_lst = prs.slides._sldIdLst  # noqa: SLF001
    slides = list(sld_id_lst)
    el = slides[old_index]
    sld_id_lst.remove(el)
    sld_id_lst.insert(new_index, el)


def add_link_line(tf, label: str, url: str, first: bool = False):
    p = tf.paragraphs[0] if first else tf.add_paragraph()
    p.space_after = Pt(8)
    r1 = p.add_run()
    r1.text = label
    set_run(r1, size=15, bold=True, color=NAVY)
    p2 = tf.add_paragraph()
    p2.space_after = Pt(14)
    r2 = p2.add_run()
    r2.text = url
    set_run(r2, size=13, color=ACCENT)
    r2.hyperlink.address = url


def main() -> None:
    prs = Presentation(str(SRC))
    n0 = len(prs.slides)
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    header(slide, "Источники и документация", "Приборы Thorlabs и статья, использованная в работе")

    add_textbox(slide, 0.8, 2.65, 15.8, 0.5, "Документация на элементы схемы", size=16, bold=True, color=ACCENT)
    box = slide.shapes.add_textbox(Cm(0.8), Cm(3.2), Cm(15.8), Cm(14.5))
    tf = box.text_frame
    tf.word_wrap = True
    add_link_line(tf, "Лазер CPS635R — страница Thorlabs", "https://www.thorlabs.com/item/CPS635R", first=True)
    add_link_line(tf, "Лазер CPS635R — spec sheet (PDF)", "https://optomechs.com/pdf/manuals/CPS635R/CPS635R_SpecSheet.pdf")
    add_link_line(tf, "Поляризатор LPVISE100-A — Thorlabs", "https://www.thorlabs.com/item/LPVISE100-A")
    add_link_line(tf, "Поляризаторы LPVISE — таблица характеристик", "https://www.thorlabs.com/economy-film-polarizers-with-windows?pn=LPVISE100-A")
    add_link_line(tf, "Фотоприёмник DET36A2 — Thorlabs", "https://www.thorlabs.com/item/DET36A2")
    add_link_line(tf, "DET36A2 — руководство пользователя (PDF)", "https://labs.phys.utk.edu/mbreinig/phys421/modules/m5/DET36A2-Manual.pdf")

    add_textbox(slide, 17.0, 2.65, 15.6, 0.5, "Статья", size=16, bold=True, color=ACCENT)
    add_textbox(
        slide, 17.0, 3.2, 15.6, 3.2,
        "J. del Hoyo et al. High accuracy and precision measurement method of the extinction coefficient and retardance of non-perfect linear polarizers. Measurement, vol. 256, 2025, art. 118190.",
        size=14,
    )
    box2 = slide.shapes.add_textbox(Cm(17.0), Cm(6.6), Cm(15.6), Cm(5.5))
    tf2 = box2.text_frame
    tf2.word_wrap = True
    add_link_line(tf2, "DOI", "https://doi.org/10.1016/j.measurement.2025.118190", first=True)
    add_link_line(tf2, "ScienceDirect (полная статья)", "https://www.sciencedirect.com/science/article/pii/S0263224125015490")

    add_textbox(
        slide, 17.0, 12.2, 15.6, 4.5,
        "В расчёте из документации взяты: P0, λ, τ, S(λ), площадь ФП. Статья обосновывает, почему реальный поляризатор неидеален (τ < 1).",
        size=14,
    )

    # before last slide (Спасибо)
    move_slide(prs, n0, n0)  # already last
    move_slide(prs, n0, n0)  # no-op if already last... wait last is thank you at n0-1
    # new slide is at index n0; thank you is n0-1
    # we want: ..., выводы, NEW, спасибо
    # so move new from n0 to n0 (still last). Need to swap: move new to n0-1
    move_slide(prs, n0, n0 - 1)

    try:
        prs.save(str(SRC))
        print("SAVED", SRC, "slides", len(prs.slides))
    except PermissionError:
        alt = SRC.with_name("Prezentatsiya_NIR_links.pptx")
        prs.save(str(alt))
        print("LOCKED, SAVED", alt)

    docs = Path(r"C:\Users\frytisss\optical-energy-calc\docs\Prezentatsiya_NIR.pptx")
    try:
        prs.save(str(docs))
    except PermissionError:
        pass


if __name__ == "__main__":
    main()
