# Fight sound library

[Open the player](Listen.html) · [Browse only CC0](Listen.html#cc0) · [Yuki fight studies](References/Blooodyuki/Listening.md) · [Elderwick references](Listen.html#elderwick) · [CSV index](Catalog/Sounds.csv) · [JSON index](Catalog/Sounds.json)

This collection holds 1,335 distinct production effects in 35 banks and 38 reference soundtracks across two separate shelves. It contains existing recordings and published effects. No film was remixed.

## How to audition

Open **Listen.html** in Chrome or Edge. Keep the folders together. The local player does not need a server. Select a sound, use the waveform to seek, or loop a passage. Speed changes playback rate and pitch together. Preview level begins at 60%. The original file is unchanged.

Use the star to save a sound in this browser. **Save selection** exports the file paths, time range, speed, preview level, usage note and source URL to CSV. The player remembers one range per starred recording. Open [Yuki’s 119 bookmarks](References/Blooodyuki/Bookmarks.csv) or [Elderwick’s 42 bookmarks](References/Elderwicked/Bookmarks.csv) to see all the time ranges. **Copy path** gives the location for an editor. Use **Open file** if a browser lacks support for a particular format.

## Where to start

| Need | Try these searches |
|---|---|
| Light contact to finishing blow | `jab`, `medium punch`, `heavy punch`, `impact punch heavy`, `knock out` |
| Vanish, reappear or dash | `vanishing`, `teleport`, `kung fu swish`, `ninja`, `dimensional` |
| Draw, deflect, parry | `extract sword`, `katana`, `sword clash`, `block` |
| Charge, beam or barrage | `power up`, `retro charge`, `laser beam`, `force field`, `zap` |
| Environment reacting to a hit | `earthquake`, `crash`, `impact glass`, `dragon breath` |
| Elemental abilities | `lightning spell`, `ice spell`, `fire spell`, `wind spell`, `dark magic` |

## Sources and terms

| Collection | Indexed effects | Use |
|---|---:|---|
| [Kenney](Collections/Kenney/) | 360 | CC0 from five packs, including [Impact Sounds](https://kenney.nl/assets/impact-sounds). The publisher's two duplicate pairs remain in their original folders. |
| [OpenGameArt](Collections/OpenGameArt/Credits.md) | 286 | CC0 selections from 13 packs. See [150 Combat Sound Effects](https://opengameart.org/content/150-combat-sound-effects) for elemental attacks and [sword attacks and clashes](https://opengameart.org/content/20-sword-sound-effects-attacks-and-clashes) for blades. |
| [Elemental and RPG](Collections/Elemental/) | 444 | Six CC0 packs, including [80 RPG effects](https://opengameart.org/content/80-cc0-rpg-sfx) and [Ziph’s FM collection](https://opengameart.org/content/some-sounds-2). The FM names retain their numbers. Low, mid and bright describe measured spectral energy. |
| [Taira Komori · Fantasy](Collections/Fantasy/) and [Action](Collections/Action/) | 245 | Eleven local selections, including [fighting](https://taira-komori.net/attack01en.html), [samurai](https://taira-komori.net/jidaigeki01en.html), [magic](https://taira-komori.net/magic01en.html) and [anime motion](https://taira-komori.net/anime01.html). [Creator terms](https://taira-komori.net/welcome.html) allow editing and use within projects. Keep source files private. Do not redistribute or sell these as a bank. |
| [Blooodyuki](Listen.html#blooodyuki) | 30 separate references | [Listening guide](References/Blooodyuki/Listening.md) with source credits and CC0 searches. Private reference only. Reuse permission unverified. |
| [Elderwick](References/Elderwicked/) | 8 separate references | Audio credited to [@elderwicked](https://www.instagram.com/elderwicked/). No reuse grant verified. Treat as private listening references unless cleared. |

The catalog displays one action category per sound and indexes multiple tags. These are search aids. Each entry has a source link and a file checksum. [Checks](Catalog/Checks.json) and [duplicates](Catalog/Duplicates.json) record the count after comparing decoded audio at its native rate and channel layout. All indexed files decoded successfully. The original Komori file `swish1_1.mp3` has a seek-header warning. Some lossy sources decode with peaks over 0 dBFS, so allow headroom when editing.

## Elderwick listening map

Eight public posts appeared on 18 December 2026. I copied the AAC audio streams into stereo 44.1 kHz M4A files without re-encoding. The tracks total 97.15 seconds. The markers are listening guides and some share tails or include other sounds. Reel 4 includes a vocal sound near the end. Each original post credits the sound to Elderwick.

| Reel | Listening cue | Visual credit on post |
|---|---|---|
| [01](https://www.instagram.com/elderwicked/reel/Dgr7uvmBhew/) | [Metal, glints and a heavy surge](References/Elderwicked/01%20-%20Dgr7uvmBhew.m4a) | @halu_vfx |
| [02](https://www.instagram.com/elderwicked/reel/Dgp-G1KTYxr/) | [Chimes, punch and rippling finish](References/Elderwicked/02%20-%20Dgp-G1KTYxr.m4a) | @namutree_04 |
| [03](https://www.instagram.com/elderwicked/reel/Dgg3mWktkNF/) | [Fire throws and ignition](References/Elderwicked/03%20-%20Dgg3mWktkNF.m4a) | @cephalopodSalad |
| [04](https://www.instagram.com/elderwicked/reel/Dgb3TH4RwCa/) | [Sword draw, parries and finisher](References/Elderwicked/04%20-%20Dgb3TH4RwCa.m4a) | @3Kazo__ · @Aurezyn |
| [05](https://www.instagram.com/elderwicked/reel/DgaKbmxTtdS/) | [Air strikes and low explosion](References/Elderwicked/05%20-%20DgaKbmxTtdS.m4a) | @Shaw_wjl |
| [06](https://www.instagram.com/elderwicked/reel/Deq_UDrBucU/) | [Rapid barrage and glass](References/Elderwicked/06%20-%20Deq_UDrBucU.m4a) | @NaphatSuri87065 · @kungosAnimator |
| [07](https://www.instagram.com/elderwicked/reel/DeleofSRzqj/) | [Blade rush and close hits](References/Elderwicked/07%20-%20DeleofSRzqj.m4a) | @elevelen |
| [08](https://www.instagram.com/elderwicked/reel/DecEVfkTuMO/) | [Energy dive and bass pulse](References/Elderwicked/08%20-%20DecEVfkTuMO.m4a) | @PeidyDevy · Anime Guardians X |

## Maintaining the bank

The [indexer](Tools/catalog.py) runs with the existing Blender 4.2 Python environment and local audio libraries. Rebuild with `python -B Tools/catalog.py` from this folder using that interpreter. It reads each collection’s index, measures duration and peaks, generates waveform data and checks the Reel timestamps. Keep the individual source notices alongside the recordings. The catalog does not include extra ZIP copies in its counts.
