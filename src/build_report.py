#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Сборка корректного Word-отчёта через python-docx."""

from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.shared import Cm, Pt

ROOT = Path(__file__).resolve().parents[1]
DOCS = ROOT / "docs"
OUT = DOCS / "Otchet_energeticheskiy_raschet_OS.docx"


def set_run_font(run, name="Times New Roman", size=12, bold=False):
    run.font.name = name
    run._element.rPr.rFonts.set(qn("w:eastAsia"), name)
    run.font.size = Pt(size)
    run.bold = bold


def add_para(doc, text, *, size=12, bold=False, center=False, first_line=True, space_after=6):
    p = doc.add_paragraph()
    if center:
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.5
    if first_line and not center:
        pf.first_line_indent = Cm(1.25)
    else:
        pf.first_line_indent = Cm(0)
    run = p.add_run(text)
    set_run_font(run, size=size, bold=bold)
    return p


def add_heading(doc, text, level=1):
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.line_spacing = 1.5
    run = p.add_run(text)
    set_run_font(run, size=14 if level == 1 else 12, bold=True)
    return p


def add_bullet(doc, text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.line_spacing = 1.5
    # clear default runs if any and set font
    if p.runs:
        p.runs[0].text = text
        set_run_font(p.runs[0], size=12)
    else:
        run = p.add_run(text)
        set_run_font(run, size=12)
    return p


def add_table(doc, headers, rows):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.style = "Table Grid"
    for i, h in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = ""
        run = cell.paragraphs[0].add_run(h)
        set_run_font(run, size=11, bold=True)
    for r_i, row in enumerate(rows):
        for c_i, val in enumerate(row):
            cell = table.rows[r_i + 1].cells[c_i]
            cell.text = ""
            run = cell.paragraphs[0].add_run(str(val))
            set_run_font(run, size=11)
    doc.add_paragraph()
    return table


def add_picture(doc, path: Path, caption: str, width_cm=15.5):
    if not path.exists():
        add_para(doc, f"[Нет файла: {path.name}]", center=True, first_line=False)
        return
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    run = p.add_run()
    run.add_picture(str(path), width=Cm(width_cm))
    add_para(doc, caption, size=11, center=True, first_line=False, space_after=10)


def build():
    doc = Document()
    section = doc.sections[0]
    section.top_margin = Cm(2)
    section.bottom_margin = Cm(2)
    section.left_margin = Cm(3)
    section.right_margin = Cm(1.5)

    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)
    style._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

    add_para(doc, "ОТЧЁТ ПО РАБОТЕ", size=18, bold=True, center=True, first_line=False)
    add_para(
        doc,
        "Энергетический расчёт оптической системы",
        size=14,
        bold=True,
        center=True,
        first_line=False,
    )
    add_para(
        doc,
        "Схема: лазер → поляризатор → прозрачный объект → анализатор → фотоприёмник",
        size=12,
        center=True,
        first_line=False,
    )
    add_para(doc, "Рабочая длина волны λ = 635 нм", center=True, first_line=False)
    add_para(doc, "Дата расчёта: 16.07.2026", center=True, first_line=False, space_after=14)

    add_heading(doc, "1. Цель работы")
    add_para(
        doc,
        "Выполнить энергетический расчёт оптической системы заданной структуры: "
        "подобрать конкретные элементы для выбранной длины волны, обосновать выбор "
        "по документации, реализовать алгоритм расчёта в виде программы и получить "
        "численные результаты энергетического расчёта.",
    )

    add_heading(doc, "2. Общая схема оптической системы")
    add_para(doc, "Оптический канал имеет вид:", first_line=False)
    add_para(
        doc,
        "Лазер → Поляризатор → Прозрачный объект исследования → Анализатор → Фотоприёмник",
        center=True,
        first_line=False,
    )
    add_para(doc, "P0 → P1 → P2 → P3 = Pд → Iφ, Uвых", center=True, first_line=False)
    add_picture(doc, DOCS / "scheme.png", "Рисунок 1 – Схема оптической системы")
    add_para(
        doc,
        "Система представляет собой поляризационный канал пропускания. Излучение лазера "
        "проходит через линейный поляризатор, затем через исследуемый прозрачный объект, "
        "далее через анализатор и регистрируется фотоприёмником. На фотоприёмнике свет "
        "поглощается и преобразуется в электрический сигнал (фототок и напряжение). "
        "Оптический луч после фотоприёмника не продолжается.",
    )

    add_heading(doc, "3. Выбор рабочей длины волны")
    add_para(doc, "Выбрана длина волны λ = 635 нм (красный видимый диапазон).")
    add_para(doc, "Обоснование:", bold=True, first_line=False)
    add_bullet(doc, "стандартная длина волны коммерческих диодных лазерных модулей;")
    add_bullet(doc, "попадает в рабочий диапазон плёночных поляризаторов (400–700 нм);")
    add_bullet(doc, "Si-фотодиод на 635 нм имеет достаточную чувствительность (около 0.45 А/Вт);")
    add_bullet(doc, "удобна для юстировки в учебной лабораторной установке.")

    add_heading(doc, "4. Подбор элементов и характеристики")

    add_heading(doc, "4.1. Источник — Thorlabs CPS635R", level=2)
    add_table(
        doc,
        ["Параметр", "Значение"],
        [
            ["Тип", "коллимированный лазерный диодный модуль"],
            ["Длина волны (typ.)", "635 нм"],
            ["Мощность (typ.)", "1.2 мВт"],
            ["Профиль пучка", "круглый, коллимированный"],
            ["Класс лазера", "3R"],
            ["Поляризационный коэффициент экстинкции", "~20 дБ"],
        ],
    )
    add_para(
        doc,
        "Обоснование: низкая мощность безопасна для учебных работ; λ согласована с "
        "поляризаторами и ФП; коллимированный пучок упрощает геометрию сбора (ηg ≈ 1). "
        "Документация: Thorlabs CPS635R.",
    )

    add_heading(doc, "4.2. Поляризатор и анализатор — Thorlabs LPVISE100-A (2 шт.)", level=2)
    add_table(
        doc,
        ["Параметр", "Значение"],
        [
            ["Тип", 'полимерный линейный поляризатор Ø1"'],
            ["Спектральный диапазон", "400–700 нм"],
            ["Коэффициент экстинкции", "100:1"],
            ["Пропускание при совпадении осей (принято)", "τ ≈ 0.80"],
        ],
    )
    add_para(
        doc,
        "Обоснование: диапазон включает 635 нм; одинаковые модели для поляризатора и "
        "анализатора позволяют корректно применять закон Малюса; экстинкция 100:1 "
        "достаточна для учебных измерений. Документация: Thorlabs LPVISE100-A.",
    )

    add_heading(doc, "4.3. Объект исследования", level=2)
    add_table(
        doc,
        ["Параметр", "Значение"],
        [
            ["Тип", "прозрачная пластина / образец"],
            ["Коэффициент пропускания τobj", "0.85 (пример для расчёта)"],
        ],
    )
    add_para(
        doc,
        "В энергетическом расчёте объект учитывается множителем τobj. Физически "
        "0 ≤ τobj ≤ 1: значение больше 1 для пассивного объекта невозможно.",
    )

    add_heading(doc, "4.4. Фотоприёмник — Thorlabs DET36A2", level=2)
    add_table(
        doc,
        ["Параметр", "Значение"],
        [
            ["Тип", "Si фотодиод с обратным смещением"],
            ["Спектральный диапазон", "350–1100 нм"],
            ["Активная площадь", "3.6 × 3.6 мм (13 мм²)"],
            ["S(635 нм)", "≈ 0.45 А/Вт"],
            ["Темновой ток (typ.)", "0.35 нА"],
            ["Нагрузка по умолчанию", "50 Ом"],
        ],
    )
    add_para(
        doc,
        "Обоснование: Si-детектор оптимален для видимого диапазона; на 635 нм "
        "чувствительность высока; площадь достаточна для сбора пучка CPS635R. "
        "Связи: Iφ = Pд · S(λ), Uвых = Iφ · RL. Документация: Thorlabs DET36A2.",
    )

    add_heading(doc, "5. Алгоритм и расчётные соотношения")
    add_para(doc, "Шаг 1. Мощность после поляризатора: P1 = P0 · τp · cos²θ", first_line=False)
    add_para(doc, "Шаг 2. Мощность после объекта: P2 = P1 · τobj", first_line=False)
    add_para(doc, "Шаг 3. Мощность после анализатора: P3 = P2 · τa · cos²φ", first_line=False)
    add_para(doc, "Шаг 4. Мощность на фотоприёмнике: Pд = P3 · ηg", first_line=False)
    add_para(doc, "Шаг 5. Фототок: Iφ = Pд · S(λ) + Id", first_line=False)
    add_para(doc, "Шаг 6. Выходное напряжение: Uвых = Iφ · RL", first_line=False)
    add_para(doc, "Шаг 7. Коэффициент передачи системы: K = Pд / P0", first_line=False)
    add_para(doc, "Смысл параметров программы:", bold=True, first_line=False)
    add_bullet(doc, "θ — угол между поляризацией лазера и осью поляризатора;")
    add_bullet(doc, "φ — угол между осями поляризатора и анализатора (закон Малюса);")
    add_bullet(doc, "τp, τa — пропускание поляризатора и анализатора;")
    add_bullet(doc, "τobj — пропускание объекта;")
    add_bullet(doc, "ηg — доля мощности, попадающая на площадку ФП;")
    add_bullet(doc, "RL — нагрузочное сопротивление для перевода тока в напряжение.")

    add_heading(doc, "6. Результаты энергетического расчёта")
    add_para(
        doc,
        "Исходные данные номинального режима: P0 = 1.2 мВт, λ = 635 нм, θ = 0°, φ = 0°, "
        "τp = τa = 0.80, τobj = 0.85, ηg = 1, S = 0.45 А/Вт, RL = 50 Ом, Id = 0.35 нА.",
    )
    add_para(doc, "6.1. Пошаговый расчёт (номинал, φ = 0°)", bold=True, first_line=False)
    add_table(
        doc,
        ["Каскад", "Мощность, мВт", "Пояснение"],
        [
            ["P0 (лазер)", "1.200", "исходная мощность"],
            ["P1 (после поляризатора)", "0.960", "1.2 · 0.80 · cos²0°"],
            ["P2 (после объекта)", "0.816", "0.960 · 0.85"],
            ["P3 = Pд (на ФП)", "0.6528", "0.816 · 0.80 · cos²0°"],
            ["Iφ", "293.76 мкА", "0.6528·10⁻³ · 0.45"],
            ["Uвых", "14.688 мВ", "293.76·10⁻⁶ · 50"],
            ["K", "54.40 %", "Pд / P0"],
        ],
    )
    add_picture(
        doc,
        DOCS / "out" / "power_budget.png",
        "Рисунок 2 – Энергетический расчёт системы (φ = 0°)",
    )

    add_para(doc, "6.2. Влияние угла анализатора φ", bold=True, first_line=False)
    add_table(
        doc,
        ["φ, °", "Pд, мВт", "K, %", "Iφ, мкА", "Uвых, мВ"],
        [
            ["0", "0.6528", "54.40", "293.76", "14.688"],
            ["45", "0.3264", "27.20", "146.88", "7.344"],
            ["90", "≈ 0", "0.00", "≈ 0", "≈ 0"],
        ],
    )
    add_para(
        doc,
        "При φ = 45° мощность на ФП уменьшается в 2 раза (cos²45° = 0.5). "
        "При φ = 90° (скрещенные поляризаторы) в идеальной модели Pд → 0, "
        "что соответствует закону Малюса.",
    )
    add_picture(
        doc,
        DOCS / "out" / "malus_curve.png",
        "Рисунок 3 – Зависимость мощности на ФП от угла анализатора φ (закон Малюса)",
    )

    add_heading(doc, "7. Описание программы")
    add_para(
        doc,
        "Для автоматизации расчёта разработана программа на языке Python. "
        "Проект расположен в папке optical-energy-calc.",
    )
    add_para(doc, "7.1. Состав программного комплекса", bold=True, first_line=False)
    add_table(
        doc,
        ["Файл", "Назначение"],
        [
            ["src/energy_calc.py", "ядро расчёта и консольный режим"],
            ["src/app_gui.py", "графическое приложение с живой схемой"],
            ["data/components.json", "параметры выбранных элементов"],
            ["Запуск_приложения.bat", "запуск GUI двойным щелчком"],
            ["calc.html", "веб-калькулятор в браузере"],
            ["docs/...", "алгоритм, схема, отчёт, графики"],
        ],
    )

    add_para(doc, "7.2. Как работает программа", bold=True, first_line=False)
    add_para(doc, "Алгоритм работы:", first_line=False)
    add_bullet(doc, "загрузка номинальных параметров из components.json или ввод с ползунков;")
    add_bullet(doc, "по формулам раздела 5 последовательно вычисляются P1, P2, P3, Pд;")
    add_bullet(doc, "по S(λ) и RL вычисляются фототок Iφ и напряжение Uвых;")
    add_bullet(doc, "выводятся результаты по каскадам и коэффициент передачи K;")
    add_bullet(doc, "в GUI дополнительно перерисовывается схема и график мощности.")
    add_para(doc, "В графическом приложении пользователь может изменять:", first_line=False)
    add_bullet(doc, "длину волны λ — цвет пучка на схеме и чувствительность S(λ);")
    add_bullet(doc, "мощность лазера P0 — толщина пучка и абсолютные мощности;")
    add_bullet(doc, "углы θ и φ — поворот осей поляризаторов и закон Малюса;")
    add_bullet(doc, "τp, τobj, τa, ηg, RL — потери элементов и выходной сигнал.")
    add_para(
        doc,
        "На схеме оптический пучок заканчивается на входе фотоприёмника. "
        "Справа пунктиром показывается электрический выход (Iφ, Uвых), а не продолжение луча.",
    )

    add_para(doc, "7.3. Запуск программы", bold=True, first_line=False)
    add_bullet(doc, "GUI: двойной щелчок по файлу Запуск_приложения.bat")
    add_bullet(doc, "Консоль: python src/energy_calc.py --plot")
    add_bullet(doc, "Пример с углом: python src/energy_calc.py --phi 45 --plot")
    add_para(
        doc,
        "Консольная программа сохраняет графики в docs/out/: энергетический расчёт и кривую Малюса.",
    )

    add_para(doc, "7.4. Проверка корректности", bold=True, first_line=False)
    add_para(
        doc,
        "Ручной расчёт для номинального режима совпал с выводом программы: "
        "Pд = 0.6528 мВт, K = 54.40 %, Uвых = 14.688 мВ. При φ = 45° программа даёт "
        "ровно половину мощности на ФП, при φ = 90° — нулевой оптический сигнал, "
        "что подтверждает правильность реализации закона Малюса.",
    )

    add_heading(doc, "8. Выводы")
    add_bullet(doc, "Составлена схема ОС: лазер–поляризатор–объект–анализатор–фотоприёмник.")
    add_bullet(
        doc,
        "Для λ = 635 нм подобраны элементы Thorlabs: CPS635R, LPVISE100-A ×2, DET36A2; "
        "выбор обоснован по документации.",
    )
    add_bullet(
        doc,
        "Выполнен энергетический расчёт: при номинальных параметрах на ФП приходит "
        "0.6528 мВт (K = 54.4 %), Uвых ≈ 14.7 мВ.",
    )
    add_bullet(
        doc,
        "Показано влияние угла анализатора: при 45° мощность падает в 2 раза, "
        "при 90° сигнал обнуляется.",
    )
    add_bullet(
        doc,
        "Разработана программа расчёта (консоль + GUI) с живой схемой и автоматическим пересчётом.",
    )

    # сохранить в несколько мест на случай блокировки
    targets = [
        OUT,
        DOCS / "Otchet_OS.docx",
        ROOT / "Otchet_energeticheskiy_raschet_OS.docx",
    ]
    saved = []
    for path in targets:
        try:
            if path.exists():
                path.unlink()
            doc.save(str(path))
            saved.append(path)
        except Exception as exc:  # noqa: BLE001
            print(f"SKIP {path.name}: {exc}")
    print("SAVED:")
    for p in saved:
        print(p)


if __name__ == "__main__":
    build()
