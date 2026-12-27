# -*- coding: utf-8 -*-
"""370-tintinnabuli-classical -- Nightly autonomous composition.

Method 079 Tintinnabuli Composition (TINC, Arvo Part "1+1=1"): a stepwise
diatonic M-voice is projected note-by-note onto a fixed tonic triad to form
the T-voice. Every dyad holds exactly one triad tone = constant consonance.

Two-phase:
  Phase 1 = raw single-voice M-voice walk (off-grid onset jitter, unquantized
            pitch-index) — exported -phase1.mid.
  Phase 2 = grid-lock -> tiered snap (strong->chord tone, weak->scale tone) ->
            T-voice + pad + bass + arp + drums textures -> zero-drift landmark
            -> validate() -> export_dual (-perfect + -humanized).

Engine only; mido used READ-ONLY for verification.
"""
import json
import os
import random
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

from structures import MusicUnit, MusicEvent
from workflows.unitmatrix_composer import UnitMatrixComposer
from visualization.grid import write_grid_visualization
from workflows.provenance import write_provenance, AI_ASSISTED
from workflows.humanize import export_dual
from workflows.harmony_method import select_harmonizer, compose_order_for, voice_harmonizer
from workflows.selector import generative_signature
from workflows.pitch_audit import audit_voice
from workflows.harmony_plan import Chord, HarmonyPlan

INSTR_DIR = "/opt/data/repos/musicom/projects/Instruments"
if INSTR_DIR not in sys.path:
    sys.path.insert(0, INSTR_DIR)
from instrument_registry import (  # noqa: E402
    FLUTE, WARM_PAD, SYNTH_BASS_1, VIBRAPHONE, DRUM_KIT, PIANO,
)

# ============================================================================
# Selection (deterministic per-run, random-derived)
# ============================================================================
_now = int(datetime.now(timezone.utc).timestamp())
_rng = random.Random(_now)
SEED = _rng.randint(1, 99999999)
HZ_SEED = _rng.randint(1, 99999999)

# fresh concrete methods (last 7 days used: 167, 082, 053, 040, 030, 039, 027,
# 018, 021, 032, 067, 037, 066, 069, 065...). Tintinnabuli 079 is fresh.
METHOD_ID = "079"
METHOD_NAME = "Tintinnabuli Composition"
ACRONYM = "TINC"
LAYER = "concrete"
PARADIGM = "Rules-Based"

STYLE = "classical"
GENRE = "Classical"
BPM = 66
KEY = "C major"
PATTERN = "major"
SCALE_PCS = [0, 2, 4, 5, 7, 9, 11]
TONIC_PC = 0
TONIC_MIDI = 60            # C4
SCALE_INTERVALS = [0, 2, 4, 5, 7, 9, 11]
# tonic triad C-E-G = pcs {0,4,7}
TRIAD_PCS = [0, 4, 7]

# form: rondo (A B A C A) 5 x 4 bars = 20 bars
FORM = "rondo"
NAMES = ["A", "B", "A", "C", "A"]
BARS_PER = [4, 4, 4, 4, 4]
N_SECTIONS = len(NAMES)
N_BARS = sum(BARS_PER)

# per-bar chord degrees (functional iv-V-vi-IV style walk over C major, rondo
# regions): A=I region, B=IV/vi region, C=V region
DEGREES_PER_SECTION = {
    "A": [0, 5, 3, 4],   # I vi IV V
    "B": [3, 5, 1, 4],   # IV vi ii V
    "C": [4, 0, 4, 5],   # V I V vi
}
DEGREE_LABEL = {0: "I", 1: "ii", 2: "iii", 3: "IV", 4: "V", 5: "vi", 6: "vii\u00b0"}
DEGREE_QUALITY = {0: "maj", 1: "min", 2: "min", 3: "maj", 4: "maj", 5: "min", 6: "dim"}

ALL_DEGREES = []
for n in NAMES:
    ALL_DEGREES.extend(DEGREES_PER_SECTION[n])

_pc = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def degree_root_midi(deg):
    degree_pcs = [0, 2, 4, 5, 7, 9, 11]
    rel = degree_pcs[deg]
    # tonic = C (pc 0) at C3=48
    tonic_pc = _pc[KEY.split()[0]]
    # absolute pc
    abs_pc = (tonic_pc + rel) % 12
    # place at/above 48
    root = 48 + ((abs_pc - 0) % 12)
    return root

BAR = 1920
GRID16 = 120
GRID8 = 240
TICKS_PER_BEAT = 480

PROJECT = f"370-tintinnabuli-{STYLE}"
PROJ_NUM = 370
BASE = Path("/opt/data/projects/Styles") / GENRE / PROJECT
MIDI_DIR = BASE / "MIDI"
AUDIO_DIR = BASE / "Audio"
ANALYSIS_DIR = BASE / "Analysis"
SRC_DIR = BASE / "src"
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR, SRC_DIR):
    d.mkdir(parents=True, exist_ok=True)

SEC_BAR_OFFSET = []
_acc = 0
for b in BARS_PER:
    SEC_BAR_OFFSET.append(_acc)
    _acc += b

# register arcs per section (tintinnabuli: M-voice mid register bell)
REGISTER_ARC = {"A": (64, 84), "B": (62, 82), "C": (67, 88)}

# chord tones per bar
CHORD_PCS_BY_BAR = {}
ROOT_BY_BAR = {}
for bar in range(N_BARS):
    deg = ALL_DEGREES[bar]
    qual = DEGREE_QUALITY[deg]
    root_pc = degree_root_midi(deg) % 12
    if qual == "maj":
        pcs = [root_pc, (root_pc + 4) % 12, (root_pc + 7) % 12]
    elif qual == "min":
        pcs = [root_pc, (root_pc + 3) % 12, (root_pc + 7) % 12]
    else:
        pcs = [root_pc, (root_pc + 3) % 12, (root_pc + 6) % 12]
    CHORD_PCS_BY_BAR[bar] = sorted(pcs)
    ROOT_BY_BAR[bar] = degree_root_midi(deg)

# harmoniser (documented/random, deterministic)
_hrng = random.Random(SEED)
HARMONIZER = select_harmonizer(METHOD_ID, _hrng)
COMPOSE_ORDER = compose_order_for(HARMONIZER)
SIG = generative_signature(METHOD_ID)

print(f"SEED={SEED} HZ_SEED={HZ_SEED} method={METHOD_ID} harmonizer={HARMONIZER} "
      f"order={COMPOSE_ORDER}")


# ============================================================================
# Method 079: Tintinnabuli raw generator (M-voice stepwise walk)
# ============================================================================
def mvoice_walk(span_ticks, seed, lo, hi):
    """Stepwise diatonic M-voice: |m_{i+1} - m_i| <= 2 scale degrees."""
    rng = np.random.default_rng(seed)
    scale = sorted(set((TONIC_MIDI + iv) for iv in
                       [0, 2, 4, 5, 7, 9, 11] for _ in [0]))
    # build two-octave scale ladder from lo..hi
    ladder = []
    for base in range(lo - 12, hi + 13, 12):
        for iv in SCALE_INTERVALS:
            p = base + iv
            if lo <= p <= hi:
                ladder.append(p)
    ladder = sorted(set(ladder))
    n_slots = max(1, int(span_ticks // GRID8))
    events = []
    # start near tonic
    idx = ladder.index(TONIC_MIDI) if TONIC_MIDI in ladder else len(ladder) // 2
    onset = 0.0
    for i in range(n_slots):
        step = int(rng.choice([-2, -1, 0, 1, 2]))
        idx = int(np.clip(idx + step, 0, len(ladder) - 1))
        pitch = ladder[idx]
        st = int(round(onset + rng.normal(0, 14)))
        st = max(0, min(st, span_ticks - 40))
        dur = int(round(340 + rng.normal(0, 40)))
        en = min(st + dur, span_ticks - 1)
        if en <= st:
            en = st + 1
        vel = int(np.clip(72 + rng.normal(0, 10), 48, 96))
        events.append(MusicEvent(pitch=pitch, volume=vel,
                                 start_tick=st, end_tick=en))
        onset += GRID8
    return events


def tvoice(pitch, lo, hi):
    """Nearest tonic-triad tone above the M-voice pitch (T-voice projection)."""
    above = [p for p in range(lo, hi + 1) if (p % 12) in TRIAD_PCS and p > pitch]
    below = [p for p in range(lo, hi + 1) if (p % 12) in TRIAD_PCS and p <= pitch]
    if above:
        return min(above, key=lambda x: x - pitch)
    if below:
        return max(below, key=lambda x: pitch - x)
    return pitch


# ============================================================================
# PHASE 1: raw single-voice (M-voice only, off-grid)
# ============================================================================
phase1 = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TICKS_PER_BEAT, beats_per_bar=4)
phase1.create_matrix(num_voices=1, num_sections=N_SECTIONS)
phase1.add_voice("Mvoice_Raw", program=FLUTE.midi_program, channel=0)

P1_OFFGRID = 0
for s, name in enumerate(NAMES):
    phase1.add_section(name, bars=BARS_PER[s])
    span = BARS_PER[s] * BAR
    lo, hi = REGISTER_ARC[name]
    evs = mvoice_walk(span, SEED + s, lo, hi)
    if not any(e.pitch == 0 and e.end_tick == span for e in evs):
        evs.append(MusicEvent(pitch=0, volume=0, start_tick=span - 1,
                              end_tick=span))
    P1_OFFGRID += sum(1 for e in evs if e.pitch != 0 and e.start_tick % GRID16 != 0)
    phase1.set_unit(0, s, MusicUnit(events=evs))

ok1, msg1 = phase1.validate()
if not ok1:
    raise RuntimeError("phase1 validate FAIL: " + msg1)
P1_MIDI = MIDI_DIR / f"{PROJECT}-phase1.mid"
phase1.to_midi(str(P1_MIDI))
assert P1_MIDI.stat().st_size > 40
print(f"PHASE1 OK: off-grid={P1_OFFGRID}")


# ============================================================================
# PHASE 2: rules post-processing
# ============================================================================
phase2 = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TICKS_PER_BEAT, beats_per_bar=4)
VOICES = [
    ("LeadM", FLUTE.midi_program, 0),        # M-voice (stepwise melody)
    ("LeadT", VIBRAPHONE.midi_program, 1),   # T-voice (triad projection)
    ("Pad", WARM_PAD.midi_program, 2),
    ("Bass", SYNTH_BASS_1.midi_program, 3),
    ("Arp", PIANO.midi_program, 4),
    ("Drums", 0, 9),
]
N_V = len(VOICES)
phase2.create_matrix(num_voices=N_V, num_sections=N_SECTIONS)
for name, prog, ch in VOICES:
    phase2.add_voice(name, program=prog, channel=ch)
for i, name in enumerate(NAMES):
    phase2.add_section(name, bars=BARS_PER[i])

from sound.synthesis.scale_quantizer import (  # noqa: E402
    ScaleQuantizer, classify_weight, STRONG_GRID,
)
sq = ScaleQuantizer(root=TONIC_MIDI - 12, scale="major")
STRONG = STRONG_GRID.get("4/4", (0, 960))


def grid_lock_dedup(events, grid=GRID8):
    by_key = {}
    out = []
    for e in events:
        if e.pitch == 0:
            out.append(e)
            continue
        st = int(round(e.start_tick / grid) * grid)
        st = max(0, st)
        en = max(st + 1, int(e.end_tick))
        key = (st, e.pitch)
        if key in by_key:
            if en > by_key[key].end_tick:
                by_key[key] = MusicEvent(pitch=e.pitch,
                                         volume=max(e.volume, by_key[key].volume),
                                         start_tick=st, end_tick=en)
        else:
            by_key[key] = MusicEvent(pitch=e.pitch, volume=e.volume,
                                     start_tick=st, end_tick=en)
    out.extend(by_key[key] for key in sorted(by_key))
    return out


def landmark(events, span):
    out = []
    for e in events:
        if e.start_tick >= span:
            continue
        st = min(int(e.start_tick), span - 1)
        en = min(int(e.end_tick), span)
        if en <= st:
            en = st + 1
        out.append(MusicEvent(pitch=e.pitch, volume=e.volume,
                              start_tick=st, end_tick=en))
    out.sort(key=lambda e: (e.start_tick, 0 if e.pitch == 0 else 1))
    if not any(e.pitch == 0 and e.end_tick == span for e in out):
        out.append(MusicEvent(pitch=0, volume=0, start_tick=span - 1,
                              end_tick=span))
    return out


def chord_tones_in(bar, lo, hi):
    return [p for p in range(lo, hi + 1) if (p % 12) in CHORD_PCS_BY_BAR[bar]]


def scale_tones_in(lo, hi):
    return [p for p in range(lo, hi + 1) if p % 12 in SCALE_PCS]


def snap(e, bar, lo, hi):
    w = classify_weight(e.start_tick, STRONG, BAR)
    if w == "strong":
        tones = chord_tones_in(bar, lo, hi)
        return sq.tiered_quantize(e.pitch, weight="strong", chord_tones=tones)
    p = sq.quantize(e.pitch)
    if p < lo or p > hi:
        cands = scale_tones_in(lo, hi)
        if cands:
            p = min(cands, key=lambda x: abs(x - p))
    return p


def sec_of_bar(bar):
    s = 0
    while bar >= SEC_BAR_OFFSET[s] + BARS_PER[s]:
        s += 1
    return s


def snap_scale(e, lo, hi):
    """Scale-only snap (tintinnabuli M-voice is diatonic, not chord-tone)."""
    p = sq.quantize(e.pitch)
    if p < lo or p > hi:
        cands = scale_tones_in(lo, hi)
        if cands:
            p = min(cands, key=lambda x: abs(x - p))
    return p


# --- LeadM: M-voice, grid-lock -> scale-only snap (diatonic stepwise) ------
for s, name in enumerate(NAMES):
    span = BARS_PER[s] * BAR
    lo, hi = REGISTER_ARC[name]
    evs = mvoice_walk(span, SEED + s, lo, hi)
    evs = grid_lock_dedup(evs)
    out = []
    seen = {}
    for e in evs:
        if e.pitch == 0:
            continue
        pitch = snap_scale(e, lo, hi)
        key = (e.start_tick, pitch)
        if key in seen:
            if e.end_tick > seen[key].end_tick:
                seen[key] = MusicEvent(pitch=pitch,
                                       volume=max(e.volume, seen[key].volume),
                                       start_tick=e.start_tick, end_tick=e.end_tick)
        else:
            seen[key] = MusicEvent(pitch=pitch, volume=e.volume,
                                   start_tick=e.start_tick, end_tick=e.end_tick)
    out = [seen[key] for key in sorted(seen)]
    phase2.set_unit(0, s, MusicUnit(events=landmark(out, span)))


# --- LeadT: T-voice (project M-voice onto tonic triad) --------------------
for s, name in enumerate(NAMES):
    span = BARS_PER[s] * BAR
    unit = phase2.matrix.get_unit((0, s))
    m_events = [e for e in unit.events if e.pitch > 0]
    items = sorted(m_events, key=lambda e: e.start_tick)
    events = []
    for e in items:
        t = tvoice(e.pitch, 60, 96)
        events.append(MusicEvent(pitch=t, volume=max(1, e.volume - 12),
                                 start_tick=e.start_tick,
                                 end_tick=min(e.start_tick + GRID8 * 2, span - 1)))
    phase2.set_unit(1, s, MusicUnit(events=landmark(
        grid_lock_dedup(events), span)))


# --- Pad: sustained triad per bar ------------------------------------------
PAD_LO, PAD_HI = 48, 72
for bar in range(N_BARS):
    s = sec_of_bar(bar)
    t0 = (bar - SEC_BAR_OFFSET[s]) * BAR
    tones = chord_tones_in(bar, PAD_LO, PAD_HI)
    unit = phase2.matrix.get_unit((2, s))
    events = list(unit.events) if unit is not None else []
    for k, p in enumerate(tones[:3]):
        events.append(MusicEvent(pitch=p, volume=44 + 3 * k,
                                 start_tick=t0, end_tick=t0 + BAR - 60))
    phase2.set_unit(2, s, MusicUnit(events=events))


# --- Bass: root (beat 1) + fifth (beat 3) ----------------------------------
for bar in range(N_BARS):
    s = sec_of_bar(bar)
    t0 = (bar - SEC_BAR_OFFSET[s]) * BAR
    root = ROOT_BY_BAR[bar]
    if root > 48:
        root -= 12
    fifth = root + 7
    unit = phase2.matrix.get_unit((3, s))
    events = list(unit.events) if unit is not None else []
    events.append(MusicEvent(pitch=root, volume=90, start_tick=t0,
                             end_tick=t0 + int(BAR * 0.9)))
    events.append(MusicEvent(pitch=fifth, volume=74, start_tick=t0 + 960,
                             end_tick=t0 + 960 + int(BAR * 0.87)))
    phase2.set_unit(3, s, MusicUnit(events=events))


# --- Arp: soft 8th-note chord arpeggio -------------------------------------
ARP_LO, ARP_HI = 60, 84
for bar in range(N_BARS):
    s = sec_of_bar(bar)
    t0 = (bar - SEC_BAR_OFFSET[s]) * BAR
    tones = chord_tones_in(bar, ARP_LO, ARP_HI)
    unit = phase2.matrix.get_unit((4, s))
    events = list(unit.events) if unit is not None else []
    for k in range(0, 8, 2):
        t = t0 + k * GRID8
        p = tones[k % len(tones)]
        events.append(MusicEvent(pitch=p, volume=40,
                                 start_tick=t, end_tick=t + int(GRID8 * 0.6)))
    phase2.set_unit(4, s, MusicUnit(events=events))


# --- Drums: sparse ambient (kick beat 1, soft hat) -------------------------
for bar in range(N_BARS):
    s = sec_of_bar(bar)
    t0 = (bar - SEC_BAR_OFFSET[s]) * BAR
    unit = phase2.matrix.get_unit((5, s))
    events = list(unit.events) if unit is not None else []
    events.append(MusicEvent(pitch=36, volume=42, start_tick=t0,
                             end_tick=t0 + 80))
    for e8 in (2, 4, 6):
        events.append(MusicEvent(pitch=42, volume=26,
                                 start_tick=t0 + e8 * GRID8,
                                 end_tick=t0 + e8 * GRID8 + 40))
    phase2.set_unit(5, s, MusicUnit(events=events))


# finalize all non-lead cells with landmark
for s in range(N_SECTIONS):
    span = BARS_PER[s] * BAR
    for row in (1, 2, 3, 4, 5):
        unit = phase2.matrix.get_unit((row, s))
        events = list(unit.events) if unit is not None else []
        phase2.set_unit(row, s, MusicUnit(events=landmark(events, span)))

ok2, msg2 = phase2.validate()
if not ok2:
    raise RuntimeError("phase2 validate FAIL: " + msg2)
print("PHASE2 validate:", msg2)


# ============================================================================
# Audits
# ============================================================================
def global_notes(row):
    notes = []
    for s in range(N_SECTIONS):
        unit = phase2.matrix.get_unit((row, s))
        if unit is None:
            continue
        for e in unit.events:
            if e.pitch == 0:
                continue
            notes.append({"pitch": e.pitch,
                          "start_tick": SEC_BAR_OFFSET[s] * BAR + e.start_tick,
                          "end_tick": SEC_BAR_OFFSET[s] * BAR + e.end_tick})
    return notes


PITCHED = [(0, "LeadM"), (1, "LeadT"), (2, "Pad"), (3, "Bass"), (4, "Arp")]
# tintinnabuli M/T voices are diatonic counter-lines -> in-scale-only audit
# (chord_pcs_by_bar=None); pad/bass/arp follow the functional per-bar harmony.
SCALE_ONLY = {"LeadM", "LeadT"}
grid_audit = {}
harmony_audit = {}
for row, vname in PITCHED:
    notes = global_notes(row)
    onsets = [n["start_tick"] for n in notes]
    for grid_name, grid in (("16th", 120), ("8th", 240)):
        off = [o for o in onsets if o % grid != 0]
        grid_audit[f"{vname}:{grid_name}"] = f"{len(off)}/{len(onsets)}"
    if vname in SCALE_ONLY:
        r = audit_voice(notes, SCALE_PCS, chord_pcs_by_bar=None,
                        strong_grid=STRONG, bar_ticks=BAR, grid=GRID8)
    else:
        r = audit_voice(notes, SCALE_PCS, chord_pcs_by_bar=CHORD_PCS_BY_BAR,
                        strong_grid=STRONG, bar_ticks=BAR, grid=GRID8)
    harmony_audit[vname] = {
        "passes": r.passes, "audible": r.audible,
        "untagged_out_of_scale": r.untagged_out_of_scale,
        "tagged_non_resolving": r.tagged_non_resolving,
        "strong_violations": r.strong_violations,
    }
    print(f"AUDIT {vname}: {r.summary()}")

for k, v in grid_audit.items():
    print("GRID", k, v)
assert all(r["passes"] for r in harmony_audit.values()), "harmony audit FAIL"
assert all(int(x.split("/")[0]) == 0 for k, x in grid_audit.items()
           if k.endswith(":16th")), "grid audit FAIL (16th must be 0 off-grid)"


# ============================================================================
# Export dual (perfect + humanized)
# ============================================================================
perfect_mid = MIDI_DIR / f"{PROJECT}-perfect.mid"
human_mid = MIDI_DIR / f"{PROJECT}-humanized.mid"

hz_instruments = {
    "LeadM": FLUTE.humanize_dna,
    "LeadT": VIBRAPHONE.humanize_dna,
    "Pad": WARM_PAD.humanize_dna,
    "Bass": SYNTH_BASS_1.humanize_dna,
    "Arp": PIANO.humanize_dna,
    "Drums": DRUM_KIT.humanize_dna,
}
hz = export_dual(phase2, str(perfect_mid), str(human_mid),
                 style=STYLE, seed=HZ_SEED, bpm=BPM,
                 instruments=hz_instruments)
print("export_dual OK")
print(json.dumps(hz, indent=2, default=str))


# ============================================================================
# Provenance + manifest
# ============================================================================
write_provenance(str(P1_MIDI), AI_ASSISTED,
                 "Tintinnabuli 079 raw M-voice draft",
                 parameters={"phase": "1", "layer": "raw", "style": STYLE,
                             "key": KEY, "bpm": BPM, "seed": SEED,
                             "method": METHOD_ID, "form": FORM,
                             "harmonizer": HARMONIZER})
write_provenance(str(perfect_mid), AI_ASSISTED,
                 "Tintinnabuli 079 + rules (phase 2, grid-locked)",
                 parameters={"phase": "2", "layer": "perfect", "style": STYLE,
                             "key": KEY, "bpm": BPM, "seed": SEED,
                             "humanize_seed": HZ_SEED,
                             "method": METHOD_ID, "form": FORM,
                             "harmonizer": HARMONIZER,
                             "compose_order": COMPOSE_ORDER})
write_provenance(str(human_mid), AI_ASSISTED,
                 "Tintinnabuli 079 + rules + humanize (phase 2)",
                 parameters={"phase": "2", "layer": "humanized", "style": STYLE,
                             "key": KEY, "bpm": BPM, "seed": SEED,
                             "humanize_seed": HZ_SEED,
                             "method": METHOD_ID, "form": FORM,
                             "harmonizer": HARMONIZER})

gv = ANALYSIS_DIR / "grid_visualization.txt"
write_grid_visualization(phase2.matrix, str(gv), ticks_per_character=120,
                         voice_names=[v[0] for v in VOICES], bpm=BPM)

manifest = {
    "project": PROJECT, "genre": GENRE, "method": METHOD_NAME,
    "method_id": METHOD_ID, "paradigm": PARADIGM, "layer": LAYER,
    "form": FORM, "key": KEY, "key_pcs": SCALE_PCS, "bpm": BPM,
    "bars": N_BARS, "sections": NAMES, "bars_per_section": BARS_PER,
    "harmonizer": HARMONIZER, "compose_order": COMPOSE_ORDER,
    "generative_signature": SIG,
    "degrees": ALL_DEGREES,
    "seed": SEED, "hz_seed": HZ_SEED,
    "phase1_midi": str(P1_MIDI), "perfect_midi": str(perfect_mid),
    "humanized_midi": str(human_mid),
    "phase1_offgrid": P1_OFFGRID,
    "grid_audit": grid_audit, "harmony_audit": harmony_audit,
}
with open(ANALYSIS_DIR / "manifest.json", "w") as f:
    json.dump(manifest, f, indent=2, default=str)

print("COMPOSITION DONE")
print(f"PHASE1={P1_MIDI}")
print(f"PERFECT={perfect_mid}")
print(f"HUMANIZED={human_mid}")
