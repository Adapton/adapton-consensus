"""Publish static redirects from the old Pages paths to Adapton Reports."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DESTINATION = "https://adapton.github.io/adapton-reports/"


def redirect(out, suffix=""):
    url = DESTINATION + suffix
    out.mkdir(parents=True, exist_ok=True)
    (out / "index.html").write_text(f"""<!doctype html>
<html lang="en"><head>
<meta charset="utf-8">
<title>Adapton implementation notes have moved</title>
<link rel="canonical" href="{url}">
<script>location.replace("{url}" + location.search + location.hash)</script>
<meta http-equiv="refresh" content="0;url={url}">
</head><body><a href="{url}">Continue to Adapton Reports</a></body></html>
""", encoding="utf-8")


if __name__ == "__main__":
    site = ROOT / "_site"
    redirect(site)
    redirect(site / "reports")
    for report in json.loads((ROOT / "reports/series.json").read_text()):
        number = f"{report['n']:03d}"
        redirect(site / "reports" / number, number + "/")
    (site / ".nojekyll").touch()
