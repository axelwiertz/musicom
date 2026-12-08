# -*- coding: utf-8 -*-
"""332-ambient-costas-array -- Ambient via Costas Array Distinct-Displacement.

Nightly composition job (2026-12-08). Selection (seeded 2026120823):
style=Ambient, method=112 Costas Array Distinct-Displacement Composition (CADDC,
CONCRETE layer, Rules-Based paradigm), form=through-composed (6 sections x 4
bars), harmoniser=functional (template source), compose_order=harmony-first,
key=F major (ionian), 72 BPM.

MUSICAL DNA
  - Key F major (ionian) = pc {F,G,A,Bb,C,D,E} = {5,7,9,10,0,2,4}; tonic F=5.
  - 72 BPM, 4/4, 480 TPB, BAR=1920, quarter=480, 8th=240, 16th=120.
  - Method 112 CADDC: a 2D Costas array (Welch construction, prime p=13,
    primitive root g=2) -- 12 dots on a 12x12 pitch-time grid, one per row and
    column, all n(n-1)/2 displacement vectors (lag, interval) pairwise
    distinct. Every pair of notes has a unique (lag, interval) signature: no
    interval repeats at any fixed lag. The y-permutation (sorted by time x)
    is the melodic DNA; dihedral / time-reversal / pitch-inversion / transpose
    morphs = the 6 sections.
  - 4-voice Ambient texture: CostasLead (Celesta 8), Harmony (Warm Pad 89),
    Bass (Synth Bass 1 38), Shimmer (Glockenspiel 9). No drums (ambient).

TWO-PHASE
  Phase 1 (raw): single celesta lead, unquantized chromatic Costas traversal,
    off-grid onsets, float pitches (single voice).
  Phase 2 (rules): lead/bass/shimmer snap to chord tones, 8th-grid snap,
    4-voice texture; harmony voice voiced by the Functional harmoniser's
    voice() (harmony-first: the I-V-vi-IV plan is established first, the lead
    snaps onto it).
  Dual-version: export_dual -> -perfect.mid (grid-locked) + -humanized.mid.

HARMONISER: select_harmonizer("112", rng) -> "functional" (112 has no
harmonic phase-1 reading -> method source dropped, template harmoniser drawn).
compose_order = harmony-first (Functional establishes the progression first).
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
from workflows.harmony_plan import Chord, HarmonyPlan
from visualization.grid import write_grid_visualization

_INSTR_DIR = "/opt/data/repos/musicom/projects/Instruments"
if _INSTR_DIR not in sys.path:
    sys.path.insert(0, _INSTR_DIR)
from instrument_registry import (  # noqa: E402
    CELESTA, WARM_PAD, SYNTH_BASS_1, GLOCKENSPIEL)

# ---------------------------------------------------------------------------
# Project layout / identity
# ---------------------------------------------------------------------------
GENRE = "Ambient"
STYLE = "ambient"
PROJECT = "332-ambient-costas-array"
BASE = os.path.join("/opt/data/projects/Styles", GENRE, PROJECT)
MIDI_DIR = os.path.join(BASE, "MIDI")
AUDIO_DIR = os.path.join(BASE, "Audio")
ANALYSIS_DIR = os.path.join(BASE, "Analysis")
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR):
    os.makedirs(d, exist_ok=True)

BPM = 72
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
raw_seed = 2026120823
RNG = random.Random(raw_seed)

# ---------------------------------------------------------------------------
# Form + harmoniser (method-driven order, deterministic from raw_seed)
# ---------------------------------------------------------------------------
FORM = pick_form(STYLE, RNG)                       # -> through-composed
_sections_built = form_to_sections(FORM)
SECTIONS = list(zip(_sections_built[0], _sections_built[1]))
TOTAL_BARS = sum(b for _, b in SECTIONS)           # 24

# Harmoniser drawn on a DEDICATED seeded stream (independent of pick_form).
_harm_rng = random.Random(raw_seed)
_HARM = select_harmonizer("112", _harm_rng)        # -> functional
_ORDER = compose_order_for(_HARM)                  # -> harmony-first
HVOICE = voice_harmonizer(_HARM)                   # FunctionalHarmonizer

hz_seed = int(hashlib.md5(
    (STYLE + KEY_NAME + str(BPM) + str(TOTAL_BARS) + PROJECT).encode()
).hexdigest()[:8], 16) % 100000

# Functional plan: I-V-vi-IV (pop) tiled over all 24 bars, in F major.
_full_plan = harmonizer_plan(_HARM, "F",
                             [n for n, _ in SECTIONS],
                             [b for _, b in SECTIONS],
                             style="ambient", seed=raw_seed)
_PLAN_CHORDS = list(_full_plan.chords)
# cadence closure: last two bars -> V then I (end on tonic F, not IV)
_i_chord = Chord(root_midi=48 + 5, quality="maj", degree="I")     # F3
_v_chord = Chord(root_midi=48 + 5 + 7, quality="maj", degree="V")  # C
_PLAN_CHORDS[-2] = _v_chord
_PLAN_CHORDS[-1] = _i_chord
_full_plan = HarmonyPlan(chords=tuple(_PLAN_CHORDS))
PLAN_CHORDS = _PLAN_CHORDS
assert len(PLAN_CHORDS) == TOTAL_BARS

# Voices + instruments (registry)
VOICES = ["CostasLead", "Harmony", "Bass", "Shimmer"]
VOICE_PROGRAMS = [CELESTA.midi_program, WARM_PAD.midi_program,
                  SYNTH_BASS_1.midi_program, GLOCKENSPIEL.midi_program]
VOICE_CHANNELS = [0, 1, 2, 3]

# ---------------------------------------------------------------------------
# Costas array core (method 112 CADDC)
# ---------------------------------------------------------------------------
# Welch construction: prime p, primitive root g. Dots (i, g^i mod p) for
# i = 0 .. p-2. Here p=13, g=2, order 12. Sorted by time x -> y sequence.
COSTAS_P = 13
COSTAS_G = 2
COSTAS_N = COSTAS_P - 1                       # 12

# y = g^i mod p  (i = 0..11) -> [1,2,4,8,3,6,12,11,9,5,10,7]
_costas_y = [pow(COSTAS_G, i, COSTAS_P) for i in range(COSTAS_N)]
# 0-based pitch index (y-1) -> [0,1,3,7,2,5,11,10,8,4,9,6]
COSTAS_SEQ = [y - 1 for y in _costas_y]
assert sorted(COSTAS_SEQ) == list(range(COSTAS_N)), "not a permutation"


def morph(seq, kind):
    if kind == "retrograde":
        return list(reversed(seq))
    if kind == "inversion":
        return [(COSTAS_N - 1) - y for y in seq]
    if kind == "retro_inversion":
        return [(COSTAS_N - 1) - y for y in reversed(seq)]
    if kind == "transpose":
        return [(y + 3) % COSTAS_N for y in seq]
    return list(seq)          # identity / reprise


MORPHS = ["identity", "retrograde", "inversion",
          "retro_inversion", "transpose", "reprise"]
SECTION_SEQ = [morph(COSTAS_SEQ, m) for m in MORPHS]

# ---------------------------------------------------------------------------
# Register zones
# ---------------------------------------------------------------------------
LEAD_LO, LEAD_HI = 65, 84        # celesta
HARM_LO, HARM_HI = 48, 72        # warm pad
BASS_LO, BASS_HI = 32, 48        # synth bass
SHIM_LO, SHIM_HI = 76, 96        # glockenspiel
LEAD_BASE = 72                   # Costas chromatic anchor (F~C)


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
# Phase 1: raw Costas traversal, single voice, off-grid chromatic pitch
# ---------------------------------------------------------------------------
NOTES_PER_BAR = 3              # onsets at 0, 720, 1440 within each bar
ONSET_OFFSETS = [0, 720, 1440]


def build_raw_events():
    """Absolute-tick raw events: single voice, chromatic pitch = LEAD_BASE + y,
    off-grid onset jitter, slight velocity wobble. One Costas statement per
    section (12 notes = 4 bars x 3)."""
    events = []
    for si, (name, bars) in enumerate(SECTIONS):
        seq = SECTION_SEQ[si]
        s_start = section_start_bars(si) * BAR
        for i, y in enumerate(seq):
            bar = i // NOTES_PER_BAR
            pos = i % NOTES_PER_BAR
            onset = s_start + bar * BAR + ONSET_OFFSETS[pos]
            onset += RNG.randint(-30, 30)          # off-grid jitter
            pitch = LEAD_BASE + y                  # 72..83 chromatic
            vel = 62 + RNG.randint(-8, 12)
            events.append({"pitch": pitch, "start": max(0, onset), "vel": vel,
                           "bar": section_start_bars(si) + bar})
    events.sort(key=lambda e: (e["start"], e["pitch"]))
    return events


def build_phase1(raw_events):
    comp = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BPB)
    comp.create_matrix(num_voices=1, num_sections=len(SECTIONS))
    comp.add_voice("RawCostas", program=CELESTA.midi_program, channel=0)
    for name, bars in SECTIONS:
        comp.add_section(name, bars=bars)
    for si, (name, bars) in enumerate(SECTIONS):
        s_start = section_start_bars(si) * BAR
        s_ticks = bars * BAR
        seg = []
        for e in raw_events:
            if s_start <= e["start"] < s_start + s_ticks:
                p = max(40, min(96, int(round(e["pitch"]))))
                seg.append(MusicEvent(pitch=p, volume=e["vel"],
                                      start_tick=int(round(e["start"])),
                                      end_tick=int(round(e["start"])) + EIGHTH))
        seg.sort(key=lambda e: e.start_tick)
        comp.set_unit(0, si, MusicUnit(events=rel_events(seg, s_start, s_ticks)))
    ok, msg = comp.validate()
    if not ok:
        raise RuntimeError(f"phase1 validate failed: {msg}")
    return comp


# ---------------------------------------------------------------------------
# Phase 2: Ambient texture (4 voices, functional harmony, 8th-grid quantized)
# ---------------------------------------------------------------------------
def build_lead(raw_events):
    """Celesta lead: Costas chromatic contour -> chord-tone snap, 8th-grid."""
    events = []
    seen = set()
    for e in raw_events:
        onset = snap_grid(e["start"])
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
        end = min((bar + 1) * BAR, onset + QUARTER + EIGHTH)
        events.append(MusicEvent(pitch=p, volume=e["vel"],
                                 start_tick=onset, end_tick=end))
    events.sort(key=lambda e: (e.start_tick, e.pitch))
    return events


def build_harmony():
    """Warm pad -- voiced by the Functional harmoniser (I-V-vi-IV, one chord
    per bar, sustained full bar), snapped to register + chord tones."""
    harm_events = HVOICE.voice(_full_plan, key="F", seed=raw_seed)
    out = []
    seen = set()
    for e in harm_events:
        if e.pitch <= 0:
            continue
        onset = snap_grid(e.start_tick)
        bar = min(TOTAL_BARS - 1, onset // BAR)
        ct = chord_tones(bar, HARM_LO, HARM_HI)
        if not ct:
            continue
        p = min(ct, key=lambda t: abs(t - e.pitch))
        key = (onset, p)
        if key in seen:
            continue
        seen.add(key)
        # sustain the full bar for the pad
        end = min((bar + 1) * BAR, onset + BAR)
        out.append(MusicEvent(pitch=p, volume=max(50, e.volume),
                              start_tick=onset, end_tick=end))
    return sorted(out, key=lambda e: (e.start_tick, e.pitch))


def build_bass():
    """Synth bass: root sustained full bar + fifth at beat 2, chord-tone safe."""
    events = []
    for bar in range(TOTAL_BARS):
        c = PLAN_CHORDS[bar]
        root = to_register(c.root_midi - 12, BASS_LO, BASS_HI)
        cts = chord_tones(bar, BASS_LO, BASS_HI)
        fifth = min(cts, key=lambda t: abs(t - (root + 7)))
        t0 = bar * BAR
        events.append(MusicEvent(pitch=root, volume=70,
                                 start_tick=t0, end_tick=t0 + BAR))
        events.append(MusicEvent(pitch=fifth, volume=58,
                                 start_tick=t0 + QUARTER + EIGHTH,
                                 end_tick=t0 + 2 * QUARTER))
    events.sort(key=lambda e: e.start_tick)
    return events


def build_shimmer():
    """Glockenspiel shimmer: sparse high chord tones (3rd + 5th an octave up)
    on weak beats, quiet."""
    events = []
    for bar in range(TOTAL_BARS):
        cts = chord_tones(bar, SHIM_LO, SHIM_HI)
        root = PLAN_CHORDS[bar].root_midi
        if len(cts) < 2:
            continue
        t0 = bar * BAR
        # two quiet high tones on beats 1 and 3.5
        upper = sorted(cts)[1:] or [cts[0] + 12]
        a = upper[len(upper) // 2]
        b = upper[-1]
        events.append(MusicEvent(pitch=a, volume=40,
                                 start_tick=t0 + QUARTER,
                                 end_tick=t0 + QUARTER + EIGHTH))
        events.append(MusicEvent(pitch=b, volume=36,
                                 start_tick=t0 + 3 * QUARTER + EIGHTH,
                                 end_tick=t0 + 4 * QUARTER))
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
    print("Costas sequence (y-sorted by x):", COSTAS_SEQ)
    print("Sections:", [f"{n}({b}b)" for n, b in SECTIONS],
          "| total bars:", TOTAL_BARS)
    print("Morphs:", MORPHS)
    print("Chords/bar:", [(c.degree, c.root_midi) for c in PLAN_CHORDS])

    raw_events = build_raw_events()
    print("Phase-1 raw Costas events:", len(raw_events))
    phase1 = build_phase1(raw_events)
    phase1_mid = os.path.join(MIDI_DIR, PROJECT + "-phase1.mid")
    phase1.to_midi(phase1_mid)
    write_provenance(
        phase1_mid, AI_ASSISTED,
        "musicom composition 332 (phase=1 raw content, method 112 CADDC)",
        parameters={"bpm": BPM, "bars": TOTAL_BARS, "seed": raw_seed,
                    "phase": 1, "quantized": False, "key": KEY_NAME,
                    "form": FORM, "style": STYLE,
                    "method": "112 CADDC (Costas Array Distinct-Displacement)",
                    "costas": {"p": COSTAS_P, "g": COSTAS_G, "n": COSTAS_N,
                               "seq": COSTAS_SEQ, "morphs": MORPHS}},
        notes="Raw Welch Costas array (p=13, g=2) traversal -> single celesta "
              "lead, off-grid chromatic float pitch, one morph per section.")
    write_grid_visualization(
        phase1.matrix,
        os.path.join(ANALYSIS_DIR, "grid_visualization_phase1.txt"),
        voice_names=["RawCostas"], bpm=BPM)

    # ---- Phase 2 ambient rules (4 voices, harmony voiced by functional) ----
    lead_events = build_lead(raw_events)
    vmap = {"CostasLead": lead_events, "Harmony": build_harmony(),
            "Bass": build_bass(), "Shimmer": build_shimmer()}
    phase2 = build_phase2(vmap)

    pitched = (vmap["CostasLead"] + vmap["Harmony"]
               + vmap["Bass"] + vmap["Shimmer"])
    off, tot = count_offgrid(pitched)
    off16, tot16 = count_offgrid(pitched, grid=SIXTEENTH)
    print(f"Perfect-layer off-8th (pitched): {off}/{tot}")
    print(f"Perfect-layer off-16th (pitched): {off16}/{tot16}")
    assert off == 0, f"perfect layer has {off} off-8th onsets"
    assert off16 == 0, f"perfect layer has {off16} off-16th onsets"

    tiered = {}
    for vname in ["CostasLead", "Harmony", "Bass", "Shimmer"]:
        r = tiered_audit(vmap[vname])
        tiered[vname] = {
            "audible": r.audible, "strong_ok": r.strong_ok,
            "weak_in_scale": r.weak_in_scale,
            "untagged_out_of_scale": r.untagged_out_of_scale,
            "tagged_non_resolving": r.tagged_non_resolving,
            "strong_violations": r.strong_violations,
            "collisions": r.collisions, "passes": r.passes,
        }
        assert r.passes, f"tiered audit failed for {vname}: {r.summary()}"
        print(f"  {vname}: {r.summary()}")

    write_grid_visualization(
        phase2.matrix,
        os.path.join(ANALYSIS_DIR, "grid_visualization.txt"),
        voice_names=VOICES, bpm=BPM)

    # ---- dual-version export (perfect + humanized) -----------------------
    hz_instruments = {
        "CostasLead": CELESTA.humanize_dna,
        "Harmony": WARM_PAD.humanize_dna,
        "Bass": SYNTH_BASS_1.humanize_dna,
        "Shimmer": GLOCKENSPIEL.humanize_dna,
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

    for label, path in [("perfect", perfect_path), ("humanized", humanized_path)]:
        write_provenance(
            path, AI_ASSISTED,
            f"musicom composition 332 (phase=2 rules, {label} layer, method 112 CADDC)",
            parameters={"bpm": BPM, "bars": TOTAL_BARS, "seed": raw_seed,
                        "phase": 2, "humanize": (label == "humanized"),
                        "humanize_seed": hz_seed, "key": KEY_NAME,
                        "form": FORM, "style": STYLE,
                        "harmoniser": _HARM, "compose_order": _ORDER,
                        "method": "112 CADDC"},
            notes="Phase-2 8th-grid-snapped, functional-harmonized ambient "
                  "texture. Costas contour snapped to chord tones.")

    with open(os.path.join(ANALYSIS_DIR, "summary.json"), "w") as f:
        json.dump({
            "costas": {"p": COSTAS_P, "g": COSTAS_G, "n": COSTAS_N,
                       "seq": COSTAS_SEQ, "morphs": MORPHS},
            "phase1_events": len(raw_events),
            "off_8th_perfect": off, "off_16th_perfect": off16,
            "tiered_audit": tiered,
            "chords": [f"{c.degree}:{c.root_midi}:{c.quality}"
                       for c in PLAN_CHORDS],
            "humanize": {
                "seed": hz_seed,
                "profiles": {v: str(d.get("profile"))
                             for v, d in hz.items()},
                "stats": _hs,
            },
        }, f, indent=2)

    print(f"Humanize seed: {hz_seed}")
    print("Hz stats:", json.dumps(_hs, indent=2))
    print("DONE. MIDI files written.")


if __name__ == "__main__":
    main()
