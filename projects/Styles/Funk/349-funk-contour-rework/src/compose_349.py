# -*- coding: utf-8 -*-
"""349 — Funk contour rework (method 095, abstract layer).

Rework of 220-funk-contour-groove (Funk / Method 095 Contour Theory
Composition). Preserves musical identity (Funk, E-minor-pentatonic contour
DNA, 100 BPM, trumpet-led 5-voice band) and EXTENDS it: 6 -> 8 contour-band
sections (32 bars), two new contour templates (wave, archvalley), style
micro-variation through the realization spine, plus harmoniser-voiced chord
comping (chordarp) for the harmony layer.

Two-phase: phase 1 = raw contour draft (single trumpet, whole-tone off-grid)
-> phase 2 = realize spine (snap to E-minor-pentatonic + grid-lock + funk
style variation) + chordarp harmony (clavi pad) + chord-tone funk bass +
backbeat kit. Dual-version export (perfect + humanized), mastered to funk
loudness (-13 LUFS).

Style: funk | Key: E minor (pentatonic melody DNA) | 100 BPM | 8 x 4 = 32 bars.
"""
from __future__ import annotations

import json
import os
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
from workflows.harmony_method import (harmonizer_plan, voice_harmonizer,
                                      compose_order_for, select_harmonizer)

_INSTR_DIR = "/opt/data/repos/musicom/projects/Instruments"
if _INSTR_DIR not in sys.path:
    sys.path.insert(0, _INSTR_DIR)
from instrument_registry import by_name as _instr_by_name  # noqa: E402

from utilities.env import fluidsynth_bin
from sound.render.fluidsynth import discover_soundfont
from sound.effects.mastering import master, target_for_style
from sound.utils.io import read_wav, write_wav

# ============================================================================
# Configuration
# ============================================================================
STYLE = "funk"
METHOD_ID = "095"
METHOD_NAME = "Contour Theory Composition (CTC)"
LAYER = "abstract"
PARADIGM = "Contour/Shape-based"
SIGNATURE = ("Contour Segments (CSeg rank series) + Contour Adjacency Series "
             "(+/-/0 direction string), transformed under the dihedral group "
             "{I,R,RI}; E-minor-pentatonic realization")
KEY = "Em"                     # harmoniser key (E natural minor)
PENTA_PCS = [4, 7, 9, 11, 2]   # E minor pentatonic (E G A B D) — melodic DNA
AEOLIAN_PCS = [4, 6, 7, 9, 11, 0, 2]  # E natural minor (harmony scale)
BPM = 100
FORM = "contour-8"
SECTION_NAMES = ["Intro", "Theme", "Variation", "Development", "Bridge",
                 "Climax", "Coda", "Outro"]
BARS_PER = [4] * 8               # 8 x 4 bars = 32 bars (longer than 24)
SEED = 2026121743
HZ_SEED = int(SEED) & 0x7FFFFFFF

BAR = 1920
GRID = 120                        # 16th-note grid lock
SECTION_LEN = 4 * BAR             # 7680 ticks

# Harmoniser: method 095 has no profile -> select_harmonizer draws the 4
# templates; seed the RNG for determinism. Reject `abstract` (ignores key,
# C-anchored subset walk -> violates E-minor identity) and `satb` (lead-first,
# returns [] with lead=None). Keep the first key-respecting harmony-first pick.
_sel_rng = random.Random(SEED)
HARMONIZER = select_harmonizer(METHOD_ID, _sel_rng)
while HARMONIZER in ("abstract", "satb"):
    HARMONIZER = select_harmonizer(METHOD_ID, _sel_rng)
COMPOSE_ORDER = compose_order_for(HARMONIZER)

# 5-voice funk band (identity preserved from 220)
VOICES = [
    ("Lead", "trumpet"),
    ("Counter", "tenor_sax"),
    ("Pad", "clavi"),
    ("Bass", "double_bass"),
    ("Drums", "drum_kit"),
]

PROJECT = "349-funk-contour-rework"
BASE = Path("/opt/data/projects/Styles/Funk") / PROJECT
MIDI_DIR = BASE / "MIDI"
AUDIO_DIR = BASE / "Audio"
ANALYSIS_DIR = BASE / "Analysis"
SRC_DIR = BASE / "src"
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR, SRC_DIR):
    d.mkdir(parents=True, exist_ok=True)

rng = random.Random(SEED)

# ============================================================================
# Method 095: Contour Theory — CSeg + CAS + dihedral transforms
# ============================================================================
# Length-4 contour vocabulary (normalized rank sequence), keyed by CAS shape.
# Eight templates (two NEW vs the 6-section source: "wave" and "archvalley").
VOCAB4 = {
    "oscillate":  [0, 3, 1, 2],   # + - +
    "arch":       [0, 2, 3, 1],   # + + -
    "valley":     [2, 1, 0, 3],   # - - +
    "chaos":      [1, 3, 0, 2],   # + - +
    "wave":       [0, 3, 2, 1],   # + - -   (new)
    "rising":     [0, 1, 2, 3],   # + + +
    "falling":    [3, 2, 1, 0],   # - - -
    "archvalley": [0, 2, 1, 3],   # + - +   (new)
}
SECTION_TEMPLATES = ["oscillate", "arch", "valley", "chaos",
                     "wave", "rising", "falling", "archvalley"]

TRANSFORMS = ["id", "I", "R", "RI"]
DENSITY = {0: 1, 1: 2, 2: 2, 3: 2, 4: 2, 5: 2, 6: 1, 7: 1}


def cseg_cas(ranks):
    return "".join("+" if b > a else ("-" if b < a else "0")
                   for a, b in zip(ranks, ranks[1:]))


def transform_ranks(ranks, tf):
    n = len(ranks)
    if tf == "I":
        return [n - 1 - r for r in ranks]
    if tf == "R":
        return list(reversed(ranks))
    if tf == "RI":
        return [n - 1 - r for r in reversed(ranks)]
    return list(ranks)


# Funk 16th-note syncopation grids (multiples of 120 -> on-grid).
FULL_GRID = [0, 6, 10, 14]
HALF_GRIDS = ([0, 3, 5, 7], [8, 11, 13, 15])

# Lead register arc (statement -> lift -> peak -> fall), E-octave anchored.
LEAD_REGISTER = {
    0: (64, 76), 1: (64, 76), 2: (64, 78), 3: (69, 82),
    4: (67, 81), 5: (72, 86), 6: (60, 74), 7: (52, 67),
}


def motif_ranks(s_idx, bar_in_sec, m_idx):
    """Contour rank series for one motif, dihedral-transformed per bar+motif."""
    ptype = SECTION_TEMPLATES[s_idx]
    seed = VOCAB4[ptype]
    tf_idx = (s_idx + bar_in_sec * 2 + m_idx) % 4
    return transform_ranks(seed, TRANSFORMS[tf_idx]), TRANSFORMS[tf_idx]


def motif_onsets(bar_in_sec, m_idx, n_motifs):
    if n_motifs == 1:
        return FULL_GRID
    return HALF_GRIDS[m_idx]


def contour_stream(s_idx):
    """Yield (rank_frac, onset_ticks, velocity, rank) for a section's lead."""
    out = []
    for bar_in_sec in range(4):
        bar_start = bar_in_sec * BAR
        n_motifs = DENSITY[s_idx]
        for m_idx in range(n_motifs):
            ranks, tf = motif_ranks(s_idx, bar_in_sec, m_idx)
            onsets = motif_onsets(bar_in_sec, m_idx, n_motifs)
            for i, r in enumerate(ranks):
                frac = r / 3.0                                # 0..1 contour height
                onset = bar_start + onsets[i] * GRID
                vel = 72 + r * 6
                out.append((frac, onset, vel, r))
    out.sort(key=lambda x: x[1])
    return out


def counter_stream(s_idx, base_fracs):
    """Counter = INVERTED contour on offbeat 8th positions (call/response)."""
    out = []
    for bar_in_sec in range(4):
        bar_start = bar_in_sec * BAR
        ranks, _ = motif_ranks(s_idx, bar_in_sec, 0)
        inv = [3 - r for r in ranks]                          # inversion (I)
        for i, r in enumerate(inv[:4]):
            onset = bar_start + [2, 6, 10, 14][i] * GRID      # offbeat 8ths
            frac = r / 3.0
            vel = 84 - i * 4
            out.append((frac, onset, vel, r))
    out.sort(key=lambda x: x[1])
    return out


# ============================================================================
# Phase 1: raw contour draft (single trumpet, whole-tone, off-grid)
# ============================================================================
def export_phase1():
    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=1, num_sections=len(SECTION_NAMES))
    composer.add_voice("RawLead", program=_instr_by_name("trumpet").midi_program,
                       channel=0)
    for name in SECTION_NAMES:
        composer.add_section(name, bars=4)
    jrng = random.Random(SEED + 1)
    for s, name in enumerate(SECTION_NAMES):
        lo, _ = LEAD_REGISTER[s]
        events = []
        for frac, onset, vel, r in contour_stream(s):
            raw_pitch = lo + int(2 * r)      # whole-tone realization (chromatic)
            jitter = jrng.randint(-30, 31)
            t_onset = max(1, min(onset + jitter, SECTION_LEN - 2))
            end = min(t_onset + jrng.randint(150, 260), SECTION_LEN - 1)
            events.append(MusicEvent(raw_pitch, vel, t_onset, end))
        events.sort(key=lambda e: (e.start_tick, e.end_tick))
        events.append(MusicEvent(0, 0, SECTION_LEN - 1, SECTION_LEN))
        composer.fill_voice_section("RawLead", name, MusicUnit(events=events))
    ok, msg = composer.validate()
    assert ok, f"phase1 validate failed: {msg}"
    path = MIDI_DIR / f"{PROJECT}-phase1.mid"
    composer.to_midi(str(path))
    assert path.stat().st_size > 40
    return path


# ============================================================================
# Phase 2: realize spine + chordarp harmony + funk band
# ============================================================================
def _clamp_unit(events, section_len):
    unit = MusicUnit()
    for e in events:
        e.start_tick = max(0, min(e.start_tick, section_len - 1))
        e.end_tick = min(max(e.end_tick, e.start_tick + 1), section_len)
        unit.add_event(e)
    unit.add_event(MusicEvent(0, 0, section_len, section_len))
    return unit


def _in_register(note, lo, hi):
    while note < lo:
        note += 12
    while note > hi:
        note -= 12
    return note


def _drum_section(s, section_bars):
    """Funk kit: kick 1&3 (+ghost), snare backbeat 2&4, 16th hi-hat + clap."""
    evs = []
    for bar in range(section_bars):
        t0 = bar * BAR
        evs.append(MusicEvent(36, 100, t0, t0 + 120))              # kick 1
        evs.append(MusicEvent(36, 88, t0 + 960, t0 + 1080))        # kick 3
        evs.append(MusicEvent(36, 64, t0 + 1680, t0 + 1740))       # ghost kick
        evs.append(MusicEvent(38, 88, t0 + 480, t0 + 580))         # snare 2
        evs.append(MusicEvent(38, 92, t0 + 1440, t0 + 1540))       # snare 4
        for pos in range(16):                                       # 16th hats
            acc = 70 if pos % 4 == 0 else 48
            evs.append(MusicEvent(42, acc, t0 + pos * GRID,
                                  t0 + pos * GRID + 40))
        evs.append(MusicEvent(39, 70, t0 + 480, t0 + 540))         # clap 2
        evs.append(MusicEvent(39, 70, t0 + 1440, t0 + 1500))       # clap 4
    return evs


def build_phase2(full_plan, all_contour, all_counter):
    programs = []
    for vname, iname in VOICES:
        if iname == "drum_kit":
            programs.append((vname, 0, 9))
        else:
            programs.append((vname, _instr_by_name(iname).midi_program,
                             VOICES.index((vname, iname))))

    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=len(VOICES), num_sections=len(SECTION_NAMES))
    for vname, prog, ch in programs:
        composer.add_voice(vname, program=prog, channel=ch)
    for name in SECTION_NAMES:
        composer.add_section(name, bars=4)

    hv = voice_harmonizer(HARMONIZER)
    section_len = SECTION_LEN
    REG_BASS = (33, 52)
    REG_COUNTER = (55, 74)

    bar_offset = 0
    for s, name in enumerate(SECTION_NAMES):
        plan_slice = full_plan.slice(bar_offset, 4)
        lo, hi = LEAD_REGISTER[s]

        # --- Lead (trumpet): contour -> realize (pentatonic, no chord snap) --
        from workflows.cell_engine import CellContext
        lead_ctx = CellContext(
            key=KEY, pattern="minor_pentatonic",
            chord_tones=(), register=(lo, hi), density=1.0,
            root_midi=lo, section_bars=4, section_len=section_len,
            bar_ticks=BAR, seed=SEED, style=STYLE,
            harmony_plan=None, voice_idx=0, instrument_name="trumpet",
        )
        lead_raw = [RawNote(pitch_index=f, onset=float(o), velocity=v)
                    for (f, o, v, _r) in all_contour[s]]
        vseed = (SEED * 1009 + s)
        lead_unit = realize(lead_raw, lead_ctx, "lead", grid=GRID,
                            scale_pcs=PENTA_PCS, variation="style",
                            method_id=METHOD_ID, variation_seed=vseed)
        composer.fill_voice_section("Lead", name, lead_unit)

        # --- Counter (tenor sax): inverted contour, offbeat, pentatonic -----
        cnt_ctx = CellContext(
            key=KEY, pattern="minor_pentatonic",
            chord_tones=(), register=REG_COUNTER, density=1.0,
            root_midi=REG_COUNTER[0], section_bars=4, section_len=section_len,
            bar_ticks=BAR, seed=SEED, style=STYLE,
            harmony_plan=None, voice_idx=1, instrument_name="tenor_sax",
        )
        cnt_raw = [RawNote(pitch_index=f, onset=float(o), velocity=v)
                   for (f, o, v, _r) in all_counter[s]]
        cseed = (SEED * 1013 + s)
        cnt_unit = realize(cnt_raw, cnt_ctx, "counter", grid=GRID,
                           scale_pcs=PENTA_PCS, variation="style",
                           method_id=METHOD_ID, variation_seed=cseed)
        composer.fill_voice_section("Counter", name, cnt_unit)

        # --- Pad (clavi): harmoniser-voiced chord comping (chordarp) --------
        pad_events = hv.voice(plan_slice, key=KEY, seed=SEED, lead=None)
        pad_unit = _clamp_unit(list(pad_events), section_len)
        composer.fill_voice_section("Pad", name, pad_unit)

        # --- Bass (double bass): chord-tone funk line (quality-aware) -------
        bass_events = []
        for b in range(4):
            ch = full_plan.chord_at(bar_offset + b)
            tones = list(ch.chord_tones())          # root/3rd/5th, correct quality
            root = _in_register(tones[0], REG_BASS[0], REG_BASS[1])
            fifth = _in_register(tones[2], REG_BASS[0], REG_BASS[1])
            octave = _in_register(tones[0] + 12, REG_BASS[0], REG_BASS[1])
            base = b * BAR
            # funk "on the one": root/octave/root/fifth/octave (all chord tones)
            pat = [(0, root), (6, octave), (8, root), (11, fifth), (14, octave)]
            for pos, note in pat:
                t_on = base + pos * GRID
                dur = 300 if pos == 0 else 160
                bass_events.append(MusicEvent(note, 96 if pos == 0 else 84,
                                              t_on, min(t_on + dur, section_len)))
        bass_unit = _clamp_unit(bass_events, section_len)
        composer.fill_voice_section("Bass", name, bass_unit)

        # --- Drums (funk kit) ----------------------------------------------
        drum_unit = _clamp_unit(_drum_section(s, 4), section_len)
        composer.fill_voice_section("Drums", name, drum_unit)

        bar_offset += 4

    ok, msg = composer.validate()
    assert ok, f"phase2 validate failed: {msg}"
    return composer


# ============================================================================
# Audits (read-only mido)
# ============================================================================
def grid_audit(midi_path):
    import mido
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
    import mido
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


def harmony_audit(midi_path, chord_pcs_by_bar):
    import mido
    mid = mido.MidiFile(str(midi_path))
    results = {}
    # track order == voice order (Lead, Counter, Pad, Bass, Drums)
    names = ["Lead", "Counter", "Pad", "Bass", "Drums"]
    for i, track in enumerate(mid.tracks[1:]):
        ch = None
        for m in track:
            if m.type == "note_on":
                ch = m.channel
                break
        notes = []
        t = 0
        for m in track:
            t += m.time
            if getattr(m, "channel", None) == 9:
                continue
            if m.type == "note_on" and m.velocity > 0:
                notes.append({"pitch": m.note, "start_tick": t,
                              "end_tick": t + 240})
        pitched = [n for n in notes if n["pitch"] > 0]
        vname = names[i] if i < len(names) else f"track{i+1}"
        if not pitched:
            results[vname] = {"audible": 0, "passes": True,
                              "untagged_out_of_scale": 0,
                              "tagged_non_resolving": 0, "strong_violations": 0}
            continue
        if vname in ("Lead", "Counter"):
            # pentatonic melody roles -> in-scale-only (no chord requirement)
            r = audit_voice(pitched, PENTA_PCS, chord_pcs_by_bar=None,
                            strong_grid=(0, 960), bar_ticks=BAR, grid=240)
        else:
            # harmony roles -> in-chord (aeolian scale + per-bar chord pcs)
            r = audit_voice(pitched, AEOLIAN_PCS, chord_pcs_by_bar=chord_pcs_by_bar,
                            strong_grid=(0, 960), bar_ticks=BAR, grid=240)
        results[vname] = {"audible": r.audible, "passes": r.passes,
                          "channel": ch, "mode": "in-scale-only" if vname in
                          ("Lead", "Counter") else "in-chord",
                          "untagged_out_of_scale": r.untagged_out_of_scale,
                          "tagged_non_resolving": r.tagged_non_resolving,
                          "strong_violations": r.strong_violations}
    return results


# ============================================================================
# Render + master
# ============================================================================
def render_and_master(midi_path, out_name):
    sf = discover_soundfont()
    wav = AUDIO_DIR / f"{out_name}.wav"
    ogg = AUDIO_DIR / f"{out_name}.ogg"
    r = subprocess.run(
        [fluidsynth_bin(), "-ni", "-g", "1.2", "-F", str(wav), sf, str(midi_path)],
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
         "-codec:a", "libopus", "-application", "voip", "-b:a", "48k", str(ogg)],
        capture_output=True, text=True)
    if r2.returncode != 0:
        raise RuntimeError(f"ffmpeg failed: {r2.stderr[-300:]}")
    mono = np.mean(audio, axis=1) if audio.ndim > 1 else audio
    silent = float(np.sum(np.abs(mono) < 0.001) / len(mono))
    return {"wav_bytes": wav.stat().st_size, "ogg_bytes": ogg.stat().st_size,
            "lufs": rep["integrated_lufs"], "dbtp": rep["true_peak_db"],
            "silence_ratio": silent, "target_lufs": target,
            "duration": float(len(mono) / sr)}


# ============================================================================
# Main
# ============================================================================
def main():
    n_bars = sum(BARS_PER)
    print(f"HARMONIZER={HARMONIZER} compose_order={COMPOSE_ORDER}")

    print("=== Phase 1: raw contour draft ===")
    phase1_midi = export_phase1()
    print(f"  phase1.mid -> {phase1_midi.name}")

    # raw phase-2 material (clean, in-register contour height)
    all_contour, all_counter = [], []
    for s in range(len(SECTION_NAMES)):
        all_contour.append(contour_stream(s))
        all_counter.append(counter_stream(s, all_contour[-1]))

    print("=== Harmony plan ===")
    full_plan = harmonizer_plan(HARMONIZER, KEY, SECTION_NAMES, BARS_PER,
                                style=STYLE, seed=SEED)

    print("=== Phase 2: realize + harmony ===")
    composer = build_phase2(full_plan, all_contour, all_counter)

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
    print("\n=== Audits ===")
    grid_perfect = grid_audit(perfect_path)
    grid_humanized = grid_audit(humanized_path)
    drift = zero_drift_audit(perfect_path)
    print(f"  perfect grid:     off16={grid_perfect['off_16']}/{grid_perfect['total']}")
    print(f"  humanized grid:   off16={grid_humanized['off_16']}/{grid_humanized['total']}")
    print(f"  zero-drift:       distinct={drift['distinct_lengths']}")
    harm = harmony_audit(perfect_path, chord_pcs_by_bar)
    for t, r in harm.items():
        if r.get("audible", 0) == 0:
            continue
        st = "PASS" if r["passes"] else "FAIL"
        print(f"  harmony {t}: {st} untagged={r['untagged_out_of_scale']} "
              f"nonres={r['tagged_non_resolving']} strong={r['strong_violations']}")

    # --- render + master ----------------------------------------------------
    print("\n=== Render + master ===")
    renders = {}
    for midi, out in [(phase1_midi, f"{PROJECT}-phase1"),
                      (perfect_path, f"{PROJECT}-perfect"),
                      (humanized_path, f"{PROJECT}-humanized")]:
        rep = render_and_master(midi, out)
        renders[out] = rep
        print(f"  {out}: LUFS={rep['lufs']:.2f} dBTP={rep['dbtp']:.2f} "
              f"silence={rep['silence_ratio']*100:.1f}% dur={rep['duration']:.1f}s")

    # --- provenance ---------------------------------------------------------
    provenance_meta = {
        "style": STYLE, "method_id": METHOD_ID, "method": METHOD_NAME,
        "layer": LAYER, "paradigm": PARADIGM, "key": KEY, "bpm": BPM,
        "form": FORM, "harmonizer": HARMONIZER,
        "compose_order": COMPOSE_ORDER, "seed": SEED, "hz_seed": HZ_SEED,
        "signature": SIGNATURE, "source_project": "220-funk-contour-groove",
    }
    for midi in (phase1_midi, perfect_path, humanized_path):
        write_provenance(
            artifact_path=str(midi), classification="ai-generated",
            generator=f"musicom Contour Theory Composition (method {METHOD_ID})",
            sources=[f"methods_db:{METHOD_ID}", f"style_registry:{STYLE}"],
            parameters=provenance_meta)

    # --- summary + params ---------------------------------------------------
    summary = {
        "project": PROJECT, "style": STYLE, "method_id": METHOD_ID,
        "method": METHOD_NAME, "layer": LAYER, "paradigm": PARADIGM,
        "signature": SIGNATURE, "key": KEY, "bpm": BPM, "form": FORM,
        "harmonizer": HARMONIZER, "compose_order": COMPOSE_ORDER,
        "seed": SEED, "hz_seed": HZ_SEED, "bars": n_bars,
        "sections": list(zip(SECTION_NAMES, BARS_PER)),
        "pentatonic_pcs": PENTA_PCS, "aeolian_pcs": AEOLIAN_PCS,
        "contour_templates": dict(zip(SECTION_NAMES, SECTION_TEMPLATES)),
        "contour_cas": {k: cseg_cas(v) for k, v in VOCAB4.items()},
        "chord_progression_pcs": [sorted(set(t % 12 for t in c.chord_tones()))
                                  for c in full_plan.chords],
        "voices": [v[0] for v in VOICES],
        "grid_perfect": grid_perfect, "grid_humanized": grid_humanized,
        "zero_drift": drift, "harmony_audit": harm, "humanize": hz,
        "renders": renders,
    }
    (ANALYSIS_DIR / "summary.json").write_text(
        json.dumps(summary, indent=2, default=str))
    (BASE / "params.json").write_text(json.dumps({
        "project": PROJECT, "proj_num": 349, "style": STYLE,
        "method_id": METHOD_ID, "layer": LAYER, "form": FORM, "key": KEY,
        "bpm": BPM, "harmonizer": HARMONIZER, "compose_order": COMPOSE_ORDER,
        "seed": SEED, "segments": SECTION_NAMES,
        "voices": VOICES, "signature": SIGNATURE,
    }, indent=2))

    # --- grid visualization -------------------------------------------------
    viz = ["# Grid visualization — 349 Funk Contour rework",
           "E minor pentatonic contour DNA, 100 BPM, 8 x 4-bar sections.",
           "CSeg rank series; funk 16th syncopation (full-bar vs half-bar).",
           ""]
    for s, name in enumerate(SECTION_NAMES):
        d = DENSITY[s]
        nt = SECTION_TEMPLATES[s]
        cas = cseg_cas(VOCAB4[nt])
        row = "".join("█" if i in FULL_GRID else "░" for i in range(16))
        viz.append(f"{name:12s} template={nt:11s} CAS={cas:3s} "
                   f"motifs={d} 16th:[{row}]")
    (ANALYSIS_DIR / "grid_visualization.txt").write_text("\n".join(viz))

    _write_report(n_bars, full_plan, grid_perfect, grid_humanized, drift,
                  harm, hz, renders)

    print("\n=== DONE ===")
    return summary


def _write_report(n_bars, full_plan, grid_perfect, grid_humanized, drift, harm,
                  hz, renders):
    lines = [
        f"# REPORT — {PROJECT}",
        "",
        f"- **Project:** {PROJECT} (349)",
        f"- **Source:** 220-funk-contour-groove (Funk / method 095) — extension",
        f"- **Style:** {STYLE}",
        f"- **Method:** {METHOD_ID} — {METHOD_NAME} (Layer: **{LAYER}**, Paradigm: {PARADIGM})",
        f"- **Generative signature:** {SIGNATURE}",
        f"- **Form:** {FORM} — {len(SECTION_NAMES)} x {BARS_PER[0]} bars = {n_bars} bars",
        f"- **Harmoniser:** `{HARMONIZER}`, compose_order={COMPOSE_ORDER}",
        f"- **Key:** {KEY} (E-minor-pentatonic melodic DNA {PENTA_PCS}) | **BPM:** {BPM}",
        f"- **Seed:** {SEED} | **Hz seed:** {HZ_SEED}",
        "",
        "## Rework decision",
        "- Audit of 220: standards 1-5 pass (engine/zero-drift/grid/5-voice/",
        "  two-phase). Only standard 6 (index.html) missing -> docs-only gap.",
        "  Extension chosen (not redesign): preserve identity, lengthen + vary.",
        "",
        "## What changed vs source",
        "- 6 -> 8 contour-band sections (32 bars; +2 templates wave/archvalley).",
        "- Harmony now harmoniser-voiced (`chordarp`) instead of hand-rolled",
        "  palettes; lead/counter snap through the realization spine.",
        "- Layer split: pentatonic melody (Lead/Counter) over aeolian harmony",
        "  (Pad/Bass) — both E-minor, audited separately.",
        "- Dual-version export (perfect + humanized) + per-artifact provenance",
        "  + index.html dashboard (all missing in the source).",
        "",
        "## Contour templates",
    ]
    for s, name in enumerate(SECTION_NAMES):
        nt = SECTION_TEMPLATES[s]
        ranks = VOCAB4[nt]
        cas = cseg_cas(ranks)
        lines.append(f"- {name:12s} {nt:12s} CSeg={ranks}  CAS={cas}")
    lines += ["", "## Voices (instrument registry)"]
    for vname, iname in VOICES:
        inst = _instr_by_name(iname)
        lines.append(f"- **{vname}** — {inst.name} (program {inst.midi_program})"
                     f"{' [ch 9 drums]' if iname == 'drum_kit' else ''}")
    lines += ["", "## Chord progression (harmoniser) — per-bar pitch classes"]
    for b, ch in enumerate(full_plan.chords):
        pcs = sorted(set(t % 12 for t in ch.chord_tones()))
        lines.append(f"- bar {b:2d}: {pcs}  (tones {sorted(ch.chord_tones())})")
    lines += ["", "## Verification"]
    lines += [
        f"- **Grid (perfect):** off-16th = {grid_perfect['off_16']}/{grid_perfect['total']}",
        f"- **Grid (humanized):** off-16th = {grid_humanized['off_16']}/{grid_humanized['total']} (must be > 0)",
        f"- **Zero-drift:** distinct track lengths = {drift['distinct_lengths']} (must be 1)",
        "- **Harmony audit (perfect):**",
    ]
    for t, r in harm.items():
        if r.get("audible", 0) == 0:
            continue
        st = "PASS" if r["passes"] else "FAIL"
        lines.append(f"  - {t} [{r['mode']}]: {st} untagged={r['untagged_out_of_scale']} "
                     f"nonres={r['tagged_non_resolving']} strong={r['strong_violations']}")
    lines += [f"- **Humanization:** seed={HZ_SEED}", "", "## Renders (mastered)"]
    for out, rep in renders.items():
        lines.append(f"- {out}: LUFS={rep['lufs']:.2f} dBTP={rep['dbtp']:.2f} "
                     f"silence={rep['silence_ratio']*100:.1f}% dur={rep['duration']:.1f}s")
    lines += ["", "## Files",
              "- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)",
              "- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)",
              "- Analysis/: `summary.json`, `grid_visualization.txt`",
              "- `index.html` dashboard, `README.md`, `params.json`"]
    (BASE / "REPORT.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
