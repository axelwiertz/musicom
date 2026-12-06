# -*- coding: utf-8 -*-
"""329-lounge-pso-swarm -- Lounge via Particle Swarm Optimization (PSOC).

Nightly composition job (2026-12-06). Selection (seeded 2026120623):
style=Lounge, method=117 Particle Swarm Optimization (PSOC, CONCRETE layer,
Stochastic/metajeuristic paradigm), form=blues-12 (12 bars, 1 section),
harmoniser=chordarp (template source), compose_order=harmony-first, key=F
major (ionian), 90 BPM.

MUSICAL DNA
  - Key F major (ionian) = pc {C,D,E,F,G,A,Bb} = {0,2,4,5,7,9,10}; tonic F=5.
  - 90 BPM, 4/4, 480 TPB, BAR=1920, quarter=480, 8th=240, 16th=120.
  - Method 117 PSOC: a swarm of candidate melodies (particles) evolves under
    velocity attraction toward each particle's personal best and the swarm's
    global best. Fitness = chord-tone gravity + interval smoothness + tonic
    pull. Converged global-best = the raw lead contour (Phase 1), then snapped
    to chord tones + 8th grid in Phase 2.
  - 4-voice Lounge texture: Lead (Tenor Sax), Harmony (Rhodes), Bass (Double
    Bass), Drums (Drum Kit, ch 9).

TWO-PHASE
  Phase 1 (raw): single tenor-sax lead, unquantized PSO global-best contour,
    off-grid continuous onsets, chromatic/float pitches.
  Phase 2 (rules): lead/harmony/bass snap to chord tones (chordarp plan),
    8th-grid snap, 4-voice texture; harmony voice voiced by the chordarp
    harmoniser's voice().
  Dual-version: export_dual -> -perfect.mid (grid-locked) + -humanized.mid.

HARMONISER: select_harmonizer("117", rng) -> "chordarp" (117 has no harmonic
phase-1 reading -> method source dropped, template harmoniser drawn).
compose_order = harmony-first.
"""

import json
import os
import sys
import hashlib
import random

from structures import MusicUnit, MusicEvent
from workflows.unitmatrix_composer import UnitMatrixComposer
from workflows.humanize import export_dual
from workflows.provenance import write_provenance, AI_ASSISTED
from workflows.pitch_audit import audit_voice
from workflows.musicom_workflow import pick_form, form_to_sections
from workflows.harmony_method import (
    select_harmonizer, harmonizer_plan, compose_order_for, voice_harmonizer)
from visualization.grid import write_grid_visualization

_INSTR_DIR = "/opt/data/repos/musicom/projects/Instruments"
if _INSTR_DIR not in sys.path:
    sys.path.insert(0, _INSTR_DIR)
from instrument_registry import (  # noqa: E402
    TENOR_SAX, RHODES, DOUBLE_BASS, DRUM_KIT)

# ---------------------------------------------------------------------------
# Project layout / identity
# ---------------------------------------------------------------------------
GENRE = "Lounge"
STYLE = "lounge"
PROJECT = "329-lounge-pso-swarm"
BASE = os.path.join("/opt/data/projects/Styles", GENRE, PROJECT)
MIDI_DIR = os.path.join(BASE, "MIDI")
AUDIO_DIR = os.path.join(BASE, "Audio")
ANALYSIS_DIR = os.path.join(BASE, "Analysis")
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR):
    os.makedirs(d, exist_ok=True)

BPM = 90
TPB = 480
BPB = 4
BAR = TPB * BPB                     # 1920
QUARTER = 480
EIGHTH = 240
SIXTEENTH = 120
GRID = 240                          # 8th (audit grid)

KEY_NAME = "F major (ionian)"
TONIC_PC = 5                        # F
INTERVALS = [0, 2, 4, 5, 7, 9, 11]  # ionian step pattern
KEY_PCS = sorted({(TONIC_PC + iv) % 12 for iv in INTERVALS})  # {0,2,4,5,7,9,10}

PC_NAME = {0: "C", 1: "Db", 2: "D", 3: "Eb", 4: "E", 5: "F", 6: "Gb",
           7: "G", 8: "Ab", 9: "A", 10: "Bb", 11: "B"}

# deterministic seed
raw_seed = 2026120623
RNG = random.Random(raw_seed)

# ---------------------------------------------------------------------------
# Form + harmoniser (method-driven order, deterministic from raw_seed)
# ---------------------------------------------------------------------------
FORM = pick_form(STYLE, RNG)                       # -> blues-12
_sections_built = form_to_sections(FORM)           # (names, bars_per)
SECTIONS = list(zip(_sections_built[0], _sections_built[1]))
TOTAL_BARS = sum(b for _, b in SECTIONS)           # 12
TOTAL_TICKS = TOTAL_BARS * BAR

_HARM = select_harmonizer("117", RNG)              # -> chordarp
_ORDER = compose_order_for(_HARM)                  # -> harmony-first
HVOICE = voice_harmonizer(_HARM)                   # ChordArpHarmonizer instance

hz_seed = int(hashlib.md5(
    (STYLE + KEY_NAME + str(BPM) + str(TOTAL_BARS) + PROJECT).encode()
).hexdigest()[:8], 16) % 100000

_full_plan = harmonizer_plan(_HARM, "F",
                             [n for n, _ in SECTIONS],
                             [b for _, b in SECTIONS],
                             style=STYLE, seed=raw_seed)
PLAN_CHORDS = list(_full_plan.chords)              # 12 Chord objects

# Voices + instruments (registry)
VOICES = ["Lead", "Harmony", "Bass", "Drums"]
VOICE_PROGRAMS = [TENOR_SAX.midi_program, RHODES.midi_program,
                  DOUBLE_BASS.midi_program, DRUM_KIT.midi_program]
VOICE_CHANNELS = [0, 1, 2, 9]   # drums on channel 9

# ---------------------------------------------------------------------------
# Particle Swarm Optimization core (method 117 PSOC)
# ---------------------------------------------------------------------------
# Dimension = one lead note (2 notes per bar). Each position = a continuous
# MIDI pitch float in [LO, HI]. Velocity attraction -> personal best + global
# best. Fitness rewards chord-tone proximity, interval smoothness, tonic pull.
NOTES_PER_BAR = 2
D = TOTAL_BARS * NOTES_PER_BAR            # 24 dimensions

LEAD_LO, LEAD_HI = 54.0, 78.0            # tenor sax range (continuous search)

P_COUNT = 40      # particles
I_MAX = 80        # iterations
W = 0.72          # inertia
C1 = 1.5          # cognitive weight
C2 = 1.5          # social weight

LEAD_LO_I, LEAD_HI_I = 54, 78             # integer register for phase 2
HARM_LO, HARM_HI = 48, 72                 # Rhodes
BASS_LO, BASS_HI = 28, 48                 # Double bass


def bar_of(note_idx):
    return note_idx // NOTES_PER_BAR


def chord_tones_abs(bar):
    return sorted(PLAN_CHORDS[bar].chord_tones())


def chord_pcs(bar):
    return sorted({t % 12 for t in PLAN_CHORDS[bar].chord_tones()})


def chord_tones(bar, lo, hi):
    out = set()
    for octv in range(-3, 11):
        for t in chord_tones_abs(bar):
            n = t + 12 * octv
            if lo <= n <= hi:
                out.add(n)
    if not out:
        root = PLAN_CHORDS[bar].root_midi
        while root < lo:
            root += 12
        while root > hi:
            root -= 12
        out.add(root)
    return sorted(out)


def to_register(pitch, lo, hi):
    p = int(pitch)
    while p < lo:
        p += 12
    while p > hi:
        p -= 12
    return p


CHORD_PCS_BY_BAR = {b: chord_pcs(b) for b in range(TOTAL_BARS)}


def _nearest_chord_tone(pitch, bar, lo, hi):
    ct = chord_tones(bar, lo, hi)
    return min(ct, key=lambda t: abs(t - pitch))


def _fitness(x):
    """Higher is better. x = list of D continuous pitches."""
    total = 0.0
    for i in range(D):
        b = bar_of(i)
        p = x[i]
        # (1) chord-tone gravity: reward proximity to nearest chord tone
        ct = chord_tones(b, LEAD_LO_I - 12, LEAD_HI_I + 12)
        nearest = min(ct, key=lambda t: abs(t - p))
        total -= abs(p - nearest) * 1.0
        # (2) tonal pull: small reward for being near a tonic-ish (F or C)
        pc = p % 12.0
        tonic_dists = [abs(pc - 5.0), abs(pc - 0.0), abs(pc - 7.0)]
        total -= min(tonic_dists) * 0.3
        # (3) smoothness: penalize large consecutive intervals
        if i > 0:
            interval = abs(p - x[i - 1])
            if interval > 12.0:
                total -= (interval - 12.0) * 0.6
    return total


def run_pso():
    """Optimize D-dimensional lead contour. Returns gbest positions (float)."""
    lo = LEAD_LO
    hi = LEAD_HI
    positions = [[RNG.uniform(lo, hi) for _ in range(D)]
                 for _ in range(P_COUNT)]
    velocities = [[RNG.uniform(-1.0, 1.0) for _ in range(D)]
                  for _ in range(P_COUNT)]
    pbest = [list(p) for p in positions]
    pbest_fit = [_fitness(p) for p in positions]

    gbest_idx = max(range(P_COUNT), key=lambda i: pbest_fit[i])
    gbest = list(pbest[gbest_idx])
    gbest_fit = pbest_fit[gbest_idx]

    for _ in range(I_MAX):
        for i in range(P_COUNT):
            for d in range(D):
                r1 = RNG.random()
                r2 = RNG.random()
                v = (W * velocities[i][d]
                     + C1 * r1 * (pbest[i][d] - positions[i][d])
                     + C2 * r2 * (gbest[d] - positions[i][d]))
                velocities[i][d] = v
                positions[i][d] = min(hi, max(lo, positions[i][d] + v))
        for i in range(P_COUNT):
            f = _fitness(positions[i])
            if f > pbest_fit[i]:
                pbest_fit[i] = f
                pbest[i] = list(positions[i])
            if f > gbest_fit:
                gbest_fit = f
                gbest = list(positions[i])
    return gbest, gbest_fit


def section_start_bars(si):
    return sum(b for _, b in SECTIONS[:si])


# ---------------------------------------------------------------------------
# Convenience helpers
# ---------------------------------------------------------------------------
def snap_grid(t, grid=EIGHTH):
    return int(round(t / float(grid)) * grid)


def rel_events(abs_events, s_start, s_len):
    out = []
    for e in abs_events:
        s = e.start_tick - s_start
        en = e.end_tick - s_start
        if en <= 0 or s >= s_len:
            continue
        s = max(0, s)
        en = min(s_len, en)
        if en <= s:
            en = min(s_len, s + EIGHTH)
        out.append(MusicEvent(pitch=e.pitch, volume=e.volume,
                              start_tick=s, end_tick=en))
    out.sort(key=lambda e: e.start_tick)
    out.append(MusicEvent(pitch=0, volume=0,
                          start_tick=max(0, s_len - 10), end_tick=s_len))
    return out


# ---------------------------------------------------------------------------
# Phase 1: raw PSO global-best contour, single voice, off-grid float
# ---------------------------------------------------------------------------
def build_raw_content(gbest):
    """Phase 1: unquantized PSO contour -> raw float pitch events."""
    events = []
    for i in range(D):
        b = bar_of(i)
        pitch = gbest[i]
        # off-grid onset: grid quarter + continuous jitter
        base_onset = b * BAR + (i % NOTES_PER_BAR) * QUARTER
        onset = base_onset + (i % 3) * 40.0     # 40-tick jitter -> off-grid
        vel = int(min(110, 60 + 4 * (i % NOTES_PER_BAR)))
        events.append({
            "pitch": pitch, "start": onset, "vel": vel,
            "bar": b, "section": SECTIONS[0][0], "voice": 0,
        })
    events.sort(key=lambda e: (e["start"], e["pitch"]))
    return events


def build_phase1(raw_events):
    comp = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BPB)
    comp.create_matrix(num_voices=1, num_sections=len(SECTIONS))
    comp.add_voice("RawPSO", program=TENOR_SAX.midi_program, channel=0)
    for name, bars in SECTIONS:
        comp.add_section(name, bars=bars)
    for si, (name, bars) in enumerate(SECTIONS):
        s_start = section_start_bars(si) * BAR
        s_ticks = bars * BAR
        seg = []
        for e in raw_events:
            p = int(round(e["pitch"]))
            p = max(40, min(96, p))
            s = int(round(e["start"]))
            seg.append(MusicEvent(pitch=p, volume=e["vel"],
                                  start_tick=s, end_tick=s + EIGHTH))
        seg.sort(key=lambda e: e.start_tick)
        comp.set_unit(0, si, MusicUnit(events=rel_events(seg, s_start, s_ticks)))
    ok, msg = comp.validate()
    if not ok:
        raise RuntimeError(f"phase1 validate failed: {msg}")
    return comp


# ---------------------------------------------------------------------------
# Phase 2: Lounge texture (4 voices, chordarp harmony, 8th-grid quantized)
# ---------------------------------------------------------------------------
def build_lead(raw_events):
    """Tenor sax lead: PSO contour -> chord-tone snap, 8th-grid swing pulse."""
    events = []
    seen = set()
    for e in raw_events:
        bar = min(TOTAL_BARS - 1, e["bar"])
        ct = chord_tones(bar, LEAD_LO_I, LEAD_HI_I)
        if not ct:
            continue
        p = min(ct, key=lambda t: abs(t - e["pitch"]))
        onset = snap_grid(int(e["start"]))
        onset = min(onset, (bar + 1) * BAR - EIGHTH)
        if onset in seen:
            continue
        seen.add(onset)
        dur = EIGHTH + SIXTEENTH if RNG.random() < 0.25 else EIGHTH + QUARTER
        end = min((bar + 1) * BAR, onset + dur)
        events.append(MusicEvent(pitch=p, volume=e["vel"],
                                 start_tick=onset, end_tick=end))
    events.sort(key=lambda e: (e.start_tick, e.pitch))
    return events


def build_harmony():
    """Rhodes harmony voice -- voiced by the chordarp harmoniser, snapped to
    the 8th grid AND to chord tones."""
    harm_events = HVOICE.voice(_full_plan, key="F", seed=raw_seed)
    out = []
    seen = set()
    for e in harm_events:
        if e.pitch <= 0:
            continue
        onset = snap_grid(e.start_tick, EIGHTH)
        bar = min(TOTAL_BARS - 1, onset // BAR)
        ct = chord_tones(bar, HARM_LO, HARM_HI)
        if not ct:
            continue
        p = min(ct, key=lambda t: abs(t - e.pitch))
        key = (onset, p)
        if key in seen:
            continue
        seen.add(key)
        end = min(onset + QUARTER + EIGHTH, e.end_tick)
        out.append(MusicEvent(pitch=p, volume=e.volume,
                              start_tick=onset, end_tick=max(onset + EIGHTH, end)))
    return sorted(out, key=lambda e: (e.start_tick, e.pitch))


def build_bass():
    """Walking double bass: chord tones only (root, fifth, octave, third),
    all diatonic to F major and in-chord, 8th-grid aligned."""
    events = []
    for bar in range(TOTAL_BARS):
        c = PLAN_CHORDS[bar]
        root = to_register(c.root_midi - 12, BASS_LO, BASS_HI)
        cts = chord_tones(bar, BASS_LO, BASS_HI)
        fifth = min(cts, key=lambda t: abs(t - (root + 7)))
        third = min(cts, key=lambda t: abs(t - (root + 4)))
        t0 = bar * BAR
        events.append(MusicEvent(pitch=root, volume=88,
                                 start_tick=t0,
                                 end_tick=t0 + QUARTER + EIGHTH))
        events.append(MusicEvent(pitch=fifth, volume=80,
                                 start_tick=t0 + QUARTER,
                                 end_tick=t0 + QUARTER + EIGHTH))
        events.append(MusicEvent(pitch=root + 12 if root + 12 <= BASS_HI else root,
                                 volume=84,
                                 start_tick=t0 + 2 * QUARTER,
                                 end_tick=t0 + 2 * QUARTER + QUARTER))
        events.append(MusicEvent(pitch=third, volume=76,
                                 start_tick=t0 + 3 * QUARTER,
                                 end_tick=t0 + 3 * QUARTER + QUARTER))
    events.sort(key=lambda e: e.start_tick)
    return events


def build_drums():
    """Lounge kit (channel 9): brushed snare on 2&4, kick on 1&3, ride/hi-hat."""
    KICK, SNARE, RIDE, HH = 36, 38, 51, 42
    events = []
    for bar in range(TOTAL_BARS):
        t0 = bar * BAR
        # soft kick on 1 and 3
        events.append(MusicEvent(pitch=KICK, volume=52,
                                 start_tick=t0,
                                 end_tick=t0 + SIXTEENTH))
        events.append(MusicEvent(pitch=KICK, volume=48,
                                 start_tick=t0 + 2 * QUARTER,
                                 end_tick=t0 + 2 * QUARTER + SIXTEENTH))
        # brushed snare on 2 and 4
        events.append(MusicEvent(pitch=SNARE, volume=44,
                                 start_tick=t0 + QUARTER,
                                 end_tick=t0 + QUARTER + SIXTEENTH // 2))
        events.append(MusicEvent(pitch=SNARE, volume=44,
                                 start_tick=t0 + 3 * QUARTER,
                                 end_tick=t0 + 3 * QUARTER + SIXTEENTH // 2))
        # ride cymbal: quarter pulse
        for o in range(0, 4):
            events.append(MusicEvent(pitch=RIDE, volume=58,
                                     start_tick=t0 + o * QUARTER,
                                     end_tick=t0 + o * QUARTER + SIXTEENTH))
    events.sort(key=lambda e: e.start_tick)
    return events


def build_phase2(vmap):
    comp = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BPB)
    comp.create_matrix(num_voices=len(VOICES), num_sections=len(SECTIONS))
    row_map = {}
    for name, prog, ch in zip(VOICES, VOICE_PROGRAMS, VOICE_CHANNELS):
        row_map[name] = comp.add_voice(name, program=prog, channel=ch)
    for name, bars in SECTIONS:
        comp.add_section(name, bars=bars)
    for si, (name, bars) in enumerate(SECTIONS):
        s_start = section_start_bars(si) * BAR
        s_ticks = bars * BAR
        for vname, all_ev in vmap.items():
            seg = [e for e in all_ev if s_start <= e.start_tick < s_start + s_ticks]
            comp.set_unit(row_map[vname], si,
                          MusicUnit(events=rel_events(seg, s_start, s_ticks)))
    ok, msg = comp.validate()
    if not ok:
        raise RuntimeError(f"phase2 validate failed: {msg}")
    return comp


# ---------------------------------------------------------------------------
# Audits
# ---------------------------------------------------------------------------
def count_offgrid(events, grid=GRID):
    off = sum(1 for e in events if e.pitch > 0 and e.start_tick % grid != 0)
    return off, sum(1 for e in events if e.pitch > 0)


def tiered_audit(events):
    return audit_voice(events, KEY_PCS, chord_pcs_by_bar=CHORD_PCS_BY_BAR,
                       strong_grid=(0,), bar_ticks=BAR, grid=EIGHTH)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    gbest, gbest_fit = run_pso()
    print(f"PSO converged: gbest_fit={gbest_fit:.2f} over {I_MAX} iters, "
          f"{P_COUNT} particles, {D} dims")

    raw_events = build_raw_content(gbest)
    print("Phase-1 raw PSO events:", len(raw_events))
    phase1 = build_phase1(raw_events)
    phase1_mid = os.path.join(MIDI_DIR, PROJECT + "-phase1.mid")
    phase1.to_midi(phase1_mid)
    write_provenance(
        phase1_mid, AI_ASSISTED,
        "musicom composition 329 (phase=1 raw content, method 117 PSOC)",
        parameters={"bpm": BPM, "bars": TOTAL_BARS, "seed": raw_seed,
                    "phase": 1, "quantized": False, "key": KEY_NAME,
                    "form": FORM + " " + str([b for _, b in SECTIONS]),
                    "style": STYLE,
                    "method": "117 PSOC (Particle Swarm Optimization)",
                    "pso": {"particles": P_COUNT, "iterations": I_MAX,
                            "w": W, "c1": C1, "c2": C2,
                            "gbest_fit": round(gbest_fit, 3)}},
        notes="Raw Particle Swarm Optimization global-best contour -> single "
              "tenor sax lead, off-grid float pitch traversal. PSO: inertia "
              "w=0.72, cognitive/social c1=c2=1.5, 40 particles x 80 iters, "
              "24-dim lead space (2 notes/bar x 12 bars).")
    write_grid_visualization(
        phase1.matrix,
        os.path.join(ANALYSIS_DIR, "grid_visualization_phase1.txt"),
        voice_names=["RawPSO"], bpm=BPM)

    # ---- Phase 2 lounge rules (4 voices, harmony voiced by chordarp) --------
    vmap = {"Lead": build_lead(raw_events), "Harmony": build_harmony(),
            "Bass": build_bass(), "Drums": build_drums()}
    phase2 = build_phase2(vmap)

    pitched = (vmap["Lead"] + vmap["Harmony"] + vmap["Bass"])
    off, tot = count_offgrid(pitched)
    off16, tot16 = count_offgrid(pitched, grid=SIXTEENTH)
    print(f"Perfect-layer off-8th (pitched): {off}/{tot}")
    print(f"Perfect-layer off-16th (pitched): {off16}/{tot16}")
    assert off == 0, f"perfect layer has {off} off-8th onsets"
    assert off16 == 0, f"perfect layer has {off16} off-16th onsets"

    tiered = {}
    for vname in ["Lead", "Harmony", "Bass"]:
        r = tiered_audit(vmap[vname])
        tiered[vname] = {
            "audible": r.audible, "strong_ok": r.strong_ok,
            "weak_in_scale": r.weak_in_scale,
            "untagged_out_of_scale": r.untagged_out_of_scale,
            "tagged_non_resolving": r.tagged_non_resolving,
            "strong_violations": r.strong_violations, "passes": r.passes,
        }
        assert r.passes, f"tiered audit failed for {vname}: {r.summary()}"
        print(f"  {vname}: {r.summary()}")

    write_grid_visualization(
        phase2.matrix,
        os.path.join(ANALYSIS_DIR, "grid_visualization.txt"),
        voice_names=VOICES, bpm=BPM)

    # ---- dual-version export (perfect + humanized) -------------------------
    hz_instruments = {
        "Lead": TENOR_SAX.humanize_dna,
        "Harmony": RHODES.humanize_dna,
        "Bass": DOUBLE_BASS.humanize_dna,
        "Drums": DRUM_KIT.humanize_dna,
    }
    perfect_path = os.path.join(MIDI_DIR, PROJECT + "-perfect.mid")
    humanized_path = os.path.join(MIDI_DIR, PROJECT + "-humanized.mid")
    hz = export_dual(phase2, perfect_path, humanized_path,
                     style=STYLE, seed=hz_seed, bpm=BPM,
                     instruments=hz_instruments)

    def _hz_stats():
        out = {}
        for vname, d in hz.items():
            out[vname] = {
                "seed": d.get("seed"),
                "n_notes": d.get("n_notes"),
                "mean_abs_shift_ticks": d.get("mean_abs_shift_ticks"),
                "max_abs_shift_ticks": d.get("max_abs_shift_ticks"),
                "mean_abs_vel_delta": d.get("mean_abs_vel_delta"),
                "timing_sigma_ticks": d.get("timing_sigma_ticks"),
            }
        return out

    _hs = _hz_stats()

    # ---- provenance for phase-2 exports ------------------------------------
    for label, path in [("perfect", perfect_path), ("humanized", humanized_path)]:
        write_provenance(
            path, AI_ASSISTED,
            f"musicom composition 329 (phase=2 rules, {label} layer, method 117 PSOC)",
            parameters={"bpm": BPM, "bars": TOTAL_BARS, "seed": raw_seed,
                        "phase": 2, "humanize": (label == "humanized"),
                        "humanize_seed": hz_seed, "key": KEY_NAME,
                        "form": FORM, "style": STYLE,
                        "harmoniser": _HARM, "compose_order": _ORDER,
                        "method": "117 PSOC"},
            notes="Phase-2 8th-grid-snapped, chordarp-harmonized lounge texture. "
                  "PSO global-best contour snapped to chord tones.")

    # ---- save audit results -------------------------------------------------
    with open(os.path.join(ANALYSIS_DIR, "summary.json"), "w") as f:
        json.dump({
            "pso": {"particles": P_COUNT, "iterations": I_MAX, "dims": D,
                    "w": W, "c1": C1, "c2": C2,
                    "gbest_fit": round(gbest_fit, 3)},
            "phase1_events": len(raw_events),
            "off_8th_perfect": off, "off_16th_perfect": off16,
            "tiered_audit": tiered,
            "chords": [str(c) for c in PLAN_CHORDS],
            "humanize": {
                "seed": hz_seed,
                "profiles": {v: str(p) for v, p in hz.get("profiles", {}).items()},
                "stats": _hs,
            },
        }, f, indent=2)

    print(f"Humanize seed: {hz_seed}")
    print("Hz stats:", json.dumps(_hs, indent=2))
    print("DONE. MIDI files written.")


if __name__ == "__main__":
    main()
