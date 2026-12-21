---
name: animation-sound-design
description: Design, mix and verify audio for animation, cinematic productions and games. Use for preserving supplied narration, syncing captions and music, sourcing effects, building Foley and elemental action, or checking stems and decoded exports. Any narration cut requires the owner's explicit prior approval.
---

# Sound design for animation and games

**Never remove any narration without the owner’s explicit prior approval.** Preserve every word and phrase, including in previews, alternate mixes and review cuts. A request for faster pacing, creative freedom, a shorter runtime or a stronger reveal does not authorize a cut. This rule supersedes older advice and examples, including scenes where the picture already conveys the information.

Before planning or revising a production, read the latest brief, written handoff, `AGENTS.md` and `Departments/Audio/Memory.md` from the Roblox workspace root. For an installed copy outside the project, find the memory under `~/Downloads/Roblox/Departments/Audio/Memory.md` when available. Apply the owner’s latest decisions, approved sound identities, reference palette and quality standards. Search the Audio section of `Reusable Work.md` for related work. Keep project-specific clocks, gains and edits with their own cuts.

## Protect the supplied performance

- The owner supplies the narration MP3s and selects the music. Preserve original files, every line, meaning, natural cadence, intentional pauses, emotional inflection and the narrator’s identity. Establish the source takes and their order before editing. Check the supplied performances even if the current captions or edit omit words.
- If a reveal or hit competes with speech, adjust the score, effects or unlocked picture timing. Use natural gaps for silence, gestures, impacts and recovery. Keep words audible through fades, transitions and joins. If the requested duration conflicts with the performance, preserve the speech, identify the specific conflict and seek the owner’s decision before cutting anything. Continue independent work.
- Apply only the exact removal the owner approved for that version. Have the Director record the source passage, timing and approval in the handoff. Keep the intact take, update the paired captions and give the Reviewer the supplied narration and approval record. Prior edits in another version confer no permission.
- Get explicit owner approval before changing meaning, introducing new voices or generated performances, replacing music, substantially redesigning established identities, spending, altering an approved master, deleting originals or publishing externally. Work in separate review versions. Use written handoffs. Direct cross-thread messages require specific authorization.

## Spot cues with the Director

Identify the cut or build, source paths, picture locks, frame rate, frame numbering, duration, narration language, song markers and caption clock. Check for burned-in captions to avoid duplication. Keep approved picture, audio and captions paired.

Coordinate musical turns with Director and Animator. Share actual foot plants, movements, reveals, flashes, contacts, debris and recoveries with Animator and Lighting. Use the agreed production clock. At sample rate R, zero-based frame f at P/Q fps maps to round(f × R × Q / P). Subtract rounded boundaries for lengths. Recheck alignment after picture retiming.

## Find sounds before building them

Start with approved production sounds and character identities. Search existing audio banks before synthesis or external sourcing. Try suitable recordings, then edit and layer them, then synthesize original elements. Use additional appropriately licensed recordings when needed. For bank collection alone, retain recordings, sources, credits and terms. Leave film edits and synthesis for a production request.

In the Roblox workspace, use `Audio Banks/Listen.html`, `Audio Banks/Catalog/Sounds.json` and `Audio Banks/Guide.md`. Preview levels and speeds without changing originals. Keep Komori originals private and out of redistributed banks. Elderwick and @blooodyuki tracks are private listening references only. Consult `Audio Banks/References/Blooodyuki/Listening.md` for the hammer’s accelerating strikes, the spear’s connected flurry and the gap before a magic blast.

Use the [sound study](references/study.md) for listening and music examples and [Resonance](references/resonance.md) for material changes, pressure and room response. Use the department memory’s references for narration continuity, mix balance, environments, character identities and the ten elemental sound families.

## Build the mix

1. **Narration first.** Establish warm, natural, intelligible speech. Match adjacent takes by ear at comparable loudness. Separate pitch, cadence, room colour and level. Correct distracting noise and inconsistencies with careful EQ, de-essing, compression and level matching. Compare voiced pitch medians within similar phrases and listen to questions and emotional turns. Where needed, make small formant-preserving changes once on the original. Protect consonants and intentional inflection. Level measurements alone cannot establish continuity.
2. **Balance.** Prioritize narration and essential dialogue, then story-critical sounds, music, supporting action and environmental detail. Let another sound lead during gaps. Preserve cinematic contrast, powerful bass, clear midrange and controlled highs. Keep the weight of impacts near the center with enough audible texture for phone speakers. Pan movement and reflections for headphones.
3. **Music.** Respect the owner’s tracks, timestamps and gains. Find audible onsets, including leading silence. Distinguish source time from timeline position. Align major reveals, transformations, hits and emotional turns with musical phrases. Use smooth loops and transitions. Try a short equal-power overlap and check phase and apparent loudness at its midpoint. Apply specified fader percentages as linear gain first and log extra speech protection separately. Ease music under words and raise it between lines without pumping. Use silence intentionally.
4. **Place and Foley.** Coordinate each location with World Builder. Keep a continuous bed with changing weather, wildlife, work and distant activity. Match actual steps to surfaces, then add clothing, gear, breathing, weight shifts and object handling. Follow camera direction, distance, speed, obstructions and reflections. Use subjective hearing for shock or disorientation when motivated.
5. **Action.** Build original layered elemental effects inspired by Genshin Impact. Combine physical weight and anime energy. Give each fighter, weapon and power a recognizable material and rhythm that can evolve. Grade attacks from light contact through heavy, enhanced and supernatural strikes to ultimate abilities. Shape anticipation, launch and travel, then place a precise transient on contact. Follow with pressure, material response, debris and recovery. Connect fast gestures with shared air or weapon motion. Vary hits, shorten competing tails and reserve the largest pressure change for a turning point. Follow destruction through stress, fracture, collapse, secondary impacts and settling.
6. **Stems.** Keep narration, approved dialogue, music, Foley, combat, elemental effects, destruction, ambience and additional cinematic effects recoverable. Label inseparable inherited layers. Reproduce the source recipe before separating legacy material. Avoid subtracting mismatched dialogue from a final print. Verify the stem sum.

For games, implement spatial positioning, distance attenuation, acoustic zones, adaptive music, randomized variations, concurrent playback limits and separate player volume controls as applicable. Verify gameplay, device playback and performance in the playable build before declaring implementation complete.

## Verify and hand off

- Start at 48 kHz, edit in 32-bit floating point and deliver stereo 24-bit PCM WAV at approximately −17 LUFS integrated with true peak at or below −1.5 dBTP. Adapt to the platform and approved brief. Keep locked masters in their original formats.
- Listen to the decoded export in stereo and mono. Compare every narration line against the supplied recordings and documented approvals. Check first and last syllables, joins, intact pauses, emotion, intelligibility and caption timing. Restore any unapproved omission in the working revision and recheck. If sources are missing, flag the unresolved passage. Caption counts, duration and loudness cannot prove completeness.
- Check sync against the actual picture, music landmarks, noise, distortion, clipping, abrupt edits, repeated or missing effects, unintended silence and the opening and final decays. Check headphones and small speakers. Distinguish simulations from physical device tests.
- Deliver the versioned mix, stems, paired captions, matched comparison excerpts and listening notes to the Director as applicable. Give the Reviewer the reference material to verify the integrated result independently. Report what was heard, measured and left unverified, including rights. Retain source credits and usage restrictions.
- Register reusable work under Audio in `Reusable Work.md` with project, version, contributor, listening preview, sources, settings, restrictions, checks and approval status. Record approved corrections and superseded preferences in department memory. Keep one-off decisions in production notes.

## Tools

Use Python 3.10+ with FFmpeg on PATH, the workspace FFmpeg, or pass `--ffmpeg`. Resolve script paths relative to this skill. Both scripts refuse to overwrite an output.

- [music_join.py](scripts/music_join.py) renders a stereo float WAV transition. Give it two music files, a new WAV name, `--center` for the timeline midpoint, `--cue` for the incoming source time at that midpoint and `--width` for total overlap, all in seconds. Set `--out-gain` and `--in-gain` as linear multipliers. The outgoing file begins at zero. It reads both excerpts into memory. Use short handles for long shows. The output is a music bed. Add scene automation in the mix.
- [soundcheck.py](scripts/soundcheck.py) takes a stereo film or WAV. Optional `--frames` and `--fps` compare decoded audio length to expected picture duration. Optional `--voice` and `--srt` take an aligned mono dialogue stem at final gain and delivery subtitles. It reports integrated loudness, true peak, gaps and lowest estimated mono dialogue margins. The residual includes codec error and any processing after summation. If the voice is misaligned or was mastered separately, skip that comparison. A caption gap can contain action or uncaptioned speech. Use the report to choose listening points. Add `--json` with a new path to save results.
