> Archived reference. Original project paths, data and applications may be required. Apply the current brief and review status.

# Fight sound library

Open the player · Browse only CC0 · Yuki fight studies · Elderwick references · CSV index · JSON index

This collection holds 1,335 distinct production effects in 35 banks and 38 reference soundtracks across two separate shelves. It contains existing recordings and published effects. No film was remixed.

## How to audition

Open **Listen.html** in Chrome or Edge. Keep the folders together. The local player does not need a server. Select a sound, use the waveform to seek, or loop a passage. Speed changes playback rate and pitch together. Preview level begins at 60%. The original file is unchanged.

Use the star to save a sound in this browser. **Save selection** exports the file paths, time range, speed, preview level, usage note and source URL to CSV. The player remembers one range per starred recording. Open Yuki’s 119 bookmarks or Elderwick’s 42 bookmarks to see all the time ranges. **Copy path** gives the location for an editor. Use **Open file** if a browser lacks support for a particular format.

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
| Kenney | 360 | CC0 from five packs, including Impact Sounds. The publisher's two duplicate pairs remain in their original folders. |
| OpenGameArt | 286 | CC0 selections from 13 packs. See 150 Combat Sound Effects for elemental attacks and sword attacks and clashes for blades. |
| Elemental and RPG | 444 | Six CC0 packs, including 80 RPG effects and Ziph’s FM collection. The FM names retain their numbers. Low, mid and bright describe measured spectral energy. |
| Taira Komori · Fantasy and Action | 245 | Eleven local selections, including fighting, samurai, magic and anime motion. Creator terms allow editing and use within projects. Keep source files private. Do not redistribute or sell these as a bank. |
| Blooodyuki | 30 separate references | Listening guide with source credits and CC0 searches. Private reference only. Reuse permission unverified. |
| Elderwick | 8 separate references | Audio credited to @elderwicked. No reuse grant verified. Treat as private listening references unless cleared. |

The catalog displays one action category per sound and indexes multiple tags. These are search aids. Each entry has a source link and a file checksum. Checks and duplicates record the count after comparing decoded audio at its native rate and channel layout. All indexed files decoded successfully. The original Komori file `swish1_1.mp3` has a seek-header warning. Some lossy sources decode with peaks over 0 dBFS, so allow headroom when editing.

## Elderwick listening map

Eight public posts appeared on 18 December 2026. I copied the AAC audio streams into stereo 44.1 kHz M4A files without re-encoding. The tracks total 97.15 seconds. The markers are listening guides and some share tails or include other sounds. Reel 4 includes a vocal sound near the end. Each original post credits the sound to Elderwick.

| Reel | Listening cue | Visual credit on post |
|---|---|---|
| 01 | Metal, glints and a heavy surge | @halu_vfx |
| 02 | Chimes, punch and rippling finish | @namutree_04 |
| 03 | Fire throws and ignition | @cephalopodSalad |
| 04 | Sword draw, parries and finisher | @3Kazo__ · @Aurezyn |
| 05 | Air strikes and low explosion | @Shaw_wjl |
| 06 | Rapid barrage and glass | @NaphatSuri87065 · @kungosAnimator |
| 07 | Blade rush and close hits | @elevelen |
| 08 | Energy dive and bass pulse | @PeidyDevy · Anime Guardians X |

## Maintaining the bank

The indexer runs with the existing Blender 4.2 Python environment and local audio libraries. Rebuild with `python -B Tools/catalog.py` from this folder using that interpreter. It reads each collection’s index, measures duration and peaks, generates waveform data and checks the Reel timestamps. Keep the individual source notices alongside the recordings. The catalog does not include extra ZIP copies in its counts.
