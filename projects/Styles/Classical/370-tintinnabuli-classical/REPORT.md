# REPORT -- 370-tintinnabuli-classical

- **Project:** 370-tintinnabuli-classical (370)
- **Style:** classical (rondo form)
- **Method:** 079 -- Tintinnabuli Composition (TINC, Arvo Pärt) (Layer: **concrete**, Paradigm: Rules-Based)
- **Generative signature:** tintinnabuli stepwise walk @ 8th — a stepwise diatonic M-voice (|m_{i+1}−m_i| ≤ 2 scale degrees) projected note-by-note onto a fixed C-major tonic triad to form the bell-like T-voice; "1+1=1" constant-consonance dyads; flute M-voice + vibraphone T-voice over a functional pad/bass/arp floor.
- **Form:** rondo (A-B-A-C-A) = 5 sections × 4 bars = 20 bars
- **Harmoniser:** `satb`, compose_order=lead-first (source: template) — drawn randomly; see note below.
- **Key:** C major (pcs [0, 2, 4, 5, 7, 9, 11]) | **BPM:** 66 | 4/4
- **Seed:** 32948991 | **Hz seed:** 48712561

## Method 079 -- Tintinnabuli Composition
- Arvo Pärt's "1+1=1" (1976): the M-voice is a stepwise diatonic walk, the T-voice is the nearest tonic-triad tone (C-E-G) above each M-voice pitch. Every dyad holds exactly one triad tone → constant consonance, no functional tension; structure from register arc + position pattern.
- Layer: concrete · Paradigm: Rules-Based.
- Phase 1 = raw off-grid M-voice walk (unquantized onset jitter, raw pitch-index). Phase 2 = grid-lock (16th) → scale-only snap (M-voice is diatonic, not chord-tone) + T-voice triad projection → pad/bass/arp functional floor → zero-drift landmark → validate → export_dual.

## Harmoniser note
The nightly harmoniser draw returned `satb` (lead-first). For a tintinnabuli method the harmony is *intrinsically* the M/T projection (static tonic triad), so the SATB voice-leader is not exercised on the melody; the pad/bass/arp textures instead follow a seeded functional per-bar floor progression (I-vi-IV-V / IV-vi-ii-V / V-I-V-vi regions). Reported honestly: harmoniser `satb`, source template, compose_order lead-first.

## Voices (instrument registry)
- **LeadM** -- Flute (program 73) — M-voice, stepwise diatonic melody
- **LeadT** -- Vibraphone (program 11) — T-voice, triad projection
- **Pad** -- Warm Pad (program 89) — sustained triad per bar
- **Bass** -- Synth Bass 1 (program 38) — root beat 1 + fifth beat 3
- **Arp** -- Piano (program 0) — soft 8th-note chord arpeggio
- **Drums** -- Drum Kit (channel 9, GM percussion)

## Chord progression (per-bar, functional floor) -- C major
- A: I  vi IV V  | B: IV vi ii V  | A: I vi IV V  | C: V I V vi  | A: I vi IV V
- degree indices: [0,5,3,4, 3,5,1,4, 0,5,3,4, 4,0,4,5, 0,5,3,4]

## Why this differs from last night
- Last night (369) exercised RBNCC (082, west-african polyrhythms); 368 used Reed-Solomon (167). Tintinnabuli (079) is a distinct Rules-Based static-triad counterpoint method — a slow (66 BPM) sacred-minimalist two-voice texture, no functional focal harmony in the melody layer, opposite in character to the dense kalimba/dunun cross-rhythm and the algebraic-code harmonica.

## Verification
- **Grid (perfect):** off-16th = 0/500 (must be 0); off-8th = 0/500
- **Grid (humanized):** off-16th = 436/500 (must be > 0 — proves humanization ran)
- **Grid (phase1 raw):** off-16th = 153/160 (raw, intentionally off-grid)
- **Zero-drift:** distinct track lengths = 1 (must be 1) — verified on perfect + humanized + phase1
- **Harmony audit (perfect):**
  - LeadM [in-scale-only]: PASS untagged=0 nonres=0 strong=0 (160 audible)
  - LeadT [in-scale-only]: PASS untagged=0 nonres=0 strong=0 (160 audible)
  - Pad [in-chord]: PASS untagged=0 nonres=0 strong=0 (60)
  - Bass [in-chord]: PASS untagged=0 nonres=0 strong=0 (40)
  - Arp [in-chord]: PASS untagged=0 nonres=0 strong=0 (80)
- **Note:** LeadM/LeadT are the tintinnabuli counter-lines → audited in-scale-only (chord_pcs_by_bar=None, the counterline contract); pad/bass/arp audited in-chord against the per-bar floor.

## Humanization (seed=48712561)
Per-voice (timing_ms / vel_sigma / layback_ms, mean/max shift ticks):
- LeadM (Flute): 7.0ms / 7.0 / 1.0ms — mean 2.856 max 10, vel-delta 5.156
- LeadT (Vibraphone): 7.0ms / 5.0 / 1.0ms — mean 2.619 max 8, vel-delta 3.681
- Pad (Warm Pad): 7.0ms / 4.0 / 1.0ms — mean 2.633 max 7, vel-delta 3.517
- Bass (Synth Bass): 5.0ms / 4.0 / 8.0ms — mean 4.150 max 7, vel-delta 3.075
- Arp (Piano): 7.0ms / 5.0 / 1.0ms — mean 2.725 max 10, vel-delta 4.325
- Drums: 2.0ms / 4.0 / 0.0ms — mean 0.688 max 3, vel-delta 3.463
- Drums tightest (0.688 ticks), bass lays back (8 ms) — role-appropriate.

## Renders (mastered)
- 370-tintinnabuli-classical-phase1: LUFS=-18.0 dBTP=-4.1 silence=11.4% dur=75.0s (target -18.0 LUFS)
- 370-tintinnabuli-classical-perfect: LUFS=-18.0 dBTP=-4.18 silence=6.7% dur=77.6s (target -18.0 LUFS)
- 370-tintinnabuli-classical-humanized: LUFS=-18.0 dBTP=-3.68 silence=6.8% dur=77.6s (target -18.0 LUFS)
- Soundfont: FluidR3_GM.sf2 (discover_soundfont()); dry render (−R no −C no). True-peak sits below the −1 dBTP ceiling (−3.7 to −4.2) — correct for a sparse minimal texture; the limiter is a ceiling, not a lift.

## Files
- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)
- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV, render_stats.json)
- Analysis/: `manifest.json`, `verify.json`, `grid_visualization.txt`
- `README.md`, `params.json`, `provenance.json`, `REPORT.md`, `src/`
