# -*- coding: utf-8 -*-
"""358 -- Klezmer "statement/complement" freylekh (method 076).

Two-phase: phase 1 = raw Prouhet-Thue-Morse draft.  The Thue-Morse sequence
t(n) = popcount(n) mod 2 (parity of the base-2 digit sum) drives a
self-similar rise/fall pitch walk: bit 0 = step up (the "statement"), bit 1 =
step down (the "complement").  Overlap-free (no XXX cube) -> aperiodic,
recursively nested contour.  Onsets carry a golden-ratio aperiodic gap
(off-grid by construction, echoing the sequence's aperiodicity).

Phase 2 = realization spine (snap to D natural minor + 16th grid + klezmer
style variation) + engine harmoniser (selectable) + a klezmer band (clarinet
lead / accordion harmony / fiddle counter / acoustic bass / drum kit).
Dual-version export (perfect + humanized), mastered to the folk/klezmer
loudness target.

Style: klezmer | Key: Dm (D natural minor) | 138 BPM | form via FORM_PALETTE.
Method 076: Prouhet-Thue-Morse Automatic Sequence (Rules-Based, concrete).
"""
from __future__ import annotations

import json
import math
import random
import subprocess
import sys
from collections import Counter
from pathlib import Path

import numpy as np

from structures import MusicEvent, MusicUnit
from workflows.unitmatrix_composer import UnitMatrixComposer
from workflows.humanize import export_dual
from workflows.realize_spine import realize
from workflows.method_contract import RawNote
from workflows.pitch_audit import audit_voice
from workflows.provenance import write_provenance
from workflows.harmony_method import (select_harmonizer, harmonizer_plan,
                                      voice_harmonizer, compose_order_for)
from workflows.musicom_workflow import FORM_PALETTE, form_to_sections, pick_form
from workflows.selector import generative_signature
from rules.harmony import QUALITY_INTERVALS

_INSTR_DIR = "/opt/data/repos/musicom/projects/Instruments"
if _INSTR_DIR not in sys.path:
    sys.path.insert(0, _INSTR_DIR)
from instrument_registry import by_name as _instr_by_name  # noqa: E402

from utilities.env import fluidsynth_bin, soundfont_path
from sound.effects.mastering import master, target_for_style
from sound.utils.io import read_wav, write_wav

# ============================================================================
# Configuration
# ============================================================================
STYLE = "klezmer"
METHOD_ID = "076"
METHOD_NAME = "Prouhet-Thue-Morse Automatic Sequence"
LAYER = "concrete"
PARADIGM = "Rules-Based"
GEN_SIG = generative_signature(METHOD_ID)  # spec-only -> returns the bare ID
SIGNATURE = ("Thue-Morse parity-of-popcount pitch walk: t(n)=popcount(n) mod 2 "
             "drives a self-similar rise/fall contour (0=statement up, "
             "1=complement down); overlap-free & aperiodic (no XXX cube), so the "
             "melody is recursively nested with zero verbatim repeats. Golden-"
             "ratio aperiodic onset gaps echo the sequence's aperiodicity. "
             "D-natural-minor clarinet realization @ 16th with a klezmer band.")

KEY = "Dm"                       # D natural minor (aeolian)
PATTERN = "minor"
KEY_LABEL = "D natural minor"
BPM = 138
SEED = 20261221
HZ_SEED = int(SEED) & 0x7FFFFFFF

BAR = 1920
GRID = 120                       # 16th-note grid lock
TICKS_PER_SEC = 480 * BPM / 60   # 1104 ticks/sec at 138 BPM

# Thue-Morse parameters (the method's DNA)
TM_STEP = 0.05                   # pitch-index step scale per bit
DT_LO = 0.10                     # min inter-onset gap (seconds)
DT_HI = 0.18                     # max inter-onset gap (seconds)

# D natural minor pitch classes: D E F G A Bb C
SCALE_PCS = [2, 4, 5, 7, 9, 10, 0]
ROOT_PC = 2
ROOT_MIDI = 50                   # D3

VOICES = [
    ("Lead", "clarinet"),
    ("Harm", "accordion"),
    ("Counter", "fiddle"),
    ("Bass", "acoustic_bass"),
    ("Drums", "drum_kit"),
]
CHANNELS = {"Lead": 0, "Harm": 1, "Counter": 2, "Bass": 3, "Drums": 9}

PROJECT = "358-klezmer-thue-morse"
PROJ_NUM = 358
BASE = Path("/opt/data/projects/Styles/Klezmer") / PROJECT
MIDI_DIR = BASE / "MIDI"
AUDIO_DIR = BASE / "Audio"
ANALYSIS_DIR = BASE / "Analysis"
SRC_DIR = BASE / "src"
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR, SRC_DIR):
    d.mkdir(parents=True, exist_ok=True)


# --- form (from the shared palette, style-weighted) -------------------------
_form_rng = random.Random(SEED + 17)
FORM = pick_form(STYLE, rng=_form_rng)
_names, _bars = form_to_sections(FORM)
if not _names:
    FORM = "aabb"
    _names, _bars = ["A", "A", "B", "B"], [8, 8, 8, 8]
SECTION_NAMES = list(_names)
BARS_PER = list(_bars)

# de-duplicate repeated section names into A1/A2/B1/B2 labels
_cnt = Counter(SECTION_NAMES)
_running = {}
SECTION_LABELS = []
for n in SECTION_NAMES:
    if _cnt[n] > 1:
        _running[n] = _running.get(n, 0) + 1
        SECTION_LABELS.append(f"{n}{_running[n]}")
    else:
        SECTION_LABELS.append(n)

N_BARS = sum(BARS_PER)
N_SECTIONS = len(SECTION_LABELS)


def register_arc(s):
    """Klezmer clarinet register arc: lifts mid-piece (freylekh sweep)."""
    frac = s / max(N_SECTIONS - 1, 1)
    lift = 2 * min(frac, 1 - frac)          # 0 -> 1 -> 0 across the piece
    return (int(68 + 4 * lift), int(89 + 4 * lift))


# ============================================================================
# Method 076: Prouhet-Thue-Morse -- raw phase-1 generator
# ============================================================================
def thue_morse_raw(section_len, register, rng, step_scale, dt_lo, dt_hi):
    """popcount-parity walk in pitch-index space -> RawNote stream.

    bit = bin(k).count("1") & 1 builds t(0)=0,1,1,0,1,0,0,1,...  bit 0 steps UP
    (the statement), bit 1 steps DOWN (the complement).  The reflection inside
    [0.05, 0.95] keeps the walk in register while preserving the self-similar
    contour.  Inter-onset gaps are golden-ratio aperiodic (echoing Thue-Morse's
    overlap-free aperiodicity), fractional/off-grid by construction.
    """
    T = section_len / TICKS_PER_SEC
    phi = 0.6180339887498949
    raw = []
    t = 0.0
    dev = 0.5
    k = 0
    while t < T:
        bit = bin(k).count("1") & 1          # Thue-Morse t(k)
        dev += step_scale * (1 if bit == 0 else -1)
        if dev < 0.05:
            dev = 0.05 + (0.05 - dev)
        elif dev > 0.95:
            dev = 0.95 - (dev - 0.95)
        dev = min(0.95, max(0.05, dev))
        gap = dt_lo + (dt_hi - dt_lo) * ((k * phi) % 1.0)
        t += gap
        # Prouhet equal-power accent: the complement (bit 1) is the "answer"
        vel = int(min(116, 74 + (18 if bit == 1 else 8) + rng.randint(-4, 4)))
        raw.append(RawNote(pitch_index=dev, onset=t * TICKS_PER_SEC,
                           velocity=vel))
        k += 1
    return raw


def export_phase1(all_raw, all_reg):
    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=1, num_sections=N_SECTIONS)
    composer.add_voice("RawTM", program=_instr_by_name("clarinet").midi_program,
                       channel=0)
    for label, bars in zip(SECTION_LABELS, BARS_PER):
        composer.add_section(label, bars=bars)
    for s in range(N_SECTIONS):
        section_len = BARS_PER[s] * BAR
        lo, hi = all_reg[s]
        evs = []
        for rn in all_raw[s]:
            pitch = int(round(lo + rn.pitch_index * (hi - lo)))
            onset = max(1, min(int(round(rn.onset)), section_len - 2))
            evs.append(MusicEvent(pitch, rn.velocity, onset,
                                  min(onset + random.Random(SEED + s).randint(120, 240),
                                      section_len - 1)))
        evs.sort(key=lambda e: (e.start_tick, e.end_tick))
        unit = MusicUnit()
        for e in evs:
            unit.add_event(e)
        unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("RawTM", SECTION_LABELS[s], unit)
    ok, msg = composer.validate()
    assert ok, f"phase1 validate failed: {msg}"
    path = MIDI_DIR / f"{PROJECT}-phase1.mid"
    composer.to_midi(str(path))
    assert path.stat().st_size > 40
    return path


def re_lock_grid(unit, grid=120, section_len=None):
    """Re-lock onsets to the 16th grid (variation may have re-timed notes)."""
    events = [e for e in unit.events if e.pitch > 0]
    out = []
    seen = set()
    for e in events:
        st = int(round(e.start_tick / grid) * grid)
        if section_len:
            st = max(0, min(st, section_len - grid))
        if (st, e.pitch) in seen:
            continue
        seen.add((st, e.pitch))
        end = min(st + grid, section_len) if section_len else st + grid
        out.append(MusicEvent(e.pitch, e.volume, st, end))
    out.append(MusicEvent(0, 0, section_len, section_len))
    return MusicUnit(events=out)


def fold(note, lo, hi):
    while note > hi:
        note -= 12
    while note < lo:
        note += 12
    return note


# ============================================================================
# Klezmer kit (channel 9) -- driving 4/4 freylekh pulse (oom-pah-ish)
# ============================================================================
def klezmer_kit(section_len, section_bars, lift=False):
    evs = []
    for b in range(section_bars):
        base = b * BAR
        # kick on beats 1 and 3 (freylekh "oom")
        evs.append(MusicEvent(36, 84, base, base + 200))
        evs.append(MusicEvent(36, 78, base + 960, base + 1160))
        # side-stick / rim on beats 2 and 4 (the "pah")
        evs.append(MusicEvent(37, 64, base + 480, base + 560))
        evs.append(MusicEvent(37, 64, base + 1440, base + 1520))
        # cymbal 8th off-beats (shimmer), denser on the lift
        for slot in (240, 720, 1200, 1680):
            evs.append(MusicEvent(49 if not lift else 51,
                                  42 if lift else 46,
                                  base + slot, base + slot + 60))
        if lift:
            for slot in (120, 600, 1080, 1560):
                evs.append(MusicEvent(49, 44, base + slot, base + slot + 40))
    return evs


def main():
    hrng = random.Random(SEED + 1)

    # --- harmoniser selection (random, method-driven order) -----------------
    harm = select_harmonizer(METHOD_ID, random.Random(SEED + 2))
    order = compose_order_for(harm)
    hvoice = voice_harmonizer(harm)

    print("=== Phase 1: raw Thue-Morse draft ===")
    all_raw, all_reg = [], []
    for s in range(N_SECTIONS):
        lo, hi = register_arc(s)
        section_len = BARS_PER[s] * BAR
        raw = thue_morse_raw(section_len, (lo, hi), hrng, TM_STEP, DT_LO, DT_HI)
        all_raw.append(raw)
        all_reg.append((lo, hi))
        print(f"  {SECTION_LABELS[s]}: {len(raw)} raw onsets (bars={BARS_PER[s]})")
    phase1_midi = export_phase1(all_raw, all_reg)
    print(f"  phase1.mid -> {phase1_midi.name}")

    full_plan = harmonizer_plan(harm, KEY, SECTION_NAMES, BARS_PER,
                                style=STYLE, seed=SEED)
    print(f"\nharmoniser={harm} compose_order={order} "
          f"voice={type(hvoice).__name__}  form={FORM}")

    print("=== Phase 2: realize + harmoniser + klezmer band ===")
    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=len(VOICES), num_sections=N_SECTIONS)
    for vname, iname in VOICES:
        if vname == "Drums":
            composer.add_voice(vname, program=0, channel=9)
        else:
            composer.add_voice(vname, program=_instr_by_name(iname).midi_program,
                               channel=CHANNELS[vname])
    for label, bars in zip(SECTION_LABELS, BARS_PER):
        composer.add_section(label, bars=bars)

    bar_offset = 0
    for s in range(N_SECTIONS):
        section_bars = BARS_PER[s]
        section_len = section_bars * BAR
        plan_slice = full_plan.slice(bar_offset, section_bars)
        lo, hi = register_arc(s)
        from workflows.cell_engine import CellContext

        tones = tuple(plan_slice.chord_at(0).chord_tones()) if plan_slice else ()
        lead_ctx = CellContext(
            key=KEY, pattern=PATTERN, chord_tones=tones,
            register=(lo, hi), density=1.0, root_midi=ROOT_MIDI,
            section_bars=section_bars, section_len=section_len,
            bar_ticks=BAR, seed=SEED, style=STYLE,
            harmony_plan=plan_slice, voice_idx=0,
            instrument_name="clarinet",
        )
        vseed = (SEED * 1009 + s)
        lead_unit = realize(all_raw[s], lead_ctx, "lead", grid=GRID,
                            scale_pcs=SCALE_PCS, variation="style",
                            method_id=METHOD_ID, variation_seed=vseed)
        lead_unit = re_lock_grid(lead_unit, grid=GRID, section_len=section_len)
        composer.fill_voice_section("Lead", SECTION_LABELS[s], lead_unit)

        # harmoniser-voiced harmony (accordion pad -- NOT hand-rolled)
        lead_dicts = None
        if order == "lead-first":
            lead_dicts = [{"pitch": e.pitch, "volume": e.volume,
                           "start_tick": e.start_tick, "end_tick": e.end_tick}
                          for e in lead_unit.events if e.pitch > 0]
        hseed = SEED * 1013 + s
        harm_evs = hvoice.voice(plan_slice, key=KEY, seed=hseed, lead=lead_dicts)

        def to_unit(evs, lo_reg=None, hi_reg=None):
            u = MusicUnit()
            seen = set()
            for e in evs:
                if e.pitch <= 0:
                    continue
                p = fold(e.pitch, lo_reg, hi_reg) if lo_reg else e.pitch
                st = max(0, min(int(e.start_tick), section_len - 1))
                en = min(int(e.end_tick), section_len)
                if en <= st:
                    en = st + GRID
                if (st, p) in seen:
                    continue
                seen.add((st, p))
                u.add_event(MusicEvent(p, e.volume, st, en))
            u.add_event(MusicEvent(0, 0, section_len, section_len))
            return u

        composer.fill_voice_section("Harm", SECTION_LABELS[s],
                                    to_unit(harm_evs, 48, 79))

        # --- bass: root / fifth / octave-pickup from the per-bar chord -------
        b_evs = []
        for bar in range(section_bars):
            t0 = bar * BAR
            chord = plan_slice.chord_at(bar)
            root = fold(chord.root_midi, 38, 50)
            iv = QUALITY_INTERVALS.get(chord.quality, QUALITY_INTERVALS["maj"])
            fifth = fold(root + iv[2], 38, 50)
            b_evs.append(MusicEvent(root, 82, t0, t0 + 380))
            b_evs.append(MusicEvent(fifth, 74, t0 + 960, t0 + 1340))
            b_evs.append(MusicEvent(root, 68, t0 + 1680, t0 + 1840))
        composer.fill_voice_section("Bass", SECTION_LABELS[s], to_unit(b_evs))

        # --- counter: diatonic fiddle line, active on contrast sections ------
        c_evs = []
        if s % 2 == 1:
            steps = [0, 2, 4, 2, 5, 4, 2, 0]
            base_pc = 74
            for bar in range(section_bars):
                t0 = bar * BAR
                for k in range(8):
                    pc = base_pc + steps[k % len(steps)]
                    while (pc % 12) not in SCALE_PCS:
                        pc += 1
                    c_evs.append(MusicEvent(pc, 70, t0 + k * 240,
                                            t0 + k * 240 + 180))
        composer.fill_voice_section("Counter", SECTION_LABELS[s], to_unit(c_evs))

        composer.fill_voice_section(
            "Drums", SECTION_LABELS[s],
            to_unit(klezmer_kit(section_len, section_bars, lift=(s % 2 == 1))))

        bar_offset += section_bars

    ok, msg = composer.validate()
    assert ok, f"phase2 validate failed: {msg}"

    hz_instruments = {}
    for vname, iname in VOICES:
        try:
            hz_instruments[vname] = _instr_by_name(iname).humanize_dna
        except Exception:
            hz_instruments[vname] = None
    perfect_path = MIDI_DIR / f"{PROJECT}-perfect.mid"
    humanized_path = MIDI_DIR / f"{PROJECT}-humanized.mid"
    hz = export_dual(composer, str(perfect_path), str(humanized_path),
                     style=STYLE, seed=HZ_SEED, bpm=BPM,
                     instruments=hz_instruments)
    print(f"  perfect.mid   -> {perfect_path.name}")
    print(f"  humanized.mid -> {humanized_path.name}")

    chord_pcs_by_bar = {}
    for b, ch in enumerate(full_plan.chords):
        chord_pcs_by_bar[b] = tuple(set(t % 12 for t in ch.chord_tones()))

    # --- audits -------------------------------------------------------------
    import mido

    def grid_audit(midi_path):
        mid = mido.MidiFile(str(midi_path))
        off_16, total = 0, 0
        for track in mid.tracks:
            t = 0
            for m in track:
                t += m.time
                if m.type == "note_on" and m.velocity > 0:
                    total += 1
                    if t % 120 != 0:
                        off_16 += 1
        return {"off_16": off_16, "total": total}

    def zero_drift_audit(midi_path):
        mid = mido.MidiFile(str(midi_path))
        lengths = []
        for track in mid.tracks[1:]:
            t = 0
            mx = 0
            for m in track:
                t += m.time
                if m.type == "note_off" or (m.type == "note_on" and m.velocity == 0):
                    mx = max(mx, t)
            lengths.append(mx)
        return {"track_max_ticks": lengths, "distinct_lengths": len(set(lengths))}

    CHANNEL_TO_VOICE = {0: "Lead", 1: "Harm", 2: "Counter", 3: "Bass"}
    STRONG = (0, 960)

    def harmony_audit(midi_path):
        mid = mido.MidiFile(str(midi_path))
        results = {}
        for track in mid.tracks[1:]:
            ch = None
            for m in track:
                if getattr(m, "channel", None) is not None and m.type == "note_on":
                    ch = m.channel
                    break
            if ch == 9:
                continue
            notes = []
            t = 0
            for m in track:
                t += m.time
                if getattr(m, "channel", None) == 9 or m.type == "program_change":
                    continue
                if m.type == "note_on" and m.velocity > 0 and m.note > 0:
                    notes.append({"pitch": m.note, "start_tick": t,
                                  "end_tick": t + 240})
            vname = CHANNEL_TO_VOICE.get(ch, f"ch{ch}")
            if not notes:
                results[vname] = {"audible": 0, "passes": True, "mode": "-"}
                continue
            if ch in (0, 2):   # lead + counter = in-scale-only
                r = audit_voice(notes, SCALE_PCS, chord_pcs_by_bar=None,
                                strong_grid=STRONG, bar_ticks=BAR, grid=240)
                mode = "in-scale-only"
            else:              # harm + bass = in-chord
                r = audit_voice(notes, SCALE_PCS, chord_pcs_by_bar=chord_pcs_by_bar,
                                strong_grid=STRONG, bar_ticks=BAR, grid=240)
                mode = "in-chord"
            results[vname] = {
                "audible": r.audible, "passes": r.passes, "channel": ch,
                "mode": mode, "untagged_out_of_scale": r.untagged_out_of_scale,
                "tagged_non_resolving": r.tagged_non_resolving,
                "strong_violations": r.strong_violations,
            }
        return results

    print("\n=== Audits ===")
    grid_perfect = grid_audit(perfect_path)
    grid_humanized = grid_audit(humanized_path)
    drift = zero_drift_audit(perfect_path)
    print(f"  perfect grid:   off16={grid_perfect['off_16']}/{grid_perfect['total']}")
    print(f"  humanized grid: off16={grid_humanized['off_16']}/{grid_humanized['total']}")
    print(f"  zero-drift:     distinct={drift['distinct_lengths']}")
    harm_audit = harmony_audit(perfect_path)
    for t, r in harm_audit.items():
        if r.get("audible", 0) == 0:
            continue
        st = "PASS" if r["passes"] else "FAIL"
        print(f"  harmony {t} [{r['mode']}]: {st} "
              f"untagged={r['untagged_out_of_scale']} "
              f"nonres={r['tagged_non_resolving']} strong={r['strong_violations']}")

    # --- render + master ----------------------------------------------------
    print("\n=== Render + master ===")
    sf = soundfont_path() if soundfont_path() else None
    if not sf:
        from sound.render.fluidsynth import discover_soundfont
        sf = discover_soundfont()
    fl = fluidsynth_bin()

    def render_and_master(midi_path, out_name):
        wav = AUDIO_DIR / f"{out_name}.wav"
        ogg = AUDIO_DIR / f"{out_name}.ogg"
        r = subprocess.run([fl, "-ni", "-g", "1.2", "-R", "no", "-C", "no",
                            "-F", str(wav), sf, str(midi_path)],
                           capture_output=True, text=True)
        if r.returncode != 0 or not wav.exists() or wav.stat().st_size < 1000:
            raise RuntimeError(f"fluidsynth failed: {r.stderr[-400:]}")
        audio, sr = read_wav(str(wav))
        target = target_for_style(STYLE)
        mastered, rep = master(audio, target_lufs=target, ceiling_db=-1.0,
                               sample_rate=sr)
        write_wav(str(wav), mastered, sr, normalize=False)
        r2 = subprocess.run(
            ["ffmpeg", "-y", "-loglevel", "error", "-i", str(wav),
             "-codec:a", "libopus", "-application", "voip", "-b:a", "48k",
             str(ogg)], capture_output=True, text=True)
        if r2.returncode != 0:
            raise RuntimeError(f"ffmpeg failed: {r2.stderr[-300:]}")
        mono = np.mean(audio, axis=1) if audio.ndim > 1 else audio
        silent = float(np.sum(np.abs(mono) < 0.001) / len(mono))
        return {
            "wav_bytes": wav.stat().st_size,
            "ogg_bytes": ogg.stat().st_size,
            "lufs": rep["integrated_lufs"],
            "dbtp": rep["true_peak_db"],
            "silence_ratio": silent,
            "target_lufs": target,
            "duration": float(len(mono) / sr),
        }

    renders = {}
    for midi, out in [(phase1_midi, f"{PROJECT}-phase1"),
                      (perfect_path, f"{PROJECT}-perfect"),
                      (humanized_path, f"{PROJECT}-humanized")]:
        rep = render_and_master(midi, out)
        renders[out] = rep
        print(f"  {out}: LUFS={rep['lufs']:.2f} dBTP={rep['dbtp']:.2f} "
              f"silence={rep['silence_ratio']*100:.1f}% dur={rep['duration']:.1f}s")

    # --- provenance ---------------------------------------------------------
    prov_meta = {
        "style": STYLE, "method_id": METHOD_ID, "method": METHOD_NAME,
        "layer": LAYER, "paradigm": PARADIGM, "key": KEY, "bpm": BPM,
        "form": FORM, "harmonizer": harm, "compose_order": order,
        "seed": SEED, "hz_seed": HZ_SEED, "signature": SIGNATURE,
        "tm_step": TM_STEP, "dt_lo": DT_LO, "dt_hi": DT_HI,
    }
    for midi in (phase1_midi, perfect_path, humanized_path):
        write_provenance(
            artifact_path=str(midi), classification="ai-generated",
            generator=f"musicom {METHOD_NAME} (method {METHOD_ID})",
            sources=[f"methods_db:{METHOD_ID}", f"style_registry:{STYLE}"],
            parameters=prov_meta)

    # --- summary + params ---------------------------------------------------
    summary = {
        "project": PROJECT, "proj_num": PROJ_NUM, "style": STYLE,
        "method_id": METHOD_ID, "method": METHOD_NAME, "layer": LAYER,
        "paradigm": PARADIGM, "signature": SIGNATURE, "key": KEY,
        "key_label": KEY_LABEL, "bpm": BPM, "form": FORM,
        "harmonizer": harm, "compose_order": order,
        "seed": SEED, "hz_seed": HZ_SEED, "bars": N_BARS,
        "sections": list(zip(SECTION_LABELS, BARS_PER)),
        "scale_pcs": SCALE_PCS,
        "thue_morse": {"step": TM_STEP, "dt_lo": DT_LO, "dt_hi": DT_HI},
        "chord_progression_pcs": [sorted(set(t % 12 for t in c.chord_tones()))
                                  for c in full_plan.chords],
        "chord_progression_degree": [c.degree for c in full_plan.chords],
        "voices": [v[0] for v in VOICES],
        "grid_perfect": grid_perfect, "grid_humanized": grid_humanized,
        "zero_drift": drift, "harmony_audit": harm_audit,
        "humanize": hz, "renders": renders,
    }
    (ANALYSIS_DIR / "summary.json").write_text(
        json.dumps(summary, indent=2, default=str))
    (BASE / "params.json").write_text(json.dumps({
        "project": PROJECT, "proj_num": PROJ_NUM, "style": STYLE,
        "method_id": METHOD_ID, "layer": LAYER, "form": FORM, "key": KEY,
        "bpm": BPM, "harmonizer": harm, "compose_order": order,
        "seed": SEED, "sections": SECTION_LABELS, "voices": VOICES,
        "signature": SIGNATURE,
    }, indent=2))

    # --- grid visualization --------------------------------------------------
    viz = [f"# Grid visualization -- 358 Klezmer Thue-Morse",
           f"{KEY_LABEL}, {BPM} BPM, {FORM} ({N_BARS} bars).",
           "Thue-Morse (method 076): popcount-parity pitch walk,",
           f"  step={TM_STEP}, gap {DT_LO}-{DT_HI}s (golden-ratio aperiodic).",
           "Onset histogram per section (16th slots):", ""]
    for s, name in enumerate(SECTION_LABELS):
        section_len = BARS_PER[s] * BAR
        slots = section_len // 120
        hist = [0] * slots
        for rn in all_raw[s]:
            idx = int(rn.onset / 120)
            if 0 <= idx < slots:
                hist[idx] += 1
        row = "".join("S" if c >= 3 else ("o" if c >= 1 else ".") for c in hist)
        viz.append(f"{name:4s} {row}")
        viz.append(f"     {' '.join(str(x) for x in hist)}")
    (ANALYSIS_DIR / "grid_visualization.txt").write_text("\n".join(viz))

    _write_report(full_plan, grid_perfect, grid_humanized, drift, harm_audit,
                  hz, renders, harm, order)
    _write_readme(harm)

    print("\n=== DONE ===")
    return summary


def _write_report(full_plan, grid_perfect, grid_humanized, drift, harm_audit,
                  hz, renders, harm, order):
    src = "template" if not harm.startswith("method:") else harm
    lines = [
        f"# REPORT -- {PROJECT}",
        "",
        f"- **Project:** {PROJECT} ({PROJ_NUM})",
        f"- **Style:** {STYLE}",
        f"- **Method:** {METHOD_ID} -- {METHOD_NAME} (Layer: **{LAYER}**, Paradigm: {PARADIGM})",
        f"- **Generative signature:** {SIGNATURE}",
        f"- **Form:** {FORM} -- {N_SECTIONS} x sections = {N_BARS} bars "
        f"({', '.join(f'{n}:{b}' for n, b in zip(SECTION_LABELS, BARS_PER))})",
        f"- **Harmoniser:** `{harm}`, compose_order={order} (source: {src})",
        f"- **Key:** {KEY_LABEL} ({SCALE_PCS}) | **BPM:** {BPM}",
        f"- **Seed:** {SEED} | **Hz seed:** {HZ_SEED}",
        "",
        "## Why this piece differs from last night",
        "- Last night (357) was a Japanese Christoffel-word rework (method 069) at "
        "88 BPM in E major.  Tonight is a fresh CONCRETE Klezmer method (076 "
        "Prouhet-Thue-Morse) at 138 BPM in D natural minor -- a popcount-parity "
        "self-similar pitch walk (0=statement up, 1=complement down) with a "
        "clarinet/accordion/fiddle/bass freylekh band, vs last night's koto/"
        "shakuhachi/shamisen/taiko ensemble.",
        "",
        f"## Method {METHOD_ID} -- {METHOD_NAME}",
        f"- Thue-Morse t(n)=popcount(n) mod 2: bit 0 = step up (statement), bit 1 "
        "= step down (complement); the reflection-bounded walk yields a "
        "self-similar, overlap-free contour (no XXX cube) with zero verbatim "
        "repeats.",
        f"- Velocity accents the complement (bit 1) -- the Prouhet equal-power "
        "partition (statement vs answer halves).",
        f"- Onset gaps are golden-ratio aperiodic (echoing the sequence's "
        "aperiodicity); fractional/off-grid in phase 1, snapped to D natural "
        "minor + 16th grid via the realize spine in phase 2.",
        "",
        "## Voices (instrument registry)",
    ]
    for vname, iname in VOICES:
        if vname == "Drums":
            lines.append("- **Drums** -- Drum Kit (channel 9, GM percussion)")
            continue
        inst = _instr_by_name(iname)
        lines.append(f"- **{vname}** -- {inst.name} (program {inst.midi_program})")
    lines += ["", f"## Chord progression (`{harm}` harmoniser) -- per-bar"]
    for b, ch in enumerate(full_plan.chords):
        pcs = sorted(set(t % 12 for t in ch.chord_tones()))
        lines.append(f"- bar {b:2d}: {ch.degree:>4s} root={ch.root_midi:3d} {pcs}  "
                     f"(tones {sorted(ch.chord_tones())})")
    lines += ["", "## Verification"]
    lines += [
        f"- **Grid (perfect):** off-16th = {grid_perfect['off_16']}/{grid_perfect['total']} (must be 0)",
        f"- **Grid (humanized):** off-16th = {grid_humanized['off_16']}/{grid_humanized['total']} (must be > 0)",
        f"- **Zero-drift:** distinct track lengths = {drift['distinct_lengths']} (must be 1)",
        "- **Harmony audit (perfect):**",
    ]
    for t, r in harm_audit.items():
        if r.get("audible", 0) == 0:
            continue
        st = "PASS" if r["passes"] else "FAIL"
        lines.append(f"  - {t} [{r['mode']}]: {st} "
                     f"untagged={r['untagged_out_of_scale']} "
                     f"nonres={r['tagged_non_resolving']} "
                     f"strong={r['strong_violations']}")
    hz_lines = ["  - seed=%s" % HZ_SEED]
    if isinstance(hz, dict) and any(isinstance(v, dict) for v in hz.values()):
        hz_lines.append("  - per-voice (timing_ms / vel / layback_ms, mean/max shift ticks):")
        for v in ("Lead", "Harm", "Counter", "Bass", "Drums"):
            vd = hz.get(v)
            if isinstance(vd, dict):
                p = vd.get("profile", {})
                hz_lines.append(
                    f"    - {v}: {p.get('timing_sigma_ms')}ms / {p.get('velocity_sigma')} / "
                    f"layback {p.get('layback_ms')}ms -- mean {vd.get('mean_abs_shift_ticks')} "
                    f"max {vd.get('max_abs_shift_ticks')} ticks, vel-delta "
                    f"{vd.get('mean_abs_vel_delta')}")
    lines += ["- **Humanization:**"]
    lines += hz_lines
    lines += ["", "## Renders (mastered)"]
    for out, rep in renders.items():
        lines.append(f"- {out}: LUFS={rep['lufs']:.2f} dBTP={rep['dbtp']:.2f} "
                     f"silence={rep['silence_ratio']*100:.1f}% dur={rep['duration']:.1f}s "
                     f"(target {rep['target_lufs']} LUFS)")
    lines += ["", "## Files",
              "- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)",
              "- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)",
              "- Analysis/: `summary.json`, `grid_visualization.txt`",
              "- `README.md`, `params.json`, `REPORT.md`"]
    (BASE / "REPORT.md").write_text("\n".join(lines) + "\n")


def _write_readme(harm):
    lines = [
        f"# {PROJECT}",
        "",
        "Autonomous nightly composition (Klezmer / method 076 Prouhet-Thue-Morse)",
        "",
        f"- **Style:** klezmer | **Key:** {KEY_LABEL} | **BPM:** {BPM}",
        f"- **Form:** {FORM} ({N_BARS} bars)",
        f"- **Method:** 076 (concrete, Rules-Based) -- popcount-parity self-similar walk",
        f"- **Harmoniser:** {harm}",
        f"- **Seed:** {SEED}",
        "",
        "## Listen",
        f"- `Audio/{PROJECT}-perfect.ogg` -- grid-locked concrete layer",
        f"- `Audio/{PROJECT}-humanized.ogg` -- style + instrument humanization",
        f"- `Audio/{PROJECT}-phase1.ogg` -- raw Thue-Morse draft",
        "",
        "## Edit",
        f"- `MIDI/{PROJECT}-perfect.mid` / `-humanized.mid`",
        "",
        "Full details in `REPORT.md`.",
    ]
    (BASE / "README.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
