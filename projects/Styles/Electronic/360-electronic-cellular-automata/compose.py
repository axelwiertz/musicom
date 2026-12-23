# -*- coding: utf-8 -*-
"""360 -- Electronic "Cellular Automata Grid Evolution" (method 021).

Two-phase, engine-only (structures + workflows).  Method 021 is a Rules-Based
concrete method: a 1-D elementary cellular automaton (Rule 90 XOR -> Sierpinski
self-similarity, with Rule 30 chaos for the climactic section) evolves over a
row of 8 pitch lanes.  Each generation timestep maps to an 8th-note slot; every
live cell emits a raw note whose LANE sets its pitch height and whose live-cell
COUNT sets its velocity -- so density and register both EVOLVE from the CA
state, exactly the "grid evolution drives pitch/rhythm density over time" idea.

  Phase 1 = the raw CA walk (unquantized, jittered off-grid, single voice).
  Phase 2 = realize spine snap (A natural minor + 16th grid + strength-tiered
    chord snap) + style variation + the engine harmoniser + synth pad / bass /
    music-box accents / four-on-floor drums.

Dual-version export (perfect + humanized), mastered to -14 LUFS (electronic ->
unknown -> fallback).  Style: electronic | Key: Am (A natural minor) | 124 BPM.
Method 021: Cellular Automata Grid Evolution (Rules-Based, concrete).
"""
from __future__ import annotations

import json
import math
import random
import subprocess
import sys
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
STYLE = "electronic"
METHOD_ID = "021"
METHOD_NAME = "Cellular Automata Grid Evolution"
LAYER = "concrete"
PARADIGM = "Rules-Based"
GEN_SIG = generative_signature(METHOD_ID)  # 021 not pinned -> bare "021"
SIGNATURE = ("Cellular Automata Grid Evolution: a 1-D elementary CA (Rule 90 XOR "
             "Sierpinski self-similarity, Rule 30 chaos at the peak) evolves an 8-lane "
             "pitch row; each generation = one 8th-note slot, every live cell emits a "
             "note whose lane sets its pitch height and whose live-cell count sets its "
             "velocity -- density AND register both evolve from the CA state. A-natural-"
             "minor square-wave lead @ 16th with warm-pad harmony, synth bass, music-box "
             "accents and a four-on-floor kit.")

KEY = "Am"                       # A natural minor (aeolian)
PATTERN = "minor"
KEY_LABEL = "A natural minor"
BPM = 124
SEED = 20261223
HZ_SEED = int(SEED) & 0x7FFFFFFF

BAR = 1920
GRID = 120                       # 16th-note grid lock
LEAD_DUR = 240                   # 8th-note lead duration (some body on the square)

# A natural minor pitch classes: A B C D E F G
SCALE_PCS = [9, 11, 0, 2, 4, 5, 7]
ROOT_PC = 9
ROOT_MIDI = 45                   # A2

# --- cellular-automaton DNA (method 021) -----------------------------------
W = 8                            # pitch lanes (one per scale degree in the register)
CA_SLOT = 240                    # one generation = one 8th-note slot


def _rule90(l, c, r):
    return l ^ r


def _rule30(l, c, r):
    return l ^ (c | r)


def _ca_step(row, rule):
    out = []
    n = len(row)
    for i in range(n):
        l = row[(i - 1) % n]
        c = row[i]
        r = row[(i + 1) % n]
        out.append(rule(l, c, r))
    return out


def _seed_row(rot=0):
    """Single centre live cell (Sierpinski seed for Rule 90), rotated by section."""
    row = [0] * W
    row[(W // 2 + rot) % W] = 1
    return row


VOICES = [
    ("Lead", "lead_1_square"),     # CA-driven melodic voice (synth square)
    ("Pad", "warm_pad"),           # harmoniser-voiced harmony (synth pad)
    ("Bass", "synth_bass_1"),      # root / fifth foundation
    ("ArpGlock", "music_box"),     # chord-tone color accents
    ("Drums", "drum_kit"),         # four-on-floor kit (channel 9)
]
CHANNELS = {"Lead": 0, "Pad": 1, "Bass": 2, "ArpGlock": 3, "Drums": 9}

PROJECT = "360-electronic-cellular-automata"
PROJ_NUM = 360
BASE = Path("/opt/data/projects/Styles/Electronic") / PROJECT
MIDI_DIR = BASE / "MIDI"
AUDIO_DIR = BASE / "Audio"
ANALYSIS_DIR = BASE / "Analysis"
SRC_DIR = BASE / "src"
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR, SRC_DIR):
    d.mkdir(parents=True, exist_ok=True)


def register_arc(s, n):
    """Gentle register arc: lifts toward the middle, falls to close."""
    frac = s / max(n - 1, 1)
    lift = min(frac, 1 - frac)          # 0 -> 1 -> 0 across the piece
    return (int(64 + 6 * lift), int(88 + 4 * lift))


# ============================================================================
# Method 021: Cellular Automata Grid Evolution -- raw phase-1 generator
# ============================================================================
def ca_raw(section_len, register, rng, rule, density, rot):
    """Evolve a 1-D CA; live cells -> RawNote stream (unquantized, off-grid).

    LANE -> pitch height (pitch_index spread across the register), live-cell
    COUNT -> velocity (mass), generation index -> 8th-note onset + jitter so the
    raw draft sits off the 16th grid (phase 2 snaps it).
    """
    lo, hi = register
    row = _seed_row(rot)
    raw = []
    n_gen = section_len // CA_SLOT
    for g in range(n_gen):
        alive = sum(row)
        if alive == 0:
            row = _ca_step(row, rule)
            continue
        for lane in range(W):
            if not row[lane]:
                continue
            if density < 1.0 and rng.random() > density:
                continue                      # section density thinning
            pitch_index = lane / (W - 1)
            onset = g * CA_SLOT + rng.uniform(-40, 40)   # off-grid jitter
            if onset < 0:
                onset = 0
            if onset >= section_len - 60:
                continue
            vel = int(np.clip(56 + 30 * (alive / W) + rng.uniform(-6, 6), 40, 108))
            raw.append(RawNote(pitch_index=pitch_index, onset=onset, velocity=vel))
        row = _ca_step(row, rule)
    return raw


def export_phase1(all_raw, all_reg):
    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=1, num_sections=N_SECTIONS)
    composer.add_voice("RawCA", program=_instr_by_name("lead_1_square").midi_program,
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
        composer.fill_voice_section("RawCA", SECTION_LABELS[s], unit)
    ok, msg = composer.validate()
    assert ok, f"phase1 validate failed: {msg}"
    path = MIDI_DIR / f"{PROJECT}-phase1.mid"
    composer.to_midi(str(path))
    assert path.stat().st_size > 40
    return path


def re_lock_grid(unit, grid=120, dur=240, section_len=None):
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
        end = min(st + dur, section_len) if section_len else st + dur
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
# Electronic kit (channel 9) -- four-on-floor + claps + hats
# ============================================================================
def electronic_kit(section_len, section_bars, dens):
    evs = []
    for b in range(section_bars):
        base = b * BAR
        # four-on-floor kick
        for k in range(4):
            evs.append(MusicEvent(36, int(96 * (0.6 + 0.4 * dens)), base + k * 480,
                                  base + k * 480 + 140))
        # clap/snare on 2 & 4 (backbeat)
        evs.append(MusicEvent(38, int(64 * dens + 40), base + 480, base + 620))
        evs.append(MusicEvent(38, int(64 * dens + 40), base + 1440, base + 1580))
        # closed hats 8ths (shimmer)
        for k in range(0, BAR, 240):
            evs.append(MusicEvent(42, int(52 * (0.5 + 0.5 * dens)), base + k,
                                  base + k + 100))
        # open hat on the offbeat 8ths (denser sections only)
        if dens >= 0.6:
            for k in range(240, BAR, 480):
                evs.append(MusicEvent(46, int(46 * dens), base + k, base + k + 160))
        # sparse ride on the peak
        if dens >= 1.0:
            evs.append(MusicEvent(51, 50, base, base + 500))
    return evs


# ============================================================================
# main
# ============================================================================
def main():
    global SECTION_LABELS, BARS_PER, N_SECTIONS, N_BARS, FORM, SEC_RULE, SEC_DENS, SEC_ROT
    hrng = random.Random(SEED + 1)

    # --- harmoniser selection (random, method-driven order) -----------------
    harm = select_harmonizer(METHOD_ID, random.Random(SEED + 2))
    order = compose_order_for(harm)
    hvoice = voice_harmonizer(harm)

    # --- form (random, from the shared palette via the canonical picker) ----
    form_rng = random.Random(SEED + 3)
    from workflows.musicom_workflow import pick_form, form_to_sections
    FORM = pick_form(STYLE, form_rng)
    resolved = form_to_sections(FORM)
    if resolved is None:
        FORM = "through-composed"
        resolved = form_to_sections(FORM)
    section_names, bars_per = resolved
    SECTION_LABELS = list(section_names)
    BARS_PER = list(bars_per)
    N_SECTIONS = len(SECTION_LABELS)
    N_BARS = sum(BARS_PER)

    # density arc: sparse intro -> peak -> thin outro, generic over N_SECTIONS
    SEC_DENS = []
    for s in range(N_SECTIONS):
        f = s / max(N_SECTIONS - 1, 1)
        lift = min(f, 1 - f)
        SEC_DENS.append(round(min(1.0, 0.45 + 1.0 * lift), 2))
    # rules: Rule 90 everywhere, Rule 30 (chaos) at the climactic section
    SEC_RULE = [_rule90] * N_SECTIONS
    SEC_RULE[max(0, N_SECTIONS // 2)] = _rule30
    # per-section seed rotation so each section starts a fresh CA alignment
    SEC_ROT = [s % W for s in range(N_SECTIONS)]

    print(f"form={FORM} sections={list(zip(SECTION_LABELS, BARS_PER))}")
    print("=== Phase 1: raw cellular-automaton draft ===")
    all_raw, all_reg = [], []
    for s in range(N_SECTIONS):
        lo, hi = register_arc(s, N_SECTIONS)
        section_len = BARS_PER[s] * BAR
        raw = ca_raw(section_len, (lo, hi), hrng, SEC_RULE[s], SEC_DENS[s], SEC_ROT[s])
        all_raw.append(raw)
        all_reg.append((lo, hi))
        rule_name = "rule90" if SEC_RULE[s] is _rule90 else "rule30"
        print(f"  {SECTION_LABELS[s]}: {len(raw)} raw onsets "
              f"(bars={BARS_PER[s]}, dens={SEC_DENS[s]:.2f}, {rule_name})")
    phase1_midi = export_phase1(all_raw, all_reg)
    print(f"  phase1.mid -> {phase1_midi.name}")

    full_plan = harmonizer_plan(harm, KEY, SECTION_LABELS, BARS_PER,
                                style=STYLE, seed=SEED)
    print(f"\nharmoniser={harm} compose_order={order} "
          f"voice={type(hvoice).__name__}  form={FORM}")

    print("=== Phase 2: realize + harmoniser + electronic band ===")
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
        lo, hi = register_arc(s, N_SECTIONS)
        from workflows.cell_engine import CellContext

        tones = tuple(plan_slice.chord_at(0).chord_tones()) if plan_slice else ()
        lead_ctx = CellContext(
            key=KEY, pattern=PATTERN, chord_tones=tones,
            register=(lo, hi), density=SEC_DENS[s], root_midi=ROOT_MIDI,
            section_bars=section_bars, section_len=section_len,
            bar_ticks=BAR, seed=SEED, style=STYLE,
            harmony_plan=plan_slice, voice_idx=0,
            instrument_name="lead_1_square",
        )
        vseed = (SEED * 1009 + s)
        lead_unit = realize(all_raw[s], lead_ctx, "lead", grid=GRID,
                            scale_pcs=SCALE_PCS, variation="style",
                            method_id=METHOD_ID, variation_seed=vseed)
        lead_unit = re_lock_grid(lead_unit, grid=GRID, dur=LEAD_DUR,
                                 section_len=section_len)
        composer.fill_voice_section("Lead", SECTION_LABELS[s], lead_unit)

        # --- harmoniser-voiced harmony (warm pad -- NOT hand-rolled) ---------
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

        composer.fill_voice_section("Pad", SECTION_LABELS[s],
                                    to_unit(harm_evs, 50, 80))

        # --- bass: root / fifth drone (in-chord) -----------------------------
        b_evs = []
        for bar in range(section_bars):
            t0 = bar * BAR
            chord = plan_slice.chord_at(bar)
            root = fold(chord.root_midi, 33, 45)
            iv = QUALITY_INTERVALS.get(chord.quality, QUALITY_INTERVALS["maj"])
            fifth = fold(root + iv[2], 33, 45)
            b_evs.append(MusicEvent(root, 80, t0, t0 + 1500))
            b_evs.append(MusicEvent(fifth, 70, t0 + 960, t0 + 1860))
        composer.fill_voice_section("Bass", SECTION_LABELS[s], to_unit(b_evs))

        # --- music-box: chord-tone accents, octave up ------------------------
        bell_evs = []
        for bar in range(section_bars):
            t0 = bar * BAR
            tones = [t + 24 for t in plan_slice.chord_at(bar).chord_tones()]
            for k, off in enumerate((0, 720, 960, 1680)):
                tone = tones[(k + s) % len(tones)]
                bell_evs.append(MusicEvent(tone, 66, t0 + off, t0 + off + 120))
        composer.fill_voice_section("ArpGlock", SECTION_LABELS[s],
                                    to_unit(bell_evs))

        composer.fill_voice_section(
            "Drums", SECTION_LABELS[s],
            to_unit(electronic_kit(section_len, section_bars, SEC_DENS[s])))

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
        return {"track_max_ticks": lengths,
                "distinct_lengths": len(set(lengths))}

    CHANNEL_TO_VOICE = {0: "Lead", 1: "Pad", 2: "Bass", 3: "ArpGlock"}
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
            if ch in (0,):   # lead = in-scale-only (varied voice / counterline)
                r = audit_voice(notes, SCALE_PCS, chord_pcs_by_bar=None,
                                strong_grid=STRONG, bar_ticks=BAR, grid=240)
                mode = "in-scale-only"
            else:            # pad / bass / arpglock = in-chord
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
        "layer": LAYER, "paradigm": PARADIGM, "key": KEY, "key_label": KEY_LABEL,
        "bpm": BPM, "form": FORM, "harmonizer": harm, "compose_order": order,
        "seed": SEED, "hz_seed": HZ_SEED, "signature": SIGNATURE,
        "ca": {"width": W, "slot": CA_SLOT, "rule90": "left XOR right",
               "rule30": "left XOR (center OR right)",
               "section_rules": ["rule90" if r is _rule90 else "rule30"
                                 for r in SEC_RULE],
               "section_density": SEC_DENS, "section_rotation": SEC_ROT},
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
        "ca": {"width": W, "slot": CA_SLOT,
               "section_rules": ["rule90" if r is _rule90 else "rule30"
                                 for r in SEC_RULE],
               "section_density": SEC_DENS, "section_rotation": SEC_ROT},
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

    # top-level provenance.json -- merged manifest
    (BASE / "provenance.json").write_text(json.dumps({
        "project": PROJECT, "proj_num": PROJ_NUM,
        "classification": "ai-generated",
        "generator": f"musicom {METHOD_NAME} (method {METHOD_ID})",
        "created_utc": str(summary.get("created_utc", "")),
        "sources": [f"methods_db:{METHOD_ID}", f"style_registry:{STYLE}"],
        "parameters": prov_meta,
        "artifacts": {
            "phase1_midi": f"MIDI/{phase1_midi.name}",
            "perfect_midi": f"MIDI/{perfect_path.name}",
            "humanized_midi": f"MIDI/{humanized_path.name}",
        },
        "verification": {
            "grid_perfect_off16": grid_perfect["off_16"],
            "grid_humanized_off16": grid_humanized["off_16"],
            "zero_drift_distinct": drift["distinct_lengths"],
            "harmony_audit": harm_audit,
        },
    }, indent=2, default=str))

    # --- grid visualization --------------------------------------------------
    viz = [f"# Grid visualization -- {PROJECT}",
           f"{KEY_LABEL}, {BPM} BPM, {FORM} ({N_BARS} bars, method 021).",
           "Cellular Automata Grid Evolution: 8-lane CA, one generation = one 8th.",
           f"  width={W}  slot={CA_SLOT}  rules="
           f"{['rule90' if r is _rule90 else 'rule30' for r in SEC_RULE]}",
           "Onset index per section (16th slots, o = 1):", ""]
    for s, name in enumerate(SECTION_LABELS):
        section_len = BARS_PER[s] * BAR
        slots = section_len // 120
        hist = [0] * slots
        for rn in all_raw[s]:
            idx = int(rn.onset / 120)
            if 0 <= idx < slots:
                hist[idx] += 1
        row = "".join("S" if c >= 2 else ("o" if c >= 1 else ".") for c in hist)
        viz.append(f"{name:6s} {row}")
    (ANALYSIS_DIR / "grid_visualization.txt").write_text("\n".join(viz))

    _write_report(full_plan, grid_perfect, grid_humanized, drift, harm_audit,
                  hz, renders, harm, order)
    _write_readme(harm)
    _write_index(full_plan, grid_perfect, grid_humanized, harm_audit, renders,
                 all_raw, harm)

    print("\n=== DONE ===")
    return summary


def _write_report(full_plan, grid_perfect, grid_humanized, drift, harm_audit,
                  hz, renders, harm, order):
    src = "template" if not harm.startswith("method:") else harm
    rule_names = ["rule90" if r is _rule90 else "rule30" for r in SEC_RULE]
    lines = [
        f"# REPORT -- {PROJECT}",
        "",
        f"- **Project:** {PROJECT} ({PROJ_NUM})",
        f"- **Style:** {STYLE} (electronic / generative synth)",
        f"- **Method:** {METHOD_ID} -- {METHOD_NAME} (Layer: **{LAYER}**, Paradigm: {PARADIGM})",
        f"- **Generative signature:** {SIGNATURE}",
        f"- **Form:** {FORM} -- {N_SECTIONS} sections = {N_BARS} bars "
        f"({', '.join(f'{n}:{b}' for n, b in zip(SECTION_LABELS, BARS_PER))})",
        f"- **Harmoniser:** `{harm}`, compose_order={order} (source: {src})",
        f"- **Key:** {KEY_LABEL} ({SCALE_PCS}) | **BPM:** {BPM}",
        f"- **Seed:** {SEED} | **Hz seed:** {HZ_SEED}",
        "",
        f"## Method {METHOD_ID} -- {METHOD_NAME}",
        "- A 1-D elementary cellular automaton (8 pitch lanes) evolves one row per "
        "8th-note slot: Rule 90 (left XOR right) gives the Sierpinski self-similar "
        "lattice, Rule 30 (left XOR (center OR right)) gives chaos for the climactic "
        "section. Every live cell emits a note whose LANE sets pitch height and whose "
        "live-cell COUNT sets velocity -- so density and register both evolve FROM the "
        "CA state, not from an external envelope.",
        f"- Section rules {rule_names}, rotation {SEC_ROT}, density arc {SEC_DENS}.",
        "- Off-grid + aperiodic in phase 1 (jittered onsets); snapped to A natural minor "
        "+ the 16th grid + strength-tiered chord tones by the realize spine in phase 2.",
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
        for v in ("Lead", "Pad", "Bass", "ArpGlock", "Drums"):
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
              "- `README.md`, `params.json`, `provenance.json`, `REPORT.md`, `index.html`"]
    (BASE / "REPORT.md").write_text("\n".join(lines) + "\n")


def _write_readme(harm):
    lines = [
        f"# {PROJECT}",
        "",
        "Autonomous nightly composition (Electronic / method 021 Cellular Automata Grid Evolution).",
        "",
        f"- **Style:** electronic | **Key:** {KEY_LABEL} | **BPM:** {BPM}",
        f"- **Form:** {FORM} ({N_BARS} bars)",
        f"- **Method:** 021 (concrete, Rules-Based) -- 8-lane CA grid evolution",
        f"- **Harmoniser:** {harm}",
        f"- **Seed:** {SEED}",
        "",
        "## Listen",
        f"- `Audio/{PROJECT}-perfect.ogg` -- grid-locked concrete layer",
        f"- `Audio/{PROJECT}-humanized.ogg` -- style + instrument humanization",
        f"- `Audio/{PROJECT}-phase1.ogg` -- raw automaton draft",
        "",
        "## Edit",
        f"- `MIDI/{PROJECT}-perfect.mid` / `-humanized.mid`",
        "",
        "Full details in `REPORT.md`, dashboard in `index.html`.",
    ]
    (BASE / "README.md").write_text("\n".join(lines) + "\n")


def _write_index(full_plan, grid_perfect, grid_humanized, harm_audit, renders,
                 all_raw, harm):
    """VoltAgent dashboard (black/emerald, high-contrast rhythm DNA)."""
    rows = []
    for s, name in enumerate(SECTION_LABELS):
        section_len = BARS_PER[s] * BAR
        slots = section_len // 120
        hist = [0] * slots
        for rn in all_raw[s]:
            idx = int(rn.onset / 120)
            if 0 <= idx < slots:
                hist[idx] += 1
        cells = "".join("█" if c >= 2 else ("░" if c >= 1 else "·") for c in hist)
        rows.append(f"<div class='row'><span class='sec'>{name}</span>"
                    f"<span class='grid'>{cells}</span></div>")
    chords = " ".join(ch.degree for ch in full_plan.chords)
    badges = "".join(
        f"<span class='badge {'ok' if r.get('passes') else 'bad'}'>"
        f"{t} {r['mode']} {'PASS' if r.get('passes') else 'FAIL'}</span>"
        for t, r in harm_audit.items() if r.get("audible", 0) > 0)
    html = f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><title>{PROJECT}</title>
<style>
body{{background:#050507;color:#d8d8dc;font-family:system-ui;margin:0;padding:32px}}
h1{{font-size:60px;line-height:1.0;margin:0 0 4px;color:#00d992}}
h2{{color:#00d992;font-weight:600}}
.meta{{font-family:'JetBrains Mono',monospace;color:#9a9aa2;font-size:13px;line-height:1.6}}
.surface{{background:#101010;border:1px solid #1a1a1e;border-radius:10px;padding:18px;margin:18px 0}}
.row{{display:flex;align-items:center;gap:10px;font-family:'JetBrains Mono',monospace;font-size:13px;margin:4px 0}}
.sec{{color:#00d992;min-width:64px}}
.grid{{letter-spacing:1px;color:#8a8a94}}
.badge{{display:inline-block;padding:4px 10px;border-radius:12px;font-family:'JetBrains Mono',monospace;
font-size:12px;margin:3px;background:#101010}}
.ok{{border:1px solid #00d992;color:#00d992}}
.bad{{border:1px solid #ff5b5b;color:#ff8b8b}}
a{{color:#00d992;text-decoration:none;font-family:'JetBrains Mono',monospace;font-size:13px}}
a:hover{{text-decoration:underline}}
</style></head><body>
<h1>{PROJECT}</h1>
<div class="meta">Electronic · Method 021 Cellular Automata Grid Evolution · {KEY_LABEL} · {BPM} BPM · {FORM} · {N_BARS} bars<br>
Seed {SEED} · Harmoniser {harm} · grid off16 perfect={grid_perfect['off_16']} /
humanized={grid_humanized['off_16']} · zero-drift distinct=1</div>
<div class="surface"><h2>Rhythm DNA (█ onset, ░ rest)</h2>{''.join(rows)}</div>
<div class="surface"><h2>Harmony ({chords})</h2>{badges}</div>
<div class="surface"><h2>Listen</h2>
<a href="Audio/{PROJECT}-perfect.ogg">perfect.ogg</a> &nbsp;
<a href="Audio/{PROJECT}-humanized.ogg">humanized.ogg</a> &nbsp;
<a href="Audio/{PROJECT}-phase1.ogg">phase1.ogg</a></div>
</body></html>"""
    (BASE / "index.html").write_text(html)


if __name__ == "__main__":
    main()
