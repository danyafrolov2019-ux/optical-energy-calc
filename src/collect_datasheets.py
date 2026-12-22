#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Собирает официальные PDF паспортов для приборов каталога."""

from __future__ import annotations

import json
import re
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
CAT = ROOT / "data" / "optopairs.json"
OUT = ROOT / "data" / "datasheets.json"

HAMAMATSU = {
    "S1337-1010BQ": "https://www.hamamatsu.com/content/dam/hamamatsu-photonics/sites/documents/99_SALES_LIBRARY/ssd/s1337_series_kspd1032e.pdf",
    "S1337-1010BR": "https://www.hamamatsu.com/content/dam/hamamatsu-photonics/sites/documents/99_SALES_LIBRARY/ssd/s1337_series_kspd1032e.pdf",
    "S1223": "https://www.hamamatsu.com/content/dam/hamamatsu-photonics/sites/documents/99_SALES_LIBRARY/ssd/s1223_series_kpin1050e.pdf",
    "S2281": "https://www.hamamatsu.com/content/dam/hamamatsu-photonics/sites/documents/99_SALES_LIBRARY/ssd/s2281_series_kspd1044e.pdf",
    "G12180-010A": "https://www.hamamatsu.com/content/dam/hamamatsu-photonics/sites/documents/99_SALES_LIBRARY/ssd/g12180_series_kird1121e.pdf",
    "G12180-020A": "https://www.hamamatsu.com/content/dam/hamamatsu-photonics/sites/documents/99_SALES_LIBRARY/ssd/g12180_series_kird1121e.pdf",
    "G12180-050A": "https://www.hamamatsu.com/content/dam/hamamatsu-photonics/sites/documents/99_SALES_LIBRARY/ssd/g12180_series_kird1121e.pdf",
}
OBIS = "https://www.coherent.com/content/dam/coherent/site/en/resources/datasheet/lasers/obis-family-ds.pdf"
NEWPORT = "https://www.excelitas.com/file-download/download/public/56271?filename=REO_Green_HeNe_Laser_Family_Datasheet.pdf"
USHIO_HL6320G = "https://www.ushio.co.jp/jp/products/product_file/file/UIE_DS_HL6320G.pdf"


def pdf_ok(url: str) -> bool:
    req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0"})
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            ctype = resp.headers.get("Content-Type", "")
            return resp.status == 200 and "pdf" in ctype.lower()
    except Exception:
        return False


def thorlabs_doc(page, part: str) -> dict | None:
    page.goto(f"https://www.thorlabs.com/item/{part}", wait_until="domcontentloaded", timeout=60000)
    try:
        page.wait_for_selector('[aria-label*=".pdf"]', timeout=25000)
    except Exception:
        return None
    labels = page.eval_on_selector_all('[aria-label*=".pdf"]', "els => els.map(e => e.getAttribute('aria-label'))")
    imgs = page.eval_on_selector_all(
        "img",
        "els => els.map(e => e.src).filter(s => s.includes('globalassets/items'))",
    )
    chosen = None
    kind = None
    for label in labels:
        if "Spec Sheet" in label or "Manual" in label:
            m = re.search(r"Open (\S+\.pdf)", label, re.I)
            if m:
                chosen = m.group(1)
                kind = "паспорт" if "Spec Sheet" in label else "руководство"
                break
    if not chosen or not imgs:
        return None
    folder = imgs[0].split("/globalassets/items/")[1].rsplit("/", 1)[0]
    url = f"https://media.thorlabs.com/globalassets/items/{folder}/{chosen.lower()}"
    if not pdf_ok(url):
        return None
    return {"url": url, "kind": kind, "file": chosen}


def main() -> None:
    data = json.loads(CAT.read_text(encoding="utf-8"))
    docs: dict[str, dict] = {}
    for det_id, url in HAMAMATSU.items():
        docs[det_id] = {"url": url, "kind": "паспорт", "vendor": "Hamamatsu"}
    docs["R-30972"] = {"url": NEWPORT, "kind": "паспорт", "vendor": "Excelitas / Newport"}
    docs["HL6320G"] = {"url": USHIO_HL6320G, "kind": "паспорт", "vendor": "Ushio"}

    thorlabs_ids = []
    for item in data["lasers"] + data["detectors"]:
        pid = item["id"]
        if pid.startswith("OBIS-"):
            docs[pid] = {"url": OBIS, "kind": "паспорт семейства", "vendor": "Coherent"}
        elif pid not in docs and not pid.startswith(("S", "G")):
            thorlabs_ids.append(pid)

    missing = []
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        for i, pid in enumerate(thorlabs_ids, 1):
            found = None
            for _ in range(2):
                try:
                    found = thorlabs_doc(page, pid)
                except Exception:
                    found = None
                if found:
                    break
            if found:
                docs[pid] = found
                print(f"{i}/{len(thorlabs_ids)} {pid} {found['file']}", flush=True)
            else:
                missing.append(pid)
                print(f"{i}/{len(thorlabs_ids)} {pid} MISSING", flush=True)
        browser.close()

    OUT.write_text(json.dumps({"docs": docs, "missing": missing}, ensure_ascii=False, indent=2), encoding="utf-8")
    print("saved", len(docs), "missing", len(missing))


if __name__ == "__main__":
    main()
