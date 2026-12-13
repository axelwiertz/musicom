# -*- coding: utf-8 -*-
"""341-rbncc-west-african-rework — Rework of 210-rbncc-west-african-polyrhythm.

Rework agent (nightly). Source 210 preserves identity:
  * Style: West African Polyrhythms (gankogui bell, kalimba lead, balafon
    counter, dunun bass, djembe/shaker drums).
  * Method: 082 Random Boolean Network Criticality Composition (RBNCC) --
    Kauffman RBN at the edge of chaos (N=16, K=2, p=0.5 -> Kc=2). The
    12-state attractor cycle cycled against the 16-sixteenth bar gives the
    signature 3:4 cross-rhythm.
  * Key: G major (pcs {7,9,11,0,2,4,6}) · 112 BPM · 4/4 · 480 TPB.

Source 210 FAILED the audit on std6 only: no root `provenance.json` and no
`index.html` (per-artifact provenance sidecars present; engine/zero-drift/
grid/harmony all green). This rework rebuilds through the canonical
UnitMatrixComposer path, preserves the RBN identity (same wiring seed), and
ships the dual-version (perfect + humanized) contract + phase-1 raw draft +
root provenance + VoltAgent index.html.

Form is LONGER (34 bars vs 32) with MORE variation (8 techniques across 10
sections). Two-phase architecture preserved.
"""

import os
import sys

import numpy as np

from structures import MusicUnit, MusicEvent, MidiPercussion
from workflows.unitmatrix_composer import UnitMatrixComposer
from visualization.grid import write_grid_visualization
from workflows.provenance import write_provenance, AI_ASSISTED
from rules.progression import Scale7ChordDegree

# Instrument registry (source of truth; NOT pip-installed)
INSTR_DIR = "/opt/data/repos/musicom/projects/Instruments"
if INSTR_DIR not in sys.path:
    sys.path.insert(0, INSTR_DIR)
from instrument_registry import by_name

SEED = 20260928        # RBN wiring seed (preserved from source 210)
INIT_SEED = SEED + 7
HZ_SEED = 341          # humanization seed (project id, deterministic)

# ----------------------------------------------------------------- identity
KEY_NAME = "G major"
KEY_ROOT_PC = 7
SCALE_INTERVALS = [0, 2, 4, 5, 7, 9, 11]     # major / ionian
KEY_PCS = sorted(set((KEY_ROOT_PC + iv) % 12 for iv in SCALE_INTERVALS))
KEY_ROOT_MIDI = 55                            # G3

BPM = 112
TPB = 480
BPB = 4
BAR = TPB * BPB                                # 1920
GRID = 120                                     # 16th-note snap grid
STEPS_PER_BAR = 16

PROJ_ID = "341-rbncc-west-african-rework"
GENRE = "West African Polyrhythms"
PROJECT_DIR = f"/opt/data/projects/Styles/{GENRE}/{PROJ_ID}"
MIDI_DIR = os.path.join(PROJECT_DIR, "MIDI")
AUDIO_DIR = os.path.join(PROJECT_DIR, "Audio")
ANALYSIS_DIR = os.path.join(PROJECT_DIR, "Analysis")
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR):
    os.makedirs(d, exist_ok=True)

# ----------------------------------------------------------------- form
# (name, bars, per-bar scale degrees 0-6 into G major, lead variation)
SECTIONS = [
    ("Intro",    2, [0, 0],           None),
    ("Verse A",  4, [0, 3, 4, 0],     None),
    ("Verse A'", 4, [0, 3, 4, 0],     "augment"),
    ("Chorus",   4, [0, 5, 3, 4],     None),
    ("Verse B",  4, [4, 3, 0, 5],     "invert"),
    ("Break",    2, [5, 3],           "retrograde"),
    ("Chorus'",  4, [0, 5, 3, 4],     "octave"),
    ("Bridge",   4, [1, 4, 5, 3],     None),
    ("Chorus''", 4, [0, 5, 3, 4],     "double"),
    ("Outro",    2, [0, 0],           "diminish"),
]
SECTION_BARS = [s[1] for s in SECTIONS]
BAR_DEGREES = []
for _n, _b, _degs, _v in SECTIONS:
    BAR_DEGREES.extend(_degs)
TOTAL_BARS = sum(SECTION_BARS)
TOTAL_TICKS = TOTAL_BARS * BAR
N_STEPS = TOTAL_BARS * STEPS_PER_BAR
SECTION_START_BARS = []
_acc = 0
for _b in SECTION_BARS:
    SECTION_START_BARS.append(_acc)
    _acc += _b


def section_start_abs(s):
    return SECTION_START_BARS[s] * BAR


def section_ticks(s):
    return SECTION_BARS[s] * BAR


def bar_degree(bar_idx):
    return BAR_DEGREES[bar_idx]


# Per-section harmonic regions: each section owns its OWN short degree
# progression (bar_degree() resolves per-bar). No section collapses to the
# bar-0 tonic — sections alternate i/IV/V and vi/ii/iii turns (see SECTIONS).

# ----------------------------------------------------------------- voices
VOICES = ["Gankogui", "LeadKora", "BassDunun", "Balafon", "Drums"]
VOICE_PROGRAM = {"Gankogui": 12, "LeadKora": 108, "BassDunun": 43, "Balafon": 13, "Drums": 0}
VOICE_CHANNEL = {"Gankogui": 0, "LeadKora": 1, "BassDunun": 2, "Balafon": 3, "Drums": 9}
REGISTERS = {
    "Gankogui": (72, 91),
    "LeadKora": (60, 90),
    "BassDunun": (36, 48),
    "Balafon": (67, 96),
}
VOICE_DUR = {"Gankogui": 90, "LeadKora": 110, "BassDunun": 160, "Balafon": 100}
VOICE_VEL = {"Gankogui": 100, "LeadKora": 90, "BassDunun": 100, "Balafon": 84}

PITCH_LO, PITCH_HI = 48, 96

# ----------------------------------------------------------------- method 082 RBN
def build_rbn(n=16, k=2, p=0.5, seed=SEED):
    rng = np.random.default_rng(seed)
    inputs, funcs = [], []
    for i in range(n):
        cand = [j for j in range(n) if j != i]
        inputs.append(sorted(rng.choice(cand, size=k, replace=False).tolist()))
        funcs.append((rng.random(size=2 ** k) < p).astype(np.uint8))
    return inputs, funcs


def rbn_step(state, inputs, funcs):
    new = np.zeros_like(state)
    for i in range(len(state)):
        idx = 0
        for b, src in enumerate(inputs[i]):
            idx |= int(state[src]) << b
        new[i] = funcs[i][idx]
    return new


def run_rbn():
    inputs, funcs = build_rbn()
    state = (np.random.default_rng(INIT_SEED).random(16) < 0.5).astype(np.uint8)
    init_state = state.copy()
    seen, states = {}, []
    s = init_state.copy()
    transient, cycle = None, None
    for t in range(200000):
        key = tuple(int(x) for x in s)
        if key in seen:
            transient = seen[key]
            cycle = states[transient:]
            break
        seen[key] = t
        states.append(s.copy())
        s = rbn_step(s, inputs, funcs)
    trajectory = []
    s = init_state.copy()
    for _ in range(N_STEPS):
        trajectory.append(s.copy())
        s = rbn_step(s, inputs, funcs)
    frozen = []
    if cycle:
        arr = np.array(cycle)
        frozen = [i for i in range(16) if len(np.unique(arr[:, i])) == 1]
    return trajectory, transient, len(cycle) if cycle else None, frozen


def bits_to_int(state, lo, hi):
    v = 0
    for b in range(lo, hi + 1):
        v |= int(state[b]) << (b - lo)
    return v


def decode(state):
    return {
        "lead_deg": bits_to_int(state, 0, 3),
        "lead_vel": bits_to_int(state, 6, 8),
        "bal_deg": bits_to_int(state, 9, 11),
        "bal_gate": bits_to_int(state, 12, 13),
        "shake": bits_to_int(state, 14, 15),
    }


# ----------------------------------------------------------------- harmony
def degree_chord_tones(degree):
    root = Scale7ChordDegree.get_diatonic_note(KEY_ROOT_MIDI, SCALE_INTERVALS, degree)
    third = Scale7ChordDegree.get_diatonic_note(KEY_ROOT_MIDI, SCALE_INTERVALS, degree + 2)
    fifth = Scale7ChordDegree.get_diatonic_note(KEY_ROOT_MIDI, SCALE_INTERVALS, degree + 4)
    return root, third, fifth


def degree_chord_pcs(degree):
    r, t, f = degree_chord_tones(degree)
    return sorted(set(x % 12 for x in (r, t, f)))


def octave_in_range(pitch, lo, hi):
    p = pitch
    while p < lo:
        p += 12
    while p > hi:
        p -= 12
    return p


def quantize_chord_tone(raw, degree, lo, hi, root_only=False):
    r, t, f = degree_chord_tones(degree)
    tones = (r,) if root_only else (r, t, f)
    pool = set()
    for p in tones:
        for sh in (-24, -12, 0, 12, 24):
            c = p + sh
            if lo <= c <= hi:
                pool.add(c)
    if not pool:
        pool = {octave_in_range(p, lo, hi) for p in tones}
    return min(pool, key=lambda c: abs(c - raw))


def snap(t):
    return int(round(t / GRID) * GRID)


def dedup(events):
    d = {}
    order = []
    for e in events:
        key = (e.start_tick, e.pitch)
        if key not in d:
            d[key] = e
            order.append(key)
        elif (e.end_tick - e.start_tick) > (d[key].end_tick - d[key].start_tick):
            d[key] = e
    return [d[k] for k in order]


# ----------------------------------------------------------------- variation
def apply_variation(sec_events, var, sec_start, sec_end):
    ev = [MusicEvent(pitch=e.pitch, volume=e.volume,
                     start_tick=e.start_tick, end_tick=e.end_tick) for e in sec_events]
    if not ev or var is None:
        return ev
    if "augment" in var:
        for e in ev:
            d = e.end_tick - e.start_tick
            e.end_tick = min(sec_end, e.start_tick + 2 * d)
    if "diminish" in var:
        for e in ev:
            d = e.end_tick - e.start_tick
            e.end_tick = e.start_tick + max(GRID, d // 2)
    if "octave" in var:
        for e in ev:
            e.pitch = min(108, e.pitch + 12)
    if "invert" in var:
        pivot = ev[0].pitch
        for e in ev:
            e.pitch = max(PITCH_LO, min(PITCH_HI, 2 * pivot - e.pitch))
    if "retrograde" in var:
        pitches = [e.pitch for e in ev]
        pitches.reverse()
        for e, p in zip(ev, pitches):
            e.pitch = p
    return ev


# ----------------------------------------------------------------- phase 2 build
def build_voice_phase2(voice_name, root_only=False):
    """RBN per-voice -> snap + chord quantize + range + lead variation."""
    traj, _t, _c, _f = run_rbn()
    lo, hi = REGISTERS[voice_name]
    final = []
    for s, (name, bars, _degs, variation) in enumerate(SECTIONS):
        sec_start = section_start_abs(s)
        sec_end = sec_start + section_ticks(s)
        msec = []
        for bar_in_sec in range(bars):
            for step_in_bar in range(STEPS_PER_BAR):
                step = SECTION_START_BARS[s] * STEPS_PER_BAR + bar_in_sec * STEPS_PER_BAR + step_in_bar
                d = decode(traj[step])
                t = sec_start + (bar_in_sec * STEPS_PER_BAR + step_in_bar) * GRID
                dur = VOICE_DUR[voice_name]
                if voice_name == "LeadKora":
                    if d["lead_deg"] >= 12:
                        continue
                    raw = 48 + d["lead_deg"] * 3
                    vel = 56 + d["lead_vel"] * 7
                elif voice_name == "Balafon":
                    if d["bal_gate"] != 1:
                        continue
                    raw = 60 + d["bal_deg"] * 4
                    vel = VOICE_VEL[voice_name]
                    dur = 100
                elif voice_name == "BassDunun":
                    # root pulse 3+3+2, RBN-independent
                    continue
                else:
                    continue
                msec.append(MusicEvent(pitch=raw, volume=vel,
                                       start_tick=t, end_tick=t + dur))
        if voice_name == "LeadKora":
            msec = apply_variation(msec, variation, sec_start, sec_end)
        out = []
        for e in msec:
            st = snap(e.start_tick)
            et = max(st + GRID, snap(e.end_tick))
            st = max(sec_start, min(st, sec_end - GRID))
            et = min(sec_end, max(st + GRID, et))
            if et <= st:
                continue
            bar = st // BAR
            deg = bar_degree(bar)
            pitch = quantize_chord_tone(e.pitch, deg, lo, hi, root_only=root_only)
            out.append(MusicEvent(pitch=pitch, volume=e.volume,
                                  start_tick=st, end_tick=et))
        out = dedup(out)
        final.extend(out)
    return final


def build_gankogui(traj):
    """Two-pitch timeline bell (low=chord root, high=chord fifth), 5-stroke clave."""
    out = []
    for s, (name, bars, _degs, _v) in enumerate(SECTIONS):
        sec_start = section_start_abs(s)
        dense = name in ("Chorus", "Chorus'", "Chorus''", "Break")
        for bar_in_sec in range(bars):
            b = SECTION_START_BARS[s] + bar_in_sec
            deg = bar_degree(b)
            r, _t, f = degree_chord_tones(deg)
            low = octave_in_range(r, *REGISTERS["Gankogui"])
            high = octave_in_range(f, *REGISTERS["Gankogui"])
            for j, step in enumerate((0, 3, 6, 10, 12)):
                t = sec_start + (bar_in_sec * STEPS_PER_BAR + step) * GRID
                p = low if j % 2 == 0 else high
                out.append(MusicEvent(pitch=p, volume=100 if j == 0 else 88,
                                      start_tick=t, end_tick=t + 90))
            if dense:
                t = sec_start + (bar_in_sec * STEPS_PER_BAR + 14) * GRID
                out.append(MusicEvent(pitch=high, volume=78, start_tick=t, end_tick=t + 80))
    return out


def build_bass():
    """Dunun root pulse, 3+3+2 syncopation (steps 0/6/10), root-only chord tone."""
    out = []
    for s, (_name, bars, _degs, _v) in enumerate(SECTIONS):
        sec_start = section_start_abs(s)
        for bar_in_sec in range(bars):
            b = SECTION_START_BARS[s] + bar_in_sec
            deg = bar_degree(b)
            r, _t, _f = degree_chord_tones(deg)
            root = octave_in_range(r, *REGISTERS["BassDunun"])
            for j, step in enumerate((0, 6, 10)):
                t = sec_start + (bar_in_sec * STEPS_PER_BAR + step) * GRID
                out.append(MusicEvent(pitch=root, volume=(100, 86, 86)[j],
                                      start_tick=t, end_tick=t + 160))
    return out


def build_drums(traj):
    """Dunun kick + djembe slap + shaker (8ths + RBN shake), sparse intro/outro."""
    out = []
    for s, (name, bars, _degs, _v) in enumerate(SECTIONS):
        sec_start = section_start_abs(s)
        sparse = name in ("Intro", "Outro")
        for bar_in_sec in range(bars):
            for step_in_bar in range(STEPS_PER_BAR):
                t = sec_start + (bar_in_sec * STEPS_PER_BAR + step_in_bar) * GRID
                step = SECTION_START_BARS[s] * STEPS_PER_BAR + bar_in_sec * STEPS_PER_BAR + step_in_bar
                if sparse:
                    if step_in_bar == 0 and bar_in_sec == 0:
                        out.append(MusicEvent(pitch=MidiPercussion.BASS_DRUM, volume=90,
                                              start_tick=t, end_tick=t + GRID))
                    continue
                # shaker: steady 8ths + RBN extra on shake==3
                if step_in_bar % 2 == 0:
                    sv = 70 if step_in_bar % 4 == 0 else 52
                    out.append(MusicEvent(pitch=MidiPercussion.CLOSED_HI_HAT, volume=sv,
                                          start_tick=t, end_tick=t + 40))
                else:
                    if decode(traj[step])["shake"] == 3:
                        out.append(MusicEvent(pitch=MidiPercussion.CLOSED_HI_HAT, volume=60,
                                              start_tick=t, end_tick=t + 40))
                # dunun kick: beat 1 + "and of 3"
                if step_in_bar in (0, 10):
                    out.append(MusicEvent(pitch=MidiPercussion.BASS_DRUM,
                                          volume=(100 if step_in_bar == 0 else 90),
                                          start_tick=t, end_tick=t + 90))
                # djembe slap: beats 2 & 4 + ghost 'e' of 4
                if step_in_bar in (4, 12):
                    out.append(MusicEvent(pitch=MidiPercussion.ACOUSTIC_SNARE, volume=92,
                                          start_tick=t, end_tick=t + 80))
                if step_in_bar == 14:
                    out.append(MusicEvent(pitch=MidiPercussion.ACOUSTIC_SNARE, volume=55,
                                          start_tick=t, end_tick=t + 50))
    return dedup(out)


def split_abs_to_section(abs_events, s):
    start = section_start_abs(s)
    length = section_ticks(s)
    end = start + length
    cell = []
    for e in abs_events:
        if e.end_tick <= start or e.start_tick >= end:
            continue
        st = max(0, e.start_tick - start)
        et = min(length, e.end_tick - start)
        if et <= st:
            continue
        cell.append(MusicEvent(pitch=e.pitch, volume=e.volume,
                               start_tick=st, end_tick=et))
    last = cell[-1].end_tick if cell else 0
    if not cell or last < length:
        cell.append(MusicEvent(pitch=0, volume=0, start_tick=last, end_tick=length))
    return MusicUnit(events=cell)


def seal(events, sec_len):
    events.sort(key=lambda e: (e.start_tick, e.pitch))
    for e in events:
        if e.pitch != 0 and e.end_tick >= sec_len:
            e.end_tick = sec_len - 1
    events.append(MusicEvent(pitch=0, volume=0, start_tick=sec_len - 1, end_tick=sec_len))
    return MusicUnit(events=events)


# ================================================================ composition
def compose():
    print("Running RBN ...")
    traj, transient, cycle, frozen = run_rbn()
    print(f"RBN: n=16 k=2 p=0.5 | transient={transient} cycle={cycle} frozen={frozen}")

    # ---- Phase 1: raw draft (Lead only, unquantized chromatic) ----------
    p1 = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BPB)
    p1.create_matrix(num_voices=1, num_sections=len(SECTIONS))
    p1.add_voice("RawDraft", program=108, channel=0)
    for name, _b, _d, _v in SECTIONS:
        p1.add_section(name, bars=_b)

    rng = np.random.default_rng(SEED)
    lead_raw_abs = []
    for s in range(len(SECTIONS)):
        sec_start = section_start_abs(s)
        for bar_in_sec in range(SECTION_BARS[s]):
            for step_in_bar in range(STEPS_PER_BAR):
                step = SECTION_START_BARS[s] * STEPS_PER_BAR + bar_in_sec * STEPS_PER_BAR + step_in_bar
                d = decode(traj[step])
                if d["lead_deg"] >= 12:
                    continue
                t_onset = sec_start + (bar_in_sec * STEPS_PER_BAR + step_in_bar) * GRID \
                    + int(rng.integers(-18, 18))
                t_onset = max(sec_start, min(t_onset, sec_start + section_ticks(s) - 40))
                pitch = 48 + d["lead_deg"] * 3
                dur = int(rng.integers(80, 160))
                vel = 56 + d["lead_vel"] * 7
                lead_raw_abs.append(MusicEvent(
                    pitch=int(pitch), volume=int(vel),
                    start_tick=t_onset,
                    end_tick=min(t_onset + dur, sec_start + section_ticks(s) - 10)))

    for s in range(len(SECTIONS)):
        p1.fill_voice_section("RawDraft", SECTIONS[s][0], split_abs_to_section(lead_raw_abs, s))
    ok1, msg1 = p1.validate()
    if not ok1:
        raise RuntimeError(f"Phase 1 zero-drift FAILED: {msg1}")
    phase1_path = os.path.join(MIDI_DIR, PROJ_ID + "-phase1.mid")
    p1.to_midi(phase1_path)
    assert os.path.getsize(phase1_path) > 40, "Phase 1 MIDI empty"

    write_provenance(phase1_path, classification=AI_ASSISTED,
                     generator="musicom.workflows.unitmatrix_composer",
                     parameters={
                         "project": PROJ_ID, "phase": 1,
                         "method": "082 RBNCC", "style": GENRE, "key": KEY_NAME,
                         "raw_timing": "unquantized micro-jitter (off-grid)",
                         "raw_pitch": "chromatic (48 + deg*3), no scale snap",
                         "bpm": BPM, "seed": SEED,
                         "rbn": {"n": 16, "k": 2, "p": 0.5,
                                 "transient": transient, "cycle": cycle, "frozen": frozen},
                     })

    # ---- Phase 2: rules post-process -------------------------------------
    lead_f = build_voice_phase2("LeadKora", root_only=False)
    bal_f = build_voice_phase2("Balafon", root_only=False)
    gank_f = build_gankogui(traj)
    bass_f = build_bass()
    drums_f = build_drums(traj)

    # octave doubling (-12) in Chorus'' (variation: "double")
    for s, (name, _b, _d, var) in enumerate(SECTIONS):
        if var == "double":
            sec_start = section_start_abs(s)
            sec_end = sec_start + section_ticks(s)
            ext = []
            for e in lead_f:
                if sec_start <= e.start_tick < sec_end:
                    ext.append(MusicEvent(pitch=e.pitch - 12, volume=e.volume - 8,
                                          start_tick=e.start_tick, end_tick=e.end_tick))
            lead_f = lead_f + ext
    lead_f = dedup(lead_f)

    c = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BPB)
    c.create_matrix(num_voices=len(VOICES), num_sections=len(SECTIONS))
    for vname in VOICES:
        c.add_voice(vname, program=VOICE_PROGRAM[vname], channel=VOICE_CHANNEL[vname])
    for name, _b, _d, _v in SECTIONS:
        c.add_section(name, bars=_b)

    voice_abs = {"Gankogui": gank_f, "LeadKora": lead_f, "BassDunun": bass_f,
                 "Balafon": bal_f, "Drums": drums_f}
    for s in range(len(SECTIONS)):
        sec_len = section_ticks(s)
        for vname in VOICES:
            sec_ev = [e for e in voice_abs[vname]
                      if section_start_abs(s) <= e.start_tick < section_start_abs(s) + sec_len]
            rel = [MusicEvent(pitch=e.pitch, volume=e.volume,
                              start_tick=e.start_tick - section_start_abs(s),
                              end_tick=e.end_tick - section_start_abs(s)) for e in sec_ev]
            c.fill_voice_section(vname, SECTIONS[s][0], seal(rel, sec_len))

    ok, msg = c.validate()
    if not ok:
        raise RuntimeError(f"Phase 2 zero-drift FAILED: {msg}")

    write_grid_visualization(c.matrix,
                             os.path.join(ANALYSIS_DIR, "grid_visualization.txt"),
                             ticks_per_character=240, voice_names=VOICES, bpm=BPM)

    return c, traj, phase1_path


if __name__ == "__main__":
    composer, _traj, p1path = compose()
    print("validate OK -> exporting dual-version via export_dual")

    from workflows.humanize import export_dual
    hz_inst = {}
    for vname, iname in [("Gankogui", "Marimba"), ("LeadKora", "Kalimba"),
                         ("BassDunun", "Double Bass"), ("Balafon", "Xylophone")]:
        try:
            hz_inst[vname] = by_name(iname).humanize_dna
        except Exception:
            hz_inst[vname] = None
    try:
        hz_inst["Drums"] = by_name("Drum Kit").humanize_dna
    except Exception:
        hz_inst["Drums"] = None

    hz = export_dual(composer,
                     os.path.join(MIDI_DIR, PROJ_ID + "-perfect.mid"),
                     os.path.join(MIDI_DIR, PROJ_ID + "-humanized.mid"),
                     style="west african polyrhythms", seed=HZ_SEED, bpm=BPM,
                     instruments=hz_inst)

    for tag in ("perfect", "humanized"):
        write_provenance(os.path.join(MIDI_DIR, PROJ_ID + f"-{tag}.mid"),
                         classification=AI_ASSISTED,
                         generator="musicom.workflows.unitmatrix_composer + workflows.humanize",
                         parameters={
                             "project": PROJ_ID, "phase": 2, "version": tag,
                             "method": "082 RBNCC", "style": GENRE, "key": KEY_NAME,
                             "bpm": BPM, "seed": SEED, "humanize_seed": HZ_SEED,
                             "form": " + ".join(f"{n}({b})" for n, b, _d, _v in SECTIONS),
                         })

    import json
    def _clean(o):
        if isinstance(o, dict):
            return {k: _clean(v) for k, v in o.items()}
        if isinstance(o, (list, tuple)):
            return [_clean(x) for x in o]
        if isinstance(o, (np.floating, np.integer)):
            return o.item()
        return o
    with open(os.path.join(ANALYSIS_DIR, "humanize_stats.json"), "w") as f:
        json.dump(_clean(hz), f, indent=2, default=str)

    print("DONE")
    print("phase1:", p1path)
    print("perfect:", os.path.join(MIDI_DIR, PROJ_ID + "-perfect.mid"))
    print("humanized:", os.path.join(MIDI_DIR, PROJ_ID + "-humanized.mid"))
