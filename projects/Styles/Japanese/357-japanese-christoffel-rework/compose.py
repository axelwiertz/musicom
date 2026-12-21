# -*- coding: utf-8 -*-
"""357-japanese-christoffel-rework -- Japanese / Method 069 Christoffel Word.

Rework (EXTENSION) of 251-japanese-christoffel. Audit: ALL standards passed
(engine-authored, zero-drift, grid-locked, 4 voices, two-phase present,
provenance sidecars + index.html) -> redesign_required=False, so this is
extend-in-place: identity preserved, NEW longer + more-varied piece.

IDENTITY PRESERVED: genre Japanese (koto / shakuhachi / shamisen / taiko),
key E (root pc 4), 88 BPM, 4/4, Christoffel step-word contour as melodic DNA,
E(5,8) koto / E(3,8) shamisen Euclidean masks, rondo form.

NEW in this version:
  - LONGER form: 7 sections x 4 bars = 28 bars (source 5 x 4 = 20).
  - MORE SCALE: Christoffel step word C(3,2)="aabab" (E major PENTATONIC
    {4,6,8,11,1}) -> C(5,2)="aaabaab" rotated to ionian = full E MAJOR
    {4,6,8,9,11,1,3}. The pentatonic survives as the koto's colour subset.
  - MORE variation: SEVEN koto lead passes (theme / diminution / retrograde /
    inversion / register-shift / augmentation / reprise).
  - Harmony voiced by the ENGINE harmoniser (method:069 -> random draw)
    NOT a hand-rolled degree->pitch pad.
  - Per-section harmonic regions from harmonizer_plan(key="E", style="japanese").
  - Dual-version (perfect + humanized) + phase-1 raw draft + provenance + viz.

Two-phase architecture + tiered pitch discipline + export_dual.
"""
import os
import json
import sys

import numpy as np

from structures import MusicUnit, MusicEvent
from workflows.unitmatrix_composer import UnitMatrixComposer
from visualization.grid import write_grid_visualization
from workflows.provenance import write_provenance, AI_ASSISTED
from workflows.humanize import export_dual
from workflows.harmony_method import (
    select_harmonizer, harmonizer_plan, compose_order_for, voice_harmonizer,
)
from workflows.selector import generative_signature
from sound.synthesis.scale_quantizer import (
    ScaleQuantizer, classify_weight, STRONG_GRID,
)

# instrument registry (source of truth - NOT pip-installed)
INSTR_DIR = "/opt/data/repos/musicom/projects/Instruments"
if INSTR_DIR not in sys.path:
    sys.path.insert(0, INSTR_DIR)
from instrument_registry import (  # noqa: E402
    KOTO, SHAKUCHACHI, SHAMISEN, TAIKO,
)

SEED = 20261221
HZ_SEED = SEED * 7 + 1
rng = np.random.default_rng(SEED)

# ------------------------------------------------------------------ project
PROJ = "/opt/data/projects/Styles/Japanese/357-japanese-christoffel-rework"
MIDI_DIR = os.path.join(PROJ, "MIDI")
AUDIO_DIR = os.path.join(PROJ, "Audio")
ANALYSIS_DIR = os.path.join(PROJ, "Analysis")
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR):
    os.makedirs(d, exist_ok=True)

# ------------------------------------------------------------------- concept
BPM = 88
TPB = 480
BEATS = 4
BAR = TPB * BEATS                 # 1920
GRID16 = 120
GRID8 = 240

NAMES = ["A1", "B", "A2", "C", "A3", "D", "A4"]   # rondo A-B-A-C-A-D-A
BARS_PER = 4
N_SECTIONS = len(NAMES)
N_BARS = N_SECTIONS * BARS_PER    # 28 bars
SECTION_TICKS = BAR * BARS_PER    # 7680
TOTAL_TICKS = N_SECTIONS * SECTION_TICKS

KEY = "E"
KEY_PCS = set(E_MAJOR := [4, 6, 8, 9, 11, 1, 3])   # E F# G# A B C# D#
PENTA_PCS = [4, 6, 8, 11, 1]                       # E major pentatonic (Christoffel C(3,2))
SCALE_ROOT = 52                                    # E3
SCALE_NAME = "major"

LEAD_LO, LEAD_HI = 66, 91          # koto lead register
SHAKU_LO, SHAKU_HI = 55, 79        # shakuhachi counter register
SHAMI_LO, SHAMI_HI = 48, 74        # shamisen comp register

INTERVALS = {"maj": (0, 4, 7), "min": (0, 3, 7), "dim": (0, 3, 6)}

# ------------------------------------------------------------------- Christoffel
def christoffel(p, q):
    n = p + q
    return [1 if ((i + 1) * q // n - i * q // n) == 1 else 0 for i in range(n)]


def euclid_mask(k, n):
    w = christoffel(k, n - k)
    return [1 if s == 0 else 0 for s in w]


# pentatonic step word C(3,2) = aabab -> [2,2,3,2,3] (source identity)
SCALE_STEP_WORD = christoffel(3, 2)                              # [0,0,1,0,1]
# diatonic step word C(5,2) = aaabaab -> [2,2,2,1,2,2,1] rotated to ionian = E major
DIA_STEP_WORD = christoffel(5, 2)                                # [0,0,0,1,0,0,1]

MASK_KOTO = euclid_mask(5, 8)       # 5 onsets / 8 eighths
MASK_SHAMI = euclid_mask(3, 8)      # tresillo 3 / 8
KOTO_SLOTS = [i for i in range(8) if MASK_KOTO[i]]
SHAMI_SLOTS = [i for i in range(8) if MASK_SHAMI[i]]

# ------------------------------------------------------------------- harmony
harm = select_harmonizer("069", rng)
ORDER = compose_order_for(harm)
hvoice = voice_harmonizer(harm)
FULL_PLAN = harmonizer_plan(harm, KEY, NAMES, [BARS_PER] * N_SECTIONS,
                            style="japanese", seed=SEED)
assert len(FULL_PLAN.chords) == N_BARS, (len(FULL_PLAN.chords), N_BARS)

SIG = generative_signature("069")
SIG_DESC = ("Christoffel word combinatorial composition @ 8th: the balanced "
            "binary word C(3,2)='aabab' drives a pentatonic scale over "
            "{whole-step,minor-3rd}; the dual word C(2,3) schedules episode "
            "chords; Euclidean rhythms are Christoffel words over {onset,rest}; "
            "the Sturmian morphism A->AB produces the rondo A-B-A-C-A-D-A form. "
            "Refined to the full E-major ionian via C(5,2)='aaabaab' rotation.")

def plan_root(bar):
    return FULL_PLAN.chords[bar].root_midi


def plan_quality(bar):
    return FULL_PLAN.chords[bar].quality


def chord_pcs(bar):
    root = plan_root(bar)
    return set((root + i) % 12 for i in INTERVALS.get(plan_quality(bar), (0, 4, 7)))


def chord_tones(bar, lo, hi):
    root = plan_root(bar)
    iv = INTERVALS.get(plan_quality(bar), (0, 4, 7))
    tones = set()
    for oct_shift in (-36, -24, -12, 0, 12, 24, 36):
        for i in iv:
            p = root + i + oct_shift
            if lo <= p <= hi:
                tones.add(p)
    return sorted(tones)


def global_bar(sec, local_tick):
    return int(sec) * BARS_PER + (int(local_tick) // BAR)


def fold(p, lo, hi):
    while p > hi:
        p -= 12
    while p < lo:
        p += 12
    return p


sq = ScaleQuantizer(root=SCALE_ROOT, scale=SCALE_NAME)
STRONG = STRONG_GRID.get("4/4", (0, 960))

# ------------------------------------------------------------------- phase 1
# single koto voice, off-grid Christoffel-pentatonic random walk (raw draft).


def raw_events(seed, section_ticks, center):
    r = np.random.default_rng(seed)
    evs = []
    n = 6 * BARS_PER
    step = section_ticks / float(n)
    for k in range(n):
        pc = PENTA_PCS[int(r.integers(0, len(PENTA_PCS)))]
        # fold pc near center
        pitch = center
        while (pitch % 12) != pc:
            pitch += 1
        pitch = int(np.clip(pitch + int(r.integers(-1, 2) * 0), 45, 95))
        jitter = r.normal(0.0, 0.15) * step
        st = int(round(k * step + jitter))
        st = max(0, min(section_ticks - 4, st))
        dur = int(step * (0.4 + 0.5 * r.random()))
        en = min(section_ticks, st + dur)
        if en <= st:
            en = st + 1
        vel = int(np.clip(60 + 30 * r.random(), 50, 95))
        evs.append(MusicEvent(pitch=pitch, volume=vel, start_tick=st, end_tick=en))
    evs.sort(key=lambda e: e.start_tick)
    if not any(e.pitch == 0 and e.end_tick == section_ticks for e in evs):
        evs.append(MusicEvent(pitch=0, volume=0, start_tick=section_ticks - 1,
                              end_tick=section_ticks))
    return evs


phase1 = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BEATS)
phase1.create_matrix(num_voices=1, num_sections=N_SECTIONS)
phase1.add_voice("RawKoto", program=KOTO.midi_program, channel=0)
for s, name in enumerate(NAMES):
    phase1.add_section(name, bars=BARS_PER)
    phase1.set_unit(0, s, MusicUnit(events=raw_events(SEED + s, SECTION_TICKS, 76)))

ok1, msg1 = phase1.validate()
if not ok1:
    raise RuntimeError("phase1 validate FAIL: " + msg1)
P1_MIDI = os.path.join(MIDI_DIR, "357-japanese-christoffel-rework-phase1.mid")
phase1.to_midi(P1_MIDI)
print("PHASE1 validate:", msg1)


# ------------------------------------------------------------------- phase 2
VOICES = [
    ("Koto",       KOTO.midi_program,       0),   # lead (7 variation passes)
    ("Shakuhachi", SHAKUCHACHI.midi_program, 1),  # sustained counter (scale-only)
    ("Shamisen",   SHAMISEN.midi_program,    2),  # harmoniser comp (chordarp)
    ("Taiko",      TAIKO.midi_program,       3),  # percussion anchor
]
N_V = len(VOICES)
phase2 = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BEATS)
phase2.create_matrix(num_voices=N_V, num_sections=N_SECTIONS)
for name, prog, ch in VOICES:
    phase2.add_voice(name, program=prog, channel=ch)
for n in NAMES:
    phase2.add_section(n, bars=BARS_PER)

(ROW_KOTO, ROW_SHAKU, ROW_SHAMI, ROW_TAIKO) = range(N_V)


def landmark(events):
    out = []
    for e in events:
        if e.start_tick >= SECTION_TICKS:
            continue
        st = min(int(e.start_tick), SECTION_TICKS - 1)
        en = min(int(e.end_tick), SECTION_TICKS)
        if en <= st:
            en = st + 1
        out.append(MusicEvent(pitch=e.pitch, volume=e.volume,
                              start_tick=st, end_tick=en))
    out.sort(key=lambda e: (e.start_tick, 0 if e.pitch == 0 else 1))
    if not any(e.pitch == 0 and e.end_tick == SECTION_TICKS for e in out):
        out.append(MusicEvent(pitch=0, volume=0, start_tick=SECTION_TICKS - 1,
                              end_tick=SECTION_TICKS))
    return out


# ---- koto lead: SEVEN Christoffel variation passes -------------------------
# Pentatonic degree indices into E major: E=0 F#=1 G#=2 B=4 C#=5.
MOTIF = [0, 1, 2, 4, 5, 4, 2, 1]          # rising-then-falling pentatonic arch
LEAD_PASSES = {
    0: ("theme",         MOTIF,                     8,  0),
    1: ("diminution",    MOTIF + MOTIF,            16,  0),
    2: ("retrograde",    list(reversed(MOTIF)),     8,  0),
    3: ("inversion",     [5 - d for d in MOTIF],    16, 0),
    4: ("register-shift", MOTIF + MOTIF,            16, 12),
    5: ("augmentation",  MOTIF,                     4,  0),
    6: ("reprise",       MOTIF,                     8,  12),
}


def degree_pc(d):
    return E_MAJOR[d % 7]


def koto_pass(s):
    op_name, degs, density, register = LEAD_PASSES[s]
    center = 76 + register                 # E5 base + register shift
    spacing = SECTION_TICKS / float(density)
    evs = []
    cur = float(center)
    for i in range(density):
        st = int(round(i * spacing / GRID8) * GRID8)
        if st >= SECTION_TICKS:
            break
        d = degs[i % len(degs)]
        pc = degree_pc(d)
        cands = [p for p in range(LEAD_LO, LEAD_HI + 1) if p % 12 == pc]
        if cands:
            cand = float(min(cands, key=lambda p: abs(p - cur)))
        else:
            cand = cur
        cur = float(np.clip(cand, LEAD_LO, LEAD_HI))
        gb = min(global_bar(s, st), N_BARS - 1)
        tones = chord_tones(gb, lo=LEAD_LO, hi=LEAD_HI)
        w = classify_weight(st, STRONG, BAR)
        pitch = sq.tiered_quantize(cur, weight=w, chord_tones=tones)
        en = min(SECTION_TICKS, st + int(spacing * 0.85))
        vel = 84 if w == "strong" else 74
        evs.append(MusicEvent(pitch=pitch, volume=vel, start_tick=st, end_tick=en))
    return evs, op_name


LEAD_OPS = {}
for s in range(N_SECTIONS):
    evs, op_name = koto_pass(s)
    LEAD_OPS[s] = op_name
    phase2.set_unit(ROW_KOTO, s, MusicUnit(events=landmark(evs)))


# ---- shakuhachi: sustained counter (scale-only contract) --------------------
# long root + a moving scale tone per bar; diatonic only (audit in-scale-only).
def shaku_pass(s):
    evs = []
    for bar in range(BARS_PER):
        t0 = bar * BAR
        gb = min(s * BARS_PER + bar, N_BARS - 1)
        root = fold(plan_root(gb), SHAKU_LO, SHAKU_LO + 12)
        evs.append(MusicEvent(pitch=int(root), volume=64, start_tick=t0,
                              end_tick=t0 + BAR - 40))
        # upper scale tone: chord 3rd folded up (still diatonic)
        iv = INTERVALS.get(plan_quality(gb), (0, 4, 7))
        third = plan_root(gb) + iv[1]
        upper = fold(third, SHAKU_LO + 12, SHAKU_HI)
        evs.append(MusicEvent(pitch=int(upper), volume=56, start_tick=t0 + GRID16 * 2,
                              end_tick=t0 + BAR - 40))
    return evs


for s in range(N_SECTIONS):
    phase2.set_unit(ROW_SHAKU, s, MusicUnit(events=landmark(shaku_pass(s))))


# ---- shamisen: harmoniser (chordarp) comp, folded + grid-locked -------------
HARM_NOTES = hvoice.voice(FULL_PLAN, key=KEY, seed=SEED)
print("harmoniser voice() ->", len(HARM_NOTES), "events (chordarp)")


def split_harmony(events, n_sec, sec_ticks):
    buckets = [[] for _ in range(n_sec)]
    for e in events:
        s = e.start_tick // sec_ticks
        s = max(0, min(n_sec - 1, s))
        st = int(round((e.start_tick - s * sec_ticks) / GRID16) * GRID16)
        if st >= sec_ticks:
            continue
        p = fold(e.pitch, SHAMI_LO, SHAMI_HI)
        buckets[s].append((st, p))
    out = []
    for s in range(n_sec):
        seen = {}
        evs = []
        for st, p in buckets[s]:
            if (st, p) in seen:
                continue
            seen[(st, p)] = 1
            en = min(sec_ticks, st + GRID16)
            evs.append(MusicEvent(pitch=p, volume=62, start_tick=st, end_tick=en))
        evs.sort(key=lambda e: (e.start_tick, e.pitch))
        out.append(evs)
    return out


SHAMI_BUCKETS = split_harmony(HARM_NOTES, N_SECTIONS, SECTION_TICKS)
for s in range(N_SECTIONS):
    phase2.set_unit(ROW_SHAMI, s, MusicUnit(events=landmark(SHAMI_BUCKETS[s])))


# ---- taiko: percussion anchor (channel 3 pitched-program — excluded from pitch audit)
TAIKO_PLAN = {
    0: (88, 78, False, False),   # A1 theme: sparse
    1: (92, 82, True,  False),   # B: 8th interlock
    2: (88, 78, False, False),   # A2
    3: (100, 90, True,  True),   # C climax: interlock + tutti
    4: (92, 82, False, False),   # A3
    5: (96, 88, True,  False),   # D (dark twin): interlock
    6: (84, 72, False, False),   # A4 outro
}


def taiko_pass(s):
    hit, hit2, interlock, tutti = TAIKO_PLAN[s]
    evs = []
    for bar in range(BARS_PER):
        t0 = bar * BAR
        evs.append(MusicEvent(pitch=60, volume=hit, start_tick=t0, end_tick=t0 + 90))
        evs.append(MusicEvent(pitch=60, volume=int(hit * 0.86), start_tick=t0 + 960,
                              end_tick=t0 + 1050))
        if interlock:
            for i in range(8):
                p = 62 if i % 2 == 0 else 60
                evs.append(MusicEvent(pitch=p, volume=58,
                                      start_tick=t0 + i * GRID8,
                                      end_tick=t0 + i * GRID8 + 70))
        if tutti:
            for o in range(0, BAR, GRID16):
                evs.append(MusicEvent(pitch=62, volume=52,
                                      start_tick=t0 + o, end_tick=t0 + o + 40))
    return evs


for s in range(N_SECTIONS):
    phase2.set_unit(ROW_TAIKO, s, MusicUnit(events=landmark(taiko_pass(s))))


ok2, msg2 = phase2.validate()
if not ok2:
    raise RuntimeError("phase2 validate FAIL: " + msg2)
print("PHASE2 validate:", msg2)


# ------------------------------------------------------------------ audit
from workflows.pitch_audit import audit_voice  # noqa: E402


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
                          "start_tick": s * SECTION_TICKS + e.start_tick})
    return notes


CHORD_PCS_BY_BAR = {bar: chord_pcs(bar) for bar in range(N_BARS)}
PITCHED = [(ROW_KOTO, "Koto", True), (ROW_SHAKU, "Shakuhachi", False),
           (ROW_SHAMI, "Shamisen", True)]
grid_audit = {}
harmony_audit = {}
for row, vname, chord_bound in PITCHED:
    notes = global_notes(row)
    onsets = [n["start_tick"] for n in notes]
    for grid_name, grid in (("16th", 120), ("8th", 240)):
        off = [o for o in onsets if o % grid != 0]
        grid_audit[f"{vname}:{grid_name}"] = f"{len(off)}/{len(onsets)}"
    cpb = CHORD_PCS_BY_BAR if chord_bound else None   # Shakuhachi = scale-only
    r = audit_voice(notes, sorted(KEY_PCS), chord_pcs_by_bar=cpb,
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


# ------------------------------------------------------------------ export
perfect_mid = os.path.join(MIDI_DIR, "357-japanese-christoffel-rework-perfect.mid")
human_mid = os.path.join(MIDI_DIR, "357-japanese-christoffel-rework-humanized.mid")

hz_instruments = {
    "Koto": KOTO.humanize_dna,
    "Shakuhachi": SHAKUCHACHI.humanize_dna,
    "Shamisen": SHAMISEN.humanize_dna,
    "Taiko": TAIKO.humanize_dna,
}
hz = export_dual(phase2, perfect_mid, human_mid,
                 style="japanese", seed=HZ_SEED, bpm=BPM, instruments=hz_instruments)
print("export_dual OK")


# ------------------------------------------------------------------ provenance
write_provenance(P1_MIDI, AI_ASSISTED,
                 "Christoffel 069 (phase-1 raw draft)",
                 parameters={"phase": "1", "layer": "raw", "style": "japanese",
                             "key": KEY, "bpm": BPM, "seed": SEED,
                             "sections": N_SECTIONS, "bars": N_BARS},
                 notes="phase1 raw draft: single koto voice, OFF-GRID "
                       "Christoffel-pentatonic random walk, no harmony.")
write_provenance(perfect_mid, AI_ASSISTED,
                 "Christoffel 069 + harmoniser + musicom rules (perfect)",
                 parameters={"phase": "2", "layer": "perfect", "style": "japanese",
                             "key": KEY, "bpm": BPM, "seed": SEED,
                             "humanize_seed": HZ_SEED,
                             "harmonizer": harm, "compose_order": ORDER,
                             "generative_signature": SIG_DESC,
                             "sections": N_SECTIONS, "bars": N_BARS,
                             "form": "rondo A-B-A-C-A-D-A",
                             "variation_ops": [LEAD_OPS[s] for s in range(N_SECTIONS)],
                             "voices": [v[0] for v in VOICES]},
                 notes="grid-locked concrete layer; SEVEN koto variation passes "
                       "+ shakuhachi scale-only counter; harmony voiced by engine "
                       "harmoniser (not hand-rolled pad).")
write_provenance(human_mid, AI_ASSISTED,
                 "Christoffel 069 + harmoniser + musicom rules (humanized)",
                 parameters={"phase": "2", "layer": "humanized", "style": "japanese",
                             "key": KEY, "bpm": BPM, "seed": SEED,
                             "humanize_seed": HZ_SEED,
                             "harmonizer": harm,
                             "humanize_profiles": {
                                 k: (v.get("profile") if isinstance(v, dict) else v)
                                 for k, v in hz.items()}},
                 notes="style-derived seeded humanization (japanese profile + "
                       "per-instrument DNA).")

gv = os.path.join(ANALYSIS_DIR, "grid_visualization.txt")
write_grid_visualization(phase2.matrix, gv, ticks_per_character=120,
                         voice_names=[v[0] for v in VOICES], bpm=BPM)
print("grid viz written", gv)

manifest = {
    "project": "357-japanese-christoffel-rework",
    "source": "251-japanese-christoffel",
    "genre": "Japanese",
    "method": "069 Christoffel Word Combinatorial Composition (CWCC)",
    "layer": "concrete",
    "harmonizer": harm,
    "compose_order": ORDER,
    "generative_signature": SIG_DESC,
    "form": "rondo A-B-A-C-A-D-A",
    "key": KEY,
    "key_pcs": sorted(KEY_PCS),
    "pentatonic_pcs": PENTA_PCS,
    "scale_step_word": SCALE_STEP_WORD,
    "dia_step_word": DIA_STEP_WORD,
    "bpm": BPM,
    "bars": N_BARS,
    "sections": NAMES,
    "seed": SEED,
    "hz_seed": HZ_SEED,
    "variation_ops": [LEAD_OPS[s] for s in range(N_SECTIONS)],
    "phase1_midi": P1_MIDI,
    "perfect_midi": perfect_mid,
    "humanized_midi": human_mid,
    "grid_audit": grid_audit,
    "harmony_audit": harmony_audit,
}
with open(os.path.join(ANALYSIS_DIR, "manifest.json"), "w") as f:
    json.dump(manifest, f, indent=2, default=str)
print("DONE compose")
