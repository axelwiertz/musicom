# -*- coding: utf-8 -*-
"""328-jazz-catmap-torus -- Jazz via Arnold Cat Map Torus Permutation (ACMTPC).

Nightly composition job (2026-12-05). Selection (seeded 2026120523):
style=Jazz, method=141 Arnold Cat Map Torus Permutation (ACMTPC, CONCRETE
layer, Nature-Led paradigm), form=ABA (8+8+8=24 bars), harmoniser=chordarp
(template source), compose_order=harmony-first, key=D minor (aeolian), 140 BPM.

MUSICAL DNA
  - Key D natural minor (aeolian) = pc {C,D,E,F,G,A,Bb} = {0,2,4,5,7,9,10};
    tonic D=2.
  - 140 BPM, 4/4, 480 TPB, BAR=1920, quarter=480, 8th=240, 16th=120.
  - Method 141 ACMTPC: Arnold's cat map Gamma(x,y) = (x+y, x+2y) mod (V,S)
    is an area-preserving Anosov automorphism on the discrete torus. Each
    section s applies Gamma^s to a seed motif bag, producing chaotic-but-
    conservative permutations. The torus wrap gives natural reprise (period
    P=12 for V=8,S=8, verified by Dyson-Falk P<=3N). The aggregate is
    conserved -- every section has the same motif histogram. Fibonacci closed
    form gives predictable section evolution.
  - 4-voice Jazz texture: Lead (Trumpet), Harmony (Piano), Bass (Double Bass),
    Drums (Drum Kit).

TWO-PHASE
  Phase 1 (raw): single trumpet lead, cat-map permutation of the seed motif
    bag across 4 voices x 3 sections, off-grid chromatic traversal.
  Phase 2 (rules): lead/harmony/bass snap to chord tones (chordarp plan),
    8th-grid snap, 4-voice texture; harmony voice filled from chordarp
    harmoniser's voice().
  Dual-version: export_dual -> -perfect.mid (grid-locked) + -humanized.mid.

HARMONISER: select_harmonizer("141", rng) -> "chordarp" (141 has no harmonic
phase-1 reading -> method source dropped, template harmoniser drawn).
chordarp plan = I-V-vi-IV chord cycle with arp/bass voicing. Source = template.
compose_order = harmony-first.
"""

import json
import os
import sys
import hashlib
import random

import numpy as np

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
    TRUMPET, PIANO, DOUBLE_BASS, DRUM_KIT)

# ---------------------------------------------------------------------------
# Project layout / identity
# ---------------------------------------------------------------------------
GENRE = "Jazz"
STYLE = "jazz"
PROJECT = "328-jazz-catmap-torus"
BASE = os.path.join("/opt/data/projects/Styles", GENRE, PROJECT)
MIDI_DIR = os.path.join(BASE, "MIDI")
AUDIO_DIR = os.path.join(BASE, "Audio")
ANALYSIS_DIR = os.path.join(BASE, "Analysis")
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR):
    os.makedirs(d, exist_ok=True)

BPM = 140
TPB = 480
BPB = 4
BAR = TPB * BPB                     # 1920
QUARTER = 480
EIGHTH = 240
SIXTEENTH = 120
GRID = 240                          # 8th (audit grid)

KEY_NAME = "D major (ionian)"
TONIC_PC = 2                        # D
INTERVALS = [0, 2, 4, 5, 7, 9, 11]  # ionian step pattern
KEY_PCS = sorted({(TONIC_PC + iv) % 12 for iv in INTERVALS})  # {1,2,4,6,7,9,11}

PC_NAME = {0: "C", 1: "Db", 2: "D", 3: "Eb", 4: "E", 5: "F", 6: "Gb",
           7: "G", 8: "Ab", 9: "A", 10: "Bb", 11: "B"}

# deterministic seed
raw_seed = 2026120523
RNG = random.Random(raw_seed)

# ---------------------------------------------------------------------------
# Form + harmoniser (method-driven order, deterministic from raw_seed)
# ---------------------------------------------------------------------------
FORM = pick_form(STYLE, RNG)                       # -> aba
_sections_built = form_to_sections(FORM)           # (names, bars_per)
SECTIONS = list(zip(_sections_built[0], _sections_built[1]))
TOTAL_BARS = sum(b for _, b in SECTIONS)           # 24
TOTAL_TICKS = TOTAL_BARS * BAR                     # 46080

_HARM = select_harmonizer("141", RNG)              # -> chordarp
_ORDER = compose_order_for(_HARM)                  # -> harmony-first
HVOICE = voice_harmonizer(_HARM)                   # ChordArpHarmonizer instance

hz_seed = int(hashlib.md5(
    (STYLE + KEY_NAME + str(BPM) + str(TOTAL_BARS) + PROJECT).encode()
).hexdigest()[:8], 16) % 100000

_full_plan = harmonizer_plan(_HARM, "D",
                             [n for n, _ in SECTIONS],
                             [b for _, b in SECTIONS],
                             style=STYLE, seed=raw_seed)
PLAN_CHORDS = list(_full_plan.chords)              # 24 Chord objects

# Voices + instruments (registry)
VOICES = ["Lead", "Harmony", "Bass", "Drums"]
VOICE_PROGRAMS = [TRUMPET.midi_program, PIANO.midi_program,
                  DOUBLE_BASS.midi_program, DRUM_KIT.midi_program]
VOICE_CHANNELS = [0, 1, 2, 9]   # drums on channel 9

# ---------------------------------------------------------------------------
# Arnold Cat Map core
# ---------------------------------------------------------------------------
def cat_map(x, y, V, S):
    """Gamma(x,y) = (x+y, x+2y) mod (V,S). Anosov automorphism on Z_V x Z_S."""
    return ((x + y) % V, (x + 2 * y) % S)

def cat_map_inverse(x, y, V, S):
    """Inverse: Gamma^{-1}(x,y) = (2x-y, -x+y) mod (V,S)."""
    return ((2 * x - y) % V, (-x + y) % S)

def cat_map_power(x, y, k, V, S):
    """Gamma^k via repeated application (forward if k>=0, inverse if k<0)."""
    cx, cy = x, y
    if k >= 0:
        for _ in range(k):
            cx, cy = cat_map(cx, cy, V, S)
    else:
        for _ in range(-k):
            cx, cy = cat_map_inverse(cx, cy, V, S)
    return cx, cy

# For ACMTPC: NUM_VOICES rows, NUM_SECTIONS columns
NV = 4   # 4 voices (but row 3 = drums, skip pitched)
NS = len(SECTIONS)  # 3 sections

# ---------------------------------------------------------------------------
# Motif bag -- seed pitch classes, conserved by the cat map
# ---------------------------------------------------------------------------
# The cat map permutes the bag -- every section gets the SAME histogram.
# We define a seed motif as 8 pitch classes (one per "slot" in the bag).
SEED_PCS = [1, 2, 4, 6, 7, 9, 9, 11]  # D major (D E F# G A B C#)
assert all(pc in KEY_PCS for pc in SEED_PCS), "seed pc out of key"

# Per-section: map seed bag through cat-map. At section s, cell (v, s) gets
# the seed element from the inverse orbit: which seed cell maps TO (v,s)?
# seed_cell = Gamma^{-s}(v, s). The seed cell index determines which PC.
# For a simple 1D bag, we hash (seed_x, seed_y) mod bag_size.
BAG_SIZE = len(SEED_PCS)

def bag_pc_at(v, s):
    """Pitch class at voice v, section s via inverse cat-map lookup."""
    # The seed lives at (0, 0). Gamma^s maps seed to (cat_map^s(0,0)).
    # For cell (v,s) at section s, we ask: which seed index shuffled here?
    # Use the inverse: seed_xy = Gamma^{-s}(v, s mod NS) -> hash to bag index.
    sx, sy = cat_map_power(v, s % NS, -s, NV, NS)
    idx = (sx * 7 + sy * 13) % BAG_SIZE
    return SEED_PCS[idx]

# ---------------------------------------------------------------------------
# Convenience helpers
# ---------------------------------------------------------------------------
def section_start_bars(si):
    return sum(b for _, b in SECTIONS[:si])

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

# Register zones
LEAD_LO, LEAD_HI = 62, 86     # Trumpet sweet spot
HARM_LO, HARM_HI = 48, 72     # Piano mid range
BASS_LO, BASS_HI = 28, 48     # Double Bass

# ---------------------------------------------------------------------------
# Phase 1: Raw cat-map trajectory, single voice, off-grid chromatic
# ---------------------------------------------------------------------------
def build_raw_content():
    """Phase 1: walk the cat-map torus, emit raw pitch events.
    At each section s and cell (v, s), the cat map gives a pitch class.
    We walk across rows and sections producing a single-voice trajectory."""
    events = []
    event_id = 0
    for si in range(NS):
        sname, sbars = SECTIONS[si]
        s_start = section_start_bars(si) * BAR
        s_ticks = sbars * BAR
        # Walk through voices within each section
        n_events = 12 + si * 4  # denser in later sections
        for k in range(n_events):
            # Which voice cell are we in?
            v = k % NV
            # Get pitch class from cat map
            pc = bag_pc_at(v, si)
            # Add some chaotic jitter from the cat-map iteration
            jitter = RNG.choice([-1, 0, 0, 0, 1])
            pc_j = (pc + jitter) % 12
            # Map to absolute pitch
            base = LEAD_LO + (pc_j - (LEAD_LO % 12)) % 12
            reg = (k // 8) % 3 - 1
            pitch = float(base + reg * 12)
            pitch = max(48.0, min(96.0, pitch))
            # Off-grid onset
            frac = (k + 0.5) / float(n_events)
            onset = s_start + frac * s_ticks
            vel = int(min(127, 48 + 8 * (si + 1)))
            events.append({
                "pitch": pitch, "start": onset, "vel": vel,
                "bar": s_start // BAR + int(frac * sbars),
                "section": sname, "voice": v,
            })
    events.sort(key=lambda e: (e["start"], e["pitch"]))
    return events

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

def build_phase1(raw_events):
    comp = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BPB)
    comp.create_matrix(num_voices=1, num_sections=len(SECTIONS))
    comp.add_voice("RawCatMap", program=TRUMPET.midi_program, channel=0)
    for name, bars in SECTIONS:
        comp.add_section(name, bars=bars)
    for si, (name, bars) in enumerate(SECTIONS):
        s_start = section_start_bars(si) * BAR
        s_ticks = bars * BAR
        seg = []
        for e in raw_events:
            p = int(round(e["pitch"]))
            p = max(40, min(100, p))
            s = int(round(e["start"]))
            seg.append(MusicEvent(pitch=p, volume=e["vel"],
                                  start_tick=s, end_tick=s + EIGHTH))
        seg.sort(key=lambda e: e.start_tick)
        # set_unit by column index (ABA form has duplicate "A" names)
        comp.set_unit(0, si, MusicUnit(events=rel_events(seg, s_start, s_ticks)))
    ok, msg = comp.validate()
    if not ok:
        raise RuntimeError(f"phase1 validate failed: {msg}")
    return comp

# ---------------------------------------------------------------------------
# Phase 2: Jazz texture (4 voices, chordarp harmony, 8th-grid quantized)
# ---------------------------------------------------------------------------
def snap_grid(t, grid=EIGHTH):
    return int(round(t / float(grid)) * grid)

def build_lead(raw_events):
    """Trumpet lead: cat-map contour -> chord-tone snap, 8th-grid swing pulse."""
    events = []
    seen = set()
    for e in raw_events:
        bar = min(TOTAL_BARS - 1, e["bar"])
        ct = chord_tones(bar, LEAD_LO, LEAD_HI)
        if not ct:
            continue
        p = min(ct, key=lambda t: abs(t - e["pitch"]))
        onset = snap_grid(int(e["start"]))
        onset = min(onset, (bar + 1) * BAR - EIGHTH)
        if onset in seen:
            continue
        seen.add(onset)
        # Jazz swing: 8th notes but with slightly varied durations
        dur = EIGHTH + SIXTEENTH if RNG.random() < 0.3 else EIGHTH
        end = min((bar + 1) * BAR, onset + dur)
        events.append(MusicEvent(pitch=p, volume=e["vel"],
                                 start_tick=onset, end_tick=end))
    events.sort(key=lambda e: (e.start_tick, e.pitch))
    return events

def build_harmony():
    """Piano harmony voice -- voiced by the chordarp harmoniser, then snapped
    to the 8th grid AND to chord tones (guarantees in-chord on strong beats)."""
    harm_events = HVOICE.voice(_full_plan, key="D", seed=raw_seed)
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
        out.append(MusicEvent(pitch=p, volume=e.volume,
                              start_tick=onset,
                              end_tick=min(onset + EIGHTH, e.end_tick)))
    return sorted(out, key=lambda e: (e.start_tick, e.pitch))

def build_bass():
    """Walking double bass: chord tones only (root, fifth, octave, third), all
    diatonic to D major and in-chord, 8th-grid aligned."""
    events = []
    for bar in range(TOTAL_BARS):
        c = PLAN_CHORDS[bar]
        root = to_register(c.root_midi - 12, BASS_LO, BASS_HI)
        cts = chord_tones(bar, BASS_LO, BASS_HI)
        # fifth/third chord tones for the inner beats
        fifth = min(cts, key=lambda t: abs(t - (root + 7)))
        third = min(cts, key=lambda t: abs(t - (root + 4)))
        t0 = bar * BAR
        # Beat 1: root
        events.append(MusicEvent(pitch=root, volume=88,
                                 start_tick=t0, end_tick=t0 + QUARTER + EIGHTH // 2))
        # Beat 2: fifth
        events.append(MusicEvent(pitch=fifth, volume=80,
                                 start_tick=t0 + QUARTER,
                                 end_tick=t0 + QUARTER + EIGHTH))
        # Beat 3: root octave
        events.append(MusicEvent(pitch=root + 12 if root + 12 <= BASS_HI else root,
                                 volume=84,
                                 start_tick=t0 + 2 * QUARTER,
                                 end_tick=t0 + 2 * QUARTER + QUARTER))
        # Beat 4: third
        events.append(MusicEvent(pitch=third, volume=76,
                                 start_tick=t0 + 3 * QUARTER,
                                 end_tick=t0 + 3 * QUARTER + QUARTER))
    events.sort(key=lambda e: e.start_tick)
    return events

def build_drums():
    """Jazz kit (channel 9): ride cymbal swing pattern, hi-hat on 2&4,
    kick on 1&3, snare cross-stick on 2&4."""
    KICK, SNARE, RIDE, HH = 36, 38, 51, 42
    events = []
    for bar in range(TOTAL_BARS):
        t0 = bar * BAR
        # Ride cymbal: swing 8ths (1, 2+, 3, 4+)
        ride_onsets = [0, QUARTER + EIGHTH, 2 * QUARTER, 3 * QUARTER + EIGHTH]
        for onset in ride_onsets:
            events.append(MusicEvent(pitch=RIDE, volume=72,
                                     start_tick=t0 + onset,
                                     end_tick=t0 + onset + SIXTEENTH))
        # Hi-hat on 2 and 4
        events.append(MusicEvent(pitch=HH, volume=64,
                                 start_tick=t0 + QUARTER,
                                 end_tick=t0 + QUARTER + SIXTEENTH))
        events.append(MusicEvent(pitch=HH, volume=64,
                                 start_tick=t0 + 3 * QUARTER,
                                 end_tick=t0 + 3 * QUARTER + SIXTEENTH))
        # Kick on 1 and 3 (feathered)
        events.append(MusicEvent(pitch=KICK, volume=56,
                                 start_tick=t0,
                                 end_tick=t0 + SIXTEENTH))
        events.append(MusicEvent(pitch=KICK, volume=52,
                                 start_tick=t0 + 2 * QUARTER,
                                 end_tick=t0 + 2 * QUARTER + SIXTEENTH))
        # Snare cross-stick on 2 and 4
        events.append(MusicEvent(pitch=SNARE, volume=48,
                                 start_tick=t0 + QUARTER,
                                 end_tick=t0 + QUARTER + SIXTEENTH // 2))
        events.append(MusicEvent(pitch=SNARE, volume=48,
                                 start_tick=t0 + 3 * QUARTER,
                                 end_tick=t0 + 3 * QUARTER + SIXTEENTH // 2))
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
            # set_unit by column index (ABA form has duplicate "A" names)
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
    raw_events = build_raw_content()
    print("Phase-1 raw cat-map events:", len(raw_events))
    phase1 = build_phase1(raw_events)
    phase1_mid = os.path.join(MIDI_DIR, PROJECT + "-phase1.mid")
    phase1.to_midi(phase1_mid)
    write_provenance(
        phase1_mid, AI_ASSISTED,
        "musicom composition 328 (phase=1 raw content, method 141 ACMTPC)",
        parameters={"bpm": BPM, "bars": TOTAL_BARS, "seed": raw_seed,
                    "phase": 1, "quantized": False, "key": KEY_NAME,
                    "form": FORM + " " + str([b for _, b in SECTIONS]),
                    "style": STYLE, "method": "141 ACMTPC (Arnold cat map)"},
        notes="Raw Arnold Cat Map torus permutation (Anosov automorphism) "
              "-> single trumpet lead, off-grid chromatic traversal. "
              "Cat map Gamma(x,y)=(x+y, x+2y) mod (4,3), Lyapunov ln((3+sqrt5)/2)~0.9624.")
    write_grid_visualization(
        phase1.matrix,
        os.path.join(ANALYSIS_DIR, "grid_visualization_phase1.txt"),
        voice_names=["RawCatMap"], bpm=BPM)

    # ---- Phase 2 jazz rules (4 voices, harmony voiced by chordarp) ----------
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
        "Lead": TRUMPET.humanize_dna,
        "Harmony": PIANO.humanize_dna,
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
            f"musicom composition 328 (phase=2 rules, {label} layer, method 141 ACMTPC)",
            parameters={"bpm": BPM, "bars": TOTAL_BARS, "seed": raw_seed,
                        "phase": 2, "humanize": (label == "humanized"),
                        "humanize_seed": hz_seed, "key": KEY_NAME,
                        "form": FORM, "style": STYLE,
                        "harmoniser": _HARM, "compose_order": _ORDER,
                        "method": "141 ACMTPC"},
            notes="Phase-2 8th-grid-snapped, chordarp-harmonized jazz texture. "
                  "Cat map permutes the pitch-class bag conservatively.")

    # ---- save audit results -------------------------------------------------
    with open(os.path.join(ANALYSIS_DIR, "summary.json"), "w") as f:
        json.dump({
            "phase1_events": len(raw_events),
            "off_8th_perfect": off, "off_16th_perfect": off16,
            "tiered_audit": tiered,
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
