"""Convertit report/note_projet.md en PDF (A4) : Markdown -> HTML (mistune) -> PDF (Microsoft Edge sans interface).

Utilisation, depuis la racine du dépôt, venv activé :
    python report/convertir_pdf.py
Aucune dépendance en plus : mistune est installé avec jupyter (nbconvert). Sous Mac/Linux, donner le chemin
de Chrome ou Chromium avec --browser.
"""
import argparse
import re
import subprocess
from pathlib import Path

import mistune

REPORT_DIR = Path(__file__).resolve().parent
EDGE_PATHS = [Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
              Path(r"C:\Program Files\Microsoft\Edge\Application\msedge.exe")]
CSS = """body{font-family:Calibri,Arial,sans-serif;font-size:10.5pt;line-height:1.35;margin:0 6mm;color:#191919}
h1{font-size:14pt;margin:14px 0 6px}h2{font-size:12pt;margin:10px 0 4px}
table{border-collapse:collapse;font-size:8.5pt;margin:6px 0}th,td{border:1px solid #bbb;padding:2px 5px}th{background:#f2f2f2}
blockquote{margin:4px 16px;color:#444}img{max-width:85%;display:block;margin:6px auto}
.title{text-align:center;font-size:18pt;font-weight:bold}.sub{text-align:center;color:#666;margin-bottom:12px}
@page{size:A4;margin:16mm 14mm}"""


def markdown_to_html(md_path: Path) -> str:
    """Page HTML autonome : en-tête (titre, sous-titre, auteurs) puis corps de la note."""
    _, meta, body = md_path.read_text(encoding="utf-8").split("---", 2)
    field = lambda key: re.search(rf'{key}: "(.*)"', meta).group(1)
    return (f"<!DOCTYPE html><html lang='fr'><head><meta charset='utf-8'><style>{CSS}</style></head><body>"
            f"<div class='title'>{field('title')}</div><div class='sub'>{field('subtitle')}<br>{field('author')}</div>"
            f"{mistune.html(body)}</body></html>")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--browser", help="chemin de msedge, chrome ou chromium")
    args = parser.parse_args()
    browser = Path(args.browser) if args.browser else next((p for p in EDGE_PATHS if p.exists()), None)
    if browser is None:
        raise SystemExit("Navigateur introuvable : passer --browser <chemin de Chrome ou Edge>.")

    html_path, pdf_path = REPORT_DIR / "note_projet.html", REPORT_DIR / "note_projet.pdf"
    html_path.write_text(markdown_to_html(REPORT_DIR / "note_projet.md"), encoding="utf-8")
    profile = REPORT_DIR / ".navigateur_temp"
    subprocess.run([str(browser), "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--user-data-dir={profile}", f"--print-to-pdf={pdf_path}", html_path.as_uri()], check=True)
    n_pages = len(re.findall(rb"/Type\s*/Page[^s]", pdf_path.read_bytes()))
    print(f"{pdf_path.relative_to(REPORT_DIR.parent).as_posix()} : {n_pages} pages")


if __name__ == "__main__":
    main()
