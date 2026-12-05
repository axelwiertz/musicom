# Tinkle Bell — research + verification report

**Date**: 2026-12-05 (nightly instrument job)
**Family**: World (12th entry)
**Files**: `instrument.md`, `tinkle_bell.py`, `REPORT.md`
**Registry**: `World.tinkle_bell.tinkle_bell` → key `tinkle_bell`, constant `TINKLE_BELL`

---

## 1. Instrument identity

**Tinkle Bell** (GM112) — the General MIDI 2 small handbell patch. A single
struck-metal idiophone (small handheld bell), bright, high-pitched, with a
short ~0.5–1.5 s decay. In FluidR3_GM.sf2 it renders as a clear bell tone on
every MIDI note, usable as a melodic ornament/accent voice.

Distinct from:
- **Agogo (GM113)** — paired Afro-Brazilian cone bells, alternating timeline.
- **Music Box (GM10)** — mechanical pinned-cylinder tines, music-box tone.
- **Glockenspiel (GM9)** — orchestral steel-bar metallophone, 2.5 octaves.
- **Tubular Bells (GM14)** — large brass tube chimes, 1.5 s ring.

## 2. MIDI / GM

| Item | Value |
|---|---|
| GM program | **112** (0-based; the 113th GM entry, "Tinkle Bell") |
| Channel | melodic channel 0–9 (patch is **pitched**) |
| FluidR3_GM.sf2 preset 112 | `"Tinker Bell"` (⚠ SF2 quirk: see below) |
| RenderPipeline `GM_PROGRAMS[112]` | `"Tinkle Bell"` |
| Stem file | `track00_Tinkle_Bell.wav` — **no pipeline quirk** |
| Registry stem_label | `"Tinkle_Bell"` |

GM neighbours: 111 Shanai (shenai), 113 Agogo, 114 Steel Drums, 115 Woodblock.

### ⚠ SF2 Quirk: "Tinker" vs "Tinkle"

FluidR3_GM.sf2 preset 112 is named **"Tinker Bell"** (one-word, 'inker'),
while the GM2 specification and pipeline GM_PROGRAMS use **"Tinkle Bell"**
('inkle'). This is a cosmetic spelling difference in the SF2 file only —
stem labels and routing come from the pipeline's GM_PROGRAMS list, which
uses the correct "Tinkle Bell" spelling. **No routing impact.**

## 3. Range

| Zone | MIDI | Pitches | Register |
|---|---|---|---|
| Full (patch) | 55–96 | G3–C7 | GM pitched-bell span |
| Low | 55–69 | G3–A4 | larger low bell: rounder, slower decay |
| Mid (core) | 70–79 | A#4–G5 | brightest full ring, idiomatic ornament register |
| High | 80–96 | G#5–C7 | tiny high bell: thin bright tick, fast decay |

- `RANGE_MIN = 55`, `RANGE_MAX = 96`
- `SOLO_RANGE = (72, 84)` — C5–C6, the bell's clearest ring
- `SWEET_SPOT = (74, 82)` — D5–A5, fullest sparkle

## 4. Articulations (`ARTICULATIONS`, velocity + duration_factor)

Single struck bell — one note at a time, no two-bell rolls or chords.

| Key | Velocity | Duration × | Meaning |
|---|---|---|---|
| `open` | 88 | 0.8 | full free ring — melodic notes, downbeat accents |
| `damped` | 60 | 0.15 | hand-muted — dry click, staccato ornaments |
| `accent` | 104 | 0.7 | hard strike — brightest sparkle, cuts through mix |
| `ghost` | 40 | 0.10 | barely-there tick — fills space without ringing |
| `rim` | 84 | 0.08 | edge strike — thin metallic ping, sharpest attack |

## 5. Timbre DNA

- **Harmonic content**: bright metallic bell — strong fundamental, inharmonic
  upper partials (~2.76×, ~5.40×, ~8.93×). Thinner and shorter than church
  bell; higher and shorter than agogo; similar structure to glockenspiel but
  narrower range and faster decay.
- **Attack**: ~1–2 ms — hard mallet/stick on small metal bell
- **Decay**: ~0.5–1.5 s free ring; high notes die faster. Hand muting cuts
  to dry click.
- **Release**: natural decay (no damper)
- **Vibrato**: NONE native — fixed pitch per note

## 6. Role in Arrangement

- Lead melody (C5–C6 sweet spot) — delicate high bell line in sparse arrangements
- Ornament (core role) — quick high-register fills, grace notes, accent hits
- Accent — downbeat hits, punctuation in rhythmic patterns
- **NOT** a bass voice, **NOT** a chord-sustain pad, **NOT** a timeline voice
  (Agogo is the timeline). Use for colour and accent only.

## 7. Synthesis Engine Recommendation

### Primary: ModalSynth (`sound/synthesis/modal.py`)

- `preset='bell'` — stock inharmonic struck-metal resonator. Models a struck
  bell as a bank of damped sinusoidal modes at partial ratios ~1:2.76:5.40:8.93.
- Custom `TINKLE_BELL_MODES` (if stock 'bell' is too church-like):
  - f0 at A5 (880 Hz), amp 1.0, decay 3.5
  - ~2.76× (2428 Hz), amp 0.35, decay 5.0
  - ~5.40× (4752 Hz), amp 0.12, decay 7.0
  - ~8.93× (7858 Hz), amp 0.04, decay 9.0

### Fallback: Karplus-Strong (`sound/synthesis/karplus_strong.py`)

- `loop_gain=0.9950` — moderate damping, short bell ring ~0.5–1.5 s
- Between kalimba (0.9940) and banjo (0.9960); shorter than sitar (0.9975)
- `width=0.30` — narrow stereo spread, intimate sparkle
- `role='accent'`

## 8. Production Defaults

| Parameter | Value | Reasoning |
|---|---|---|
| REVERB_TAIL | 1.4 s | small room — short ring, keep attack dry |
| EQ_BODY | 600 Hz, -1.5 dB | cut mid-body resonance |
| EQ_PRESENCE | 4000 Hz, +2.0 dB | brighten metallic ring |
| EQ_AIR | 9000 Hz, +1.5 dB | subtle top-end lift |
| PAN | 0.0 | centre; +0.10–0.25 for stereo spread |

## 9. Engine Verification

### UnitMatrixComposer

- **Zero-drift**: True (OK) ✓
- **Voices**: 1 (Tinkle Bell solo, channel 0, program 112)
- **Sections**: 1 (1 bar, 1920 ticks)
- **Notes**: G5–A5–C6–A5–G5–E5–D5–C5 (8-note ascending/descending line)
- **Terminal landmark**: yes (BAR at end of unit)
- **MIDI exported**: 120 bytes ✓ (> 40)

### FluidSynth WAV render

- **SoundFont**: `/opt/data/micromamba/envs/musicom/share/soundfonts/FluidR3_GM.sf2`
  (resolved via `discover_soundfont()`)
- **Command**: `fluidsynth -ni -g 1.2 -F <wav> <sf2> <mid>`
- **WAV size**: 801,580 bytes ✓ (> 40)
- **Solo render**: single voice (Tinkle Bell only) — no comb-filtering

### Stem label verification

- **Pipeline GM_PROGRAMS[112]**: `"Tinkle Bell"` → sanitised `Tinkle_Bell`
  → stem file `track00_Tinkle_Bell.wav` ✓ (no pipeline quirk)
- **FluidR3 preset 112 SF2 name**: `"Tinker Bell"` ⚠ (cosmetic SF2 spelling)

## 10. Registration Proof

Full `registry_table()` shows the Tinkle Bell row:

```
| World | Tinkle Bell | 112 | 55–96 | lead, harmony, accent |
```

Verification:
- `by_name('tinkle bell')` → `<Instrument Tinkle Bell (family=World, program=112, range=55-96)>`
- `by_program(112)` → `<Instrument Tinkle Bell (family=World, program=112, range=55-96)>`
- `TINKLE_BELL.in_sweet_spot(74)` = True
- `TINKLE_BELL.in_sweet_spot(30)` = False
- `TINKLE_BELL.stem_label` = `'Tinkle_Bell'`
- Total registered instruments: **107 keys**

## 11. Quirks Summary

| Quirk | Severity | Detail |
|---|---|---|
| SF2 preset name | ⚠ Cosmetic | FluidR3 names it "Tinker Bell" (inker) vs GM "Tinkle Bell" (inkle). No routing impact. |
| Pipeline | ✅ None | GM_PROGRAMS[112] = "Tinkle Bell" → stem `Tinkle_Bell`. Exact match. |
| Channel | ⚠ Reminder | Use melodic channel (0–9). Channel 9 = drum map + program-0 fallback. |
| Single-note | ⚠ Idiom | One bell per note — no chords, no alternating bell rolls (that's Agogo). |