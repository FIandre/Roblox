"""Render a portable, offline comparison of map views and local model previews."""
from html import escape
import os
from pathlib import Path, PureWindowsPath
from urllib.parse import quote, urlsplit


def _local(value: str, root: Path, output_dir: Path, image=False) -> str:
    # Reject drive paths, alternate streams and network shares before probing the disk.
    path = PureWindowsPath(value)
    if not value or path.anchor or ":" in value or ".." in path.parts:
        return ""
    try:
        file = (root / Path(*path.parts)).resolve(strict=True)
        if not file.is_relative_to(root) or not file.is_file():
            return ""
        if image and file.suffix.lower() not in {".jpg", ".jpeg", ".png", ".webp"}:
            return ""
        return quote(Path(os.path.relpath(file, output_dir)).as_posix(), safe="/")
    except (OSError, ValueError, RuntimeError):
        return ""


def _https(value: str) -> bool:
    if not value.lower().startswith("https://") or "\\" in value or any(
        c.isspace() or ord(c) < 32 or ord(c) == 127 for c in value
    ):
        return False
    try:
        url = urlsplit(value)
        return bool(url.hostname and url.username is None and url.port != 0)
    except ValueError:
        return False


_CSS = """
*{box-sizing:border-box}
body{margin:0;background:#f1f3f5;color:#162639;font:16px/1.5 system-ui,sans-serif;overflow-wrap:anywhere}
main,header>div{max-width:1080px;margin:auto;padding:26px 4%}
header{background:#12283c;color:white;border-top:5px solid #63d5c1}
header small{color:#8de2d1}small,b{font:bold .76rem/1.5 system-ui;letter-spacing:.08em;text-transform:uppercase}
h1,h2,p,figure,dl,dd{margin:0}h1{font-size:clamp(1.7rem,4vw,2.7rem);margin:.2em 0}header p{color:#c7dae7}
article{background:white;border:1px solid #ced9df;border-radius:14px;margin-bottom:26px;overflow:hidden;box-shadow:0 4px 14px #12283c08}
.head,section,details{padding:18px 22px}.head{display:flex;align-items:center;justify-content:space-between;gap:12px}
.head small,b,dt{color:#496176}h2{font-size:1.25rem}
strong{padding:5px 12px;font-size:.8rem;letter-spacing:.06em;border-radius:18px}
.hold{color:#81400c;background:#ffeed3}.reuse{color:#07594e;background:#d8f6ed}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:2px}figure,.pair>div{min-width:0}
figcaption{font-size:.91rem;padding:10px 20px;background:#edf1f5}figcaption b{display:block}
.view{height:clamp(180px,31vw,345px);display:grid;grid-template:100% / 100%;place-items:center;background:#142234;color:#c2d0dc}
.view a,.view img{width:100%;height:100%;min-height:0;display:block;object-fit:contain}
.view span{text-align:center;padding:14px;font-size:.9rem}
section.pair{gap:24px}section p{white-space:pre-line}
.review{margin:0 22px 16px;padding:13px 18px;border-radius:6px}.review b{color:inherit}
details{border-top:1px solid #e2e9ec}summary{cursor:pointer;font-weight:600}
dl{display:grid;grid-template-columns:27% 1fr;gap:7px 18px;font-size:.92rem;margin-top:14px}
dt{font-weight:600}dd{white-space:pre-line}a{color:#066b7b;text-underline-offset:3px}
@media(max-width:580px){section.pair,dl{grid-template-columns:1fr;gap:6px}.head,section,details{padding:14px}
.review{margin:0 14px 14px}figcaption{padding:8px}dt{margin-top:6px}.head small{font-size:.69rem}}
@media print{article{break-inside:avoid;box-shadow:none}.view{height:180px}}
"""


def render_board(title: str, rows: list[dict], root: Path, output_dir: Path) -> str:
    """Return HTML only. Decisions are supplied by the review workflow."""
    root, output_dir = root.resolve(), output_dir.resolve()

    def link(value):
        href = value if _https(value) else _local(value, root, output_dir)
        if not href:
            return escape(value)
        return f'<a href="{escape(href)}" target="_blank" rel="noopener noreferrer">{escape(value)}</a>'

    def view(label, caption, path):
        src = _local(path, root, output_dir, image=True)
        if src:
            image = (f'<a href="{src}" target="_blank" rel="noopener noreferrer">'
                     f'<img src="{src}" alt="{label} · {escape(caption)}" loading="lazy"></a>')
        else:
            image = '<span>No local image available</span>'
        return (f'<figure><div class="view">{image}</div>'
                f'<figcaption><b>{label}</b>{escape(caption)}</figcaption></figure>')

    def fields(row, labels):
        return "".join(f"<dt>{label}</dt><dd>{link(row[key]) if key in links else escape(row[key])}</dd>"
                       for key, label in labels if row.get(key))

    links = {"Source_path_or_listing", "Reference_URL_and_time", "Other_views", "Usage_terms_and_link", "Companion_files"}
    placement = [("Landmark_and_facing", "Landmark and facing"), ("Distinct_placements", "Placements"),
                 ("Scale_estimate_and_basis", "Scale and basis"), ("Intended_use", "Intended use")]
    evidence = [("Reference_URL_and_time", "Map reference"), ("Reference_frame", "Reference still"),
                ("Other_views", "Other views"), ("Visible_design", "Visible design"), ("Unknowns", "Unknowns"),
                ("Source_path_or_listing", "Model source"), ("Selector", "Object or collection"),
                ("Companion_files", "Dependencies"), ("Preview_inspected", "Candidate preview"),
                ("Creator_and_uploader", "Credits"), ("Usage_terms_and_link", "Usage terms"),
                ("Availability", "Availability"), ("Engine_test", "Engine test"), ("Review_key", "Review key")]
    reuse = sum(row.get("Decision") == "REUSE" for row in rows)
    count = "1 candidate" if len(rows) == 1 else f"{len(rows)} candidates"
    result = [f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src 'self' file:; style-src 'unsafe-inline'; base-uri 'none'">
<title>{escape(title)} · World Builder</title><style>{_CSS}</style></head><body>
<header><div><small>World Builder &nbsp; / &nbsp; Model comparison</small><h1>{escape(title)}</h1>
<p>{count} &nbsp; · &nbsp; {reuse} for reuse &nbsp; · &nbsp; {len(rows)-reuse} on hold</p></div></header><main>"""]
    if not rows:
        result.append("<p>No items have been recorded for this map.</p>")
    for row in rows:
        def text(key, default=""):
            return escape(row.get(key) or default)

        decision, style = ("REUSE", "reuse") if row.get("Decision") == "REUSE" else ("HOLD", "hold")
        reference = view("Map view", row.get("Screen_position") or "Position unknown", row.get("Reference_frame", ""))
        model = view("Model", row.get("Candidate") or "No candidate selected", row.get("Preview_inspected", ""))
        layout, sources = fields(row, placement), fields(row, evidence)
        result.append(f"""
<article><div class="head"><div><small>{text("Item_ID")} &nbsp; / &nbsp; {text("Area","Area unknown")}</small>
<h2>{text("Item_name", "Unidentified item")}</h2></div><strong class="{style}">{decision}</strong></div>
<div class="pair">{reference}{model}</div>
<section class="pair"><div><b>Match</b><p>{text("Match","No match recorded")}</p></div>
<div><b>Differences</b><p>{text("Differences","No comparison recorded")}</p></div></section>
<div class="review {style}"><b>{text("Reviewer","Awaiting review")}</b>
<p>{text("Reason_or_owner_question","No review notes supplied")}</p></div>
<details open><summary>Placement</summary><dl>{layout or "<dt>Unknown</dt>"}</dl></details>
<details open><summary>Sources and checks</summary><dl>{sources or "<dt>Unknown</dt>"}</dl></details></article>""")
    return "".join(result) + "</main></body></html>"
