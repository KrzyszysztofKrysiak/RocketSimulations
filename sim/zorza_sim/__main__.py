"""CLI: python -m zorza_sim <komenda> params/zorza-mk1.yaml [...]

Komendy:
  feed-report      raport ukladu zasilania (XLSX + MD)
  landing-json     dane dla zakladki SIMULATION
  port-sensitivity raport wrazliwosci portu
  params-view      widok parametrow ze statusami (JSON)
  params-set       wpisanie wartosci parametru niezamrozonego
  params-status    nadanie statusu parametrowi
  params-reset     skasowanie nadpisan
  cad-export       eksport kompletu rysunkow i modeli do CAD
  serve            lokalne API dla aplikacji desktopowej
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .params import Params, default_overrides_path, default_status_path
from .report.xlsx import feed_report


def _add_params_arg(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("params_path")
    parser.add_argument(
        "--overrides",
        default=None,
        help="plik nadpisan (domyslnie params/overrides.yaml, jesli istnieje)",
    )


def _load(args) -> Params:
    """Parametry z naniesionymi nadpisaniami aplikacji."""
    from .status import load_overrides

    path = Path(args.params_path)
    ov_path = Path(args.overrides) if getattr(args, "overrides", None) else default_overrides_path(path)
    overrides = load_overrides(ov_path)
    return Params.load(path, overrides=overrides, status_path=default_status_path(path))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="zorza_sim")
    sub = parser.add_subparsers(dest="cmd", required=True)

    fr = sub.add_parser("feed-report", help="raport ukladu zasilania (XLSX + MD)")
    _add_params_arg(fr)
    fr.add_argument("--out", default="release/out")

    lj = sub.add_parser("landing-json", help="dane dla zakladki SIMULATION landinga")
    _add_params_arg(lj)
    lj.add_argument("--repo", default=".")
    lj.add_argument("--out", default="public/data/sim")

    ps = sub.add_parser("port-sensitivity", help="raport wrazliwosci portu (Faza 2)")
    _add_params_arg(ps)
    ps.add_argument("--out", default="docs/Engineering-Reports/PORT_SENSITIVITY.md")

    pv = sub.add_parser("params-view", help="widok parametrow ze statusami (JSON)")
    _add_params_arg(pv)
    pv.add_argument("--out", default="-", help="'-' = stdout")

    pset = sub.add_parser("params-set", help="wpisanie wartosci parametru niezamrozonego")
    _add_params_arg(pset)
    pset.add_argument("path", help="sciezka kropkowana, np. oxidizer_tank.fill_mass_initial")
    pset.add_argument("value", help="wartosc Z JEDNOSTKA, np. '1.54 kg'")

    pst = sub.add_parser("params-status", help="nadanie statusu parametrowi")
    _add_params_arg(pst)
    pst.add_argument("path")
    pst.add_argument("status", help="FROZEN|DERIVED|CONFIRMED|PROPOSED|ASSUMED|TBD|UNKNOWN|INFO")
    pst.add_argument("--reason", required=True, help="uzasadnienie (obowiazkowe)")
    pst.add_argument("--unfreeze", action="store_true", help="zgoda na odmrozenie sprzetu")

    prs = sub.add_parser("params-reset", help="skasowanie nadpisan")
    _add_params_arg(prs)
    prs.add_argument("path", nargs="?", help="pusto = skasuj wszystkie")

    ce = sub.add_parser("cad-export", help="eksport kompletu rysunkow i modeli do CAD")
    _add_params_arg(ce)
    ce.add_argument("--out", default="release/cad")
    ce.add_argument("--formats", default="step,stl,dxf")

    sv = sub.add_parser("serve", help="lokalne API dla aplikacji desktopowej")
    _add_params_arg(sv)
    sv.add_argument("--port", type=int, default=8765)
    sv.add_argument("--repo", default=".")
    sv.add_argument("--static", default=None,
                    help="katalog ze zbudowanym interfejsem (paczka: resources/ui)")

    args = parser.parse_args(argv)

    if args.cmd == "feed-report":
        xlsx, md = feed_report(_load(args), args.out)
        print(f"zapisano: {xlsx}")
        print(f"zapisano: {md}")
        return 0

    if args.cmd == "landing-json":
        from .report.landing_json import write_dashboard

        path = write_dashboard(_load(args), args.repo, args.out)
        print(f"zapisano: {path}")
        return 0

    if args.cmd == "port-sensitivity":
        from .ballistics.port_sensitivity import report_md, sweep

        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(report_md(sweep(_load(args))), encoding="utf-8")
        print(f"zapisano: {out}")
        return 0

    if args.cmd == "params-view":
        payload = _params_payload(args)
        text = json.dumps(payload, ensure_ascii=False, indent=2)
        if args.out == "-":
            print(text)
        else:
            out = Path(args.out)
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_text(text, encoding="utf-8")
            print(f"zapisano: {out}")
        return 0

    if args.cmd == "params-set":
        return _cmd_params_set(args)

    if args.cmd == "params-status":
        return _cmd_params_status(args)

    if args.cmd == "params-reset":
        return _cmd_params_reset(args)

    if args.cmd == "cad-export":
        from .cadexport import export_all

        result = export_all(
            _load(args), args.out, formats=[f.strip() for f in args.formats.split(",") if f.strip()])
        for item in result["files"]:
            print(f"zapisano: {item['path']}")
        if result["skipped"]:
            print(f"pominieto (brak modelu): {', '.join(result['skipped'])}", file=sys.stderr)
        return 0

    if args.cmd == "serve":
        from .server import serve

        serve(args.params_path, repo=args.repo, port=args.port, static_dir=args.static)
        return 0

    return 2


# --- pomocnicze ----------------------------------------------------------------


def _params_payload(args) -> dict:
    """Widok parametrow: wartosci po nadpisaniach + statusy + slad nadpisan."""
    import yaml

    from .status import StatusRegistry, apply_overrides, load_overrides

    path = Path(args.params_path)
    base = yaml.safe_load(path.read_text(encoding="utf-8"))
    registry = StatusRegistry.load(default_status_path(path))
    ov_path = Path(args.overrides) if getattr(args, "overrides", None) else default_overrides_path(path)
    overrides = load_overrides(ov_path)
    effective = apply_overrides(base, overrides, registry) if overrides else base
    view = registry.as_view(effective)
    for row in view:
        row["overridden"] = row["path"] in overrides
        if row["overridden"]:
            from .status import get_path

            row["base_value"] = get_path(base, row["path"])
    return {
        "params_path": str(path),
        "overrides_path": str(ov_path),
        "overrides": overrides,
        "parameters": view,
        "legend": {
            "FROZEN": "sprzet wykonany/kupiony — nieedytowalne",
            "DERIVED": "wielkosc pochodna — liczy silnik, nieedytowalne",
            "CONFIRMED": "potwierdzona decyzja projektowa",
            "PROPOSED": "propozycja, decyzja otwarta",
            "ASSUMED": "zalozenie robocze",
            "TBD": "do ustalenia",
            "UNKNOWN": "jawnie nieznana, do zmierzenia",
            "INFO": "metadana, nie wielkosc inzynierska",
        },
    }


def _cmd_params_set(args) -> int:
    import yaml

    from .status import StatusRegistry, apply_overrides, load_overrides, save_overrides

    path = Path(args.params_path)
    base = yaml.safe_load(path.read_text(encoding="utf-8"))
    registry = StatusRegistry.load(default_status_path(path))
    ov_path = Path(args.overrides) if args.overrides else default_overrides_path(path)
    overrides = load_overrides(ov_path)
    kandydat = dict(overrides)
    kandydat[args.path] = args.value
    try:
        apply_overrides(base, kandydat, registry)   # waliduje zanim zapisze
    except Exception as exc:
        print(f"odrzucone: {exc}", file=sys.stderr)
        return 1
    save_overrides(ov_path, kandydat)
    entry = registry.get(args.path)
    print(f"{args.path} = {args.value}  [{entry.status.value}]  -> {ov_path}")
    return 0


def _cmd_params_status(args) -> int:
    from .status import StatusRegistry

    path = Path(args.params_path)
    status_path = default_status_path(path)
    registry = StatusRegistry.load(status_path)
    try:
        updated = registry.set_status(
            args.path, args.status, reason=args.reason, unfreeze=args.unfreeze)
    except Exception as exc:
        print(f"odrzucone: {exc}", file=sys.stderr)
        return 1
    registry.save(status_path)
    print(f"{args.path}: -> {updated.status.value}  ({updated.reason})")
    return 0


def _cmd_params_reset(args) -> int:
    from .status import load_overrides, save_overrides

    path = Path(args.params_path)
    ov_path = Path(args.overrides) if args.overrides else default_overrides_path(path)
    overrides = load_overrides(ov_path)
    if args.path:
        if args.path not in overrides:
            print(f"brak nadpisania dla {args.path}", file=sys.stderr)
            return 1
        overrides.pop(args.path)
    else:
        overrides = {}
    save_overrides(ov_path, overrides)
    print(f"nadpisania: {len(overrides)} -> {ov_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
