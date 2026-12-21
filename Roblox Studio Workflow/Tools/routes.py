"""One owner-relevant decision at a time. Topic names describe lookups, never scene labels."""
import re

REF = "roblox-production-archive/references/"
KIT = REF + "Toolkit/"
FILM = KIT + "r6-film-director/"
R6 = KIT + "roblox-animation-direction/"
SOUND = KIT + "animation-sound-design/"
STUDY = "Roblox/r6-film-director/"
LOOK = "Roblox/roblox-animation-direction/assets/"
RESCUE = FILM + "references/rescue-flow.md"
LIGHT = R6 + "references/genshin-lighting.md"

# Guide and section, role and memory section, original helper, optional matching media, cue.
TOPICS = {
    "assets": (KIT+"asset-manager/WORKFLOW.md", "Before a build", "Asset Manager", "Source selection",
               KIT+"asset-manager/manage.py", None, "Verify real Roblox UGC first. Hold unmatched sources."),
    "cast": ("import-chara/SKILL.md", "Import Chara", "Asset Manager", "Visual and technical standards",
             "import-chara/scripts/check_obj.py", None, "Compare the actual imported appearance to the exact Studio source."),
    "world": (KIT+"world-builder/Guide.md", "Find and review", "World Builder", "3. World design standards",
              KIT+"world-builder/scripts/board.py", None, "Match each approved location to the script."),
    "camera": (RESCUE, "Build one legible camera move", "Director", "Camera principles",
               R6+"scripts/three/lens.js", STUDY+"assets/rescue-flow.mp4",
               "Rescue Flow study at 18.70 s. Track the continuous rescue. Owner records 7812, 7881, 7887."),
    "motion": ("humanoid-motion/references/mechanics.md", "Put the weight somewhere", "Animator",
               "03. R6 character preservation", "humanoid-motion/scripts/check_motion.py",
               LOOK+"R6 Motion Study.mp4", "48 frames at 30 fps. Head lead, reaction and arm follow-through."),
    "pacing": (FILM+"references/pacing.md", "Apply it to a new scene", "Director", "Camera principles",
               FILM+"scripts/action_scan.py", STUDY+"references/duel.mp4", "Butterfly Storm timing. Transfer rhythm only."),
    "fight": (RESCUE, "Make each contact change the scene", "Animator", "08. Combat choreography and weapons",
              FILM+"scripts/action_scan.py", STUDY+"references/duel.mp4",
              "Only the owner-directed exchange. Watch anticipation, contact and recovery."),
    "aerial": (FILM+"references/aerial-combat.md", "Stage the exchange", "Animator", "10. Flight and aerial combat",
               FILM+"scripts/flight_timing.py", STUDY+"assets/counterflight.mp4",
               "Rapid flashes. Counterflight f45–59 is a timing test. The four original Reels are linked, not embedded. Owner records 9508, 9518."),
    "lighting": (LIGHT, "Shape the shot", "Lighting", "5. Cel shading and realism",
                 R6+"scripts/check_scene.py", LOOK+"red-tide-daylight.jpg",
                 "Use the right-hand study for light separation. Owner records 7726, 7733."),
    "effects": (RESCUE, "Light the decision", "Lighting", "8. Combat visual effects",
                R6+"scripts/three/effects.js", LOOK+"red-tide-effects.jpg", "Compare the lower view. Keep the response readable."),
    "finish": (LIGHT, "Finish the outlines", "Lighting", "9. Cinematic finishing",
               R6+"assets/soft-lines.ffgraph", LOOK+"soft-lines.png", "Right-hand finish once on clean picture, then sharp text."),
    "audio": (SOUND+"Guide.md", "Protect the supplied performance", "Audio", "Narration comes first",
              SOUND+"scripts/soundcheck.py", None, "Read the full Audio memory before timing. Preserve every word."),
    "music": (SOUND+"Guide.md", "Build the mix", "Audio", "Music and emotional storytelling",
              SOUND+"scripts/music_join.py", None, "Use current soundtrack and approvals only."),
    "review": (REF+"Departments/Director/Production Standards.md", "Before polish", "Reviewer", "2. Owner preferences",
               R6+"scripts/review.mjs", None, "Review evidence independently. Old reviewer sessions stay closed."),
    "mesh": (KIT+"game-asset-workflow/Guide.md", "Prove the result", "Asset Manager", "Visual and technical standards",
             KIT+"game-asset-workflow/scripts/audit.py", None, "Inspect the existing asset without redesign."),
    "blender": (KIT+"blender-asset-library/Guide.md", "Check the handoff", "Asset Manager", "Visual and technical standards",
                "import-chara/scripts/check_blend.py", None, "Inspect an authorized file separately from the live scene."),
}


def section(data, heading):
    body = data.decode("utf-8-sig").replace("\r\n", "\n")
    parts = re.split(r"^#{1,6} (.+)$", body, flags=re.M)
    for title, text in zip(parts[1::2], parts[2::2]):
        if title.strip() == heading:
            value = " ".join(text.split())
            if len(value) <= 560:
                return value
            stop = value.rfind(". ", 160, 560)
            return value[:stop+1] if stop > 0 else value[:558].rsplit(" ", 1)[0]+" …"
    raise ValueError(f"Section not found: {heading}")


def topic(name, archive, z, args):
    guide, title, role, heading, tool, clip, cue = TOPICS[name]
    memory = REF + "Departments/" + role + "/Memory.md"

    def selected(path):
        data = archive.portable(path)
        if z:
            original = archive.verified(z, "Skills/" + path, 4 * archive.MIB)
            if original != data:
                raise ValueError(f"Library copy differs from verified master: {path}")
            return original
        return data

    print("Current brief and owner workflow take priority over historical examples.")
    for kind, path, title in [("Guide", guide, title), ("Memory", memory, heading)]:
        print(f"{kind} · Library/{path} · {title}\n{section(selected(path), title)}")
    print(f"Original helper · Library/{tool} · {len(selected(tool))} bytes, not executed")
    print(cue)
    if clip:
        print("Reference ·", clip)
        if not z:
            print("Private media unavailable. Use the local written study only.")
        elif not args.notes_only:
            archive.media(z, clip, args.out)
