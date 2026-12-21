"""Build the offline source index from the 18 December 2026 scouting snapshot."""
import json
import shutil
from html import escape
from pathlib import Path
from PIL import Image

here = Path(__file__).resolve().parent
guide = here.parent
scout = guide.parent / "Scouting"
previews = guide / "Previews"
previews.mkdir(exist_ok=True)


def data(file):
    return json.loads((scout / file).read_text(encoding="utf-8-sig"))


accounts = {
    5557861053: "Ririho258", 7626035478: "UtahimeIoriOfficial",
    5684481828: "UraumeSukunaLeftHand", 10612633756: "meguna_89",
    10578914773: "MegumiFushiguroJJS1", 11697968465: "satorugojo42236",
    5805264543: "MergedBeast",
}
agito = data("Beasts/Candidates.json")["Merged Beast Agito"]
figure = agito["fullFigureAccessories"][0]
kit = agito["WhiteAshKit"]
catalog = {a["id"]: a for a in [figure] + kit["parts"]}
assets = {}
studio = {
    5557861053: ("R15", "Ijichi"), 7626035478: ("R15", "Utahime", "UtaRear"),
    124379706739677: ("", "Gakuganji"), 10248473645: ("", "BiwaFront"),
    17831030739: ("R6", "Hair"), 5684481828: ("R6", "Uraume"),
    16649794476: ("", "Maho", "MahoRear"), 10578914773: ("R15", "Megumi"),
    5805264543: ("R15", "Agito", "AgitoRear", "AgitoSide"),
    17251068038: ("", "Geto"), 11697968465: ("R6", "YoungGojo"),
    10612633756: ("R15", "DamagedMeguna"),
}
for _, *shots in studio.values():
    for shot in shots:
        path = scout / f"Studio/{shot}.jpg"
        shutil.copyfile(path, previews / path.name)
        assert path.read_bytes() == (previews / path.name).read_bytes()


def link(url, text, style=""):
    return f'<a class="{style}" href="{escape(url)}" target="_blank" rel="noopener noreferrer">{escape(str(text))}</a>'


def profile(i):
    return f"https://www.roblox.com/users/{i}/profile"


def source(i):
    if i in accounts:
        path = f"Users/{i}/Avatar.png" if i != 5805264543 else f"Beasts/{i}.png"
        return "Profile", path, profile(i), link(profile(i), "@" + accounts[i])
    if i in catalog:
        row = catalog[i]
        entry = next(x for x in data("Beasts/" + row["evidence"]) if x["id"] == i)
        assert row["creator"] == entry["creatorName"] and entry["creatorType"] == "Group"
        group = link("https://www.roblox.com/communities/" + str(entry["creatorTargetId"]), row["creator"])
        return "Catalog", "Beasts/" + row["preview"], row["url"], group
    record = data(f"Info/{i}.json")
    assert record["asset"]["id"] == i and record["creator"]["type"] == 1
    author = record["creator"]
    return "Creator Store", f"Store420/{i}.png", f"https://create.roblox.com/store/asset/{i}", link(profile(author["id"]), "@" + author["name"])


def photo(i, title):
    _, path, _, _ = source(i)
    copy = previews / f"{i}.png"
    shutil.copyfile(scout / path, copy)
    assert copy.read_bytes() == (scout / path).read_bytes()
    assets[i] = path
    # Compute CSS framing from the saved thumbnail's transparent margin. Never resample it.
    with Image.open(copy) as im:
        width, height = im.size
        left, top, right, bottom = im.getchannel("A").getbbox()
    max_w = 78 * width / (right - left)
    max_h = 88 * width / (bottom - top)
    cx, cy = 50 * (left + right) / width, 50 * (top + bottom) / height
    css = f"--w:{max_w:.3f}%;--h:{max_h:.3f}cqh;--x:-{cx:.3f}%;--y:-{cy:.3f}%"
    return f'''<a class="photo" href="Previews/{i}.png" aria-label="Inspect {escape(title)}" style="{css}">
    <img src="Previews/{i}.png" alt="{escape(title)} — Roblox preview" width="{width}" height="{height}">
    <span aria-hidden="true" class="zoom"><svg width="17" height="17" viewBox="0 0 18 18" fill="none" stroke="currentColor" stroke-width="1.5"><circle cx="7.5" cy="7.5" r="5.4"/><path d="m11.5 11.5 4.6 4.6M7.5 4.5v6M4.5 7.5h6"/></svg></span></a>'''


# Cue names and proposed timings are transcribed from the local P02 cue sheet.
opening = [
    (5557861053, "Ijichi", "A01", "00:00–00:05", "223.01, 08", "Barrier",
     "Side-parted hair, glasses and a dark suit fit his arrival.",
     "The avatar wears a jacket and red tie. The ritual close-up shows rolled white sleeves and a dark tie."),
    (7626035478, "Utahime", "A01", "00:00–00:05", "223.08–09", "Ritual",
     "The scar and crossed collar fit. The Studio rear view confirms the large white bow.",
     "The avatar wears red hakama. Check the wider sleeves, wrist bells and bare feet in the ritual panels."),
    (124379706739677, "Gakuganji", "A01", "00:00–00:05", "223.01, 09", "Musician",
     "The white robe and long beard fit. The red V-shaped guitar differs from the broad, dark lute on the roof.",
     "The listing reports one script. Keep it disabled. The separate biwa is an alternative."),
    (10248473645, "Biwa", "A01", "00:00–00:05", "223.01, 09", "Separate prop",
     "The pear-shaped body and side pegs bring this instrument closer to the one Gakuganji holds.",
     "The long neck and crescent inlays are stylized. The exact instrument remains open."),
    (17831030739, "Sukuna", "A02–F02", "00:05–04:30", "224.02", "Megumi as host",
     "The R6 model has Megumi’s dark hair, Sukuna’s markings, a light wrap and paired armbands.",
     "The wheel is already attached. It first appears over Sukuna in B08 at 01:57."),
    (5684481828, "Uraume", "A03", "00:10–00:15", "223.12–14", "Opposite roof",
     "A red streak breaks up the white bob. The black outer layer covers one shoulder.",
     "The rooftop panels show Uraume at a distance, leaving the robe details uncertain."),
]

later = [
    (16649794476, "Mahoraga", "B07", "01:49–01:57", "229.15", "Summon",
     "The preview shows the winged head, forearm blade and adaptation wheel together.",
     "Returns in C04–E03, 02:32–04:00. Confirm that the blade and wheel can move separately."),
    (10578914773, "Megumi", "B07", "01:49–01:57", "230.05", "Soul",
     "The spikes and high collar match Megumi’s silhouette beneath the wheel.",
     "The preview shows him standing alone. The panel shows him curled up, with a separate wheel overhead."),
    (101399687967330, "Rabbit Escape", "C05", "02:41–02:52", "233.06", "Swarm",
     "The preview shows a white swarm. Max Elephant’s water jet is a separate effect.",
     "The swarm loaded in Studio as one mesh, but its texture failed to load."),
    (5805264543, "Agito", "D01–D03", "02:52–03:22", "233.14, 234.06", "Merged beast",
     "This avatar has antlers, spiral eyes, a striped torso and feathered shoulders.",
     "Studio shows pointed black cloth at the waist. The snake-headed tail is missing. Agito falls at 03:17.5."),
    (17251068038, "Geto", "F01", "04:09–04:20", "236.01, 09", "Student",
     "Tied hair, a loose forelock, earrings and a dark school uniform fit the airport reunion.",
     "The preview has a neutral face. The reference opens on Geto smiling and waving."),
    (11697968465, "Young Gojo", "F01", "04:09–04:20", "236.01, 09", "Student",
     "Round tinted glasses, white spikes and the buttoned student uniform match the airport memory.",
     "This is the younger appearance. The adult fighter’s robe belongs to the opening."),
]

alternatives = [
    (10612633756, "Injured Sukuna", "E04 / F02", "04:00 / 04:20", "235.17–18", "Alternate profile",
     "The damaged face and torn clothing fit the aftermath.", "The gold wheel is still present. P02 destroys it in E03."),
    (129697913528039, "Uraume", "A03", "00:10–00:15", "223.12–14", "Alternate model",
     "A fuller black drape and folded pale collar distinguish this option.", "The white bob has a red patch at the side."),
    (17180798668, "Megumi", "B07", "01:49–01:57", "230.05", "Alternate model",
     "The navy uniform and fuller fringe differ from the charcoal avatar.", "The wheel is absent here too."),
    (136043158578265, "Agito figure", "D01–D03", "02:52–03:22", "233.14, 234.06", "Back accessory",
     "This full figure shows the curled serpent tail and rust-colored mane.", "AvatarVerse lists it as a back accessory. Model credit goes to Fantagood."),
]


def card(i, title, cue, time, ref, role, match, gap):
    kind, _, url, author = source(i)
    rig, *shots = studio.get(i, ("",))
    if rig:
        kind += " · " + rig
    flag = " urgent" if i in (124379706739677, 101399687967330) else ""
    return f'''<article class="card{flag}" id="source-{i}" data-shots="{' '.join(shots)}">
      {photo(i, title + " · " + role)}
      <div class="copy">
      <div class="cue"><b>{cue}</b><span>{time}</span></div>
      <header><h3>{title}</h3><span class="role">{role}</span></header>
      <p>{match}</p><p class="note">{gap}</p>
      <div class="ref">Ref. {ref}</div>
      <div class="source"><div class="credit">{author}</div>
      <div class="line"><span>{kind}</span>{link(url,i,"external")}</div></div>
      </div></article>'''


def part(row, label):
    i = row["id"]
    _, _, url, author = source(i)
    return f'''<article class="part" id="source-{i}">{photo(i,"Agito · " + label)}
       <div class="copy"><h3>{label}</h3><p>{row["type"]}</p><div class="source">{link(url,i,"external")}<span class="modal-only"> · {author}</span></div></div>
       </article>'''


def group(index, key, title, subtitle, rows):
    return f'''<section class="batch" id="{key}" aria-labelledby="title-{key}">
      <div class="chapter"><div><span class="number">{index}</span><h2 id="title-{key}">{title}</h2></div>
      <span class="range">{subtitle}</span></div>
      <div class="grid">{"".join(card(*r) for r in rows)}</div>'''


parts = "".join(part(x, n) for x, n in zip(kit["parts"], ["Head", "Torso", "Left arm", "Right arm", "Pants", "Tail"], strict=True))
whiteash = source(kit["parts"][0]["id"])[3]
base = link(kit["baseReferencedByCreator"], "Roblox Girl Torso", "external")
css = (here / "style.css").read_text(encoding="utf-8")
js = (here / "inspect.js").read_text(encoding="utf-8")

page = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="light"><title>P02 cast guide · Gojo vs Sukuna</title>
<style>{css}</style></head>
<body id="top">
<div class="wrap">
  <header class="mast">
    <div class="mastline"><span class="project"><b>P02</b> Gojo vs Sukuna</span><span class="date">18 December 2026</span></div>
    <div class="intro"><div><h1>Cast guide</h1><p>Roblox sources for the proposed <strong>04:30</strong> cut at <strong>24 fps</strong>.</p></div>
    <p class="instruction"><strong>Director review</strong> <span class="screen">Select a preview for a closer look and available Studio views. </span>IDs open Roblox. Profiles can change. All choices await approval.</p></div>
  </header>
  <nav aria-label="Guide chapters"><a href="#opening">Opening</a><a href="#later">Battle &amp; airport</a><a href="#options">Alternates</a><a href="#parts">Agito parts</a>
  <button type="button" id="print" hidden>Print guide</button></nav>
  <main>
    {group("01", "opening", "The rooftops", "A01–A03 · First appearances", opening)}
    </section>
    {group("02", "later", "Battle &amp; airport", "B07–F01 · First appearances", later)}
    </section>
    {group("03", "options", "Alternate sources", "Compare with the primary previews", alternatives)}
    <section id="parts" aria-labelledby="partsTitle"><h2 id="partsTitle">Agito accessories</h2>
    <p>{whiteash} lists six separate pieces for the {base} base. Their fit together is unverified.</p>
    <div class="parts">{parts}</div></section>
    <footer><p>References follow the P02 cue sheet and chapter panels. Saved previews show the scouting snapshot only.</p>
    <a href="#top">Back to top ↑</a></footer>
    </section>
  </main>
</div>
<dialog id="viewer" aria-label="Source inspector">
  <div class="bar"><strong>Source inspector</strong><button type="button" id="close" autofocus>Close ×</button></div>
  <div id="item" aria-live="polite"></div>
  <div class="bar"><button type="button" id="prev">← Previous</button><output id="counter"></output><button type="button" id="next">Next →</button></div>
</dialog>
<script>{js}</script></body></html>'''
assert len(assets) == 22
(guide / "index.html").write_text(page, encoding="utf-8")
print(f"Saved {len(assets)} verified preview copies and guide/index.html")
