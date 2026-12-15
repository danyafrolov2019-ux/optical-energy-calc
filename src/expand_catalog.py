#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Дополняет data/optopairs.json диодами Thorlabs, лазерами Coherent и Newport и приёмниками Hamamatsu."""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(r"C:\Users\frytisss\optical-energy-calc")
CAT = ROOT / "data" / "optopairs.json"
DIODE_PAGE = Path(
    r"C:\Users\frytisss\.grok\agent-host-daemon\projects\c-Users-frytisss-optical-energy-calc\agent-tools"
    r"\c38c2bc9-2e21-4cb5-80ac-d96468d602b0.txt"
)

# Coherent OBIS LX/LS: длина волны и паспортные номиналы мощности (мВт), семейство 2024 datasheet.
OBIS = {
    ("375LX", 375): [16, 50],
    ("405LX", 405): [50, 100],
    ("413LX", 413): [140, 200, 250, 365],
    ("422LX", 422): [100],
    ("445LX", 445): [75, 365],
    ("458LX", 458): [75, 365],
    ("473LX", 473): [75, 200],
    ("488LX", 488): [50, 100, 150],
    ("488LS", 488): [20, 60, 80, 100, 150, 200],
    ("505LX", 505): [50],
    ("505LS", 505): [30, 100, 150],
    ("514LX", 514): [40],
    ("514LS", 514): [20, 100, 150],
    ("522LX", 522): [40],
    ("532LS", 532): [20, 50, 80, 100, 150, 200],
    ("552LS", 552): [20, 60, 80, 100, 150],
    ("561LS", 561): [20, 50, 80, 100, 150, 200],
    ("594LS", 594): [20, 60, 100],
    ("633LX", 633): [70],
    ("637LX", 637): [140, 160],
    ("640LX", 640): [40, 100],
    ("647LX", 647): [120],
    ("660LX", 660): [100],
    ("685LX", 685): [40],
    ("690LX", 690): [160],
    ("730LX", 730): [30],
    ("750LX", 750): [20],
    ("785LX", 785): [100],
    ("808LX", 808): [150],
    ("980LX", 980): [100, 150],
}


def si_curve(lo, hi, points):
    return points


def main() -> None:
    data = json.loads(CAT.read_text(encoding="utf-8"))
    have = {x["id"] for x in data["lasers"]}

    row = re.compile(
        r"^\| ([A-Za-z][A-Za-z0-9-]*)(?:\s+[a-z])?\s+\|\s+\|\s+(\d+(?:\.\d+)?) nm \|\s+([0-9.]+) mW"
    )
    text = DIODE_PAGE.read_text(encoding="utf-8", errors="replace")
    for line in text.splitlines():
        m = row.match(line.strip())
        if not m:
            continue
        pid, wl, power = m.group(1), float(m.group(2)), float(m.group(3))
        if pid in have:
            continue
        minimum = "(Min)" in line
        vendor = "Ushio" if pid.startswith("HL") else "Thorlabs"
        kind = "лазерный диод"
        if minimum:
            kind += ", мощность не ниже паспорта"
        data["lasers"].append(
            {
                "id": pid,
                "model": f"{vendor} {pid}",
                "wavelength_nm": wl,
                "power_mW": power,
                "linewidth_nm": 1.0,
                "kind": kind,
            }
        )
        have.add(pid)

    for (name, wl), powers in OBIS.items():
        family = "твердотельный" if name.endswith("LS") else "диодный модуль"
        for pwr in powers:
            pid = f"OBIS-{name}-{pwr}"
            if pid in have:
                continue
            data["lasers"].append(
                {
                    "id": pid,
                    "model": f"Coherent {pid}",
                    "wavelength_nm": wl,
                    "power_mW": pwr,
                    "linewidth_nm": 0.2 if name.endswith("LS") else 1.0,
                    "kind": f"Coherent OBIS, {family}",
                }
            )
            have.add(pid)

    if "R-30972" not in have:
        data["lasers"].append(
            {
                "id": "R-30972",
                "model": "Newport R-30972",
                "wavelength_nm": 543,
                "power_mW": 2.0,
                "linewidth_nm": 0.002,
                "kind": "гелий-неон, зелёный, не ниже 2 мВт",
            }
        )

    dets = {x["id"] for x in data["detectors"]}

    def add_det(item):
        if item["id"] not in dets:
            data["detectors"].append(item)
            dets.add(item["id"])

    add_det(
        {
            "id": "S1337-1010BQ",
            "model": "Hamamatsu S1337-1010BQ",
            "material": "Si",
            "range_nm": [190, 1100],
            "peak_nm": 960,
            "peak_A_per_W": 0.50,
            "dark_nA": 0.2,
            "area": "10×10 мм, темновой ток — максимум паспорта",
            "responsivity": [[190, 0.12], [633, 0.33], [930, 0.50], [960, 0.50], [1100, 0.05]],
        }
    )
    add_det(
        {
            "id": "S1337-1010BR",
            "model": "Hamamatsu S1337-1010BR",
            "material": "Si",
            "range_nm": [340, 1100],
            "peak_nm": 960,
            "peak_A_per_W": 0.62,
            "dark_nA": 0.2,
            "area": "10×10 мм",
            "responsivity": [[340, 0.10], [633, 0.40], [930, 0.60], [960, 0.62], [1100, 0.05]],
        }
    )
    add_det(
        {
            "id": "S1223",
            "model": "Hamamatsu S1223",
            "material": "Si PIN",
            "range_nm": [320, 1100],
            "peak_nm": 960,
            "peak_A_per_W": 0.60,
            "dark_nA": 0.1,
            "area": "2.4×2.8 мм",
            "responsivity": [[320, 0.08], [660, 0.45], [780, 0.52], [830, 0.54], [960, 0.60], [1100, 0.05]],
        }
    )
    add_det(
        {
            "id": "S2281",
            "model": "Hamamatsu S2281",
            "material": "Si",
            "range_nm": [190, 1100],
            "peak_nm": 960,
            "peak_A_per_W": 0.50,
            "dark_nA": 0.5,
            "area": "Ø11.3 мм, разъём BNC",
            "responsivity": [[190, 0.12], [633, 0.33], [960, 0.50], [1100, 0.05]],
        }
    )
    add_det(
        {
            "id": "G12180-010A",
            "model": "Hamamatsu G12180-010A",
            "material": "InGaAs",
            "range_nm": [900, 1700],
            "peak_nm": 1550,
            "peak_A_per_W": 0.90,
            "dark_nA": 0.8,
            "area": "Ø1 мм",
            "responsivity": [[900, 0.10], [1300, 0.80], [1550, 0.90], [1700, 0.25]],
        }
    )
    add_det(
        {
            "id": "G12180-020A",
            "model": "Hamamatsu G12180-020A",
            "material": "InGaAs",
            "range_nm": [900, 1700],
            "peak_nm": 1550,
            "peak_A_per_W": 0.90,
            "dark_nA": 1.5,
            "area": "Ø2 мм",
            "responsivity": [[900, 0.10], [1300, 0.80], [1550, 0.90], [1700, 0.25]],
        }
    )
    add_det(
        {
            "id": "G12180-050A",
            "model": "Hamamatsu G12180-050A",
            "material": "InGaAs",
            "range_nm": [900, 1700],
            "peak_nm": 1550,
            "peak_A_per_W": 0.90,
            "dark_nA": 5.0,
            "area": "Ø5 мм",
            "responsivity": [[900, 0.10], [1300, 0.80], [1550, 0.90], [1700, 0.25]],
        }
    )

    extra_pairs = [
        ("obis405", "OBIS-405LX-50", "S1337-1010BQ"),
        ("obis488", "OBIS-488LX-100", "S1223"),
        ("obis532", "OBIS-532LS-50", "DET36A2"),
        ("obis640", "OBIS-640LX-100", "FDS100"),
        ("obis785", "OBIS-785LX-100", "G12180-010A"),
        ("newport543", "R-30972", "S2281"),
        ("diode405", "L405G1", "FDS010"),
    ]
    have_p = {x["id"] for x in data["pairs"]}
    ids = {x["id"] for x in data["lasers"]}
    for pid, laser, det in extra_pairs:
        if pid not in have_p and laser in ids and det in dets:
            data["pairs"].append({"id": pid, "laser": laser, "detector": det})

    data["source"] = (
        "Thorlabs (модули CPS, диоды в корпусе TO, приёмники DET/FDS/FGA), "
        "Ushio (диоды HL из каталога Thorlabs), Coherent OBIS LX/LS, "
        "Newport R-30972, Hamamatsu S1337, S1223, S2281, G12180. "
        "Это открытые линейки, не все приборы мира. "
        "Кривые чувствительности построены по паспортным точкам."
    )
    CAT.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print("lasers", len(data["lasers"]), "detectors", len(data["detectors"]), "pairs", len(data["pairs"]))
    print("max mW", max(x["power_mW"] for x in data["lasers"]))


if __name__ == "__main__":
    main()
