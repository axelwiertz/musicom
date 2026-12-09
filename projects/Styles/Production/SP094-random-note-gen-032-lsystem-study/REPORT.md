# SP-094 Random Note Generator + Note Chance Sequencer — 032-lsystem-study

**Job:** random-style production (SP methods) — LAYER-ALIGNED
**Date (UTC):** 2026-12-09  **Seed:** 20261209
**Status:** PASS — FFT hit 1.000, harmonic energy 0.688 (≥ 0.30), silence 15.43%
(tail + inter-note decay only), LUFS −14.08, true peak −1.00 dBTP, zero-drift clean.

---

## 1. Method + selection (which registry source)

| Field | Value |
|---|---|
| Method | **SP-094** — Random Note Generator + Note Chance Sequencer (Maschine 3.7 Random Note Gen / Note Event Chance-style) |
| Registry source | `workflows.musicom_workflow.SP_METHODS` — the **implemented** dict (NOT `methods_db.md` spec-only, NOT a stale `SP-001..SP-035` range) |
| Registered module | `sound.generators.random_note_gen` → `RandomNoteGenerator`, `NoteChanceSequencer` |
| Layers used | `RandomNoteGenerator` (Lead) + `NoteChanceSequencer` (Chance) + chord-root Bass |
| Registry entries at pick time | 115 implemented |
| Recent excluded (7d) | SP-135, SP-167 |
| Already on this source | SP-036 |
| Baseline excluded | SP-001 |
| Eligible pool | 111 methods |

Selection record: `Production/.selection_cron.json`,
`Production/select_job_20261209.py`. Well-formed filter: **407 / 512**
candidate MIDIs passed (normal tpb, sane note lengths, ≥2 note tracks or a
program change, 2–600 s length); 406 with ≥3 pitch classes.

## 2. Source composition

| Field | Value |
|---|---|
| Project | `Styles/Experimental/032-lsystem-study/` |
| MIDI | `MIDI/lsystem_study.mid` |
| Method | Method 032 — Lindenmayer grammar (axiom `F`, rule `F→F+F-F-F+F`, 3 iterations) |
| Genre / key context | Experimental; **C** (drone C3, melody start C4) |
| Tempo | 110 BPM, 480 tpb, 4/4, type-1 |
| Length | 17.45 s = 8 bars = 15360 ticks |
| Voices | track1 L-Melody (prog 80 ch0, 64 notes — chromatic +2/−3 walk, all 12 pcs) · track2 Drone (prog 88 ch1, 8 C3 whole notes) |

## 3. Layer discipline (absolute — generator re-composes the whole piece)

SP-094 is a **generator** method: it produces note events, not a timbral
effect. Applied as an **absolute layer**, the pair of SP-094 tools re-compose
the whole piece in the source's key (C major) and tempo (110 BPM); no source
MIDI notes survive — only key/tempo/genre context is inherited (same convention
as the SP-100 / SP-098 generator runs). FluidSynth (SP-001) is the render
carrier, not the production layer.

```
C major, 110 BPM, 480 tpb, 8 bars (15360 ticks)
 -> RandomNoteGenerator  (Lead  = Square Lead 80, ch0, dens 0.5, 8th grid)
 -> NoteChanceSequencer  (Chance = Celesta 8,  ch1, dens 0.6 -> 50% breathing)
 -> chord-root Bass      (Bass  = Synth Bass 38, ch2, C-Am-F-G whole notes)
 -> UnitMatrixComposer (validate() = zero-drift gate) -> to_midi
 -> FluidSynth GM dry render (FluidR3_GM.sf2) + RenderPipeline stems
 -> master(target_lufs=-14, ceiling -1 dBTP)
 -> SP094-random-note-gen-032-lsystem-study.wav + .ogg (Opus 48k voip)
```

## 4. Parameters

| Param | Value | Logic |
|---|---|---|
| Lead generator | `RandomNoteGenerator(density=0.5, pitch_range=(60,84), scale="major", root=60, sequential=True)` | 64 eighth-note steps = 15360 ticks; 35 active notes |
| Chance generator | `RandomNoteGenerator(density=0.6, pitch_range=(48,72), root=60)` → `NoteChanceSequencer(default_chance=0.5)` | 128 16th steps; 43/79 notes active after re-roll (breathing) |
| Bass | chord roots C/A/F/G whole notes | 8 notes, one per bar |
| Progression | C · Am · F · G (×2) | I–vi–IV–V, all C-major |
| Key | C major, pcs {0,2,4,5,7,9,11} | inherited from source drone C3 |
| bpm | 110.0 | inherited from source set_tempo |

## 5. Two-phase architecture (mandatory for generative methods)

- **Phase 1 (raw generative draft):** the SP-094 engines' direct output — the
  Lead/Chance events are already C-major (scale="major") and grid-aligned
  (time_per_step 240/120), so the raw draft is in-key and on-grid by
  construction. Exported as `MIDI/032-lsystem-study-phase1.mid` (validate()
  gate passes; provenance `phase=1`).
- **Phase 2 (musicom rules post-processing):** (1) **chord-tone quantize** —
  each pitched note is snapped to the nearest chord tone of its bar (I–vi–IV–V),
  giving real harmonic function the raw scale-major walk lacks; (2) **voice-
  leading octave fold** — same-voice leaps > 12 semitones are folded back
  within an octave (octave folding preserves pitch class → cannot introduce
  out-of-scale notes). Exported as `MIDI/032-lsystem-study.mid` (validate()
  gate passes; provenance `phase=2`).

The chromatic L-system source needed no source rework — as a generator method
its notes do not survive; the gate applies to the *generated* composition.

## 6. PRE-FLIGHT AUDIT (3-rule gate)

**Source MIDI (informational — generator method does not preserve its notes):**

| Rule | Count | Note |
|---|---|---|
| Grid sync (16th = 120 ticks) | **30 off-grid** | source humanization `±4` ticks on eighth grid |
| Harmony — in scale (C major) | **21 out-of-scale** | L-system +2/−3 chromatic walk spans all 12 pcs |
| Zero-drift (note tracks equal) | [15360] | PASS |

**Generated final MIDI (gate — MUST be clean):**

| Rule | Count (phase1) | Count (final) | Verdict |
|---|---|---|---|
| Grid sync (16th = 120 ticks) | 0 | **0** | PASS |
| Harmony — in scale (C major) | 0 | **0** | PASS |
| Harmony — chord tone (I–vi–IV–V) | 0 | **0** | PASS |
| Zero-drift (note tracks equal) | [15360] | **[15360]** | PASS |

Final: 86 notes (35 lead + 43 chance + 8 bass), all in C major, all on the
16th grid, all tracks exactly 15360 ticks.

## 7. Render + master

| Stage | Value |
|---|---|
| Carrier | FluidSynth CLI `-ni -R 0 -C 0 -g 1.2 -F`, FluidR3_GM.sf2 (dry, FX off) |
| Master | `master(target_lufs=-14.0, ceiling_db=-1.0, sample_rate=44100)` |
| Target LUFS | `target_for_style("experimental")` → −14.0 (fallback, style not in GENRE_LUFS) |
| Integrated LUFS | **−14.08** |
| True peak | **−1.00 dBTP** (at ceiling — dense pluck transient) |
| Peak | 0.891 |
| RMS | 0.1327 |
| Stereo width ratio | 0.488 |

## 8. Verification (pitch + silence + RMS)

| Metric | Final | Dry ref | Verdict |
|---|---|---|---|
| FFT dominant-pc hit rate (0.5 s windows, 50–1000 Hz, vs C-major pcs) | **1.000** (valid windows 35) | 1.000 | PASS |
| Mean harmonic energy (first 8 harmonics of lowest fundamental) | **0.688** | 0.689 | PASS (≥ 0.30) |
| Harmonic-energy retention (final/dry) | 1.000 | — | PASS |
| Silence ratio (`|mono| < 0.001`) | **15.43 %** | — | tail + inter-note decay only |
| Zero-drift | [15360] × 3 tracks | — | PASS |

Harmonic energy 0.688 ≫ 0.30 confirms the render is **tonal, not noise** (the
2026-08-24 GENDYN failure mode). RMS-per-second map shows steady activity
secs 0–17 (0.09–0.18) then a clean ~3 s decay tail to silence — no mid-track
gaps.

## 9. Fixes applied

1. **Chord-tone quantize (Phase 2)** — snapped the raw scale-major random walk
   to the nearest I–vi–IV–V chord tone per bar (minimal ±≤6-semitone move),
   giving harmonic function; 0 out-of-chord after.
2. **Voice-leading octave fold (Phase 2)** — folded same-voice >12-semitone
   leaps within an octave (pitch-class preserving).

The chromatic source needed no rework itself (generator method: notes do not
survive). Reproducibility note: `NoteChanceSequencer` uses an OS-seeded RNG;
the producer injects `ncs._rng = random.Random(seed+999)` so the chance
realisation is deterministic per seed.

## 10. Artifacts

| File | Size | Role |
|---|---|---|
| `MIDI/032-lsystem-study.mid` | 824 B | final (phase-2, rules-processed) |
| `MIDI/032-lsystem-study-phase1.mid` | 824 B | raw generative draft (pre chord-tone quantize) |
| `Audio/SP094-random-note-gen-032-lsystem-study.wav` | 3.6 MB | mastered full mix |
| `Audio/SP094-random-note-gen-032-lsystem-study.ogg` | 169 KB | Opus 48k voip (Telegram) |
| `Audio/dry_full_mix_sp001_reference.wav` | 3.6 MB | dry FluidSynth reference |
| `Audio/stems/track00_Lead_1_square.wav` | 3.5 MB | stem |
| `Audio/stems/track01_Celesta.wav` | 3.6 MB | stem |
| `Audio/stems/track02_Synth_Bass_1.wav` | 3.5 MB | stem |
| `Analysis/render_stats.json` | 843 B | LUFS/peak/silence/RMS/pitch |
| `Scripts/produce_sp094_cron.py` | 18.8 KB | reproducible producer |
| `provenance.json` | 3.6 KB | full provenance sidecar |

---

*Report is the primary record. Chat summary is a ~6-line caveman digest.*
