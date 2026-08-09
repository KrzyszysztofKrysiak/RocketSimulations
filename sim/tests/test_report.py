"""Raport: determinizm po ponownym odczycie (plan, sekcja 2.2 — nie bajty zip)."""
from openpyxl import load_workbook

from zorza_sim.report.xlsx import feed_report


def _dump(xlsx_path):
    wb = load_workbook(xlsx_path)
    return [[cell.value for cell in row] for ws in wb.worksheets for row in ws.iter_rows()]


def test_determinizm(params, tmp_path):
    x1, m1 = feed_report(params, tmp_path / "a")
    x2, m2 = feed_report(params, tmp_path / "b")
    assert _dump(x1) == _dump(x2)
    assert m1.read_text(encoding="utf-8") == m2.read_text(encoding="utf-8")


def test_raport_zawiera_rekomendacje(params, tmp_path):
    _, md = feed_report(params, tmp_path)
    text = md.read_text(encoding="utf-8")
    assert "pole wybrane" in text
    assert "OK" in text
