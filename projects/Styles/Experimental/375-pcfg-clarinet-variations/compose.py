# -*- coding: utf-8 -*-
"""375-pcfg-clarinet-variations -- Method 034 PCFG rework of 046-pcfg-clarinet.

Rework contract (musicom rework agent):
  * preserve identity: Bb Major, 100 BPM, clarinet lead, PCFG Recursion (034),
    I-V-vi-IV harmonic DNA.
  * rebuild through the canonical engine (UnitMatrixComposer + validate).
  * LONGER (8 -> 24 bars) and MORE varied (5 voices, per-section variation ops,
    seeded tonal-gravity harmony, dual humanized render).

Spine: harmonizer plan -> PCFG raw (RawNote) -> realize() (snap/harmonize/
grid-lock/vary) -> zero-drift cell fill -> export_dual (perfect + humanized)
+ phase1 raw single-voice draft.
"""
import json
import os
import random

import mido  # read/verify ONLY (never author MIDI)

from structures import MusicUnit, MusicEvent
from workflows.unitmatrix_composer import UnitMatrixComposer
from workflows.method_contract import RawNote
from workflows.cell_engine import CellContext, default_resolve_role
from workflows.realize_spine import realize
from workflows.harmony_method import (
    select_harmonizer, harmonizer_plan, voice_harmonizer, compose_order_for,
)
from workflows.humanize import export_dual
from workflows.provenance import write_provenance, AI_ASSISTED
from workflows.pitch_audit import audit_voice
from workflows.selector import generative_signature
from visualization.grid import write_grid_visualization

import sys
sys.path.insert(0, "/opt/data/repos/musicom/projects/Instruments")
from instrument_registry import by_name  # noqa: E402

# ------------------------------------------------------------------ CONFIG --
PROJECT_ID = "375"
PROJECT_NAME = "375-pcfg-clarinet-variations"
GENRE = "Experimental"
PROJECT_DIR = "/opt/data/projects/Styles/Experimental/375-pcfg-clarinet-variations"

KEY = "Bb"
TONIC_PC = 10                      # Bb
SCALE_PCS = [10, 0, 2, 3, 5, 7, 9]  # Bb major pitch classes
MAJOR_STEPS = [0, 2, 4, 5, 7, 9, 11]
BPM = 100
BAR = 1920
SEED = 42
METHOD_ID = "034"                  # PCFG Recursion

SECTION_NAMES = ["Intro", "A", "B", "C", "D", "Outro"]
SECTION_BARS = 4
TOTAL_BARS = len(SECTION_NAMES) * SECTION_BARS   # 24

# voice: (name, instrument label, GM program, channel, register lo, register hi)
VOICES = [
    ("Lead",  "Clarinet",       71, 0, 62, 88),
    ("Pad",   "Warm Pad",       89, 1, 60, 84),
    ("Bass",  "Acoustic Bass",  32, 2, 36, 52),
    ("Arp",   "Flute",          73, 3, 72, 96),
    ("Drums", "Drum Kit",        0, 9, 0, 127),
]
VOICE_NAMES = [v[0] for v in VOICES]

# per-section explicit variation (op, params) -- all pitch-class-preserving or
# time-preserving, so the tiered in-key audit stays at 0. The retrograde
# (method-paradigm "rules" op) is applied at the RAW motif level instead (see
# lead_raw_notes), so it stays diatonic and audit-clean.
SECTION_VARIATION = {
    "Intro": None,
    "A":     [("density_scale", {"factor": 0.75})],
    "B":     [("octave_displace", {"octaves": 1})],
    "C":     [("density_scale", {"factor": 0.6})],
    "D":     None,                                       # retrograde via raw level
    "Outro": [("transpose", {"semitones": -12})],
}

GRID_BY_ROLE = {"lead": 240, "arp": 120, "bass": 960}

# ------------------------------------------------------------ PCFG GRAMMAR --
# Recursive context-free grammar. Nonterminals: BAR -> Q (beat) -> E (8th).
# Terminals: "n<degree>_<dur>" (note, scale degree 0..7), "r_<dur>" (rest).
# Every production's durations sum to exactly one bar (1920) so cells fill
# clean. This is the "syntactic hierarchy" the DB attributes to method 034.
RULES = {
    "BAR": {
        ("MOTIF", "MOTIF"): 0.50,
        ("MOTIF", "HOLD"): 0.25,
        ("MOTIF", "BREATH", "FRAG"): 0.25,
    },
    "MOTIF": {
        ("n0_e", "n2_e", "n4_e", "n7_e"): 0.30,   # rise
        ("n7_e", "n5_e", "n2_e", "n0_e"): 0.25,   # fall
        ("n0_e", "n4_e", "n7_e", "n4_e"): 0.25,   # arch
        ("n0_e", "n5_e", "n2_e", "n7_e"): 0.20,   # wave/leap
    },
    "HOLD": {
        ("n0_h",): 0.5,
        ("n7_h",): 0.5,
    },
    "BREATH": {
        ("r_q",): 1.0,
    },
    "FRAG": {
        ("n4_e", "n7_e"): 0.5,
        ("n5_e", "n0_e"): 0.5,
    },
}
DUR = {"w": 1920, "h": 960, "q": 480, "e": 240}


def expand(symbol, rng):
    if symbol not in RULES:
        return [symbol]
    items = list(RULES[symbol].items())
    patterns = [p for p, _ in items]
    weights = [w for _, w in items]
    chosen = rng.choices(patterns, weights=weights, k=1)[0]
    out = []
    for s in chosen:
        out.extend(expand(s, rng))
    return out


def expand_bar(rng):
    """One bar of lead tokens, durations summing to <= 1920 (pad if short)."""
    toks = expand("BAR", rng)
    total = 0
    kept = []
    for t in toks:
        d = DUR[t.split("_")[1]]
        if total + d <= 1920:
            kept.append(t)
            total += d
        else:
            break
    if total < 1920:
        kept.append("r_q")
    return kept


def degree_to_pitch(degree, lo, hi, base):
    d = int(degree)
    p = base + (d // 7) * 12 + MAJOR_STEPS[d % 7]
    return max(lo, min(hi, p))


def parse_token(tok):
    # returns (is_note, degree, dur_ticks)
    part, d = tok.split("_")
    if part.startswith("r"):
        return (False, 0, DUR[d])
    return (True, int(part[1:]), DUR[d])


# ----------------------------------------------------------- RAW GENERATORS --
def lead_raw_notes(section_idx, rng, lo, hi, base, velocity, reverse=False):
    """PCFG tokens -> RawNote stream (section-relative onsets, exact pitches).

    ``reverse`` applies melodic RETROGRADE at the raw-motif level (the
    method-paradigm "rules" crab), reversing note order and mirroring onset
    time so the material stays diatonic and the tiered snap re-locks it.
    """
    notes = []  # (pitch, onset, velocity)
    for b in range(SECTION_BARS):
        toks = expand_bar(rng)
        acc = 0
        base_onset = b * BAR
        for tok in toks:
            is_note, deg, dur = parse_token(tok)
            start = base_onset + acc
            if is_note:
                pitch = degree_to_pitch(deg, lo, hi, base)
                notes.append((pitch, start, velocity))
            acc += dur
    if reverse:
        section_len = SECTION_BARS * BAR
        rev = []
        for pitch, start, vel in notes:
            rev.append((pitch, section_len - start - 240, vel))
        rev.sort(key=lambda t: t[1])
        notes = rev
    return [RawNote(pitch_index=(p - lo) / (hi - lo), onset=float(s),
                    velocity=v, pitch_class=p % 12)
            for (p, s, v) in notes]


def bass_raw_notes(section_idx, rng, plan_slice):
    """Bass = chord root (beat 1) + fifth (beat 3), one RawNote each, half-note
    grid so it rings out the whole bar."""
    out = []
    for b in range(SECTION_BARS):
        chord = plan_slice.chord_at(b)
        root = chord.root_midi
        root_pc = root % 12
        fifth_pc = (root + 7) % 12
        out.append(RawNote(pitch_index=0.15, onset=b * BAR, velocity=92,
                           pitch_class=root_pc))
        out.append(RawNote(pitch_index=0.15, onset=b * BAR + 960, velocity=88,
                           pitch_class=fifth_pc))
    return out


def drum_events(section_len):
    """Fixed four-on-the-floor-ish groove (channel 9, rhythm role)."""
    evs = []
    for b in range(SECTION_BARS):
        base = b * BAR
        evs.append(MusicEvent(36, 100, base, base + 120))            # kick 1
        evs.append(MusicEvent(38, 90, base + 480, base + 600))       # snare 2
        evs.append(MusicEvent(36, 96, base + 960, base + 1080))      # kick 3
        evs.append(MusicEvent(38, 90, base + 1440, base + 1560))     # snare 4
        for h in range(8):                                           # hats 8ths
            evs.append(MusicEvent(42, 58, base + h * 240,
                                  base + h * 240 + 120))
    return evs


def wrap_unit(events, section_len):
    unit = MusicUnit()
    for e in events:
        unit.add_event(e)
    unit.add_event(MusicEvent(0, 0, section_len, section_len))
    return unit


# ------------------------------------------------------------------- MAIN --
def main():
    for sub in ("MIDI", "Audio", "Analysis"):
        os.makedirs(os.path.join(PROJECT_DIR, sub), exist_ok=True)

    rng = random.Random(SEED)
    harm = select_harmonizer(METHOD_ID, rng)          # -> "functional" @ seed 42
    order = compose_order_for(harm)
    hvoice = voice_harmonizer(harm)
    plan = harmonizer_plan(harm, KEY, SECTION_NAMES,
                           [SECTION_BARS] * len(SECTION_NAMES),
                           style="experimental", seed=SEED)
    sig = generative_signature(METHOD_ID)

    print("harmonizer:", harm, "| order:", order, "| signature:", sig)

    # -- per-voice rng streams (deterministic, distinct) --
    leads = {}
    for vi in range(len(VOICES)):
        leads[VOICE_NAMES[vi]] = random.Random(SEED * 101 + vi)

    section_len = SECTION_BARS * BAR

    # ---- full matrix (5 voices x 6 sections) ----
    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=len(VOICES), num_sections=len(SECTION_NAMES))
    for vname, inst, prog, ch, lo, hi in VOICES:
        composer.add_voice(vname, program=prog, channel=ch)
    for sname in SECTION_NAMES:
        composer.add_section(sname, bars=SECTION_BARS)

    for si, sname in enumerate(SECTION_NAMES):
        sub_plan = plan.slice(si * SECTION_BARS, SECTION_BARS)
        for vi, (vname, inst, prog, ch, lo, hi) in enumerate(VOICES):
            role = default_resolve_role(vi, inst, None) or "lead"
            ctx = CellContext(
                key=KEY, pattern="major",
                chord_tones=sub_plan.chord_at(0).chord_tones(),
                register=(lo, hi), density=1.0,
                root_midi=sub_plan.chord_at(0).root_midi,
                section_bars=SECTION_BARS, section_len=section_len,
                bar_ticks=BAR, voice_idx=vi, instrument_name=inst,
                style="experimental", harmony_plan=sub_plan, seed=SEED,
            )
            if vname == "Pad":
                evs = hvoice.voice(sub_plan, key=KEY, seed=SEED)
                unit = wrap_unit([e for e in evs if e.pitch > 0], section_len)
            elif vname == "Drums":
                unit = wrap_unit(drum_events(section_len), section_len)
            else:
                vrng = leads[vname]
                if vname == "Bass":
                    raw = bass_raw_notes(si, vrng, sub_plan)
                    var = None
                elif vname == "Lead":
                    raw = lead_raw_notes(si, vrng, lo, hi, 70, 95,
                                         reverse=(sname == "D"))
                    var = SECTION_VARIATION[sname]
                else:  # Arp
                    raw = lead_raw_notes(si, vrng, lo, hi, 82, 82)
                    var = None
                unit = realize(raw, ctx, role=role, grid=GRID_BY_ROLE[role],
                               scale_pcs=SCALE_PCS, variation=var,
                               method_id=METHOD_ID, variation_seed=SEED)
            composer.fill_voice_section(vname, sname, unit)

    ok, msg = composer.validate()
    if not ok:
        raise SystemExit("validate FAILED: " + msg)

    # ---- phase1 raw (single voice, pre-rules) ----
    p1 = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    p1.create_matrix(num_voices=1, num_sections=len(SECTION_NAMES))
    p1.add_voice("Lead", program=71, channel=0)
    for sname in SECTION_NAMES:
        p1.add_section(sname, bars=SECTION_BARS)
    for si, sname in enumerate(SECTION_NAMES):
        rawnotes = lead_raw_notes(si, random.Random(SEED + 7), 62, 88, 70, 95)
        evs = []
        for rn in rawnotes:
            # recover the exact degree pitch from the stored height bias
            pitch = int(round(62 + rn.pitch_index * (88 - 62)))
            evs.append(MusicEvent(pitch, rn.velocity, int(rn.onset),
                                  int(rn.onset) + 240))
        p1.fill_voice_section("Lead", sname, wrap_unit(evs, section_len))
    ok1, msg1 = p1.validate()
    if not ok1:
        raise SystemExit("phase1 validate FAILED: " + msg1)

    # ---- export: perfect + humanized (dual) + phase1 ----
    base = f"{PROJECT_DIR}/MIDI/{PROJECT_NAME}"
    perf = f"{base}-perfect.mid"
    hum = f"{base}-humanized.mid"
    phase1 = f"{base}-phase1.mid"
    hz_instruments = {vname: by_name(inst).humanize_dna
                      for vname, inst, *_ in VOICES}
    hz = export_dual(composer, perf, hum, style="experimental", seed=SEED,
                     bpm=BPM, instruments=hz_instruments)
    p1.to_midi(phase1)

    # ---- grid visualization ----
    write_grid_visualization(composer.matrix,
                             f"{PROJECT_DIR}/Analysis/grid_visualization.txt",
                             ticks_per_character=240,
                             voice_names=VOICE_NAMES, bpm=BPM, mode="major")

    # ---- provenance ----
    params = {
        "bpm": BPM, "key": KEY, "method": METHOD_ID,
        "harmonizer": harm, "compose_order": order,
        "seed": SEED, "sections": TOTAL_BARS,
        "voices": VOICE_NAMES, "form": "six-section (24 bars)",
    }
    write_provenance(phase1, AI_ASSISTED, f"{PROJECT_NAME}/compose.py",
                     parameters=dict(params, phase=1),
                     notes="Method 034 PCFG raw draft (pre-rules, single voice).")
    write_provenance(perf, AI_ASSISTED, f"{PROJECT_NAME}/compose.py",
                     parameters=dict(params, phase=2, humanized=False),
                     notes="Rules-processed concrete layer (grid-locked).")
    write_provenance(hum, AI_ASSISTED, f"{PROJECT_NAME}/compose.py",
                     parameters=dict(params, phase=2, humanized=True,
                                     humanize_profiles=hz),
                     notes="Humanized render (style + instrument DNA jitter).")
    with open(f"{PROJECT_DIR}/provenance.json", "w") as f:
        json.dump({"project": PROJECT_NAME, "params": params,
                   "humanize": {"seed": SEED, "profiles": hz}}, f, indent=2)

    print("harmonizer:", harm, "compose_order:", order)
    print("written:", phase1, perf, hum)
    print("grid viz + provenance OK")


if __name__ == "__main__":
    main()
