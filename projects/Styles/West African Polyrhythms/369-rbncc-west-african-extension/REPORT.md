# REPORT -- 369-rbncc-west-african-extension

- **Project:** 369-rbncc-west-african-extension (369)
- **Source:** West African Polyrhythms/341-rbncc-west-african-rework
- **Decision:** EXTENSION (source passed all 6 standards — no redesign)
- **Style:** west african polyrhythms | **Method:** 082 -- Random Boolean Network Criticality Composition (RBNCC) (Layer: **concrete**, Paradigm: Rules-Based)
- **Generative signature:** Kauffman RBN (N=16,K=2,p=0.5) at the edge of chaos: 12-state attractor cycle decoded per-16th -> kalimba lead, cycled against the 16-sixteenth bar = 3:4 cross-rhythm; G-major scale+chord snap @ 16th, per-section register/density arcs + octave displacement (Chorus') / doubling (Chorus''), marimba bell + double-bass dunun (3+3+2) + djembe/shaker kit.
- **Form:** 12 sections = 42 bars (Intro:2, Verse A:4, Verse A':4, Chorus:4, Verse B:4, Break:2, Chorus':4, Bridge:4, Verse C:4, Chorus'':4, Bridge':4, Outro:2)
- **Harmoniser:** `chordarp`, compose_order=harmony-first
- **Key:** G major (pcs [7, 9, 11, 0, 2, 4, 6]) | **BPM:** 112 | 4/4
- **Seed:** 20260928 | **Hz seed:** 369

## Method 082 -- Random Boolean Network Criticality Composition
- Kauffman RBN (N=16, K=2, p=0.5) at the edge of chaos; wiring seed 20260928 -> transient=1, cycle=12, frozen=[5]. The 12-state attractor cycle decoded per-16th against the 16-sixteenth bar gives the signature 3:4 cross-rhythm.
- Phase 1 = off-grid unquantized RBN residues; phase 2 snaps to G major + 16th grid + strength-tiered chord tones of per-section harmonic regions.
- Per-section register arc {'Intro': (60, 78), 'Verse A': (62, 84), "Verse A'": (62, 84), 'Chorus': (67, 88), 'Verse B': (60, 82), 'Break': (58, 80), "Chorus'": (69, 91), 'Bridge': (60, 84), 'Verse C': (60, 84), "Chorus''": (67, 88), "Bridge'": (62, 86), 'Outro': (58, 78)} and density gate {'intro': 10, 'verse': 13, 'chorus': 14, 'break': 11, 'bridge': 13, 'outro': 10}.

## Why this differs from last night
- Last night (368) exercised Reed-Solomon (167) -- algebraic coding. Back to the West African RBNCC (082) identity: 3:4 cross-rhythm, bell/kalimba/dunun/djembe timbres. This EXTENSION adds 2 sections (Verse C iii-vi-ii-V, Bridge' IV-V-iii-vi) = 42 bars vs 34, plus octave displacement/doubling.

## Voices (instrument registry)
- **Gankogui** -- Marimba (program 12)
- **LeadKora** -- Kalimba (program 108)
- **BassDunun** -- Double Bass (program 43)
- **Balafon** -- Xylophone (program 13)
- **Drums** -- Drum Kit (channel 9, GM percussion)

## Chord progression (`chordarp` harmoniser) -- per-bar
- bar  0:   I root= 55 [2, 7, 11] (tones [55, 59, 62])
- bar  1:   I root= 55 [2, 7, 11] (tones [55, 59, 62])
- bar  2:   I root= 55 [2, 7, 11] (tones [55, 59, 62])
- bar  3:  IV root= 60 [0, 4, 7] (tones [60, 64, 67])
- bar  4:   V root= 62 [2, 6, 9] (tones [62, 66, 69])
- bar  5:   I root= 55 [2, 7, 11] (tones [55, 59, 62])
- bar  6:   I root= 55 [2, 7, 11] (tones [55, 59, 62])
- bar  7:  IV root= 60 [0, 4, 7] (tones [60, 64, 67])
- bar  8:   V root= 62 [2, 6, 9] (tones [62, 66, 69])
- bar  9:   I root= 55 [2, 7, 11] (tones [55, 59, 62])
- bar 10:   I root= 55 [2, 7, 11] (tones [55, 59, 62])
- bar 11:  vi root= 64 [4, 7, 11] (tones [64, 67, 71])
- bar 12:  IV root= 60 [0, 4, 7] (tones [60, 64, 67])
- bar 13:   V root= 62 [2, 6, 9] (tones [62, 66, 69])
- bar 14:   V root= 62 [2, 6, 9] (tones [62, 66, 69])
- bar 15:  IV root= 60 [0, 4, 7] (tones [60, 64, 67])
- bar 16:   I root= 55 [2, 7, 11] (tones [55, 59, 62])
- bar 17:  vi root= 64 [4, 7, 11] (tones [64, 67, 71])
- bar 18:  vi root= 64 [4, 7, 11] (tones [64, 67, 71])
- bar 19:  IV root= 60 [0, 4, 7] (tones [60, 64, 67])
- bar 20:   I root= 55 [2, 7, 11] (tones [55, 59, 62])
- bar 21:  vi root= 64 [4, 7, 11] (tones [64, 67, 71])
- bar 22:  IV root= 60 [0, 4, 7] (tones [60, 64, 67])
- bar 23:   V root= 62 [2, 6, 9] (tones [62, 66, 69])
- bar 24:  ii root= 57 [0, 4, 9] (tones [57, 60, 64])
- bar 25:   V root= 62 [2, 6, 9] (tones [62, 66, 69])
- bar 26:  vi root= 64 [4, 7, 11] (tones [64, 67, 71])
- bar 27:  IV root= 60 [0, 4, 7] (tones [60, 64, 67])
- bar 28: iii root= 59 [2, 6, 11] (tones [59, 62, 66])
- bar 29:  vi root= 64 [4, 7, 11] (tones [64, 67, 71])
- bar 30:  ii root= 57 [0, 4, 9] (tones [57, 60, 64])
- bar 31:   V root= 62 [2, 6, 9] (tones [62, 66, 69])
- bar 32:   I root= 55 [2, 7, 11] (tones [55, 59, 62])
- bar 33:  vi root= 64 [4, 7, 11] (tones [64, 67, 71])
- bar 34:  IV root= 60 [0, 4, 7] (tones [60, 64, 67])
- bar 35:   V root= 62 [2, 6, 9] (tones [62, 66, 69])
- bar 36:  IV root= 60 [0, 4, 7] (tones [60, 64, 67])
- bar 37:   V root= 62 [2, 6, 9] (tones [62, 66, 69])
- bar 38: iii root= 59 [2, 6, 11] (tones [59, 62, 66])
- bar 39:  vi root= 64 [4, 7, 11] (tones [64, 67, 71])
- bar 40:   I root= 55 [2, 7, 11] (tones [55, 59, 62])
- bar 41:   I root= 55 [2, 7, 11] (tones [55, 59, 62])

## Verification
- **Grid (perfect):** off-16th = 0/2513 (must be 0)
- **Grid (humanized):** off-16th = 2193/2513 (must be > 0)
- **Zero-drift:** distinct track lengths = 1 (must be 1)
- **Harmony audit (perfect):**
  - Gankogui [in-chord]: PASS untagged=0 nonres=0 strong=0
  - LeadKora [in-scale-only]: PASS untagged=0 nonres=0 strong=0
  - BassDunun [in-chord]: PASS untagged=0 nonres=0 strong=0
  - Balafon [in-chord]: PASS untagged=0 nonres=0 strong=0
- **Humanization:**  seed=369

## Renders (mastered)
- 369-rbncc-west-african-extension-phase1: LUFS=-14.07 dBTP=-1.00 silence=7.6% dur=95.8s (target -14.0 LUFS)
- 369-rbncc-west-african-extension-perfect: LUFS=-14.11 dBTP=-1.00 silence=6.5% dur=95.8s (target -14.0 LUFS)
- 369-rbncc-west-african-extension-humanized: LUFS=-14.14 dBTP=-1.00 silence=6.5% dur=95.8s (target -14.0 LUFS)

## Files
- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)
- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)
- Analysis/: `summary.json`, `grid_visualization.txt`
- `README.md`, `params.json`, `provenance.json`, `REPORT.md`, `index.html`
