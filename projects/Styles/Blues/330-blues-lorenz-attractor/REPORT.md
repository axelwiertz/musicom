# 330-blues-lorenz-attractor — REPORT

**Nightly composition job (ID 1fc3fd65d359) · 2026-12-07 · Method 043 (concrete layer).**

## 1. Selection (LAYERED METHODOLOGY)

| Field | Value |
|---|---|
| Style | **Blues** (from `/opt/data/projects/Styles/Blues/`) |
| Method | **043 — Strange Attractor Trajectory Mapping (SATM)** (Nature-Led / chaotic dynamical systems) |
| Layer | **concrete** (weekly abstract cadence ~1/7; this draw was concrete) |
| Form | **blues-12** (12 bars, 1 section, via `pick_form("blues")` → `form_to_sections` → `(['Blues'], [12])`) |
| Harmoniser | **satb** (template source; `select_harmonizer("043", Random(raw_seed))` → "satb") |
| compose order | **lead-first** (SATB derives chords from the melody) |
| Key | **E major** (ionian), pc {1,3,4,6,8,9,11}, tonic E=4 |
| Tempo | **100 BPM**, 4/4, 480 TPB, BAR=1920, quarter=480, 8th=240, 16th=120 |
| Seed | `raw_seed = 2026120723` |

Methods excluded (used last ~7 days): 007, 011, 019, 023, 025, 026, 035, 036,
037, 042, 053, 060, 067, 069, 075, 077, 086, 117, 126, 132, 134, 136, 139,
141, 144.

Method 043 (SATM) carries **no harmonic phase-1 reading** — its phase-1 signal
is a continuous chaotic trajectory (pitch/onset/velocity), so the method-source
harmoniser option is dropped and a **template harmoniser** is drawn
(`select_harmonizer` → "satb").

### Why this differs from last night

Last night (329, Lounge) used method 117 (PSO, metaheuristic) with the
**chordarp** harmoniser in **harmony-first** order — a progression-derived
chord/arp/bass texture. Tonight (330, Blues) uses method 043 (Lorenz attractor,
chaotic trajectory) with the **satb** harmoniser in **lead-first** order — a
melody-derived four-part voice-led texture, where the harmonica lead is the
soprano and the harmoniser writes alto/tenor/bass under it.

## 2. Method — Strange Attractor Trajectory Mapping (043, Nature-Led, concrete)

The Lorenz attractor is a deterministic chaotic dynamical system:

```
dx/dt = sigma (y - x)
dy/dt = x (rho - z) - y
dz/dt = x y - beta z         sigma=10, rho=28, beta=8/3
```

A 24-point trajectory is integrated (4th-order `skip` transient trimmed, then
decimated). Coordinates map to music:

- **x** → pitch register (normalized to the harmonica sweet spot 60–79)
- **y** → onset micro-jitter (±40 ticks, deliberately off-grid in phase 1)
- **z** → velocity (62–110)

Chaotic = bounded, aperiodic, always-wandering — a melodic contour that never
repeats but stays within its attractor basin. Phase-1 exports this raw.

## 3. Two-phase architecture

### Phase 1 (raw) — `330-blues-lorenz-attractor-phase1.mid`
Single harmonica voice. Unquantized float pitches, off-grid onsets (22/24
off-8th). No harmony, no quantization — the raw Lorenz character.

### Phase 2 (rules) — `-perfect.mid` + `-humanized.mid`
4-voice Blues texture. Lead/bass snap to chord tones (per-bar), 8th-grid snap.
Harmony voice voiced by the **SATB harmoniser's `voice()`** (melody-derived:
the lead is the soprano; `HarmonyWriter` writes alto/tenor/bass under it), then
snapped to the 8th grid and to chord tones.

## 4. Harmonic plan (blues-rock I–IV–I–V, cadence closure)

`FunctionalHarmonizer` tiles the `blues-rock` progression over 12 bars, then the
final bar is forced to I for cadence closure (the tiles left bar 12 on the V
turnaround):

```
bar:  0  1  2  3  4  5  6  7  8  9  10 11
deg:  I IV  I  V  I IV  I  V  I IV  I  I
E:    E  A  E  B  E  A  E  B  E  A  E  E
```

Chords (root_midi, tones): E(52)→(52,56,59), A(57)→(57,61,64), B(59)→(59,63,66).
All diatonic to E major.

## 5. Voices + instruments (registry)

| Voice | Instrument | Program | Channel | Role |
|---|---|---|---|---|
| Lead | Harmonica | 22 | 0 | Lorenz contour, chord-tone snapped |
| Harmony | Acoustic Grand Piano | 1 | 1 | SATB voice-led (alto/tenor, melody-derived) |
| Bass | Electric Bass (finger) | 33 | 2 | walking root–5th–oct–3rd |
| Drums | Drum Kit | 0 | 9 | kick 1&3, snare 2&4, ride 8ths |

## 6. Verification (real numbers)

### 6.1 Grid audit (off-8th, pitched voices)
- **phase1**: 22/24 off-grid (raw — correct)
- **perfect**: **0/119** off-8th, **0/119** off-16th ✓
- **humanized**: **116/119** off-8th (>0 — proves the humanizer ran) ✓

### 6.2 Harmony audit (`audit_voice`, tiered pitch discipline)
| Voice | audible | strong_ok | weak_in_scale | untagged_out | non_resolving | strong_viol | PASS |
|---|---|---|---|---|---|---|---|
| Lead | 24 | 12 | 12 | 0 | 0 | 0 | ✓ |
| Harmony | 47 | 22 | 25 | 0 | 0 | 0 | ✓ |
| Bass | 48 | 24 | 24 | 0 | 0 | 0 | ✓ |

0 untagged out-of-scale, 0 non-resolving ornaments, 0 strong violations across
all pitched voices. bass/pad/harmony carry zero chromatic.

### 6.3 Humanization (seed 75821, per-voice `seed*101+row`)
| Voice | seed | n | mean abs shift (ticks) | max shift | vel delta | sigma (ticks) |
|---|---|---|---|---|---|---|
| Lead | 7657921 | 24 | 8.08 | 19 | 5.75 | 8.0 |
| Harmony | 7657922 | 47 | 5.85 | 21 | 3.75 | 8.0 |
| Bass | 7657923 | 48 | 6.96 | 13 | 2.73 | 4.0 |
| Drums | 7657924 | 144 | **1.15** | 5 | 3.10 | 1.6 |

Drums anchor (tightest), bass lays back, melodic lead loosest — matches the
per-instrument DNA (`DRUM_KIT` 2 ms / 0 layback, `ELECTRIC_BASS` 8 ms layback,
`HARMONICA`/`PIANO` timing None → style profile wins).

### 6.4 Zero-drift
All three MIDIs: `unique_track_lengths == 1` (every note track equal padded
length). Terminal landmark `MusicEvent(0,0,section_len-1,section_len)` intact.

### 6.5 Loudness (post-master, target = `target_for_style("blues")` = **-14 LUFS**)
| Artifact | integrated LUFS | true peak | duration | silence | ogg bytes |
|---|---|---|---|---|---|
| perfect | **-14.08** | -1.00 dBTP | 33.09 s | 13.0% | 242 655 |
| humanized | **-14.09** | -1.00 dBTP | 33.09 s | 13.2% | 239 465 |
| phase1 | -16.66 | -1.00 dBTP | 30.80 s | 51.6% | 272 867 |

perfect/humanized hit the -14 LUFS target (≤ -1 dBTP ceiling). phase1 is a
single sparse melody voice (24 notes) so it legitimately cannot be pushed to
-14 LUFS — reported as the raw reference (51.6% silence is intrinsic to the
sparse single-voice draft, not a mid-track gap).

## 7. Files

| Path | Size |
|---|---|
| `MIDI/330-blues-lorenz-attractor-phase1.mid` | 296 B |
| `MIDI/330-blues-lorenz-attractor-perfect.mid` | 2 237 B |
| `MIDI/330-blues-lorenz-attractor-humanized.mid` | 2 225 B |
| `Audio/330-blues-lorenz-attractor-phase1.ogg` | 272 867 B |
| `Audio/330-blues-lorenz-attractor-perfect.ogg` | 242 655 B |
| `Audio/330-blues-lorenz-attractor-humanized.ogg` | 239 465 B |
| `Analysis/grid_visualization.txt`, `grid_visualization_phase1.txt` | — |
| `Analysis/summary.json` | — |

Each MIDI has a `provenance.json` sidecar (phase=1 raw / phase=2 perfect /
phase=2 humanized, method 043 SATM, humanize seed recorded).

## 8. Fixes applied during composition

1. **Lead bar-mismatch (out-of-key)**: the first draft snapped lead pitch to
   the chord of the *raw event's* bar, but the grid-snap could push an onset
   across a bar boundary, so the pitch landed on the wrong bar's chord (7
   out-of-scale, 6 strong violations). Fixed: snap pitch to the chord of the
   FINAL grid-snapped onset's bar. Result: 0 violations.
2. **Harmoniser RNG drift**: `select_harmonizer` originally shared the
   `pick_form` RNG, so its draw silently changed with `pick_form`'s internal
   consumption ("abstract" instead of "satb"). Fixed: draw the harmoniser on a
   dedicated seeded stream `Random(raw_seed)` → deterministic "satb"
   (reproducible, documented).
3. **Cadence closure**: the tiled blues-rock plan left bar 12 on V; forced the
   final bar to tonic I for resolution.
4. **`strong_grid` canonicalized** from `(0,)` to the 4/4 `STRONG_GRID` value
   `(0, 960)` (beats 1 & 3) — the stricter, canonical strong-beat audit.

## 9. Safe / status

Composed, validated (zero-drift + grid + tiered harmony), dual-version
exported, rendered (FluidR3_GM), mastered to -14 LUFS, OGG encoded, verified.
All engine paths used (`UnitMatrixComposer`, `export_dual`, `audit_voice`,
`harmonizer_plan`, `SATBHarmonizer.voice`). No raw MIDI authoring.
