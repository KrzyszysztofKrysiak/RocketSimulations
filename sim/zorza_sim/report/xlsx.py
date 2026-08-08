"""Raport XLSX ukladu zasilania (Faza 1, wersja minimalna).

Determinizm: metadane skoroszytu maja stala date, a test porownuje tresc po
ponownym odczycie (openpyxl), nie bajty kontenera zip (plan, sekcja 2.2).
"""
from __future__ import annotations

import datetime
from pathlib import Path

from openpyxl import Workbook

from ..dag import build_default_dag
from ..params import Params

_FIXED_STAMP = datetime.datetime(2026, 1, 1, 0, 0, 0)


def feed_report(params: Params, out_dir: str | Path) -> tuple[Path, Path]:
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    results = build_default_dag().run(params)
    tank = results["tank_state"]
    dp = results["design_point"]

    wb = Workbook()
    wb.properties.created = _FIXED_STAMP
    wb.properties.modified = _FIXED_STAMP

    ws = wb.active
    ws.title = "Parametry"
    ws.append(["parametr", "wartosc"])
    for name, val in (
        ("plik", str(params.raw["meta"]["vehicle"])),
        ("rewizja", str(params.raw["meta"]["revision"])),
        ("V zbiornika", f"{params.tank.volume}"),
        ("masa N2O", f"{params.tank.fill_mass_initial}"),
        ("T poczatkowa", f"{params.tank.temperature_initial}"),
        ("rura ID", f"{params.feed_line.tube.id}"),
        ("otwory wtryskiwacza", f"{params.injector.holes_count} x {params.injector.hole_diameter}"),
        ("mdot_ox projektowe", f"{params.injector.mdot_ox_design}"),
        ("Pc projektowe", f"{params.pc_design}"),
    ):
        ws.append([name, val])

    ws2 = wb.create_sheet("Feed system")
    ws2.append(["wielkosc", "wartosc", "podstawa"])
    ws2.append(["p_sat(T0) [bar]", round(tank.pressure.to("bar").magnitude, 2),
                "CoolProp Lemmon-Span; crosscheck: verify/crosschecks/psat.md"])
    ws2.append(["udzial cieczy [%]", round(100 * tank.liquid_volume_fraction, 1),
                "rownowagowy podzial faz"])
    for el in results["line_vapak"].elements:
        ws2.append([f"dp: {el.name} [bar]", round(el.dp.magnitude, 3), "feed/line.py (vapak)"])
    ws2.append(["p przed wtryskiwaczem [bar]",
                round(dp.p_injector_inlet.magnitude, 2), "budzet cisnien"])
    ws2.append(["dp wtryskiwacza [bar]", round(dp.dp_injector.magnitude, 2),
                f"stosunek do Pc: {dp.stability_ratio:.2f} (asercja >= 0.15)"])
    for cd, a in dp.area_spi.items():
        ws2.append([f"pole SPI Cd={cd} [mm2]", round(a.magnitude, 2), "feed/injector.py"])
    for cd, a in dp.area_dyer.items():
        ws2.append([f"pole Dyer Cd={cd} [mm2]", round(a.magnitude, 2), "korekta pola +15%"])
    ws2.append(["pole wybrane 7 x 1,40 [mm2]", round(dp.chosen_area.magnitude, 2),
                "w pasmie SPI..Dyer" if dp.chosen_ok else "POZA PASMEM — sprawdz!"])

    xlsx_path = out / "feed-report.xlsx"
    wb.save(xlsx_path)

    md_path = out / "feed-report.md"
    md_lines = [
        "# ZORZA — raport ukladu zasilania (Faza 1)",
        "",
        f"p_sat({params.tank.temperature_initial}) = {tank.pressure.to('bar'):.2f~P}",
        f"p przed wtryskiwaczem (vapak) = {dp.p_injector_inlet:.2f~P}",
        f"dp wtryskiwacza = {dp.dp_injector:.2f~P} (dp/Pc = {dp.stability_ratio:.2f})",
        f"pole wybrane = {dp.chosen_area:.2f~P} ({'OK' if dp.chosen_ok else 'POZA PASMEM'})",
        "",
        "Ostrzezenie vapak: ciecz nasycona — margines do odparowania w linii jest",
        "ujemny z definicji; patrz kolumny marginesu w XLSX i verify/validity.md.",
    ]
    md_path.write_text("\n".join(md_lines), encoding="utf-8")
    return xlsx_path, md_path
