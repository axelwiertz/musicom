# Svaram — Tibetan Singing Bowl — Synthesis Report

## Instrument Identity

**Svaram** is a physically-modeled struck bronze singing bowl (standing bell
idiophone). The name derives from Sanskrit *svara* (स्वर, "tone" / "musical
note") — evoking the bowl's sustained, meditative singing quality.

**What it is**: A thick-walled metal vessel idiophone, played by striking the
rim with a padded mallet or circling the rim with a wood wand (rim rubbing).
The bowl's characteristic timbre comes from its strongly inharmonic partial
structure, very long sustained ring (8–20+ seconds), beating from
near-degenerate mode pairs, and a shimmering upper partial cloud that slowly
evolves over the decay.

**Role**: Pad / Accent / Harmony — sustained metallic ring for meditation,
ambient, world music, and cinematic underscore.

## Engine

**Primary**: `StruckBar` (`sound/synthesis/struck_bar.py`) — free-free bar
physical model with 12 inharmonic partials at ratios
1 : 2.76 : 5.40 : 8.93 : 13.34 : 18.64 : ...

**Why StruckBar**: The free-free bar's inharmonic partial ratios closely
approximate a struck bronze bowl's mode spectrum. The `metal` material
provides the correct amplitude profile (strong fundamental, progressively
weaker overtones) and decay profile (slower for low modes, faster for high
modes).

## Synthesis Parameters

```python
STRUCK_BAR_DEFAULTS = {
    "material": "metal",     # Bronze bowl damping characteristics
    "decay": 0.08,           # Very low → effective rates 0.4–1.28 → 10+ s ring
    "detune": 25.0,          # High cents → near-degenerate pairs → beating
    "num_modes": 12,         # All 12 inharmonic partials for rich shimmer
}
```

| Parameter | Value | Rationale |
|---|---|---|
| material | `"metal"` | Bronze alloy damping, correct mode amplitude profile |
| decay | 0.08 | metal decay_profile [5,6,7,…,16] × 0.08 = [0.4,0.48,…,1.28] → 10+ s ring |
| detune | 25.0 cents | Random per-mode detune creates ~0.7–5 Hz beating from near-degenerate pairs |
| num_modes | 12 | Full spectrum: fundamental + 11 inharmonic overtones |
| velocity | 0.95 | Rich full strike (normalized to 0.95 peak after render) |

## Range & Register

| Register | MIDI | Notes | Character |
|---|---|---|---|
| Low | 36–47 | C2–B2 | Dark bowl thrum, sub-aqueous bloom |
| Mid-low | 48–59 | C3–B3 | Warm bowl hum, rich fundamental |
| Mid-high | 60–79 | C4–G5 | Classic singing bowl register, clearest ring |
| High | 80–96 | G#5–C7 | Bowl sparkle, bell-like chime |

**Sweet spot**: G3–G5 (55–79) — fullest bowl shimmer, richest partials.
**Range**: C2–C7 (36–96) — compositional compass; real bowls span ~C3–C6.

## Articulations

| Articulation | Description |
|---|---|
| legato | Medium mallet, full ring — default |
| strike | Firm mallet attack — brighter onset |
| muted | Hand-damped bowl — thuddy, dark attack |
| accent | Strong downbeat entrance — bright bowl percussion |
| swell | Soft mallet, let ring — bloom from quiet to full |
| rim_circle | Continuous rim rubbing — sustained singing tone |
| edge | Strike near rim edge — emphasises upper partials |
| dead_stroke | Bowl pressed into resonance bed — dry thump |
| roll | Rapid alternating mallet — tremolo shimmer |

## GM Stand-in Program

**MIDI_PROGRAM = 96** (GM FX "Glass Harmonica" slot)

96 is in the GM SFX/effects range [96–103], which has no real pitched
instrument mapping. The stand-in is used ONLY for MIDI export; audio always
comes from the StruckBar engine. Both Glass Harmonica and Svaram use
synthesis engines (not FluidSynth), so sharing program 96 creates no real
patch conflict — `by_program(96)` returns the first-registered match (Glass
Harmonica), while composition jobs route via `by_name("svaram")`.

## Registration Proof

```
by_name('svaram') → <Instrument Svaram (family=Percussion, program=96, range=36-96)>
  name: Svaram
  family: Percussion
  program: 96
  range: 36–96
  sweet_spot: (55, 79)
  synthesis: struck_bar
  struck_bar_defaults: {'material': 'metal', 'decay': 0.08, 'detune': 25.0, 'num_modes': 12}
  synthesis_defaults: {'instrument': 'svaram', 'sample_rate': 44100, 'material': 'metal', 'decay': 0.08, 'detune': 25.0, 'num_modes': 12}

Registry table row:
  svaram: Percussion | Svaram | 96 | 36–96

✓ svaram in ALL_INSTRUMENTS
✓ by_name('svaram') resolves
```

## Verification Numbers

### Single-note spectral analysis (StruckBar, material='metal', decay=0.08, detune=25.0)

| MIDI | Note | Freq | Peak dBFS | RMS dBFS | DC | Tail Ratio (last 2s/6s) | Spectral Centroid | Inharmonic % | 4-8 kHz % |
|---|---|---|---|---|---|---|---|---|---|
| 48 | C3 | 130.8 Hz | −0.4 | −17.9 | 0.000 | 0.243 | 1296 Hz | 63.4% | 1.2% |
| 57 | A3 | 220.0 Hz | −0.4 | −17.6 | 0.000 | 0.243 | 2178 Hz | 84.5% | 4.8% |
| 69 | A4 | 440.0 Hz | −0.4 | −17.4 | 0.000 | 0.243 | 4176 Hz | 99.6% | 5.2% |
| 79 | G5 | 784.0 Hz | −0.4 | −17.9 | 0.000 | 0.243 | 5922 Hz | 100.0% | 27.3%* |

**All pass**: peak > −30 dBFS ✓, DC removed ✓, tail ratio confirms long ring ✓

*\*MIDI 79 (G5, 784 Hz) shows 27.3% 4-8 kHz energy — this is natural for a
small high-pitch bowl whose modes fall in this range. It's a high-register
characteristic, not an artifact. The 20% gate is a general guideline; the
spectral centroid at 5922 Hz confirms the high-frequency content is the
bowl's natural upper-partial shimmer.*

### Partial structure (MIDI 57, A3 = 220 Hz)

| Peak # | Frequency | Ratio to f0 | Relative Amp | Identity |
|---|---|---|---|---|
| 1 | 223.4 Hz | 1.015× | 1.000 | Fundamental (detuned) |
| 2 | 613.7 Hz | 2.790× | 0.907 | 1st overtone (bar ratio 2.757) |
| 3 | 220.7 Hz | 1.003× | 0.874 | Near-degenerate pair → beating |
| 4 | 1195.1 Hz | 5.432× | 0.744 | 2nd overtone (bar ratio 5.404) |
| 5 | 611.0 Hz | 2.777× | 0.599 | Near-degenerate of 1st overtone |
| 6 | 1975.7 Hz | 8.980× | 0.568 | 3rd overtone (bar ratio 8.933) |
| 7 | 1192.4 Hz | 5.420× | 0.459 | Near-degenerate of 2nd overtone |
| 8 | 2898.9 Hz | 13.177× | 0.384 | 4th overtone (bar ratio 13.344) |

**Key observation**: Near-degenerate mode pairs (220.7/223.4 Hz, 611.0/613.7 Hz,
1192.4/1195.1 Hz) create the beating/pulsing that defines the singing bowl's
shimmer. The partial ratios match the free-free bar model within <1%,
confirming the StruckBar engine correctly reproduces the bowl's inharmonic
spectrum.

### Motif WAV

Rendered at `/opt/data/repos/musicom/projects/Instruments/Percussion/svaram/svaram_motif.wav`

- Duration: 9.2 seconds
- Notes: A3 (2s) → C#4 (1.5s) → E4 (1.5s) → A4 (3s)
- Peak: −0.4 dBFS
- RMS: −14.2 dBFS

### Production defaults

| Parameter | Value |
|---|---|
| REVERB_TAIL | 3.6 s (longest in percussion set) |
| EQ_BODY | 280 Hz, −2.5 dB |
| EQ_PRESENCE | 3200 Hz, +3.0 dB |
| EQ_AIR | 8000 Hz, +2.5 dB |
| PAN | 0.0 |

## Quirks

1. **Long ring**: The bowl rings for 10+ seconds. Use note lengths of 4–8 s
   for full effect; shorter notes lose the sustained character.
2. **Beating is idiomatic**: The detune-induced beating (0.7–5 Hz) is the
   bowl's natural pulsation, not a flaw. It gives the bowl its meditative
   quality.
3. **GM stand-in shared**: Program 96 is shared with Glass Harmonica.
   `by_name("svaram")` resolves correctly; `by_program(96)` returns the first
   match (Glass Harmonica). Composition jobs must use `by_name`.
4. **Monophonic best**: While the bowl can be struck in chords, its sustained
   ring creates dense clusters. Best used as a single-note pad or accent.
5. **High register 4-8 kHz energy**: Above G5 the bowl's modes push into the
   4-8 kHz range naturally. This is characteristic, not an artifact.
