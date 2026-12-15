#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Энергетический расчёт оптической системы:
лазер → поляризатор → объект → анализатор → фотоприёмник
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import dataclass, asdict
from pathlib import Path
from typing import List, Optional


def _app_root() -> Path:
    if getattr(sys, "frozen", False):
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            return Path(meipass)
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[1]


ROOT = _app_root()
COMPONENTS_PATH = ROOT / "data" / "components.json"
if not COMPONENTS_PATH.exists():
    COMPONENTS_PATH = ROOT / "components.json"


@dataclass
class EnergyInput:
    P0_W: float                 # мощность лазера, Вт
    theta_deg: float            # угол лазер↔поляризатор
    tau_p: float                # пропускание поляризатора
    tau_obj: float              # пропускание объекта
    phi_deg: float              # угол поляризатор↔анализатор
    tau_a: float                # пропускание анализатора
    eta_g: float = 1.0          # геометрический коэффициент сбора
    responsivity_A_per_W: float = 0.45
    dark_current_A: float = 0.35e-9
    load_ohm: float = 50.0
    wavelength_nm: float = 635.0
    use_polarizer: bool = True
    use_object: bool = True
    use_analyzer: bool = True


@dataclass
class Stage:
    name: str
    power_W: float
    transmission: float


@dataclass
class EnergyResult:
    stages: List[Stage]
    P_detector_W: float
    photocurrent_A: float
    voltage_V: float
    system_transmission: float

    def table_rows(self) -> List[tuple]:
        rows = []
        for s in self.stages:
            rows.append((s.name, s.power_W, s.power_W * 1e3, s.transmission))
        return rows


def cos2_deg(angle_deg: float) -> float:
    return math.cos(math.radians(angle_deg)) ** 2


def calculate(inp: EnergyInput) -> EnergyResult:
    if inp.P0_W < 0:
        raise ValueError("Мощность лазера не может быть отрицательной")
    checks = [("eta_g", inp.eta_g)]
    if inp.use_polarizer:
        checks.append(("tau_p", inp.tau_p))
    if inp.use_object:
        checks.append(("tau_obj", inp.tau_obj))
    if inp.use_analyzer:
        checks.append(("tau_a", inp.tau_a))
    for name, val in checks:
        if not 0.0 <= val <= 1.0:
            raise ValueError(f"{name} должен быть в диапазоне [0, 1], получено {val}")

    p = inp.P0_W
    stages = [Stage("Лазер (P0)", p, 1.0)]

    if inp.use_polarizer:
        t1 = inp.tau_p * cos2_deg(inp.theta_deg)
        p = p * t1
        stages.append(Stage("После поляризатора", p, t1))
    if inp.use_object:
        t2 = inp.tau_obj
        p = p * t2
        stages.append(Stage("После объекта", p, t2))
    if inp.use_analyzer:
        t3 = inp.tau_a * cos2_deg(inp.phi_deg)
        p = p * t3
        stages.append(Stage("После анализатора", p, t3))

    P_d = p * inp.eta_g
    stages.append(Stage("На фотоприёмнике (Pд)", P_d, inp.eta_g))
    I_ph = P_d * inp.responsivity_A_per_W + inp.dark_current_A
    U = I_ph * inp.load_ohm
    K = P_d / inp.P0_W if inp.P0_W > 0 else 0.0
    return EnergyResult(stages, P_d, I_ph, U, K)


def load_defaults() -> EnergyInput:
    data = json.loads(COMPONENTS_PATH.read_text(encoding="utf-8"))
    return EnergyInput(
        P0_W=data["source"]["power_mW"] * 1e-3,
        theta_deg=0.0,
        tau_p=data["polarizer"]["transmission_aligned"],
        tau_obj=data["sample"]["typical_transmission"],
        phi_deg=0.0,
        tau_a=data["analyzer"]["transmission_aligned"],
        eta_g=1.0,
        responsivity_A_per_W=data["detector"]["responsivity_at_635_nm_A_per_W"],
        dark_current_A=data["detector"]["dark_current_nA"] * 1e-9,
        load_ohm=data["detector"]["load_resistance_ohm_default"],
        wavelength_nm=data["wavelength_nm"],
    )


def format_report(inp: EnergyInput, res: EnergyResult) -> str:
    lines = [
        "=" * 64,
        "ЭНЕРГЕТИЧЕСКИЙ РАСЧЁТ ОПТИЧЕСКОЙ СИСТЕМЫ",
        "Лазер -> Поляризатор -> Объект -> Анализатор -> Фотоприёмник",
        "=" * 64,
        f"λ = {inp.wavelength_nm:.0f} нм",
        "",
        "Входные параметры:",
        f"  P0          = {inp.P0_W * 1e3:.4f} мВт",
        f"  θ (лазер–пол.) = {inp.theta_deg:.1f}°",
        f"  τ_p         = {inp.tau_p:.4f}",
        f"  τ_obj       = {inp.tau_obj:.4f}",
        f"  φ (пол.–ан.)   = {inp.phi_deg:.1f}°",
        f"  τ_a         = {inp.tau_a:.4f}",
        f"  η_g         = {inp.eta_g:.4f}",
        f"  S(λ)        = {inp.responsivity_A_per_W:.3f} А/Вт",
        f"  Id          = {inp.dark_current_A * 1e9:.3f} нА",
        f"  RL          = {inp.load_ohm:.1f} Ом",
        "",
        f"{'Каскад':<32} {'P, Вт':>12} {'P, мВт':>12} {'τ этап':>10}",
        "-" * 70,
    ]
    for name, p_w, p_mw, tau in res.table_rows():
        lines.append(f"{name:<32} {p_w:12.6e} {p_mw:12.6f} {tau:10.4f}")
    lines += [
        "-" * 70,
        f"Коэффициент передачи системы K = Pд/P0 = {res.system_transmission:.6f}"
        f" ({res.system_transmission * 100:.2f} %)",
        f"Фототок Iφ     = {res.photocurrent_A * 1e6:.4f} мкА",
        f"Напряжение Uвых = {res.voltage_V * 1e3:.4f} мВ  (на RL={inp.load_ohm} Ом)",
        "=" * 64,
    ]
    return "\n".join(lines)


def try_plot(inp: EnergyInput, res: EnergyResult, out_path: Path) -> Optional[Path]:
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        return None

    names = [s.name.replace(" (", "\n(") for s in res.stages]
    powers_mw = [s.power_W * 1e3 for s in res.stages]

    fig, ax = plt.subplots(figsize=(9, 4.5))
    bars = ax.bar(range(len(names)), powers_mw, color="#c24a2e", edgecolor="#1a1a1a")
    ax.set_xticks(range(len(names)))
    ax.set_xticklabels(names, fontsize=8)
    ax.set_ylabel("Мощность, мВт")
    ax.set_title(
        f"Энергетический расчёт ОС (λ={inp.wavelength_nm:.0f} нм, "
        f"φ={inp.phi_deg:.0f}°, θ={inp.theta_deg:.0f}°)"
    )
    ax.grid(axis="y", alpha=0.3)
    for bar, val in zip(bars, powers_mw):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height(),
            f"{val:.4f}",
            ha="center",
            va="bottom",
            fontsize=8,
        )
    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


def scan_malus(inp: EnergyInput, out_path: Path) -> Optional[Path]:
    """Кривая Малюса: Pд(φ) при прочих фиксированных параметрах."""
    try:
        import matplotlib.pyplot as plt
    except ImportError:
        return None

    phis = list(range(0, 91, 1))
    powers = []
    for phi in phis:
        local = EnergyInput(**{**asdict(inp), "phi_deg": float(phi)})
        powers.append(calculate(local).P_detector_W * 1e3)

    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.plot(phis, powers, color="#1d4e89", lw=2, label="Pд(φ)")
    ax.set_xlabel("Угол анализатора φ, град")
    ax.set_ylabel("Мощность на ФП, мВт")
    ax.set_title("Закон Малюса для канала с анализатором")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_path, dpi=150)
    plt.close(fig)
    return out_path


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        description="Энергетический расчёт ОС: лазер–поляризатор–объект–анализатор–ФП"
    )
    p.add_argument("--P0-mW", type=float, default=None, help="Мощность лазера, мВт")
    p.add_argument("--theta", type=float, default=None, help="Угол лазер–поляризатор, град")
    p.add_argument("--tau-p", type=float, default=None, help="Пропускание поляризатора")
    p.add_argument("--tau-obj", type=float, default=None, help="Пропускание объекта")
    p.add_argument("--phi", type=float, default=None, help="Угол поляризатор–анализатор, град")
    p.add_argument("--tau-a", type=float, default=None, help="Пропускание анализатора")
    p.add_argument("--eta-g", type=float, default=None, help="Геометрический коэффициент")
    p.add_argument("--S", type=float, default=None, help="Чувствительность ФП, А/Вт")
    p.add_argument("--RL", type=float, default=None, help="Нагрузка, Ом")
    p.add_argument("--plot", action="store_true", help="Сохранить графики в docs/out/")
    p.add_argument("--interactive", action="store_true", help="Ввод параметров с клавиатуры")
    return p


def prompt_float(label: str, default: float) -> float:
    raw = input(f"{label} [{default}]: ").strip()
    return float(raw) if raw else default


def interactive_input(base: EnergyInput) -> EnergyInput:
    print("Ввод параметров (Enter — значение по умолчанию из components.json)\n")
    return EnergyInput(
        P0_W=prompt_float("P0, мВт", base.P0_W * 1e3) * 1e-3,
        theta_deg=prompt_float("θ, град", base.theta_deg),
        tau_p=prompt_float("τ_p", base.tau_p),
        tau_obj=prompt_float("τ_obj", base.tau_obj),
        phi_deg=prompt_float("φ, град", base.phi_deg),
        tau_a=prompt_float("τ_a", base.tau_a),
        eta_g=prompt_float("η_g", base.eta_g),
        responsivity_A_per_W=prompt_float("S(λ), А/Вт", base.responsivity_A_per_W),
        dark_current_A=base.dark_current_A,
        load_ohm=prompt_float("RL, Ом", base.load_ohm),
        wavelength_nm=base.wavelength_nm,
    )


def main() -> None:
    args = build_parser().parse_args()
    inp = load_defaults()

    if args.interactive:
        inp = interactive_input(inp)
    else:
        if args.P0_mW is not None:
            inp.P0_W = args.P0_mW * 1e-3
        if args.theta is not None:
            inp.theta_deg = args.theta
        if args.tau_p is not None:
            inp.tau_p = args.tau_p
        if args.tau_obj is not None:
            inp.tau_obj = args.tau_obj
        if args.phi is not None:
            inp.phi_deg = args.phi
        if args.tau_a is not None:
            inp.tau_a = args.tau_a
        if args.eta_g is not None:
            inp.eta_g = args.eta_g
        if args.S is not None:
            inp.responsivity_A_per_W = args.S
        if args.RL is not None:
            inp.load_ohm = args.RL

    res = calculate(inp)
    print(format_report(inp, res))

    if args.plot:
        budget = try_plot(inp, res, ROOT / "docs" / "out" / "power_budget.png")
        malus = scan_malus(inp, ROOT / "docs" / "out" / "malus_curve.png")
        if budget:
            print(f"График расчёта: {budget}")
        if malus:
            print(f"Кривая Малюса: {malus}")
        if not budget:
            print("matplotlib не установлен — графики пропущены (pip install matplotlib)")


if __name__ == "__main__":
    main()
