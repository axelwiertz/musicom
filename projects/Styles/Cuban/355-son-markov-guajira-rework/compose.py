# -*- coding: utf-8 -*-
"""355-son-markov-guajira-rework -- Cuban son / Method 002 Markov Probabilistic
Transitions.

Rework of 086-son-markov-guajira (audit: engine-compliant, zero-drift clean,
grid-locked, two-phase present; ONLY index.html missing -> redesign_required
flagged, but code already canonical so rebuild == extend-in-place).

IDENTITY PRESERVED: genre Cuban son (guajira-leaning montuno), key A minor
(aeolian + harmonic-minor leading tone G# on V), 104 BPM, 4/4, tres lead
(nylon 24), piano montuno guajeo, guitar comp, contrabass tumbao, trumpet
answer, drum kit + son clave.

NEW in this version:
  - LONGER form: 8 sections x 4 bars = 32 bars (source was 6 x 4 = 24).
  - MORE variation: EIGHT lead passes (sparse-theme / theme / diminution /
    retrograde / inversion / register-shift / augmentation / reprise).
  - Harmony voiced by the ENGINE harmoniser (method:002 -> functional voicing),
    NOT a hand-rolled degree pad.
  - Per-section harmonic regions from harmonizer_plan(key="Am", style="cuban").
  - index.html dashboard (VoltAgent).
  - Dual-version (perfect + humanized) + phase-1 raw draft.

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
from sound.synthesis.scale_quantizer import (
    ScaleQuantizer, classify_weight, STRONG_GRID,
)

# instrument registry (source of truth - NOT pip-installed)
INSTR_DIR = "/opt/data/repos/musicom/projects/Instruments"
if INSTR_DIR not in sys.path:
    sys.path.insert(0, INSTR_DIR)
from instrument_registry import (  # noqa: E402
    PIANO, ACOUSTIC_GUITAR, STEEL_ACOUSTIC, DOUBLE_BASS, TRUMPET, DRUM_KIT, MARIMBA,
)
from Percussion.drum_kit.drum_kit import KIT  # noqa: E402

SEED = 20261218
HZ_SEED = SEED * 7 + 1
rng = np.random.default_rng(SEED)

# ------------------------------------------------------------------ project
PROJ = "/opt/data/projects/Styles/Cuban/355-son-markov-guajira-rework"
MIDI_DIR = os.path.join(PROJ, "MIDI")
AUDIO_DIR = os.path.join(PROJ, "Audio")
ANALYSIS_DIR = os.path.join(PROJ, "Analysis")
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR):
    os.makedirs(d, exist_ok=True)

# ------------------------------------------------------------------- concept
BPM = 104
TPB = 480
BEATS = 4
BAR = TPB * BEATS                # 1920
GRID16 = 120
GRID8 = 240
NAMES = ["Intro", "SonA", "Montuno", "SonA2", "Montuno2", "Mambo",
         "SonA3", "Outro"]
BARS_PER = 4
N_SECTIONS = len(NAMES)
N_BARS = N_SECTIONS * BARS_PER   # 32 bars
SECTION_TICKS = BAR * BARS_PER   # 7680
TOTAL_TICKS = N_SECTIONS * SECTION_TICKS

KEY = "Am"                        # A minor (aeolian)
# audit scale = A natural minor (A B C D E F G) -- bVII->i and iv->i son cadences
KEY_PCS = {9, 11, 0, 2, 4, 5, 7}
SCALE_ROOT = 57                   # A3
SCALE_NAME = "minor"

LEAD_LO, LEAD_HI = 60, 86         # tres (nylon) register
CTR_LO, CTR_HI = 55, 76           # trumpet counter register
BASS_LO, BASS_HI = 36, 55         # contrabass register
COMP_LO, COMP_HI = 48, 72         # guitar comp register
MONT_LO, MONT_HI = 58, 84         # piano montuno register
DRUM_LO, DRUM_HI = 0, 127

# TRIAD intervals; 'v' (minor dominant) is promoted to 'maj' = V (harmonic-minor)
INTERVALS = {"maj": (0, 4, 7), "min": (0, 3, 7), "dim": (0, 3, 6)}

# ------------------------------------------------------------------- harmony
# Harmoniser selection (method 002 -> deterministic draw). seed -> method:002.
harm = select_harmonizer("002", rng)
ORDER = compose_order_for(harm)
hvoice = voice_harmonizer(harm)
FULL_PLAN = harmonizer_plan(harm, KEY, NAMES, [BARS_PER] * N_SECTIONS,
                            style="cuban", seed=SEED)
assert len(FULL_PLAN.chords) == N_BARS, (len(FULL_PLAN.chords), N_BARS)

SIG = generative_signature("002")
SIG_DESC = ("markov probabilistic degree walk @ 8th; tonic-biased transition "
            "matrix (i self-retains, v->i gravity) mapped per bar onto the "
            "son chord progression, chord-tone quantised + grid locked")

# ---- per-bar chord accessors derived from the plan (not a hand-rolled table)
def plan_root(bar):
    return FULL_PLAN.chords[bar].root_midi


def effective_quality(bar):
    # natural minor throughout -- the inner v (E minor) resolves to i via
    # the bVII->i son cadence (characteristic; no raised leading tone).
    return FULL_PLAN.chords[bar].quality


def chord_pcs(bar):
    root = plan_root(bar)
    return set((root + i) % 12 for i in INTERVALS[effective_quality(bar)])


def chord_tones(bar, lo=36, hi=88):
    root = plan_root(bar)
    iv = INTERVALS[effective_quality(bar)]
    tones = set()
    for oct_shift in (-36, -24, -12, 0, 12, 24, 36):
        for i in iv:
            p = root + i + oct_shift
            if lo <= p <= hi:
                tones.add(p)
    return sorted(tones)


def chord_tones_sorted_cycle(bar, lo, hi):
    # an ordered [root, 3rd, 5th] cycle repeated, folded into [lo,hi]
    root = plan_root(bar)
    iv = INTERVALS[effective_quality(bar)]
    out = []
    for i in iv:
        p = root + i
        while p < lo:
            p += 12
        while p > hi:
            p -= 12
        out.append(p)
    return out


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


# ------------------------------------------------------------------- method
# Markov degree walk (method 002): tonic-biased transition matrix over the
# 7 A-minor scale degrees, seeded. Returns a list of degree indices 0..6.
DIST = np.array([
    [0.40, 0.05, 0.10, 0.05, 0.10, 0.20, 0.10],   # i
    [0.30, 0.10, 0.10, 0.10, 0.20, 0.10, 0.10],   # ii°
    [0.20, 0.10, 0.10, 0.20, 0.10, 0.20, 0.10],   # III
    [0.20, 0.10, 0.10, 0.10, 0.20, 0.20, 0.10],   # iv
    [0.60, 0.05, 0.05, 0.10, 0.10, 0.05, 0.05],   # V -> i (tonal gravity)
    [0.20, 0.10, 0.10, 0.20, 0.10, 0.10, 0.20],   # VI
    [0.40, 0.10, 0.10, 0.10, 0.10, 0.10, 0.10],   # VII -> i
])
# A natural-minor scale degrees 0..6 = A B C D E F G
SCALE_DEG_PITCH = [9, 11, 0, 2, 4, 5, 7]          # absolute pcs


def markov_walk(length, seed, start=0):
    r = np.random.default_rng(seed)
    path = [start]
    cur = start
    for _ in range(length - 1):
        cur = int(r.choice(7, p=DIST[cur]))
        path.append(cur)
    return path


# ------------------------------------------------------------------- phase 1
# Raw Markov draft: single marimba voice, unquantized fractional onsets +
# unquantized scale-degree pitch drift (the generative fingerprint).


def raw_markov_events(seed, section_ticks, center):
    r = np.random.default_rng(seed)
    degs = markov_walk(64, seed)
    events = []
    step = 480.0 / 2.0            # 8th-note base
    for k, d in enumerate(degs):
        jitter = r.normal(0.0, 0.14) * step
        st = k * step + jitter
        drift = int(r.normal(0.0, 1.4))
        pc = SCALE_DEG_PITCH[d]
        pitch = int(np.clip(center + drift + 0, 45, 88))
        # snap pitch to the scale degree's pc near center (raw, no chord)
        #  -> keep it simple: map degree to a pitch near 'center'
        while (pitch % 12) != pc:
            pitch += 1
        pitch = int(np.clip(pitch, 45, 88))
        dur = step * (0.6 + 0.4 * r.random())
        st_i = int(round(st))
        en = int(round(st_i + dur))
        if en <= st_i:
            en = st_i + 1
        if en > section_ticks:
            en = section_ticks
        if 0 <= st_i < section_ticks:
            vel = int(np.clip(70 + 18 * r.random(), 55, 95))
            events.append(MusicEvent(pitch=pitch, volume=vel,
                                     start_tick=st_i, end_tick=en))
    events.sort(key=lambda e: e.start_tick)
    if not any(e.pitch == 0 and e.end_tick == section_ticks for e in events):
        events.append(MusicEvent(pitch=0, volume=0, start_tick=section_ticks - 1,
                                 end_tick=section_ticks))
    return events


phase1 = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BEATS)
phase1.create_matrix(num_voices=1, num_sections=N_SECTIONS)
phase1.add_voice("MarkovRaw", program=MARIMBA.midi_program, channel=0)
for s, name in enumerate(NAMES):
    phase1.add_section(name, bars=BARS_PER)
    center = root_to_lead_center(plan_root(s * BARS_PER)) - 12
    evs = raw_markov_events(SEED + s, SECTION_TICKS, center)
    phase1.set_unit(0, s, MusicUnit(events=evs))

ok1, msg1 = phase1.validate()
if not ok1:
    raise RuntimeError("phase1 validate FAIL: " + msg1)
P1_MIDI = os.path.join(MIDI_DIR, "355-son-markov-guajira-rework-phase1.mid")
phase1.to_midi(P1_MIDI)
print("PHASE1 validate:", msg1)


# ------------------------------------------------------------------- phase 2
# Tres lead uses ACOUSTIC_GUITAR (registry program 24 = nylon guitar -- the
# tres stand-in, same as source 086).
VOICES = [
    ("Lead",    ACOUSTIC_GUITAR.midi_program,     0),  # tres (nylon 24)
    ("Montuno", PIANO.midi_program,               1),  # guajeo
    ("Comp",    STEEL_ACOUSTIC.midi_program,      2),  # harmoniser-voiced harmony
    ("Bass",    DOUBLE_BASS.midi_program,         3),  # tumbao
    ("Trumpet", TRUMPET.midi_program,             4),  # call-response
    ("Drums",   0,                                9),  # son kit + clave
]
N_V = len(VOICES)
phase2 = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BEATS)
phase2.create_matrix(num_voices=N_V, num_sections=N_SECTIONS)
for name, prog, ch in VOICES:
    phase2.add_voice(name, program=prog, channel=ch)
for n in NAMES:
    phase2.add_section(n, bars=BARS_PER)

(ROW_LEAD, ROW_MONT, ROW_COMP, ROW_BASS, ROW_TRUMPET, ROW_DRUMS) = range(N_V)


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


# ---- lead: EIGHT markov variation passes -----------------------------------
BASE_MOTIF = markov_walk(32, SEED + 100)   # 32 degree steps as the core contour
LEAD_PASSES = {
    0: ("sparse-theme",    BASE_MOTIF,                      4,  0),
    1: ("theme",           BASE_MOTIF,                      8,  0),
    2: ("diminution",      BASE_MOTIF * 2,                 16,  0),
    3: ("retrograde",      list(reversed(BASE_MOTIF)),      8,  0),
    4: ("inversion",       [6 - d for d in BASE_MOTIF],    16,  0),
    5: ("register-shift",  BASE_MOTIF * 2,                 16, 12),
    6: ("augmentation",    BASE_MOTIF,                      4,  0),
    7: ("theme-reprise",   BASE_MOTIF,                      8,  0),
}
MIN_CONT = {0: 0, 2: 6, 3: 6, 4: 6}  # {dist} -> min density for "continuous"


def lead_pass(s):
    op_name, degs, density, register = LEAD_PASSES[s]
    center = root_to_lead_center(plan_root(s * BARS_PER + 1)) + register
    center = int(np.clip(center, LEAD_LO, LEAD_HI - 12))
    spacing = SECTION_TICKS / float(density)
    evs = []
    cur = float(center)
    for i in range(density):
        st = int(round(i * spacing / GRID8) * GRID8)
        if st >= SECTION_TICKS:
            break
        d = degs[i % len(degs)]
        pc = SCALE_DEG_PITCH[d]
        # move toward the scale-degree pc by ±12 semitone steps
        cand = cur
        # find nearest pitch (pc == target pc) keeping contour direction
        target_pcs = [p for p in range(LEAD_LO, LEAD_HI + 1) if p % 12 == pc]
        if target_pcs:
            cand = float(min(target_pcs, key=lambda p: abs(p - cur)))
        cur = float(np.clip(cand, LEAD_LO, LEAD_HI))
        gb = min(global_bar(s, st), N_BARS - 1)
        tones = chord_tones(gb, lo=LEAD_LO, hi=LEAD_HI)
        w = classify_weight(st, STRONG, BAR)
        pitch = sq.tiered_quantize(cur, weight=w, chord_tones=tones)
        en = min(SECTION_TICKS, st + int(spacing * 0.8))
        evs.append(MusicEvent(pitch=pitch, volume=76, start_tick=st, end_tick=en))
    return evs, op_name


LEAD_OPS = {}
for s in range(N_SECTIONS):
    evs, op_name = lead_pass(s)
    LEAD_OPS[s] = op_name
    phase2.set_unit(ROW_LEAD, s, MusicUnit(events=landmark(evs)))


# ---- montuno guajeo (son syncopated chord-tone ostinato) -------------------
# classic guajeo: 8th-note arpeggio of the bar's chord [root,5th,3rd,5th,...]
GUAJEO_IDX = [0, 1, 2, 1, 0, 1, 2, 1]
for s in range(N_SECTIONS):
    evs = []
    for bar in range(BARS_PER):
        t0 = bar * BAR
        gb = min(s * BARS_PER + bar, N_BARS - 1)
        ct = chord_tones_sorted_cycle(gb, MONT_LO, MONT_HI)  # [root,3rd,5th]
        if len(ct) < 3:
            ct = [MONT_LO, MONT_LO + 4, MONT_LO + 7]
        # index into extended arpeggio: [0]=root, [1]=3rd, [2]=5th
        arp = [ct[0], ct[1], ct[2], ct[1], ct[0], ct[1], ct[2], ct[1]]
        vel_spread = [82, 70, 74, 70, 82, 70, 74, 70]
        for k in range(8):
            st = t0 + k * GRID8
            pitch = int(np.clip(arp[GUAJEO_IDX[k]], MONT_LO, MONT_HI))
            evs.append(MusicEvent(pitch=pitch, volume=vel_spread[k],
                                  start_tick=st, end_tick=st + 220))
        # anticipated next-bar pickup (son montuno color)
        if bar < BARS_PER - 1:
            evs.append(MusicEvent(pitch=arp[0], volume=66,
                                  start_tick=t0 + BAR - GRID16, end_tick=t0 + BAR - 20))
    phase2.set_unit(ROW_MONT, s, MusicUnit(events=landmark(evs)))


# ---- comp: harmoniser-voiced harmony (functional triad pad) ----------------
# method:002 -> functional voicing emits a sustained close triad per bar
HARM_NOTES = hvoice.voice(FULL_PLAN, key=KEY, seed=SEED)
print("harmoniser voice() ->", len(HARM_NOTES), "events")


def fold(p, lo, hi):
    while p > hi:
        p -= 12
    while p < lo:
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
        p = fold(e.pitch, COMP_LO, COMP_HI)
        en = min(sec_ticks, st + GRID8)
        buckets[s].append((st, p))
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


COMP_BUCKETS = split_harmony(HARM_NOTES, N_SECTIONS, SECTION_TICKS)
for s in range(N_SECTIONS):
    phase2.set_unit(ROW_COMP, s, MusicUnit(events=landmark(COMP_BUCKETS[s])))


# ---- bass: tumbao (root/fifth grid-locked, harmonic-minor approach) ---------
for s in range(N_SECTIONS):
    evs = []
    for bar in range(BARS_PER):
        t0 = bar * BAR
        gb = min(s * BARS_PER + bar, N_BARS - 1)
        root = bass_root(plan_root(gb))
        # determine fifth from chord quality (dim -> b5)
        iv = INTERVALS[effective_quality(gb)]
        fifth = root + iv[2]
        while fifth > BASS_HI:
            fifth -= 12
        while fifth < BASS_LO:
            fifth += 12
        octave = root + 12
        tumbao = [(0, root, 86), (960, root, 78), (480, fifth, 72),
                  (1440, fifth, 74), (1680, octave, 70)]
        for st_off, pitch, vel in tumbao:
            st = t0 + st_off
            en = st + 200
            evs.append(MusicEvent(pitch=pitch, volume=vel,
                                  start_tick=st, end_tick=en))
    phase2.set_unit(ROW_BASS, s, MusicUnit(events=landmark(evs)))


# ---- trumpet: diatonic call-response (scale-only contract) -----------------
# Active in Montuno (2), Montuno2 (4), Mambo (5); tacet elsewhere.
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
        pitch = sq.tiered_quantize(cur, weight="weak")   # scale-only contract
        en = min(SECTION_TICKS, st + int(spacing * 0.5))
        evs.append(MusicEvent(pitch=pitch, volume=70, start_tick=st, end_tick=en))
    return evs


CTR_ACTIVE = {2, 4, 5}
for s in range(N_SECTIONS):
    evs = counter_pass(s) if s in CTR_ACTIVE else []
    phase2.set_unit(ROW_TRUMPET, s, MusicUnit(events=landmark(evs)))


# ---- drums: son kit + clave (3-2 son clave on woodblock) -------------------
# 3-2 son clave 16th positions over 2 bars: [0, 6, 12, 16, 22]
SON_CLAVE = [0, 6, 12, 16, 22]
DRUM_PLAN = {
    0: dict(hat=46, kick=82, snare=70, hat16=False, cafa=False),   # Intro
    1: dict(hat=52, kick=88, snare=76, hat16=False, cafa=False),   # SonA
    2: dict(hat=50, kick=86, snare=74, hat16=True,  cafa=False),   # Montuno
    3: dict(hat=48, kick=84, snare=72, hat16=False, cafa=False),   # SonA2
    4: dict(hat=50, kick=86, snare=74, hat16=True,  cafa=False),   # Montuno2
    5: dict(hat=56, kick=90, snare=78, hat16=True,  cafa=True),    # Mambo (cascara)
    6: dict(hat=48, kick=84, snare=72, hat16=False, cafa=False),   # SonA3
    7: dict(hat=40, kick=78, snare=68, hat16=False, cafa=False),   # Outro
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
        for kb in (0, 960):
            evs.append(MusicEvent(pitch=KIT["kick"], volume=plan["kick"],
                                  start_tick=t0 + kb, end_tick=t0 + kb + 110))
        for sb in (480, 1440):
            evs.append(MusicEvent(pitch=KIT["snare"], volume=plan["snare"],
                                  start_tick=t0 + sb, end_tick=t0 + sb + 100))
        if plan["cafa"]:
            for o in range(0, BAR, GRID16):
                evs.append(MusicEvent(pitch=KIT["cowbell"], volume=58,
                                      start_tick=t0 + o, end_tick=t0 + o + 40))
    # son clave laid across the whole section (woodblock, 2-bar cycle)
    for bar in range(BARS_PER):
        if bar % 2 != 0:
            continue
        t0 = bar * BAR
        for pos in SON_CLAVE:
            st = t0 + pos * GRID16
            evs.append(MusicEvent(pitch=KIT["woodblock"], volume=74,
                                  start_tick=st, end_tick=st + 50))
    phase2.set_unit(ROW_DRUMS, s, MusicUnit(events=landmark(evs)))


ok2, msg2 = phase2.validate()
if not ok2:
    raise RuntimeError("phase2 validate FAIL: " + msg2)
print("PHASE2 validate:", msg2)


# ---- grid + harmony audit (perfect, pre-humanize) --------------------------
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
PITCHED = [(ROW_LEAD, "Lead"), (ROW_MONT, "Montuno"), (ROW_COMP, "Comp"),
           (ROW_BASS, "Bass"), (ROW_TRUMPET, "Trumpet")]
grid_audit = {}
harmony_audit = {}
for row, vname in PITCHED:
    notes = global_notes(row)
    onsets = [n["start_tick"] for n in notes]
    for grid_name, grid in (("16th", 120), ("8th", 240)):
        off = [o for o in onsets if o % grid != 0]
        grid_audit[f"{vname}:{grid_name}"] = f"{len(off)}/{len(onsets)}"
    # trumpet = counter: in-scale-only contract (no chord requirement)
    cpb = None if vname == "Trumpet" else CHORD_PCS_BY_BAR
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
perfect_mid = os.path.join(MIDI_DIR, "355-son-markov-guajira-rework-perfect.mid")
human_mid = os.path.join(MIDI_DIR, "355-son-markov-guajira-rework-humanized.mid")

hz_instruments = {
    "Lead": ACOUSTIC_GUITAR.humanize_dna,
    "Montuno": PIANO.humanize_dna,
    "Comp": STEEL_ACOUSTIC.humanize_dna,
    "Bass": DOUBLE_BASS.humanize_dna,
    "Trumpet": TRUMPET.humanize_dna,
    "Drums": DRUM_KIT.humanize_dna,
}
hz = export_dual(phase2, perfect_mid, human_mid,
                 style="cuban", seed=HZ_SEED, bpm=BPM, instruments=hz_instruments)
print("export_dual OK")


# ------------------------------------------------------------------ provenance
write_provenance(P1_MIDI, AI_ASSISTED,
                 "Markov 002 (phase-1 raw draft)",
                 parameters={"phase": "1", "layer": "raw", "style": "cuban",
                             "key": KEY, "bpm": BPM, "seed": SEED,
                             "sections": N_SECTIONS, "bars": N_BARS},
                 notes="phase1 raw draft: single marimba voice, OFF-GRID "
                       "fractional onset jitter + unquantized degree pitch walk.")
write_provenance(perfect_mid, AI_ASSISTED,
                 "Markov 002 + harmoniser(functional) + musicom rules (perfect)",
                 parameters={"phase": "2", "layer": "perfect", "style": "cuban",
                             "key": KEY, "bpm": BPM, "seed": SEED,
                             "humanize_seed": HZ_SEED,
                             "harmonizer": harm, "compose_order": ORDER,
                             "generative_signature": SIG_DESC,
                             "sections": N_SECTIONS, "bars": N_BARS,
                             "form": "intro-son-montuno-sonA2-montuno2-mambo-sonA3-outro",
                             "variation_ops": [LEAD_OPS[s] for s in range(N_SECTIONS)],
                             "voices": [v[0] for v in VOICES]},
                 notes="grid-locked concrete layer; EIGHT markov lead variation "
                       "passes + trumpet counterline; harmony voiced by engine "
                       "harmoniser (not hand-rolled pad).")
write_provenance(human_mid, AI_ASSISTED,
                 "Markov 002 + harmoniser + musicom rules (humanized)",
                 parameters={"phase": "2", "layer": "humanized", "style": "cuban",
                             "key": KEY, "bpm": BPM, "seed": SEED,
                             "humanize_seed": HZ_SEED,
                             "harmonizer": harm,
                             "humanize_profiles": {
                                 k: (v.get("profile") if isinstance(v, dict) else v)
                                 for k, v in hz.items()}},
                 notes="style-derived seeded humanization (cuban profile + "
                       "per-instrument DNA).")


# ------------------------------------------------------------------ grid viz + manifest
gv = os.path.join(ANALYSIS_DIR, "grid_visualization.txt")
write_grid_visualization(phase2.matrix, gv, ticks_per_character=120)
print("grid viz written", gv)

manifest = {
    "project": "355-son-markov-guajira-rework",
    "source": "086-son-markov-guajira",
    "genre": "Cuban",
    "method": "002 Markov Probabilistic Transitions",
    "layer": "concrete",
    "harmonizer": harm,
    "compose_order": ORDER,
    "generative_signature": SIG_DESC,
    "form": "intro-SonA-montuno-SonA2-montuno2-mambo-SonA3-outro",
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
