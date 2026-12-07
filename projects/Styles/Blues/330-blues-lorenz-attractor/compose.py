# -*- coding: utf-8 -*-
"""330-blues-lorenz-attractor -- Blues via Strange Attractor Trajectory Mapping.

Nightly composition job (2026-12-07). Selection (seeded 2026120723):
style=Blues, method=043 Strange Attractor Trajectory Mapping (SATM, CONCRETE
layer, Nature-Led paradigm), form=blues-12 (12 bars, 1 section),
harmoniser=satb (template source), compose_order=lead-first, key=E major
(ionian), 100 BPM.

MUSICAL DNA
  - Key E major (ionian) = pc {E,F#,G#,A,B,C#,D#} = {4,6,8,9,11,1,3}; tonic E=4.
  - 100 BPM, 4/4, 480 TPB, BAR=1920, quarter=480, 8th=240, 16th=120.
  - Method 043 SATM: integrate the Lorenz attractor (sigma=10, rho=28,
    beta=8/3) as a chaotic dynamical system; sample a 24-point trajectory.
    x -> pitch register (harmonica sweet spot), y -> onset micro-jitter,
    z -> velocity. Chaotic = bounded, aperiodic, always-wandering contour.
  - 4-voice Blues texture: Lead (Harmonica 22), Harmony (Piano 1), Bass
    (Electric Bass 33), Drums (Drum Kit, ch 9).

TWO-PHASE
  Phase 1 (raw): single harmonica lead, unquantized Lorenz x-y-z trajectory,
    off-grid continuous onsets, float pitches.
  Phase 2 (rules): lead/bass snap to chord tones, 8th-grid snap, 4-voice
    texture; harmony voice voiced by the SATB harmoniser's voice() (lead-first:
    the melody is the soprano, SATB voices alto/tenor under it).
  Dual-version: export_dual -> -perfect.mid (grid-locked) + -humanized.mid.

HARMONISER: select_harmonizer("043", rng) -> "satb" (043 has no harmonic
phase-1 reading -> method source dropped, template harmoniser drawn).
compose_order = lead-first (SATB derives chords from the melody).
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
    HARMONICA, PIANO, ELECTRIC_BASS, DRUM_KIT)

# ---------------------------------------------------------------------------
# Project layout / identity
# ---------------------------------------------------------------------------
GENRE = "Blues"
STYLE = "blues"
PROJECT = "330-blues-lorenz-attractor"
BASE = os.path.join("/opt/data/projects/Styles", GENRE, PROJECT)
MIDI_DIR = os.path.join(BASE, "MIDI")
AUDIO_DIR = os.path.join(BASE, "Audio")
ANALYSIS_DIR = os.path.join(BASE, "Analysis")
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR):
    os.makedirs(d, exist_ok=True)

BPM = 100
TPB = 480
BPB = 4
BAR = TPB * BPB                     # 1920
QUARTER = 480
EIGHTH = 240
SIXTEENTH = 120
GRID = 240                          # 8th (audit grid)

KEY_NAME = "E major (ionian)"
TONIC_PC = 4                        # E
INTERVALS = [0, 2, 4, 5, 7, 9, 11]  # ionian step pattern
KEY_PCS = sorted({(TONIC_PC + iv) % 12 for iv in INTERVALS})  # {1,3,4,6,8,9,11}

PC_NAME = {0: "C", 1: "Db", 2: "D", 3: "Eb", 4: "E", 5: "F", 6: "Gb",
           7: "G", 8: "Ab", 9: "A", 10: "Bb", 11: "B"}

# deterministic seed
raw_seed = 2026120723
RNG = random.Random(raw_seed)

# ---------------------------------------------------------------------------
# Form + harmoniser (method-driven order, deterministic from raw_seed)
# ---------------------------------------------------------------------------
FORM = pick_form(STYLE, RNG)                       # -> blues-12
_sections_built = form_to_sections(FORM)           # (['Blues'], [12])
SECTIONS = list(zip(_sections_built[0], _sections_built[1]))
TOTAL_BARS = sum(b for _, b in SECTIONS)           # 12
TOTAL_TICKS = TOTAL_BARS * BAR

# Harmoniser drawn on a DEDICATED seeded stream (not the pick_form RNG), so the
# draw is independent of how many values pick_form consumes — deterministic and
# reproducible. draw = select_harmonizer("043", Random(raw_seed)) -> "satb".
_harm_rng = random.Random(raw_seed)
_HARM = select_harmonizer("043", _harm_rng)        # -> satb
_ORDER = compose_order_for(_HARM)                  # -> lead-first
HVOICE = voice_harmonizer(_HARM)                   # SATBHarmonizer instance

hz_seed = int(hashlib.md5(
    (STYLE + KEY_NAME + str(BPM) + str(TOTAL_BARS) + PROJECT).encode()
).hexdigest()[:8], 16) % 100000

# Blues-rock progression (I-IV-I-V) tiled over 12 bars -> then force a final
# I for cadence closure (the tiled plan leaves bar 12 on the V turnaround).
_full_plan = harmonizer_plan(_HARM, "E",
                             [n for n, _ in SECTIONS],
                             [b for _, b in SECTIONS],
                             style="blues-rock", seed=raw_seed)
_PLAN_CHORDS = list(_full_plan.chords)
# cadence closure: last bar -> tonic I (E), not the V turnaround
from workflows.harmony_plan import Chord, HarmonyPlan  # noqa: E402
_final = Chord(root_midi=52, quality="maj", degree="I")
_PLAN_CHORDS[-1] = _final
_full_plan = HarmonyPlan(chords=tuple(_PLAN_CHORDS))
PLAN_CHORDS = _PLAN_CHORDS

# Voices + instruments (registry)
VOICES = ["Lead", "Harmony", "Bass", "Drums"]
VOICE_PROGRAMS = [HARMONICA.midi_program, PIANO.midi_program,
                  ELECTRIC_BASS.midi_program, DRUM_KIT.midi_program]
VOICE_CHANNELS = [0, 1, 2, 9]   # drums on channel 9

# ---------------------------------------------------------------------------
# Lorenz attractor core (method 043 SATM)
# ---------------------------------------------------------------------------
# x -> pitch, y -> onset jitter, z -> velocity. Chaotic, bounded, aperiodic.
NOTES_PER_BAR = 2
N_NOTES = TOTAL_BARS * NOTES_PER_BAR        # 24

LEAD_LO, LEAD_HI = 60, 79                    # harmonica sweet spot
HARM_LO, HARM_HI = 48, 79                    # piano
BASS_LO, BASS_HI = 32, 52                    # electric bass


def lorenz_trace(n=N_NOTES, dt=0.008, skip=4000, decimate=220):
    """Integrate the Lorenz attractor; return n (x, y, z) samples."""
    sigma, rho, beta = 10.0, 28.0, 8.0 / 3.0
    x = RNG.uniform(-8.0, 8.0)
    y = RNG.uniform(-8.0, 8.0)
    z = RNG.uniform(12.0, 30.0)
    out = []
    step = 0
    while len(out) < n:
        dx = sigma * (y - x)
        dy = x * (rho - z) - y
        dz = x * y - beta * z
        x += dx * dt
        y += dy * dt
        z += dz * dt
        step += 1
        if step < skip:
            continue
        if step % decimate == 0:
            out.append((x, y, z))
    return out


def section_start_bars(si):
    return sum(b for _, b in SECTIONS[:si])


# ---------------------------------------------------------------------------
# Convenience helpers
# ---------------------------------------------------------------------------
def snap_grid(t, grid=EIGHTH):
    return int(round(t / float(grid)) * grid)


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
# Phase 1: raw Lorenz trajectory, single voice, off-grid float pitch
# ---------------------------------------------------------------------------
def build_raw_content(trace):
    xs = [p[0] for p in trace]
    ys = [p[1] for p in trace]
    zs = [p[2] for p in trace]
    xmin, xmax = min(xs), max(xs)
    zmin, zmax = min(zs), max(zs)
    events = []
    for i, (x, y, z) in enumerate(trace):
        b = i // NOTES_PER_BAR
        xn = (x - xmin) / max(xmax - xmin, 1e-9)
        yn = y / 30.0                               # ~[-1, 1]
        zn = (z - zmin) / max(zmax - zmin, 1e-9)
        pitch = LEAD_LO + xn * (LEAD_HI - LEAD_LO)  # float
        base_onset = b * BAR + (i % NOTES_PER_BAR) * QUARTER
        onset = base_onset + int(yn * 40.0)         # off-grid micro-jitter
        vel = int(62 + zn * 48)                     # 62..110
        events.append({
            "pitch": pitch, "start": onset, "vel": vel, "bar": b,
            "section": SECTIONS[0][0], "voice": 0,
        })
    events.sort(key=lambda e: (e["start"], e["pitch"]))
    return events


def build_phase1(raw_events):
    comp = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BPB)
    comp.create_matrix(num_voices=1, num_sections=len(SECTIONS))
    comp.add_voice("RawLorenz", program=HARMONICA.midi_program, channel=0)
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
# Phase 2: Blues texture (4 voices, satb harmony, 8th-grid quantized)
# ---------------------------------------------------------------------------
def build_lead(raw_events):
    """Harmonica lead: Lorenz contour -> chord-tone snap, 8th-grid swing pulse.

    Pitch is snapped to the chord of the bar the FINAL (grid-snapped) onset
    lands in — not the raw event's pre-jitter bar — so every note is in-chord
    for the bar it actually occupies."""
    events = []
    seen = set()
    for e in raw_events:
        onset = snap_grid(int(e["start"]))
        onset = max(0, onset)
        bar = min(TOTAL_BARS - 1, onset // BAR)
        ct = chord_tones(bar, LEAD_LO, LEAD_HI)
        if not ct:
            continue
        p = min(ct, key=lambda t: abs(t - e["pitch"]))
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


def build_harmony(lead_dicts):
    """Piano harmony -- voiced by the SATB harmoniser (melody-derived), then
    snapped to the 8th grid AND to chord tones."""
    harm_events = HVOICE.voice(_full_plan, key="E", seed=raw_seed, lead=lead_dicts)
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
    """Walking electric bass: chord tones only (root, fifth, octave, third),
    all diatonic to E major and in-chord, 8th-grid aligned."""
    events = []
    for bar in range(TOTAL_BARS):
        c = PLAN_CHORDS[bar]
        root = to_register(c.root_midi - 12, BASS_LO, BASS_HI)
        cts = chord_tones(bar, BASS_LO, BASS_HI)
        fifth = min(cts, key=lambda t: abs(t - (root + 7)))
        third = min(cts, key=lambda t: abs(t - (root + 4)))
        t0 = bar * BAR
        events.append(MusicEvent(pitch=root, volume=88,
                                 start_tick=t0, end_tick=t0 + QUARTER + EIGHTH))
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
    """Blues kit (channel 9): kick 1&3, snare backbeat 2&4, ride 8th pulse."""
    KICK, SNARE, RIDE = 36, 38, 51
    events = []
    for bar in range(TOTAL_BARS):
        t0 = bar * BAR
        events.append(MusicEvent(pitch=KICK, volume=60,
                                 start_tick=t0, end_tick=t0 + SIXTEENTH))
        events.append(MusicEvent(pitch=KICK, volume=50,
                                 start_tick=t0 + 2 * QUARTER,
                                 end_tick=t0 + 2 * QUARTER + SIXTEENTH))
        events.append(MusicEvent(pitch=SNARE, volume=62,
                                 start_tick=t0 + QUARTER,
                                 end_tick=t0 + QUARTER + SIXTEENTH // 2))
        events.append(MusicEvent(pitch=SNARE, volume=62,
                                 start_tick=t0 + 3 * QUARTER,
                                 end_tick=t0 + 3 * QUARTER + SIXTEENTH // 2))
        for o in range(0, 8):
            events.append(MusicEvent(pitch=RIDE, volume=54,
                                     start_tick=t0 + o * EIGHTH,
                                     end_tick=t0 + o * EIGHTH + SIXTEENTH // 2))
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
                       strong_grid=(0, 960), bar_ticks=BAR, grid=EIGHTH)


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def main():
    trace = lorenz_trace()
    print(f"Lorenz trajectory: {len(trace)} samples "
          f"(x spans {min(p[0] for p in trace):.2f}.."
          f"{max(p[0] for p in trace):.2f})")

    raw_events = build_raw_content(trace)
    print("Phase-1 raw Lorenz events:", len(raw_events))
    phase1 = build_phase1(raw_events)
    phase1_mid = os.path.join(MIDI_DIR, PROJECT + "-phase1.mid")
    phase1.to_midi(phase1_mid)
    write_provenance(
        phase1_mid, AI_ASSISTED,
        "musicom composition 330 (phase=1 raw content, method 043 SATM)",
        parameters={"bpm": BPM, "bars": TOTAL_BARS, "seed": raw_seed,
                    "phase": 1, "quantized": False, "key": KEY_NAME,
                    "form": FORM + " " + str([b for _, b in SECTIONS]),
                    "style": STYLE,
                    "method": "043 SATM (Strange Attractor Trajectory Mapping)",
                    "lorenz": {"sigma": 10.0, "rho": 28.0, "beta": 8.0 / 3.0,
                               "samples": N_NOTES}},
        notes="Raw Lorenz attractor trajectory (sigma=10, rho=28, beta=8/3) "
              "-> single harmonica lead, off-grid float pitch traversal. "
              "x->pitch, y->onset jitter, z->velocity.")
    write_grid_visualization(
        phase1.matrix,
        os.path.join(ANALYSIS_DIR, "grid_visualization_phase1.txt"),
        voice_names=["RawLorenz"], bpm=BPM)

    # ---- Phase 2 blues rules (4 voices, harmony voiced by satb) ----------
    lead_events = build_lead(raw_events)
    lead_dicts = [{"pitch": e.pitch, "volume": e.volume,
                   "start_tick": e.start_tick, "end_tick": e.end_tick}
                  for e in lead_events]
    vmap = {"Lead": lead_events, "Harmony": build_harmony(lead_dicts),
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

    # ---- dual-version export (perfect + humanized) -----------------------
    hz_instruments = {
        "Lead": HARMONICA.humanize_dna,
        "Harmony": PIANO.humanize_dna,
        "Bass": ELECTRIC_BASS.humanize_dna,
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

    # ---- provenance for phase-2 exports ----------------------------------
    for label, path in [("perfect", perfect_path), ("humanized", humanized_path)]:
        write_provenance(
            path, AI_ASSISTED,
            f"musicom composition 330 (phase=2 rules, {label} layer, method 043 SATM)",
            parameters={"bpm": BPM, "bars": TOTAL_BARS, "seed": raw_seed,
                        "phase": 2, "humanize": (label == "humanized"),
                        "humanize_seed": hz_seed, "key": KEY_NAME,
                        "form": FORM, "style": STYLE,
                        "harmoniser": _HARM, "compose_order": _ORDER,
                        "method": "043 SATM"},
            notes="Phase-2 8th-grid-snapped, satb-harmonized blues texture. "
                  "Lorenz global trajectory snapped to chord tones.")

    # ---- save audit results ----------------------------------------------
    with open(os.path.join(ANALYSIS_DIR, "summary.json"), "w") as f:
        json.dump({
            "lorenz": {"sigma": 10.0, "rho": 28.0, "beta": 8.0 / 3.0,
                       "samples": N_NOTES},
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
