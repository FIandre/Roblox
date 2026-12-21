# Flashpoint 20 · I Will Survive

[1080p movie](Gojo%20vs%20Sukuna%20-%20Flashpoint%2020.mp4) · [Phone movie](Flashpoint%2020%20-%20Phone.mp4) · [English captions](Flashpoint%2020%20-%20English.srt) · [Mix](Audio/mix.wav) · [Compare 19 then 20](Audio/Compare%2019%20then%2020.wav)

Local music revision of [Flashpoint 19](../Flashpoint%2019/Film%20notes.md). Demi Lovato’s *I Will Survive (from The Angry Birds Movie)* replaces the previous song. The supplied MP3 is preserved in Audio. The film remains 89 seconds with the same 2,322 frames, 24 fps before 0:58 and 30 fps thereafter. Both picture streams, including the subtitles and original presentation timestamps, were copied and verified packet by packet. The prior cut remains available.

## How the song fits

The piano begins on the opening frame. The music dips under Gojo and the narrator, with an extra reduction to the center of the first sung verse. The first chorus accompanies the flight and collapse. The score goes silent during the six white frames at 1:01.000–1:01.200 so the ringing comes through. It resumes on the same beat grid.

At 1:23.846–1:24.014 the drums bridge into the supplied song’s outro, offset by 6,373,229 samples at 48 kHz. Gojo speaks over the quieter beat. The whisper comes through during the two-second hold. The music fades across the last 0.4 seconds of black.

The comparison alternates 19 and 20 for each excerpt at 4.70–13.80, 36.15–41.15, 57.40–62.40 and 82.95–89.00 seconds. All 15 nonmusic tracks were copied and matched to the source hashes. The final stereo WAV sums exactly from the 16 [stems](Audio/Stems/). [Music settings and hashes](Audio/Sources.json) · [Timing](Audio/Cues.csv)

## Checks

Both final AAC streams use 320 kbps stereo at 48 kHz. Each decoded to 4,272,000 samples per channel, −14.0 LUFS integrated and −1.2 dBTP. All four dialogue cues, fusion, contact and the ending music measured zero samples of offset on each decode. [Verification](Verification.json)

Listening covered the 1080p stereo mix at 0–14, 33.7–42.6, 57–66.8 and 78–89 seconds and the phone mix in mono at 13.9–33.82, 42.4–57.2, 66.5–79.1 and 83.45–89 seconds. No external upload was made. Music usage rights for publication have not been assessed.

Run `python -B Audio/mix.py` and `python -B Build/release.py` from this folder for a rebuild using the unchanged Flashpoint 19 sources. Use `python -B Build/release.py check` to verify the exports without encoding.
