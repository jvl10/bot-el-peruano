#!/usr/bin/env python3
"""Bot para descargar el boletín oficial de El Peruano."""
from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from html import unescape
from pathlib import Path
from urllib.parse import urljoin, urlparse
from urllib.request import Request, urlopen

BASE_URL = "https://diariooficial.elperuano.pe/boletinoficial"
USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
)


class DownloadError(RuntimeError):
    """Error controlado de descarga."""


def get_yesterday_lima() -> dt.date:
    try:
        from zoneinfo import ZoneInfo

        now_lima = dt.datetime.now(ZoneInfo("America/Lima"))
    except Exception:
        now_lima = dt.datetime.now()
    return (now_lima - dt.timedelta(days=1)).date()


def candidate_date_strings(target_date: dt.date) -> list[str]:
    return [
        target_date.strftime("%d/%m/%Y"),
        target_date.strftime("%d-%m-%Y"),
        target_date.strftime("%Y-%m-%d"),
        target_date.strftime("%d%m%Y"),
    ]


def fetch_html(url: str) -> str:
    req = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(req, timeout=30) as response:
        raw = response.read()
    return raw.decode("utf-8", errors="ignore")


def extract_links(html: str, base_url: str) -> list[str]:
    hrefs = re.findall(r"href\s*=\s*['\"]([^'\"]+)['\"]", html, flags=re.IGNORECASE)
    urls: list[str] = []
    for href in hrefs:
        href = unescape(href.strip())
        if not href or href.startswith("javascript:"):
            continue
        full = urljoin(base_url, href)
        if full.startswith("http"):
            urls.append(full)
    return urls


def is_likely_pdf(url: str) -> bool:
    parsed = urlparse(url)
    target = f"{parsed.path}?{parsed.query}".lower()
    return ".pdf" in target or "pdf" in target or "descarga" in target or "download" in target


def score_url(url: str, target_date: dt.date) -> int:
    score = 0
    low = url.lower()
    if ".pdf" in low:
        score += 8
    if "boletin" in low or "bolet" in low:
        score += 5
    if "elperuano" in low:
        score += 3

    for token in candidate_date_strings(target_date):
        if token.lower() in low:
            score += 8

    return score


def find_best_candidate(links: list[str], target_date: dt.date) -> str | None:
    filtered = [u for u in links if is_likely_pdf(u)]
    if not filtered:
        filtered = links
    if not filtered:
        return None

    ranked = sorted(filtered, key=lambda u: score_url(u, target_date), reverse=True)
    return ranked[0]


def download_file(url: str, output_path: Path) -> None:
    req = Request(url, headers={"User-Agent": USER_AGENT})
    with urlopen(req, timeout=60) as response:
        body = response.read()
        content_type = response.headers.get("Content-Type", "")

    if len(body) < 500:
        # muchas páginas de error vienen cortas, lo tratamos como fallo.
        raise DownloadError("La respuesta fue demasiado corta; probablemente no es el PDF")

    if "pdf" not in content_type.lower() and not output_path.suffix.lower() == ".pdf":
        output_path = output_path.with_suffix(".pdf")

    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_bytes(body)


def infer_filename(url: str, target_date: dt.date) -> str:
    parsed = urlparse(url)
    tail = Path(parsed.path).name
    if tail and "." in tail:
        name = tail
    else:
        name = f"boletin-el-peruano-{target_date.isoformat()}.pdf"
    if not name.lower().endswith(".pdf"):
        name += ".pdf"
    return name


def run(target_date: dt.date, output_dir: Path) -> Path:
    html = fetch_html(BASE_URL)
    links = extract_links(html, BASE_URL)

    best = find_best_candidate(links, target_date)
    if not best:
        raise DownloadError("No encontré enlaces candidatos en la página del boletín")

    filename = infer_filename(best, target_date)
    destination = output_dir / filename
    download_file(best, destination)
    return destination


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Descarga el boletín oficial de El Peruano (por defecto: ayer en hora de Lima)."
    )
    parser.add_argument(
        "--date",
        help="Fecha objetivo en formato YYYY-MM-DD. Si se omite, usa ayer.",
    )
    parser.add_argument(
        "--output-dir",
        default="descargas",
        help="Carpeta de salida para el PDF descargado.",
    )
    return parser


def parse_date(raw: str | None) -> dt.date:
    if not raw:
        return get_yesterday_lima()
    try:
        return dt.date.fromisoformat(raw)
    except ValueError as exc:
        raise DownloadError("Fecha inválida. Usa formato YYYY-MM-DD") from exc


def main() -> int:
    args = build_parser().parse_args()
    try:
        target_date = parse_date(args.date)
        output = run(target_date, Path(args.output_dir))
    except Exception as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    print(f"[OK] Archivo descargado: {output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
