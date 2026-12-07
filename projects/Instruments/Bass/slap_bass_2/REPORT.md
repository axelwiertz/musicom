# Slap Bass 2 (GM37) — Instrument Report

## Instrument

| Field | Value |
|---|---|
| **Family** | Bass |
| **Name** | Slap Bass 2 |
| **MIDI Program** | 37 (GM "Slap Bass 2") |
| **GM Name** | "Slap Bass 2" |
| **Range (MIDI)** | 24–84 (C1–C6) |
| **Solo Range** | 36–60 (C2–C4) |
| **Sweet Spot** | 33–55 (A1–G3) |
| **Role** | bass, rhythm, groove, accent, ornament, lead |
| **Synthesis Engine** | Karplus-Strong (primary) |
| **FLuidR3 Preset 37** | "Pop Bass" (cosmetic SF2 name, no routing impact) |
| **Pipeline Stem Label** | `GM_PROGRAMS[37] = "Slap Bass 2"` → `trackXX_Slap_Bass_2.wav` |

## Constants (slap_bass_2.py)

```
MIDI_PROGRAM = 37
GM_NAME = "Slap Bass 2"
STEM_LABEL = "Slap_Bass_2"
RANGE_MIN = 24
RANGE_MAX = 84
SOLO_RANGE = (36, 60)
SWEET_SPOT = (33, 55)
ZONES = {
    "sub": (24, 35),
    "slap_zone": (36, 55),
    "pop_zone": (56, 72),
    "high": (73, 84),
}
ARTICULATIONS = {
    "slap": (88, 0.32),
    "pop": (94, 0.28),
    "finger": (74, 0.90),
    "ghost": (38, 0.15),
    "hammer_on": (66, 0.60),
    "pull_off": (66, 0.50),
    "staccato": (70, 0.25),
    "accent": (96, 0.38),
}
SYNTHESIS = "karplus"
KARPLUS_DEFAULTS = {
    "loop_gain": 0.9965,
    "lowpass_hz": 5200.0,
    "width": 0.35,
    "excitation": "slap",
    "noise_component": 0.03,
    "role": "bass",
}
FM_DEFAULTS = {
    "carrier_shape": "sine",
    "mod_shape": "sine",
    "mod_freq_ratio": 2.0,
    "mod_depth": 2.0,
    "attack": 0.005,
    "release": 0.15,
}
MODAL_PRESET = "string"
REVERB_TAIL = 1.3
EQ_BODY = (250, -2.0)
EQ_PRESENCE = (2800, 2.5)
EQ_AIR = (8000, 1.0)
PAN = 0.0
```

## Registration Proof

```
by_name('slap bass 2') → <Instrument Slap Bass 2 (family=Bass, program=37, range=24-84)>
by_program(37) → <Instrument Slap Bass 2 (family=Bass, program=37, range=24-84)>
SLAP_BASS_2.midi_program = 37
SLAP_BASS_2.name = 'Slap Bass 2'
SLAP_BASS_2.family = 'Bass'
SLAP_BASS_2.gm_name = 'Slap Bass 2'
SLAP_BASS_2.stem_label = 'Slap_Bass_2'
SLAP_BASS_2.in_sweet_spot(55) = True
SLAP_BASS_2.in_sweet_spot(20) = False
SLAP_BASS_2.in_range(84) = True
SLAP_BASS_2.in_range(96) = False
```

Registry table row:
```
| Bass | Slap Bass 2 | 37 | 24–84 | bass, rhythm, groove, accent, ornament, lead |
```

## Verification Results

### Zero-drift
- **UnitMatrixComposer**: 2 voices (Slap Bass 2 + Drums), 1 section, 1 bar
- **Validate**: True (OK) ✓
- **Funk groove pattern**: 16th-note slap/pop/ghost line in A with kick+snare

### MIDI Export
- **File**: `/opt/data/projects/Instruments/_test/slap_bass_2_test.mid`
- **Size**: 247 bytes (> 40 ✓)

### WAV Render (FluidSynth SOLO)
- **SoundFont**: FluidR3_GM.sf2 (via `discover_soundfont()`) ✓
- **Fluidsynth**: `/opt/data/micromamba/envs/musicom/bin/fluidsynth`
- **WAV**: `/opt/data/projects/Instruments/_test/slap_bass_2_test.wav`
- **Size**: 795,948 bytes (> 40 ✓)
- **Spectral check**: 4–8 kHz buzz energy = 5.2% (OK, no comb-filtering) ✓

### Stem Labels
- **Pipeline GM_PROGRAMS[37]** = "Slap Bass 2" → `track00_Slap_Bass_2.wav` ✓
- **STEM_LABEL** = "Slap_Bass_2" ✓ (no quirk)

### FluidR3 Preset Name
- **SF2 preset 37** = "Pop Bass" (cosmetic nickname — GM label is "Slap Bass 2")
- **Impact**: None — routing is by program number, not name

## Stem Label Quirks

- **No pipeline quirk**: `GM_PROGRAMS[37] = "Slap Bass 2"` sanitizes to `Slap_Bass_2`, which matches `STEM_LABEL = "Slap_Bass_2"`.
- **FluidR3 quirk**: The SF2 calls preset 37 "Pop Bass" rather than "Slap Bass 2" — this is cosmetic only (same as GM36 being "Slap Bass" in SF2 vs "Slap Bass 1" in the pipeline). No routing impact.

## Humanize DNA

```
HUMANIZE_DNA = (5.0, 4.0, 8.0, 0.01)
```
Bass family lays back 8 ms per the bass role convention. Timing sigma 5.0 ms (Bass family default), velocity sigma 4.0, duration sigma 0.01.

## File Locations

| File | Path |
|---|---|
| instrument.md | `/opt/data/projects/Instruments/Bass/slap_bass_2/instrument.md` |
| constants .py | `/opt/data/projects/Instruments/Bass/slap_bass_2/slap_bass_2.py` |
| verification | `/opt/data/projects/Instruments/_test/verify_slap_bass_2.py` |
| registry | `/opt/data/projects/Instruments/instrument_registry.py` |
| registry.md | `/opt/data/projects/Instruments/registry.md` |
| this report | `/opt/data/projects/Instruments/Bass/slap_bass_2/REPORT.md` |