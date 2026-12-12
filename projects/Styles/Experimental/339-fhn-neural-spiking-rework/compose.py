# -*- coding: utf-8 -*-
"""339-fhn-neural-spiking-rework — Rework of 055-neural-spiking-delay.

Rework agent (nightly). Source 055 preserves identity: E natural minor,
100 BPM, Method 037 FitzHugh-Nagumo Neural Spiking (FHNS) — an independent
FHN neuron per voice, voltage threshold crossing -> onset, inter-spike
interval -> pitch index. SP-013 feedback-delay feel (post-render).

Source 055 FAILED the audit:
  * imported ai.utils.constants / ai.utils.visualizer (deleted in the repo
    reorg) -> non-runnable against the current single-repo engine.
  * 342/342 pitched onsets off-grid (raw spike ticks exported un-quantized).
  * no -phase1.mid (two-phase contract broken).
  * no ch9 drums (4 pitched voices only).

This rework rebuilds through the canonical UnitMatrixComposer path, preserves
the FHN identity, snap-quantizes every onset to the 16th grid, quantizes every
pitch to its own bar's chord tone (diatonic E-minor), adds ch9 drums, and
ships the dual-version (perfect + humanized) contract + phase1 raw draft.

Form is LONGER (24 bars vs 16) with MORE variation (7 techniques across 8
sections). Two-phase architecture preserved.
"""

import os
import random

import numpy as np

from structures import MusicUnit, MusicEvent, MidiPercussion
from workflows.unitmatrix_composer import UnitMatrixComposer
from visualization.grid import write_grid_visualization
from workflows.provenance import write_provenance, AI_ASSISTED
from rules.progression import Scale7ChordDegree

# Instrument registry (source of truth; NOT pip-installed)
INSTR_DIR = "/opt/data/repos/musicom/projects/Instruments"
import sys
if INSTR_DIR not in sys.path:
    sys.path.insert(0, INSTR_DIR)
from instrument_registry import by_name

SEED = 339

# ----------------------------------------------------------------- identity
KEY_NAME = "E natural minor"
KEY_ROOT_PC = 4
SCALE_INTERVALS = [0, 2, 3, 5, 7, 8, 10]     # natural minor / aeolian
KEY_PCS = sorted(set((KEY_ROOT_PC + iv) % 12 for iv in SCALE_INTERVALS))
KEY_ROOT_MIDI = 52                            # E3

BPM = 100
TPB = 480
BPB = 4
BAR = TPB * BPB                                # 1920
GRID = 120                                     # 16th-note snap grid

PROJ_ID = "339-fhn-neural-spiking-rework"
GENRE = "Experimental"
PROJECT_DIR = f"/opt/data/projects/Styles/{GENRE}/{PROJ_ID}"
MIDI_DIR = os.path.join(PROJECT_DIR, "MIDI")
AUDIO_DIR = os.path.join(PROJECT_DIR, "Audio")
ANALYSIS_DIR = os.path.join(PROJECT_DIR, "Analysis")
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR):
    os.makedirs(d, exist_ok=True)

# ----------------------------------------------------------------- form
# (name, bars, per-bar scale degrees 0-6 into E natural minor, drive scale,
#   variation for the Lead voice)
SECTIONS = [
    ("Intro",    2, [0, 0],           0.40, None),
    ("Verse A",  4, [0, 3, 4, 0],     0.75, None),
    ("Verse A'", 2, [3, 6],           0.85, "augment+octave"),
    ("Chorus",   4, [6, 3, 0, 5],     1.00, None),          # density via drums
    ("Bridge",   2, [2, 5],           0.55, "invert"),
    ("Verse B",  4, [4, 6, 3, 0],     0.80, "retrograde"),
    ("Chorus'",  4, [6, 3, 0, 5],     1.05, "double"),
    ("Outro",    2, [0, 0],           0.35, "diminish"),
]
SECTION_BARS = [s[1] for s in SECTIONS]
BAR_DEGREES = []
for _n, _b, _degs, _d, _v in SECTIONS:
    BAR_DEGREES.extend(_degs)
TOTAL_BARS = sum(SECTION_BARS)
TOTAL_TICKS = TOTAL_BARS * BAR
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


# ----------------------------------------------------------------- voices
VOICES = ["Lead", "Tenor", "Bass", "Pad", "Drums"]
VOICE_PROGRAM = {"Lead": 73, "Tenor": 0, "Bass": 33, "Pad": 48, "Drums": 0}
VOICE_CHANNEL = {"Lead": 0, "Tenor": 1, "Bass": 2, "Pad": 3, "Drums": 9}
REGISTERS = {
    "Lead": (60, 84),
    "Tenor": (48, 72),
    "Bass": (36, 52),
    "Pad": (48, 72),
}
# FHN drive + refractory (in ticks) per voice — ported from source identity
I_BASE = {"Lead": 0.60, "Tenor": 0.80, "Bass": 0.35, "Pad": 0.40}
REFRACTORY_TICKS = {"Lead": 120, "Tenor": 180, "Bass": 480, "Pad": 960}
VOICE_DUR = {"Lead": 180, "Tenor": 240, "Bass": 720, "Pad": 1440}
VOICE_VEL = {"Lead": 95, "Tenor": 80, "Bass": 100, "Pad": 65}

# ----------------------------------------------------------------- FHN model
FHN_A = 0.7
FHN_B = 0.8
FHN_TAU = 12.5
FHN_DT = 0.1
STEPS_PER_TICK = 2
SPIKE_THRESHOLD = 0.5
PITCH_LO, PITCH_HI = 48, 84


def fhn_step(v, w, I_ext):
    dv = v - v ** 3 / 3.0 - w + I_ext
    dw = (v + FHN_A - FHN_B * w) / FHN_TAU
    return v + FHN_DT * dv, w + FHN_DT * dw


def voltage_trace(n_steps, I_ext, seed):
    rng = np.random.default_rng(seed)
    v = np.empty(n_steps)
    w = np.empty(n_steps)
    v[0], w[0] = -0.5, -0.3
    noise = rng.standard_normal(n_steps) * 0.15
    filt = np.zeros(n_steps)
    alpha = 0.005
    for i in range(1, n_steps):
        filt[i] = filt[i - 1] + alpha * (noise[i] - filt[i - 1])
    for i in range(n_steps - 1):
        v[i + 1], w[i + 1] = fhn_step(v[i], w[i], I_ext + filt[i])
    return v, w


def detect_spikes(v, w, refractory_steps):
    spikes = []
    last = -refractory_steps
    for i in range(1, len(v)):
        if v[i - 1] < SPIKE_THRESHOLD <= v[i] and i - last >= refractory_steps:
            spikes.append((i, w[i]))
            last = i
    return spikes


def fhn_voice_events(voice_name):
    """Run one FHN neuron across the whole piece, per-section drive scale.

    Returns list of dicts {tick, pitch_index, velocity, duration} (raw, un-
    quantized, absolute ticks).
    """
    base = I_BASE[voice_name]
    rf_tick = REFRACTORY_TICKS[voice_name]
    rf_steps = rf_tick * STEPS_PER_TICK
    cfg_seed = SEED * 101 + list(VOICES).index(voice_name)
    raw = []
    last_spike_absolute_tick = -10 ** 9
    for s, (_name, bars, _degs, drive_scale, _v) in enumerate(SECTIONS):
        sec_start = section_start_abs(s)
        sec_ticks = section_ticks(s)
        n_steps = int(sec_ticks * STEPS_PER_TICK)
        I_ext = base * drive_scale
        v, w = voltage_trace(n_steps, I_ext, cfg_seed + s * 1000)
        spikes = detect_spikes(v, w, rf_steps)
        if len(spikes) < 2:
            for sp_idx, _wv in spikes:
                tick = sec_start + int(sp_idx / STEPS_PER_TICK)
                tick = min(tick, sec_start + sec_ticks - 20)
                raw.append({"tick": tick, "pitch_index": 0.5,
                            "velocity": VOICE_VEL[voice_name],
                            "duration": VOICE_DUR[voice_name]})
            continue
        isis = [spikes[i][0] - spikes[i - 1][0] for i in range(1, len(spikes))]
        mn, mx = min(isis), max(isis)
        rng = mx - mn if mx > mn else 1
        for i, (sp_idx, wv) in enumerate(spikes):
            tick = sec_start + int(sp_idx / STEPS_PER_TICK)
            tick = max(sec_start, min(tick, sec_start + sec_ticks - 20))
            if tick <= last_spike_absolute_tick:
                tick = last_spike_absolute_tick + rf_tick
            if i == 0:
                norm_isi = 0.5
            elif i <= len(isis):
                norm_isi = (isis[i - 1] - mn) / rng
            else:
                norm_isi = 0.5
            pitch_index = 1.0 - norm_isi   # shorter ISI -> higher
            vel = int(VOICE_VEL[voice_name] * (0.7 + 0.3 * abs(wv)))
            vel = max(40, min(127, vel))
            raw.append({"tick": tick, "pitch_index": pitch_index,
                        "velocity": vel, "duration": VOICE_DUR[voice_name]})
            last_spike_absolute_tick = tick
    return raw


# ----------------------------------------------------------------- harmony
def degree_chord_tones(degree):
    """Diatonic triad on 'degree' (0-indexed into E natural minor).

    Returns (root, third, fifth) absolute MIDI via the canonical helper.
    """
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
        pool = {octave_in_range(t, lo, hi) for t in tones}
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
            e.pitch = min(96, e.pitch + 12)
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


def build_voice_phase2(raw_events, voice_name, root_only=False):
    """Snap onsets to 16ths, quantize pitch to each bar's chord, enforce range."""
    lo, hi = REGISTERS[voice_name]
    final = []
    for s, (name, _bars, _degs, _d, variation) in enumerate(SECTIONS):
        sec_start = section_start_abs(s)
        sec_end = sec_start + section_ticks(s)
        sec_events = [r for r in raw_events if sec_start <= r["tick"] < sec_end]
        # convert raw dicts -> MusicEvent with chromatic pitch from pitch_index
        msec = []
        for r in sec_events:
            chrom = PITCH_LO + int(round((PITCH_HI - PITCH_LO) * r["pitch_index"]))
            chrom = max(PITCH_LO, min(PITCH_HI, chrom))
            msec.append(MusicEvent(pitch=chrom, volume=r["velocity"],
                                   start_tick=r["tick"], end_tick=r["tick"] + r["duration"]))
        if voice_name == "Lead":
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
        dedup(out)
        final.extend(out)
    return final


def build_drums():
    """Backbeat kit entering at the chorus (density rise)."""
    out = []
    for s, (name, bars, _degs, _d, _v) in enumerate(SECTIONS):
        sec_start = section_start_abs(s)
        crash = name in ("Chorus", "Chorus'")
        if crash:
            out.append(MusicEvent(pitch=MidiPercussion.CRASH_CYMBAL, volume=80,
                                  start_tick=sec_start, end_tick=sec_start + GRID))
        for b in range(bars):
            for beat in range(BPB):
                tick = sec_start + (b * BPB + beat) * TPB
                if name in ("Intro", "Outro"):
                    if beat == 0 and b == 0:
                        out.append(MusicEvent(pitch=MidiPercussion.BASS_DRUM, volume=92,
                                              start_tick=tick, end_tick=tick + GRID))
                elif name == "Bridge":
                    pass
                else:
                    if beat % 2 == 0:
                        out.append(MusicEvent(pitch=MidiPercussion.BASS_DRUM, volume=92,
                                              start_tick=tick, end_tick=tick + GRID))
                    if beat % 2 == 1:
                        out.append(MusicEvent(pitch=MidiPercussion.ACOUSTIC_SNARE, volume=85,
                                              start_tick=tick, end_tick=tick + GRID))
                for eighth in range(2):
                    ht = tick + eighth * 240
                    out.append(MusicEvent(pitch=MidiPercussion.CLOSED_HI_HAT, volume=70,
                                          start_tick=ht, end_tick=ht + GRID))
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
    # Clamp audible notes off the exact boundary so the silent terminal
    # landmark (pitch 0) stays the unique last event; the humanizer jitters
    # audible notes backward and shrinks their tails, so relying on a "last
    # note" that touches sec_len would lose the zero-drift boundary.
    for e in events:
        if e.pitch != 0 and e.end_tick >= sec_len:
            e.end_tick = sec_len - 1
    # Always append the silent terminal landmark (zero-drift invariant).
    events.append(MusicEvent(pitch=0, volume=0, start_tick=sec_len - 1, end_tick=sec_len))
    return MusicUnit(events=events)


# ================================================================ composition
def compose():
    print("Running FHN per voice ...")
    lead_raw = fhn_voice_events("Lead")
    tenor_raw = fhn_voice_events("Tenor")
    bass_raw = fhn_voice_events("Bass")
    pad_raw = fhn_voice_events("Pad")

    # ---- Phase 1: raw draft (Lead only, unquantized chromatic) ----------
    p1 = UnitMatrixComposer(bpm=BPM, ticks_per_beat=TPB, beats_per_bar=BPB)
    p1.create_matrix(num_voices=1, num_sections=len(SECTIONS))
    p1.add_voice("RawDraft", program=73, channel=0)
    for name, _b, _d, _dv, _v in SECTIONS:
        p1.add_section(name, bars=_b)

    lead_raw_abs = []
    for r in lead_raw:
        chrom = PITCH_LO + int(round((PITCH_HI - PITCH_LO) * r["pitch_index"]))
        lead_raw_abs.append(MusicEvent(pitch=chrom, volume=r["velocity"],
                                       start_tick=r["tick"], end_tick=r["tick"] + r["duration"]))

    for s in range(len(SECTIONS)):
        p1.fill_voice_section("RawDraft", SECTIONS[s][0], split_abs_to_section(lead_raw_abs, s))
    ok1, msg1 = p1.validate()
    if not ok1:
        raise RuntimeError(f"Phase 1 zero-drift FAILED: {msg1}")
    phase1_path = os.path.join(MIDI_DIR, PROJ_ID + "-phase1.mid")
    p1.to_midi(phase1_path)
    assert os.path.getsize(phase1_path) > 40, "Phase 1 MIDI empty"
    print(f"Phase 1 MIDI: {phase1_path}")

    write_provenance(phase1_path, classification=AI_ASSISTED,
                     generator="musicom.workflows.unitmatrix_composer",
                     parameters={
                         "project": PROJ_ID, "phase": 1,
                         "method": "037 FHN Neural Spiking",
                         "style": GENRE, "key": KEY_NAME,
                         "raw_timing": "unquantized spike ticks (off-grid)",
                         "raw_pitch": "chromatic ISI mapping (no scale snap)",
                         "bpm": BPM, "seed": SEED,
                     })

    # ---- Phase 2: rules post-process -------------------------------------
    lead_f = build_voice_phase2(lead_raw, "Lead", root_only=False)
    tenor_f = build_voice_phase2(tenor_raw, "Tenor", root_only=False)
    bass_f = build_voice_phase2(bass_raw, "Bass", root_only=True)
    pad_f = build_voice_phase2(pad_raw, "Pad", root_only=False)
    drums_f = build_drums()

    # double the lead one octave down in Chorus' (octave doubling variation)
    for s, (name, _b, _d, _dv, var) in enumerate(SECTIONS):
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
    c.add_voice("Lead", program=VOICE_PROGRAM["Lead"], channel=VOICE_CHANNEL["Lead"])
    c.add_voice("Tenor", program=VOICE_PROGRAM["Tenor"], channel=VOICE_CHANNEL["Tenor"])
    c.add_voice("Bass", program=VOICE_PROGRAM["Bass"], channel=VOICE_CHANNEL["Bass"])
    c.add_voice("Pad", program=VOICE_PROGRAM["Pad"], channel=VOICE_CHANNEL["Pad"])
    c.add_voice("Drums", program=0, channel=9)
    for name, _b, _d, _dv, _v in SECTIONS:
        c.add_section(name, bars=_b)

    voice_abs = {"Lead": lead_f, "Tenor": tenor_f, "Bass": bass_f, "Pad": pad_f, "Drums": drums_f}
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
                             ticks_per_character=240,
                             voice_names=VOICES, bpm=BPM)

    return c, lead_raw_abs, phase1_path


if __name__ == "__main__":
    composer, _rawlead, p1path = compose()
    print("validate OK -> exporting dual-version via export_dual")

    from workflows.humanize import export_dual
    hz_inst = {}
    for vname, iname in [("Lead", "Flute"), ("Tenor", "Acoustic Grand Piano"),
                         ("Bass", "Electric Bass"), ("Pad", "String Ensemble")]:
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
                     style="experimental", seed=SEED, bpm=BPM, instruments=hz_inst)

    # provenance for the two phase-2 exports
    for tag in ("perfect", "humanized"):
        write_provenance(os.path.join(MIDI_DIR, PROJ_ID + f"-{tag}.mid"),
                         classification=AI_ASSISTED,
                         generator="musicom.workflows.unitmatrix_composer + workflows.humanize",
                         parameters={
                             "project": PROJ_ID, "phase": 2, "version": tag,
                             "method": "037 FHN Neural Spiking", "style": GENRE,
                             "key": KEY_NAME, "bpm": BPM, "seed": SEED,
                             "humanize_seed": hz.get("seed", SEED),
                             "form": " + ".join(f"{n}({b})" for n, b, _d, _dv, _v in SECTIONS),
                         })

    # persist humanize stats for the report/verify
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
