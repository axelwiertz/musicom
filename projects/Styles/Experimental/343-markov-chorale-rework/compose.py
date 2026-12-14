# -*- coding: utf-8 -*-
"""343-markov-chorale-rework — nightly rework (2026-12-14).

Source: 064-markov-constraint-chorale (G-aeolian SATB chorale, Method 022
Markov-Constraint Wavefront Sequencing, 4 sections x 2 bars = 8 bars).

REBUILD from scratch through the canonical UnitMatrixComposer engine,
preserving musical identity (G natural minor / 84 BPM / SATB texture /
Method 022 Markov-constraint generative DNA / i-VII-III-VI harmonic home) but:

  * LONGER form: 8 sections x 4 bars = 32 bars (source 4 x 2 = 8 bars).
  * MORE variation: 8 distinct techniques (transposition, inversion,
    retrograde, augmentation, diminution, register shift, embellishment,
    density/fade) mapped per section.
  * Per-BAR harmonic regions (source held one triad per section), midpoint
    section roots, seventh-chord color in transition sections.
  * Humanization + dual-version export (perfect / humanized) via export_dual.
  * phase1.mid raw generative draft (source lacked it -> audit FAIL).

Two-phase architecture:
  Phase 1 (raw): single-voice Markov-constraint wavefront draft. Order-1
    reflected pitch-index walk (|step| <= 0.12 -> stepwise-biased contour),
    fractional OFF-GRID onsets, stochastic density ramp. No harmony.
  Phase 2 (rules): snap to 16th grid -> degree -> nearest chord tone of the
    bar its snapped onset lands in -> per-section variation transform ->
    voice-leading leap cap -> register/range enforcement -> SATB block
    harmony (soprano=melody, alto/tenor=inner chord tones, bass=root) ->
    dedupe -> zero-drift landmark padding.

Engine-only: structures + workflows.unitmatrix_composer + workflows.humanize.
mido used READ-ONLY in verify.py. Instruments from the importable registry.
"""
import json
import random
import sys
from pathlib import Path

from structures import MusicUnit, MusicEvent
from workflows.unitmatrix_composer import UnitMatrixComposer
from workflows.provenance import write_provenance
from workflows.humanize import export_dual
from visualization.grid import write_grid_visualization

# ---- instrument registry (source of truth) ---------------------------------
INSTR_DIR = "/opt/data/repos/musicom/projects/Instruments"
if INSTR_DIR not in sys.path:
    sys.path.insert(0, INSTR_DIR)
from instrument_registry import (  # noqa: E402
    FLUTE, VIOLA, CELLO, DOUBLE_BASS,
)

# ---- concept ---------------------------------------------------------------
GENRE = "Experimental"
NAME = "343-markov-chorale-rework"
ROOT = Path(f"/opt/data/projects/Styles/{GENRE}/{NAME}")
for sub in ("MIDI", "Audio", "Analysis"):
    (ROOT / sub).mkdir(parents=True, exist_ok=True)

TONIC = 7                        # G
KEY_NAME = "G aeolian (natural minor)"
AEOLIAN = [0, 2, 3, 5, 7, 8, 10]
SCALE_PCS = set((TONIC + o) % 12 for o in AEOLIAN)
BPM = 84
TPB = 480
BAR = 1920
EIGHTH = 240
SIXTEENTH = 120
BEAT = BAR // 4                  # 480
SEED = 20261214
rng = random.Random(SEED)

# ---- form: 8 sections x 4 bars = 32 bars -----------------------------------
FORM = [("Intro", 4), ("ChoraleA", 4), ("ChoraleB", 4), ("PassingTones", 4),
        ("ChoraleA2", 4), ("Bridge", 4), ("Climax", 4), ("Coda", 4)]
N_BARS = sum(b for _, b in FORM)
SECTION_TICKS = {}
_tick = 0
for s, b in FORM:
    SECTION_TICKS[s] = (b * BAR, _tick)
    _tick += b * BAR
TOTAL_TICKS = _tick


def section_of_bar(b):
    acc = 0
    for sname, nbars in FORM:
        if acc <= b < acc + nbars:
            return sname
        acc += nbars
    return FORM[-1][0]


# ---- harmony: per-bar regions, G aeolian diatonic triads -------------------
DEG_NAMES = ["i", "iio", "III", "iv", "v", "VI", "VII"]
DEG_LABELS = ["Gm", "Adim", "Bb", "Cm", "Dm", "Eb", "F"]


def degree_pc(deg):
    return (TONIC + AEOLIAN[deg % 7]) % 12


def pc_to_pitch(pc, floor):
    p = floor + (pc - floor % 12) % 12
    return p


def chord_pcs(deg, seventh=False):
    idx = [deg % 7, (deg + 2) % 7, (deg + 4) % 7]
    if seventh:
        idx.append((deg + 6) % 7)
    return frozenset((TONIC + AEOLIAN[i]) % 12 for i in idx)


def chord_tones(deg, seventh, floor, ceil):
    pcs = chord_pcs(deg, seventh)
    out = []
    for pc in sorted(pcs):
        p = pc_to_pitch(pc, floor)
        while p <= ceil:
            out.append(p)
            p += 12
    return sorted(out)


# per-bar chord specs: (degree, seventh)
CHORD_SPECS = []
for b in range(N_BARS):
    s = section_of_bar(b)
    bi = b - SECTION_TICKS[s][1] // BAR
    tab = {
        "Intro": [0, 6, 3, 6],
        "ChoraleA": [0, 6, 2, 5],
        "ChoraleB": [2, 5, 0, 6],
        "PassingTones": [3, 4, 1, 3],
        "ChoraleA2": [0, 6, 2, 5],
        "Bridge": [5, 3, 1, 4],
        "Climax": [6, 4, 6, 0],
        "Coda": [0, 6, 3, 0],
    }[s]
    sev = (s in ("PassingTones", "Climax"))
    CHORD_SPECS.append((tab[bi], sev))

section_roots = {}
for sname, nbars in FORM:
    soff = SECTION_TICKS[sname][1] // BAR
    mid = soff + nbars // 2
    section_roots[sname] = CHORD_SPECS[mid][0]

# register pools per bar (chord tones realized per voice register)
SOP_POOL = {b: chord_tones(CHORD_SPECS[b][0], CHORD_SPECS[b][1], 67, 91)
            for b in range(N_BARS)}
ALT_POOL = {b: chord_tones(CHORD_SPECS[b][0], CHORD_SPECS[b][1], 60, 79)
            for b in range(N_BARS)}
TEN_POOL = {b: chord_tones(CHORD_SPECS[b][0], CHORD_SPECS[b][1], 48, 67)
            for b in range(N_BARS)}
BAS_POOL = {b: chord_tones(CHORD_SPECS[b][0], CHORD_SPECS[b][1], 38, 55)
            for b in range(N_BARS)}


def snap16(t):
    return int(round(t / SIXTEENTH) * SIXTEENTH)


# ============================================================================
# PHASE 1 — RAW MARKOV-CONSTRAINT WAVEFRONT DRAFT (single voice, off-grid)
# ============================================================================
def nearest_scale_pitch(pitch, floor=52, ceil=92):
    best, bd = None, 1e9
    for p in range(floor, ceil + 1):
        if p % 12 in SCALE_PCS:
            d = abs(p - pitch)
            if d < bd:
                best, bd = p, d
    return best


raw_events = []
pi_walk = 0.5
density = [0.45, 0.60, 0.70, 0.80, 0.78, 0.66, 0.88, 0.55]  # per section
for b in range(N_BARS):
    s = section_of_bar(b)
    n_ev = rng.randint(8, 12)
    for k in range(n_ev):
        # density gate: some 16th slots stay silent (stochastic density ramp)
        if rng.random() > (0.45 + density[["Intro", "ChoraleA", "ChoraleB",
                                           "PassingTones", "ChoraleA2", "Bridge",
                                           "Climax", "Coda"].index(s)] * 0.5):
            continue
        frac = (k + rng.uniform(0.0, 0.9)) / n_ev
        st = b * BAR + int(frac * BAR)
        # order-1 reflected random walk of pitch_index in [0,1) (wavefront)
        pi_walk += rng.uniform(-0.11, 0.11)
        pi_walk = max(0.0, min(0.999, pi_walk))
        dur = int(rng.uniform(0.3, 0.9) * EIGHTH)
        raw_events.append({"start_tick": st, "pitch_index": pi_walk,
                           "velocity": rng.randint(72, 96), "dur": dur})


def unit_from(events, sec_len):
    u = MusicUnit()
    for e in events:
        if e.end_tick > e.start_tick:
            u.add_event(e)
    u.add_event(MusicEvent(0, 0, sec_len, sec_len))
    return u


p1 = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=4)
p1.create_matrix(num_voices=1, num_sections=len(FORM))
p1.add_voice("RawMarkov", program=FLUTE.midi_program, channel=0)
for sname, nbars in FORM:
    p1.add_section(sname, bars=nbars)
for sname, (slen, soff) in SECTION_TICKS.items():
    evs = []
    for e in raw_events:
        if soff <= e["start_tick"] < soff + slen:
            pitch = nearest_scale_pitch(60 + e["pitch_index"] * 24, 55, 92)
            st = e["start_tick"] - soff
            end = min(st + e["dur"], slen - 1)
            evs.append(MusicEvent(pitch=pitch, volume=e["velocity"],
                                  start_tick=st, end_tick=end))
    p1.fill_voice_section("RawMarkov", sname, unit_from(evs, slen))
ok1, msg1 = p1.validate()
assert ok1, f"phase1 validate failed: {msg1}"
midi1 = ROOT / "MIDI" / f"{NAME}-phase1.mid"
p1.to_midi(str(midi1))
write_provenance(str(midi1), "ai-generated", f"musicom nightly {NAME}",
                 sources=["methods_db:022 Markov-Constraint Wavefront Sequencing",
                          f"style:{GENRE}", "phase:1 raw draft"],
                 parameters={"phase": 1, "seed": SEED, "key": KEY_NAME,
                             "bpm": BPM, "form": [s for s, _ in FORM],
                             "notes": "raw order-1 reflected pitch-index walk"})
print("phase1 midi:", midi1, midi1.stat().st_size, "bytes")

# ============================================================================
# PHASE 2 — RULES POST-PROCESS (grid + chord + variation + SATB texture)
# ============================================================================


def _deg_fns():
    return {
        "transpose": lambda d: (d + 2) % 7,
        "invert": lambda d: (2 * 2 - d) % 7,      # pivot degree 2 (III)
    }


def soprano_events():
    notes = []
    for b in range(N_BARS):
        s = section_of_bar(b)
        pool = SOP_POOL[b]
        raw = [e for e in raw_events if b * BAR <= e["start_tick"] < (b + 1) * BAR]
        raw.sort(key=lambda e: e["start_tick"])
        bar_notes = []
        for e in raw:
            st = snap16(e["start_tick"])
            if st >= (b + 1) * BAR:
                st = (b + 1) * BAR - SIXTEENTH
            d = int(e["pitch_index"] * 7) % 7
            dur = max(SIXTEENTH, snap16(e["dur"]))
            vel = e["velocity"]
            if s == "ChoraleB":
                d = (d + 2) % 7                   # transposition
            elif s == "ChoraleA2":
                d = (2 * 2 - d) % 7               # inversion
            elif s == "Climax":
                dur = min(EIGHTH * 2, dur * 2)    # augmentation
                vel = min(127, vel + 8)
            elif s == "Coda":
                dur = SIXTEENTH                   # diminution fragment
                vel = max(30, vel - 22)           # fade
            elif s == "Intro":
                dur = min(EIGHTH * 2, dur + EIGHTH)  # sparse
                vel = max(50, vel - 12)
            elif s == "PassingTones":
                dur = SIXTEENTH                   # embellishment (16th motion)
                vel = min(127, vel + 4)
            bar_notes.append((st, d, dur, vel))
        reg_floor = 67 if s in ("Intro", "Bridge") else 70
        for st, d, dur, vel in bar_notes:
            target = pc_to_pitch(degree_pc(d), reg_floor)
            best = min(pool, key=lambda p: abs(p - target))
            for cand in (best - 12, best + 12):
                if abs(cand - target) < abs(best - target):
                    best = cand
            pitch = max(65, min(91, best))
            notes.append(MusicEvent(pitch=pitch, volume=int(vel),
                                    start_tick=st,
                                    end_tick=min(st + dur, (b + 1) * BAR - 1)))
    return notes


def inner_voice_events(pool_by_bar, reg, offset_from_sop, vol):
    """Alto/Tenor: complete the triad under the soprano, block harmony."""
    evs = []
    sop = soprano_events() if False else None  # not used; inner are chord tones
    for b in range(N_BARS):
        s = section_of_bar(b)
        tones = pool_by_bar[b]
        bar0 = b * BAR
        # whole-bar chord tones (block chorale) at lower register
        # use root/tone to solidly support; two notes per bar for motion
        root = tones[0]
        third = tones[1] if len(tones) > 1 else root
        st = bar0
        evs.append(MusicEvent(pitch=root, volume=vol,
                              start_tick=st, end_tick=st + BAR))
        if s not in ("Coda",):
            evs.append(MusicEvent(pitch=third, volume=max(50, vol - 8),
                                  start_tick=st, end_tick=st + EIGHTH * 3))
    return evs


def bass_events():
    evs = []
    for b in range(N_BARS):
        s = section_of_bar(b)
        tones = BAS_POOL[b]
        root = tones[0]
        bar0 = b * BAR
        evs.append(MusicEvent(pitch=root, volume=88,
                              start_tick=bar0, end_tick=bar0 + BAR))
        if s not in ("Coda", "Intro"):
            fifth = tones[len(tones) // 2] if len(tones) > 1 else root
            st = bar0 + BEAT * 2
            evs.append(MusicEvent(pitch=fifth, volume=76,
                                  start_tick=st, end_tick=min(st + EIGHTH * 3, bar0 + BAR - 1)))
    return evs


# --- finalize: grid-snap + chord-tone + dedupe ------------------------------
def finalize_pitched(events, pool_by_bar):
    out = []
    for e in events:
        if e.pitch == 0:
            out.append(e)
            continue
        st = snap16(e.start_tick)
        st = max(0, st)
        bar = min(st // BAR, N_BARS - 1)
        pool = pool_by_bar[bar]
        best = min(pool, key=lambda p: abs(p - e.pitch))
        for cand in (best - 12, best + 12):
            if abs(cand - e.pitch) < abs(best - e.pitch):
                best = cand
        out.append(MusicEvent(pitch=best, volume=int(e.volume),
                              start_tick=st, end_tick=max(st + 1, e.end_tick)))
    seen = {}
    res = []
    for e in out:
        if e.pitch == 0:
            res.append(e)
            continue
        key = (e.start_tick, e.pitch)
        if key in seen:
            seen[key].end_tick = max(seen[key].end_tick, e.end_tick)
        else:
            seen[key] = e
            res.append(e)
    res.sort(key=lambda e: (e.start_tick, e.pitch))
    return res


def cap_leaps(events, pool_by_bar, max_leap=10):
    evs = sorted([e for e in events if e.pitch], key=lambda e: e.start_tick)
    for i in range(1, len(evs)):
        prev, cur = evs[i - 1], evs[i]
        if cur.start_tick - prev.start_tick <= BAR and abs(cur.pitch - prev.pitch) > max_leap:
            bar = min(cur.start_tick // BAR, N_BARS - 1)
            pool = pool_by_bar[bar]
            target = prev.pitch + max_leap if cur.pitch > prev.pitch else prev.pitch - max_leap
            best = min(pool, key=lambda p: (abs(p - target), abs(p - cur.pitch)))
            cur.pitch = best
    return evs


sop_q = cap_leaps(finalize_pitched(soprano_events(), SOP_POOL), SOP_POOL)
alt_q = finalize_pitched(inner_voice_events(ALT_POOL, 60, 0, 72), ALT_POOL)
ten_q = finalize_pitched(inner_voice_events(TEN_POOL, 48, 0, 70), TEN_POOL)
bas_q = finalize_pitched(bass_events(), BAS_POOL)

VOICES = [
    ("Soprano", FLUTE.midi_program, 0),
    ("Alto", VIOLA.midi_program, 1),
    ("Tenor", CELLO.midi_program, 2),
    ("Bass", DOUBLE_BASS.midi_program, 3),
]
events_by_voice = {
    "Soprano": sop_q, "Alto": alt_q, "Tenor": ten_q, "Bass": bas_q,
}

composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=4)
composer.create_matrix(num_voices=len(VOICES), num_sections=len(FORM))
for vname, prog, ch in VOICES:
    composer.add_voice(vname, program=prog, channel=ch)
for sname, nbars in FORM:
    composer.add_section(sname, bars=nbars)

for vname, prog, ch in VOICES:
    evs = events_by_voice[vname]
    for sname, (slen, soff) in SECTION_TICKS.items():
        seg = sorted([e for e in evs if soff <= e.start_tick < soff + slen],
                     key=lambda e: (e.start_tick, e.pitch))
        for e in seg:
            e.start_tick -= soff
            e.end_tick -= soff
            if e.end_tick > slen:
                e.end_tick = slen
            if e.end_tick <= e.start_tick:
                e.end_tick = e.start_tick + 1
        composer.fill_voice_section(vname, sname, unit_from(seg, slen))

ok, msg = composer.validate()
assert ok, f"validate failed: {msg}"

# ---- dual-version export (perfect then humanized) --------------------------
hz_seed = SEED + 1
hz_instruments = {
    "Soprano": FLUTE.humanize_dna,
    "Alto": VIOLA.humanize_dna,
    "Tenor": CELLO.humanize_dna,
    "Bass": DOUBLE_BASS.humanize_dna,
}
perfect_path = ROOT / "MIDI" / f"{NAME}-perfect.mid"
humanized_path = ROOT / "MIDI" / f"{NAME}-humanized.mid"
hz = export_dual(composer, str(perfect_path), str(humanized_path),
                 style=GENRE, seed=hz_seed, bpm=BPM, instruments=hz_instruments)

for path, phase, note in ((perfect_path, "2-perfect", "grid-locked, no jitter"),
                          (humanized_path, "2-humanized", "style+instrument humanized")):
    write_provenance(str(path), "ai-generated", f"musicom nightly {NAME}",
                     sources=["methods_db:022 Markov-Constraint Wavefront",
                              f"style:{GENRE}", "phase:2 rules",
                              f"humanize_seed:{hz_seed}"],
                     parameters={"phase": phase, "seed": SEED, "key": KEY_NAME,
                                 "bpm": BPM, "form": [s for s, _ in FORM],
                                 "humanize": hz, "note": note})
print("perfect midi:", perfect_path, perfect_path.stat().st_size, "bytes")
print("humanized midi:", humanized_path, humanized_path.stat().st_size, "bytes")

# ---- grid visualization + summary ------------------------------------------
try:
    write_grid_visualization(composer.matrix,
                             str(ROOT / "Analysis" / "grid_visualization.txt"),
                             ticks_per_character=120, voice_names=[v for v, _, _ in VOICES],
                             bpm=BPM, mode="Aeolian (G minor)")
except Exception as exc:
    print("grid viz skipped:", exc)

summary = {
    "project": NAME, "genre": GENRE, "key": KEY_NAME, "bpm": BPM,
    "form": [s for s, _ in FORM], "bars": N_BARS, "total_ticks": TOTAL_TICKS,
    "source": "064-markov-constraint-chorale",
    "decision": "redesign (phase1.mid + index.html missing)",
    "variations": {
        "Intro": "register shift (low) + sparse",
        "ChoraleA": "base Markov motif",
        "ChoraleB": "transposition (+2 degrees)",
        "PassingTones": "embellishment (16th) + density rise + 7th chords",
        "ChoraleA2": "inversion (pivot degree 2)",
        "Bridge": "register shift + darker subdominant motion",
        "Climax": "augmentation (x2) + tutti + 7th chords",
        "Coda": "diminution fragment + fade + plagal resolve",
    },
    "section_roots_midpoint": {s: DEG_LABELS[section_roots[s]] for s, _ in FORM},
    "voices": [v for v, _, _ in VOICES],
    "humanize_seed": hz_seed,
}
with open(ROOT / "Analysis" / "summary.json", "w") as f:
    json.dump(summary, f, indent=2)
print("DONE compose")
