# -*- coding: utf-8 -*-
"""353-hiphop-ostinato-rework -- HipHop / Method 015 Ostinato Constraint Writing.

Rework of 291-hiphop-ostinato-loop (audit: engine-compliant; only index.html +
README missing -> extension, not redesign).

EXTENSION (identity preserved): genre HipHop, key A natural minor, 92 BPM,
ostinato paradigm. New in this version:
  - LONGER form: aabbcc (6 sections x 4 bars = 24 bars) vs aabb (16 bars).
  - MORE variation: SIX lead passes (theme, diminution, register-shift+new
    contour, retrograde, INVERSION, AUGMENTATION) vs the original four.
  - NEW 5th voice: a trumpet counterline (call-response, diatonic, scale-only
    contract) active in B/C sections.
  - Harmony voiced by the engine harmoniser (chordarp = ChordDrivenArranger),
    NOT a hand-rolled DEGREES pad.
  - Per-section harmonic regions from harmonizer_plan(key="Am").

Two-phase architecture + tiered pitch discipline + export_dual + provenance.
"""
import os
import json
import sys

import numpy as np

from structures import MusicUnit, MusicEvent
from workflows.unitmatrix_composer import (
    UnitMatrixComposer, create_note_unit, create_chord_unit, create_empty_unit,
)
from visualization.grid import write_grid_visualization
from workflows.provenance import write_provenance, AI_ASSISTED
from workflows.humanize import export_dual
from workflows.harmony_method import (
    select_harmonizer, harmonizer_plan, compose_order_for, voice_harmonizer,
)
from workflows.selector import generative_signature

# instrument registry (source of truth - NOT pip-installed)
INSTR_DIR = "/opt/data/repos/musicom/projects/Instruments"
if INSTR_DIR not in sys.path:
    sys.path.insert(0, INSTR_DIR)
from instrument_registry import FLUTE, TRUMPET, SYNTH_BASS_1, RHODES, DRUM_KIT  # noqa: E402
from Percussion.drum_kit.drum_kit import KIT  # noqa: E402

SEED = 20261219
HZ_SEED = SEED * 7 + 1
rng = np.random.default_rng(SEED)

# tiered pitch discipline (engine)
from sound.synthesis.scale_quantizer import (  # noqa: E402
    ScaleQuantizer, classify_weight, STRONG_GRID,
)

# ------------------------------------------------------------------ project
PROJ = "/opt/data/projects/Styles/HipHop/353-hiphop-ostinato-rework"
MIDI_DIR = os.path.join(PROJ, "MIDI")
AUDIO_DIR = os.path.join(PROJ, "Audio")
ANALYSIS_DIR = os.path.join(PROJ, "Analysis")
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR):
    os.makedirs(d, exist_ok=True)

# ------------------------------------------------------------------- concept
BPM = 92
TPB = 480
BEATS = 4
BAR = TPB * BEATS                # 1920
GRID16 = 120
GRID8 = 240
NAMES = ["A", "A", "B", "B", "C", "C"]   # form aabbcc
BARS_PER = 4
N_SECTIONS = 6
N_BARS = 24                      # 6 sections x 4 bars
SECTION_TICKS = BAR * BARS_PER   # 7680
TOTAL_TICKS = N_SECTIONS * SECTION_TICKS

KEY = "Am"                       # A natural minor (harmonizer resolves via infer_mode)
KEY_PCS = {0, 2, 4, 5, 7, 9, 11}  # A B C D E F G
SCALE_ROOT = 57                  # A3
SCALE_NAME = "minor"

LEAD_LO, LEAD_HI = 60, 86        # flute range
CTR_LO, CTR_HI = 55, 76          # trumpet counter register
BASS_LO, BASS_HI = 36, 60        # synth-bass register
PAD_LO, PAD_HI = 48, 72          # rhodes pad register

INTERVALS = {"maj": (0, 4, 7), "min": (0, 3, 7)}

# ------------------------------------------------------------------- harmony
# Harmoniser selection (method 015 -> random harmoniser, deterministic per SEED)
harm = select_harmonizer("015", rng)
ORDER = compose_order_for(harm)
hvoice = voice_harmonizer(harm)
FULL_PLAN = harmonizer_plan(harm, KEY, NAMES, [BARS_PER] * N_SECTIONS,
                            style="hiphop", seed=SEED)
assert len(FULL_PLAN.chords) == N_BARS, (len(FULL_PLAN.chords), N_BARS)

SIG = generative_signature("015")   # -> "015" (self-describe, spec-only method)
SIG_DESC = ("ostinato constraint: static 8th-note bass ostinato cell "
            "(root/fifth/octave) + SIX lead variation passes "
            "(theme/diminution/register-shift/retrograde/inversion/augmentation)")

# --- per-bar chord accessors derived from the plan (not a hand-rolled table)
def plan_root(bar):
    return FULL_PLAN.chords[bar].root_midi

def plan_quality(bar):
    return FULL_PLAN.chords[bar].quality

def chord_tones(bar, lo=36, hi=88):
    root = plan_root(bar)
    iv = INTERVALS[plan_quality(bar)]
    tones = set()
    for oct_shift in (-24, -12, 0, 12, 24):
        for i in iv:
            p = root + i + oct_shift
            if lo <= p <= hi:
                tones.add(p)
    return sorted(tones)

def chord_pcs(bar):
    root = plan_root(bar)
    return set((root + i) % 12 for i in INTERVALS[plan_quality(bar)])


def bass_root(root):
    r = root
    while r > 48:
        r -= 12
    while r < 36:
        r += 12
    return r


def root_to_lead_center(root):
    c = root
    while c < 60:
        c += 12
    while c > 74:
        c -= 12
    return c


def global_bar(sec, local_tick):
    return int(sec) * BARS_PER + (int(local_tick) // BAR)


sq = ScaleQuantizer(root=SCALE_ROOT, scale=SCALE_NAME)
STRONG = STRONG_GRID.get("4/4", (0, 960))


# ------------------------------------------------------------------- phase 1
def raw_ostinato(seed, center_root, duration_ticks):
    r = np.random.default_rng(seed)
    events = []
    tick = 0.0
    step = 240.0
    offsets = [0, 12, 0, 7, 0, 12, 7, 12]
    idx = 0
    while tick < duration_ticks:
        jitter = r.normal(0.0, 0.16) * step
        st = tick + jitter
        drift = int(r.normal(0.0, 1.4))
        pitch = int(np.clip(center_root + offsets[idx % len(offsets)] + drift,
                            BASS_LO, BASS_HI))
        dur = step * (0.65 + 0.35 * r.random())
        en = int(round(st + dur))
        st = int(round(st))
        if en <= st:
            en = st + 1
        if en > duration_ticks:
            en = duration_ticks
        if 0 <= st < duration_ticks:
            vel = int(np.clip(72 + 18 * r.random(), 58, 96))
            events.append(MusicEvent(pitch=pitch, volume=vel,
                                     start_tick=st, end_tick=en))
        tick += step
        idx += 1
    return events


phase1 = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BEATS)
phase1.create_matrix(num_voices=1, num_sections=N_SECTIONS)
phase1.add_voice("OstinatoRaw", program=SYNTH_BASS_1.midi_program, channel=0)
for s, name in enumerate(NAMES):
    phase1.add_section(name, bars=BARS_PER)
    center = bass_root(root_to_lead_center(plan_root(s * BARS_PER)))
    evs = raw_ostinato(SEED + s, center, SECTION_TICKS)
    if not any(e.pitch == 0 and e.end_tick == SECTION_TICKS for e in evs):
        evs.append(MusicEvent(pitch=0, volume=0, start_tick=SECTION_TICKS - 1,
                              end_tick=SECTION_TICKS))
    phase1.set_unit(0, s, MusicUnit(events=evs))

ok1, msg1 = phase1.validate()
if not ok1:
    raise RuntimeError("phase1 validate FAIL: " + msg1)
P1_MIDI = os.path.join(MIDI_DIR, "353-hiphop-ostinato-rework-phase1.mid")
phase1.to_midi(P1_MIDI)
print("PHASE1 validate:", msg1)


# ------------------------------------------------------------------- phase 2
VOICES = [
    ("Lead",    FLUTE.midi_program,        0),  # variations on top
    ("Counter", TRUMPET.midi_program,      1),  # call-response counterline
    ("Bass",    SYNTH_BASS_1.midi_program, 2),  # static ostinato
    ("Pad",     RHODES.midi_program,       3),  # harmoniser-voiced harmony
    ("Drums",   0,                         9),  # boom-bap kit
]
N_V = len(VOICES)
phase2 = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BEATS)
phase2.create_matrix(num_voices=N_V, num_sections=N_SECTIONS)
for name, prog, ch in VOICES:
    phase2.add_voice(name, program=prog, channel=ch)
for n in NAMES:
    phase2.add_section(n, bars=BARS_PER)

ROW_LEAD, ROW_CTR, ROW_BASS, ROW_PAD, ROW_DRUMS = range(N_V)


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


# ---- bass: grid-locked static ostinato (root/fifth/octave, chords) --------
BASS_OFFSETS = [0, 12, 0, 7, 0, 12, 7, 12]
for s in range(N_SECTIONS):
    evs = []
    for bar in range(BARS_PER):
        t0 = bar * BAR
        gb = s * BARS_PER + bar
        root = bass_root(plan_root(gb))
        for k in range(8):
            st = t0 + k * GRID8
            pitch = int(np.clip(root + BASS_OFFSETS[k], BASS_LO, BASS_HI))
            vel = 82 if k % 2 == 0 else 70
            evs.append(MusicEvent(pitch=pitch, volume=vel,
                                  start_tick=st, end_tick=st + 200))
        if bar < BARS_PER - 1:
            evs.append(MusicEvent(pitch=root, volume=70,
                                  start_tick=t0 + BAR - GRID16,
                                  end_tick=t0 + BAR - 20))
    phase2.set_unit(ROW_BASS, s, MusicUnit(events=landmark(evs)))


# ---- pad: harmoniser-voiced harmony (chordarp -> arpeggiated chord track) --
# voice() returns absolute-tick events over the FULL 24 bars. Split per section,
# register-fold by octave, grid-lock, dedup, landmark.
HARM_NOTES = hvoice.voice(FULL_PLAN, key=KEY, seed=SEED)
print("harmoniser voice() ->", len(HARM_NOTES), "events (chordarp)")
_pmin = min(n.pitch for n in HARM_NOTES)
_pmax = max(n.pitch for n in HARM_NOTES)
print("harmony raw pitch range:", _pmin, "-", _pmax)


def fold_to_register(p):
    while p > PAD_HI:
        p -= 12
    while p < PAD_LO:
        p += 12
    return p


def split_harmony(events, n_sec, sec_ticks):
    buckets = [[] for _ in range(n_sec)]
    for e in events:
        s = e.start_tick // sec_ticks
        s = max(0, min(n_sec - 1, s))
        st = int(round((e.start_tick - s * sec_ticks) / GRID16) * GRID16)
        if st >= sec_ticks:
            continue
        if st < 0:
            st = 0
        p = fold_to_register(e.pitch)
        en = min(sec_ticks, st + GRID8)   # gentle arpeggio ring
        buckets[s].append((st, p))
    # dedup + build events
    out = []
    for s in range(n_sec):
        seen = {}
        evs = []
        for st, p in buckets[s]:
            if (st, p) in seen:
                continue
            seen[(st, p)] = 1
            evs.append(MusicEvent(pitch=p, volume=58, start_tick=st,
                                  end_tick=min(sec_ticks, st + GRID8)))
        out.append(evs)
    return out


PAD_BUCKETS = split_harmony(HARM_NOTES, N_SECTIONS, SECTION_TICKS)
for s in range(N_SECTIONS):
    phase2.set_unit(ROW_PAD, s, MusicUnit(events=landmark(PAD_BUCKETS[s])))


# ---- lead: SIX variation passes over the static ostinato ------------------
THEME = [0, 2, -2, 3, -1, 2, -3, 1]
LEAD_PASSES = {
    0: ("theme",                THEME,                    8,  0),
    1: ("diminution",           THEME * 2,                16, 0),
    2: ("register-shift",       [0, 3, 2, -1, 4, -2, 1, -3, 0, 2, -4, 3, 1, -1, 2, -2], 16, 12),
    3: ("retrograde",           list(reversed(THEME)),    8,  0),
    4: ("inversion",            [-x for x in THEME],      16, 0),
    5: ("augmentation",         THEME,                    4,  12),
}


def lead_pass(s):
    op_name, steps, density, register = LEAD_PASSES[s]
    center = root_to_lead_center(plan_root(s * BARS_PER + 1)) + register
    center = int(np.clip(center, LEAD_LO, LEAD_HI))
    spacing = SECTION_TICKS / float(density)
    evs = []
    cur = float(center)
    for i in range(density):
        st = int(round(i * spacing / GRID8) * GRID8)
        if st >= SECTION_TICKS:
            break
        cur += steps[i % len(steps)] * 2
        cur = float(np.clip(cur, LEAD_LO, LEAD_HI))
        gb = global_bar(s, st)
        gb = min(gb, N_BARS - 1)
        tones = chord_tones(gb, lo=LEAD_LO, hi=LEAD_HI)
        w = classify_weight(st, STRONG, BAR)
        pitch = sq.tiered_quantize(cur, weight=w, chord_tones=tones)
        en = min(SECTION_TICKS, st + int(spacing * 0.8))
        evs.append(MusicEvent(pitch=pitch, volume=74, start_tick=st, end_tick=en))
    return evs, op_name


LEAD_OPS = {}
for s in range(N_SECTIONS):
    evs, op_name = lead_pass(s)
    LEAD_OPS[s] = op_name
    phase2.set_unit(ROW_LEAD, s, MusicUnit(events=landmark(evs)))


# ---- counter: diatonic call-response (scale-only contract) ----------------
# Active in sections 2..5 (B B C C); tacet (landmark-only) in A A.
CTR_STEPS = [3, 1, -2, 2, -1, 1, -3, 2]


def counter_pass(s):
    center = root_to_lead_center(plan_root(s * BARS_PER)) - 12
    center = int(np.clip(center, CTR_LO, CTR_HI))
    density = 8
    spacing = SECTION_TICKS / float(density)
    evs = []
    cur = float(center)
    for i in range(density):
        st = int(round((i * spacing + GRID16 * 2) / GRID8) * GRID8)
        if st >= SECTION_TICKS:
            break
        cur += CTR_STEPS[i % len(CTR_STEPS)] * 2
        cur = float(np.clip(cur, CTR_LO, CTR_HI))
        pitch = sq.tiered_quantize(cur, weight="weak")   # scale-only
        en = min(SECTION_TICKS, st + int(spacing * 0.5))
        evs.append(MusicEvent(pitch=pitch, volume=70, start_tick=st, end_tick=en))
    return evs


for s in range(N_SECTIONS):
    if s >= 2:
        evs = counter_pass(s)
    else:
        evs = []
    phase2.set_unit(ROW_CTR, s, MusicUnit(events=landmark(evs)))


# ---- drums: boom-bap, six sections ----------------------------------------
DRUM_PLAN = {
    0: dict(hat=50, kick=86, snare=78, kick16=False, hat16=False),
    1: dict(hat=56, kick=90, snare=82, kick16=True,  hat16=False),
    2: dict(hat=54, kick=88, snare=80, kick16=True,  hat16=True),
    3: dict(hat=44, kick=82, snare=74, kick16=False, hat16=False),
    4: dict(hat=52, kick=87, snare=79, kick16=True,  hat16=True),
    5: dict(hat=40, kick=80, snare=72, kick16=False, hat16=False),
}
for s in range(N_SECTIONS):
    plan = DRUM_PLAN[s]
    evs = []
    for bar in range(BARS_PER):
        t0 = bar * BAR
        hat_step = GRID16 if plan["hat16"] else GRID8
        for k in range(0, BAR, hat_step):
            evs.append(MusicEvent(pitch=KIT["hat_closed"], volume=plan["hat"],
                                  start_tick=t0 + k, end_tick=t0 + k + 50))
        kick_slots = [0, 960]
        if plan["kick16"]:
            kick_slots += [720, 1440]
        for kb in kick_slots:
            evs.append(MusicEvent(pitch=KIT["kick"], volume=plan["kick"],
                                  start_tick=t0 + kb, end_tick=t0 + kb + 110))
        for sb in (480, 1440):
            evs.append(MusicEvent(pitch=KIT["snare"], volume=plan["snare"],
                                  start_tick=t0 + sb, end_tick=t0 + sb + 100))
    phase2.set_unit(ROW_DRUMS, s, MusicUnit(events=landmark(evs)))


ok2, msg2 = phase2.validate()
if not ok2:
    raise RuntimeError("phase2 validate FAIL: " + msg2)
print("PHASE2 validate:", msg2)


# ---- grid + harmony audit (perfect, pre-humanize) -------------------------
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
PITCHED = [(ROW_LEAD, "Lead"), (ROW_CTR, "Counter"), (ROW_BASS, "Bass"),
           (ROW_PAD, "Pad")]
grid_audit = {}
harmony_audit = {}
for row, vname in PITCHED:
    notes = global_notes(row)
    onsets = [n["start_tick"] for n in notes]
    for grid_name, grid in (("16th", 120), ("8th", 240)):
        off = [o for o in onsets if o % grid != 0]
        grid_audit[f"{vname}:{grid_name}"] = f"{len(off)}/{len(onsets)}"
    # counter audits in-scale only (counterline contract)
    cpb = None if vname == "Counter" else CHORD_PCS_BY_BAR
    r = audit_voice(notes, sorted(KEY_PCS), chord_pcs_by_bar=cpb,
                    strong_grid=STRONG, bar_ticks=BAR, grid=GRID8)
    harmony_audit[vname] = {
        "passes": r.passes, "audible": r.audible,
        "strong_ok": r.strong_ok, "weak_in_scale": r.weak_in_scale,
        "tagged": r.tagged_ornaments, "non_resolving": r.tagged_non_resolving,
        "untagged_out_of_scale": r.untagged_out_of_scale,
        "strong_violations": r.strong_violations, "collisions": r.collisions,
    }
    print(f"AUDIT {vname}: {r.summary()}")

for k, v in grid_audit.items():
    print("GRID", k, v)
assert all(r["passes"] for r in harmony_audit.values()), "harmony audit FAIL"


# ------------------------------------------------------------------ export
perfect_mid = os.path.join(MIDI_DIR, "353-hiphop-ostinato-rework-perfect.mid")
human_mid = os.path.join(MIDI_DIR, "353-hiphop-ostinato-rework-humanized.mid")

hz_instruments = {
    "Lead": FLUTE.humanize_dna,
    "Counter": TRUMPET.humanize_dna,
    "Bass": SYNTH_BASS_1.humanize_dna,
    "Pad": RHODES.humanize_dna,
    "Drums": DRUM_KIT.humanize_dna,
}
hz = export_dual(phase2, perfect_mid, human_mid,
                 style="hiphop", seed=HZ_SEED, bpm=BPM, instruments=hz_instruments)
print("export_dual OK")


# ------------------------------------------------------------------ provenance
write_provenance(P1_MIDI, AI_ASSISTED,
                 "Ostinato 015 (phase-1 raw draft)",
                 parameters={"phase": "1", "layer": "raw", "style": "hiphop",
                             "key": KEY, "bpm": BPM, "seed": SEED,
                             "sections": N_SECTIONS, "bars": N_BARS},
                 notes="phase1 raw draft: single-voice 8th-note bass ostinato, "
                       "OFF-GRID fractional onset jitter + unquantized pitch drift.")
write_provenance(perfect_mid, AI_ASSISTED,
                 "Ostinato 015 + harmoniser(chordarp) + musicom rules (perfect)",
                 parameters={"phase": "2", "layer": "perfect", "style": "hiphop",
                             "key": KEY, "bpm": BPM, "seed": SEED,
                             "humanize_seed": HZ_SEED,
                             "harmonizer": harm, "compose_order": ORDER,
                             "generative_signature": SIG_DESC,
                             "sections": N_SECTIONS, "bars": N_BARS,
                             "form": "aabbcc",
                             "variation_ops": [LEAD_OPS[s] for s in range(N_SECTIONS)],
                             "voices": [v[0] for v in VOICES]},
                 notes="grid-locked concrete layer; static bass ostinato + SIX "
                       "lead variation passes + trumpet counterline; harmony "
                       "voiced by engine harmoniser (not hand-rolled pad).")
write_provenance(human_mid, AI_ASSISTED,
                 "Ostinato 015 + harmoniser + musicom rules (humanized)",
                 parameters={"phase": "2", "layer": "humanized", "style": "hiphop",
                             "key": KEY, "bpm": BPM, "seed": SEED,
                             "humanize_seed": HZ_SEED,
                             "harmonizer": harm,
                             "humanize_profiles": {
                                 k: (v.get("profile") if isinstance(v, dict) else v)
                                 for k, v in hz.items()}},
                 notes="style-derived seeded humanization (hiphop profile + "
                       "per-instrument DNA).")


# ------------------------------------------------------------------ grid viz + manifest
gv = os.path.join(ANALYSIS_DIR, "grid_visualization.txt")
write_grid_visualization(phase2.matrix, gv, ticks_per_character=120)
print("grid viz written", gv)

manifest = {
    "project": "353-hiphop-ostinato-rework",
    "source": "291-hiphop-ostinato-loop",
    "genre": "HipHop",
    "method": "015 Ostinato Constraint Writing",
    "layer": "concrete",
    "harmonizer": harm,
    "compose_order": ORDER,
    "generative_signature": SIG_DESC,
    "form": "aabbcc",
    "key": KEY,
    "key_pcs": sorted(KEY_PCS),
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
    "hz_summary": hz,
}
with open(os.path.join(ANALYSIS_DIR, "manifest.json"), "w") as f:
    json.dump(manifest, f, indent=2, default=str)
print("DONE")
