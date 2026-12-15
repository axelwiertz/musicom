# -*- coding: utf-8 -*-
"""344 — Pitch-Class Fourier Spectrum Composition (PCFSC, method 113).

Abstract-layer method (rules.subset_network family) interpreted end-to-end via
the two-phase architecture.  Phase 1 emits a raw unquantized single-voice draft
from a Fourier-space trajectory over Z_12 (Amiot 2016).  Phase 2 snaps it to
F natural minor (aeolian) via the realization spine + a chordarp harmonizer,
then humanizes and exports dual (perfect + humanized).

Style: classical | Key: Fm (aeolian) | 90 BPM | form through-composed (S1..S6).
"""
from __future__ import annotations

import cmath
import json
import math
import os
import random
import subprocess
from pathlib import Path

import numpy as np

# --- engine imports (editable install; NO sys.path hacks) -------------------
from structures import MusicEvent, MusicUnit
from workflows.unitmatrix_composer import UnitMatrixComposer
from workflows.humanize import export_dual
from workflows.realize_spine import realize
from workflows.method_contract import RawNote
from workflows.pitch_audit import audit_voice
from workflows.provenance import write_provenance

# --- instrument registry (source of truth) ----------------------------------
import sys
_INSTR_DIR = "/opt/data/repos/musicom/projects/Instruments"
if _INSTR_DIR not in sys.path:
    sys.path.insert(0, _INSTR_DIR)
from instrument_registry import by_name as _instr_by_name

from utilities.env import fluidsynth_bin
from sound.render.fluidsynth import discover_soundfont
from sound.effects.mastering import master, target_for_style
from sound.utils.io import read_wav, write_wav

# ============================================================================
# Configuration
# ============================================================================
STYLE = "classical"
METHOD_ID = "113"
METHOD_NAME = "Pitch-Class Fourier Spectrum Composition (PCFSC)"
LAYER = "abstract"
PARADIGM = "Rules-Based"
KEY = "Fm"                # F natural minor (aeolian)
PATTERN = "aeolian"
BPM = 90
FORM = "through-composed"
SECTION_NAMES = ["S1", "S2", "S3", "S4", "S5", "S6"]
BARS_PER = [4, 4, 4, 4, 4, 4]
HARMONIZER = "chordarp"
COMPOSE_ORDER = "harmony-first"
SEED = 1121
HZ_SEED = int(SEED) & 0x7FFFFFFF

BAR = 1920
GRID = 120            # 16th-note grid lock

# F natural minor pitch classes (F=5, G=7, Ab=8, Bb=10, C=0, Db=1, Eb=3)
SCALE_PCS = [0, 1, 3, 5, 7, 8, 10]
ROOT_PC = 5            # F

# classical instrumentation (style_instruments -> classical)
VOICES = [
    ("Lead", "violin"),
    ("Harmony", "string_ensemble"),
    ("Bass", "cello"),
    ("Arp", "harp"),
    ("Drums", "drum_kit"),
]

PROJECT = "344-classical-pcfsc-fourier"
BASE = Path("/opt/data/projects/Styles/Classical") / PROJECT
MIDI_DIR = BASE / "MIDI"
AUDIO_DIR = BASE / "Audio"
ANALYSIS_DIR = BASE / "Analysis"
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR):
    d.mkdir(parents=True, exist_ok=True)

rng = random.Random(SEED)


# ============================================================================
# PCFSC Fourier core (the abstract method's algorithm body)
# ============================================================================
def f_coeff(pcs, k):
    """f_A(k) = sum_{j in A} exp(-2*pi*i*j*k/12)  (DFT over Z_12)."""
    return sum(cmath.exp(-2j * math.pi * j * k / 12.0) for j in pcs)


def magnitude_profile(pcs, kmax=6):
    return [abs(f_coeff(pcs, k)) for k in range(kmax + 1)]


def phase_profile(pcs, kmax=6):
    return [cmath.phase(f_coeff(pcs, k)) for k in range(kmax + 1)]


def fourier_distance(A, B, kmax=6):
    """Weighted Fourier-space distance between two pc-sets (tension proxy).

    Weights favour the low-order coefficients (tonic/5th/3rd → k=1,5,3) which
    carry the harmonic identity; k=0 is set cardinality; k=6 is the whole-tone/
    tritone axis. This is Bernardes' TIV-style weighted distance.
    """
    W = [0.5, 1.0, 0.6, 0.8, 0.6, 1.0, 0.7]
    return sum(W[k] * abs(f_coeff(A, k) - f_coeff(B, k)) ** 2
               for k in range(kmax + 1))


# per-section pc-pool schedule — a Fourier-space trajectory through 4 related
# F-rooted sets (aeolian -> pentatonic -> dorian -> harmonic -> pent -> aeolian)
SECTION_POOLS = [
    {5, 7, 8, 10, 0, 1, 3},     # S1 F aeolian (heptatonic, diatonic class)
    {5, 8, 10, 0, 3},           # S2 F pentatonic minor (magnitude-twin complement)
    {5, 7, 8, 10, 0, 2, 3},     # S3 F dorian (raised 6th)
    {5, 7, 8, 10, 0, 1, 4},     # S4 F harmonic minor (raised 7th)
    {5, 8, 10, 0, 3},           # S5 F pentatonic minor (return)
    {5, 7, 8, 10, 0, 1, 3},     # S6 F aeolian (recapitulation)
]

# tension curve (Fourier distance to the tonic aeolian set) -> register/density
BASE_SET = {5, 7, 8, 10, 0, 1, 3}
TENSIONS = [fourier_distance(p, BASE_SET) for p in SECTION_POOLS]
MAG_PROFILES = [magnitude_profile(list(sorted(p))) for p in SECTION_POOLS]
PHASE_PROFILES = [phase_profile(list(sorted(p))) for p in SECTION_POOLS]


# ============================================================================
# Phase 1: raw draft generation (unquantized, single voice)
# ============================================================================
def generate_raw_section(pc_pool, n_bars, register, rng):
    """Emit raw RawNotes from a pc-pool, unquantized onset + pitch index."""
    lo, hi = register
    pcs = sorted(pc_pool)
    raw = []
    for bar in range(n_bars):
        n_events = rng.randint(5, 9)
        for _ in range(n_events):
            onset = bar * BAR + rng.uniform(0, BAR)     # unquantized onset
            pc = pcs[rng.randrange(len(pcs))]
            midi = lo + ((pc - (lo % 12)) % 12)
            while midi < lo:
                midi += 12
            frac = midi + rng.uniform(-0.9, 0.9)         # fractional pitch jitter
            pitch_index = (frac - lo) / (hi - lo)
            raw.append(RawNote(pitch_index=pitch_index, onset=onset,
                               velocity=rng.randint(72, 100)))
    return raw


def raw_to_events(raw, register):
    """Phase-1 projection: RawNote -> MusicEvent with unquantized pitch/onset.

    pitch_index -> an int MIDI pitch (rounded, NOT snapped to scale), onset ->
    an int tick (rounded, NOT grid-locked). This preserves the raw character.
    """
    lo, hi = register
    evs = []
    for r in raw:
        pitch = int(round(lo + r.pitch_index * (hi - lo)))
        onset = int(round(r.onset))
        evs.append(MusicEvent(pitch, r.velocity, onset, onset + GRID))
    return evs


def _unit_from_events_local(events, section_len):
    unit = MusicUnit()
    for e in events:
        unit.add_event(e)
    unit.add_event(MusicEvent(0, 0, section_len, section_len))
    return unit


def re_lock_grid(unit, grid=120, section_len=None):
    """Final grid re-lock (CRITICAL RHYTHM-GRID SYNC).

    ``realize()`` clamps a grid-locked onset that lands exactly on the section
    seam to ``section_len - 1``, which is 1 tick OFF the 16th grid (120). This
    re-quantizes every audible onset back onto the grid (nearest multiple of
    ``grid``) and re-dedups, so the perfect render is truly 0 off-grid.
    """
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


def export_phase1(all_raw, register):
    """Export the raw single-voice draft as phase1.mid (zero-drift gate)."""
    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=1, num_sections=len(SECTION_NAMES))
    composer.add_voice("RawLead", program=_instr_by_name("violin").midi_program,
                       channel=0)
    for s, name in enumerate(SECTION_NAMES):
        composer.add_section(name, bars=BARS_PER[s])
    for s, name in enumerate(SECTION_NAMES):
        raw = all_raw[s]
        evs = raw_to_events(raw, register)
        section_len = BARS_PER[s] * BAR
        unit = MusicUnit()
        for e in evs:
            e.start_tick = max(0, min(e.start_tick, section_len - 1))
            e.end_tick = min(e.end_tick, section_len)
            unit.add_event(e)
        unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("RawLead", name, unit)
    ok, msg = composer.validate()
    assert ok, f"phase1 validate failed: {msg}"
    path = MIDI_DIR / f"{PROJECT}-phase1.mid"
    composer.to_midi(str(path))
    return path


# ============================================================================
# Phase 2: rules post-processing + full texture
# ============================================================================
def build_phase2(all_raw):
    from workflows.harmony_method import (
        harmonizer_plan, voice_harmonizer,
    )

    # resolve instrument programs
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
    for s, name in enumerate(SECTION_NAMES):
        composer.add_section(name, bars=BARS_PER[s])

    # full harmony plan (F minor, chordarp -> functional template walk)
    full_plan = harmonizer_plan(
        HARMONIZER, KEY, SECTION_NAMES, BARS_PER, style=STYLE, seed=SEED)
    hv = voice_harmonizer(HARMONIZER)

    # voice registers (role-appropriate)
    REG_LEAD = (60, 84)     # violin sweet spot
    REG_HARM = (48, 72)     # string ensemble
    REG_BASS = (36, 55)     # cello
    REG_ARP = (48, 84)      # harp

    bar_offset = 0
    for s, name in enumerate(SECTION_NAMES):
        section_bars = BARS_PER[s]
        section_len = section_bars * BAR
        plan_slice = full_plan.slice(bar_offset, section_bars)
        from workflows.cell_engine import CellContext

        def make_ctx(reg):
            return CellContext(
                key=KEY, pattern=PATTERN, chord_tones=tuple(
                    plan_slice.chord_at(0).chord_tones()),
                register=reg, density=1.0,
                root_midi=plan_slice.chord_at(0).root_midi,
                section_bars=section_bars, section_len=section_len,
                bar_ticks=BAR, seed=SEED, style=STYLE,
                harmony_plan=plan_slice,
                voice_idx=0, instrument_name="violin",
            )

        # --- Lead: realize the phase-1 raw notes (snap + grid + vary) ------
        lead_ctx = make_ctx(REG_LEAD)
        vseed = (SEED * 1009 + s)
        lead_unit = realize(
            all_raw[s], lead_ctx, "lead", grid=GRID, scale_pcs=SCALE_PCS,
            variation="style", method_id=METHOD_ID, variation_seed=vseed)
        lead_unit = re_lock_grid(lead_unit, grid=GRID, section_len=section_len)
        composer.fill_voice_section("Lead", name, lead_unit)

        # --- Harmony: voiced by the chordarp harmonizer --------------------
        harm_events = hv.voice(plan_slice, key=KEY, seed=SEED, lead=None)
        harm_unit = MusicUnit()
        for e in harm_events:
            e.start_tick = max(0, min(e.start_tick, section_len - 1))
            e.end_tick = min(e.end_tick, section_len)
            harm_unit.add_event(e)
        harm_unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("Harmony", name, harm_unit)

        # --- Bass: root + fifth walk on chord changes ----------------------
        bass_evs = []
        for b in range(section_bars):
            ch = plan_slice.chord_at(b)
            root = ch.root_midi
            while root > REG_BASS[1]:
                root -= 12
            base = b * BAR
            fifth = ch.chord_tones()[2] if len(ch.chord_tones()) > 2 else root + 7
            while fifth > REG_BASS[1]:
                fifth -= 12
            bass_evs.append(MusicEvent(root, 92, base, base + 900))
            bass_evs.append(MusicEvent(fifth, 84, base + 960, base + 960 + 700))
        bass_unit = MusicUnit()
        for e in bass_evs:
            bass_unit.add_event(e)
        bass_unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("Bass", name, bass_unit)

        # --- Arp: 16th-note arpeggio of chord tones (harp) ------------------
        arp_evs = []
        seen_arp = set()
        for b in range(section_bars):
            ch = plan_slice.chord_at(b)
            tones = list(ch.chord_tones())
            base = b * BAR
            for i in range(16):
                note = tones[i % len(tones)]
                while note < REG_ARP[0]:
                    note += 12
                while note > REG_ARP[1]:
                    note -= 12
                st = base + i * 120
                arp_evs.append(MusicEvent(note, 68, st, st + 120))
        arp_unit = MusicUnit()
        for e in arp_evs:
            arp_unit.add_event(e)
        arp_unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("Arp", name, arp_unit)

        # --- Drums: sparse classical percussion (timpani-ish) --------------
        drum_evs = []
        for b in range(section_bars):
            base = b * BAR
            drum_evs.append(MusicEvent(36, 70, base, base + 240))       # soft kick
            drum_evs.append(MusicEvent(41, 60, base + 960, base + 960 + 240))  # low tom
        drum_unit = MusicUnit()
        for e in drum_evs:
            drum_unit.add_event(e)
        drum_unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("Drums", name, drum_unit)

        bar_offset += section_bars

    return composer, full_plan


# ============================================================================
# Render + master
# ============================================================================
def render_and_master(midi_path, out_name):
    """FluidSynth WAV -> master to GENRE_LUFS -> Opus OGG."""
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
    # silence ratio + per-second RMS profile
    mono = np.mean(audio, axis=1) if audio.ndim > 1 else audio
    silent = float(np.sum(np.abs(mono) < 0.001) / len(mono))
    rms_per_sec = []
    for i in range(0, len(mono) - sr, sr):
        seg = mono[i:i + sr]
        rms_per_sec.append(float(np.sqrt(np.mean(seg ** 2))))
    return {
        "wav_bytes": wav.stat().st_size,
        "ogg_bytes": ogg.stat().st_size,
        "lufs": rep["integrated_lufs"],
        "dbtp": rep["true_peak_db"],
        "silence_ratio": silent,
        "rms_per_sec": rms_per_sec,
        "target_lufs": target,
    }


# ============================================================================
# Audits
# ============================================================================
def grid_audit(midi_path):
    import mido
    mid = mido.MidiFile(str(midi_path))
    off_16, off_8, total = 0, 0, 0
    for track in mid.tracks:
        t = 0
        for m in track:
            t += m.time
            if m.type == "note_on" and m.velocity > 0:
                total += 1
                if t % 120 != 0:
                    off_16 += 1
                if t % 240 != 0:
                    off_8 += 1
    return {"off_16": off_16, "off_8": off_8, "total": total}


def zero_drift_audit(midi_path):
    import mido
    mid = mido.MidiFile(str(midi_path))
    lengths = {}
    for i, track in enumerate(mid.tracks[1:]):
        t = 0
        mx = 0
        for m in track:
            t += m.time
            if m.type == "note_off" or (m.type == "note_on" and m.velocity == 0):
                mx = max(mx, t)
        lengths[i] = mx
    vals = set(lengths.values())
    return {"track_max_ticks": lengths, "distinct_lengths": len(vals)}


def harmony_audit(midi_path, chord_pcs_by_bar):
    import mido
    mid = mido.MidiFile(str(midi_path))
    results = {}
    for i, track in enumerate(mid.tracks[1:]):
        # resolve this track's channel (drums = 9, lead = 0)
        ch = None
        for m in track:
            if getattr(m, "channel", None) is not None and m.type == "note_on":
                ch = m.channel
                break
        notes = []
        t = 0
        for m in track:
            t += m.time
            if getattr(m, "channel", None) == 9 or m.type == "program_change":
                continue
            if m.type == "note_on" and m.velocity > 0:
                notes.append({"pitch": m.note, "start_tick": t, "end_tick": t + 240})
        pitched = [n for n in notes if n["pitch"] > 0]
        if not pitched:
            results[f"track{i+1}"] = {"audible": 0, "passes": True}
            continue
        # Lead (channel 0) is a VARIED voice -> audit in-scale-only (the
        # counterline contract: re-timing moves in-scale notes onto strong
        # beats, so the in-chord half of the strong check is snap-stage only).
        if ch == 0:
            r = audit_voice(pitched, SCALE_PCS, chord_pcs_by_bar=None,
                            strong_grid=(0, 960), bar_ticks=BAR, grid=240)
        else:
            r = audit_voice(pitched, SCALE_PCS, chord_pcs_by_bar=chord_pcs_by_bar,
                            strong_grid=(0, 960), bar_ticks=BAR, grid=240)
        results[f"track{i+1}"] = {
            "audible": r.audible, "passes": r.passes, "channel": ch,
            "mode": "in-scale-only" if ch == 0 else "in-chord",
            "untagged_out_of_scale": r.untagged_out_of_scale,
            "tagged_non_resolving": r.tagged_non_resolving,
            "strong_violations": r.strong_violations,
        }
    return results


# ============================================================================
# Main
# ============================================================================
def main():
    print("=== PCFSC Fourier trajectory ===")
    for s, (pool, mag, ten) in enumerate(zip(SECTION_POOLS, MAG_PROFILES, TENSIONS)):
        print(f"S{s+1} pool={sorted(pool)} |f|(k=1,3,5)="
              f"{[round(x,3) for x in (mag[1], mag[3], mag[5])]} tension={ten:.4f}")

    # --- Phase 1: raw generation ---
    print("\n=== Phase 1: raw draft ===")
    all_raw = []
    for s, name in enumerate(SECTION_NAMES):
        reg = (60, 84)
        raw = generate_raw_section(SECTION_POOLS[s], BARS_PER[s], reg, rng)
        all_raw.append(raw)
        print(f"  {name}: {len(raw)} raw notes")
    phase1_midi = export_phase1(all_raw, (60, 84))
    print(f"  phase1.mid -> {phase1_midi.name}")

    # --- Phase 2: rules post-processing ---
    print("\n=== Phase 2: rules post-processing ===")
    composer, full_plan = build_phase2(all_raw)

    # dual export (perfect + humanized)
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

    # --- chord pcs by bar (for harmony audit) ---
    chord_pcs_by_bar = {}
    for b, ch in enumerate(full_plan.chords):
        chord_pcs_by_bar[b] = tuple(set(t % 12 for t in ch.chord_tones()))

    # --- audits ---
    print("\n=== Audits ===")
    grid_perfect = grid_audit(perfect_path)
    grid_humanized = grid_audit(humanized_path)
    print(f"  perfect grid:   off16={grid_perfect['off_16']} "
          f"off8={grid_perfect['off_8']}/{grid_perfect['total']}")
    print(f"  humanized grid: off16={grid_humanized['off_16']} "
          f"off8={grid_humanized['off_8']}/{grid_humanized['total']}")
    drift = zero_drift_audit(perfect_path)
    print(f"  zero-drift: distinct track lengths = {drift['distinct_lengths']}")
    harm = harmony_audit(perfect_path, chord_pcs_by_bar)
    for t, r in harm.items():
        if r.get("audible", 0) == 0:
            continue
        status = "PASS" if r["passes"] else "FAIL"
        print(f"  harmony {t}: {status} untagged={r['untagged_out_of_scale']} "
              f"nonres={r['tagged_non_resolving']} strong={r['strong_violations']}")

    # --- render + master all three ---
    print("\n=== Render + master ===")
    renders = {}
    for midi, out in [(phase1_midi, f"{PROJECT}-phase1"),
                      (perfect_path, f"{PROJECT}-perfect"),
                      (humanized_path, f"{PROJECT}-humanized")]:
        rep = render_and_master(midi, out)
        renders[out] = rep
        print(f"  {out}: LUFS={rep['lufs']:.2f} dBTP={rep['dbtp']:.2f} "
              f"silence={rep['silence_ratio']*100:.1f}%")

    # --- provenance sidecars ---
    provenance_meta = {
        "style": STYLE, "method_id": METHOD_ID, "method": METHOD_NAME,
        "layer": LAYER, "paradigm": PARADIGM, "key": KEY, "bpm": BPM,
        "form": FORM, "harmonizer": HARMONIZER,
        "compose_order": COMPOSE_ORDER, "seed": SEED,
    }
    for midi in (phase1_midi, perfect_path, humanized_path):
        write_provenance(
            artifact_path=str(midi),
            classification="ai-generated",
            generator=f"musicom PCFSC (method {METHOD_ID})",
            sources=[f"methods_db:{METHOD_ID}", f"style_registry:{STYLE}"],
            parameters=provenance_meta,
        )

    # --- summary.json ---
    summary = {
        "project": PROJECT, "style": STYLE, "method_id": METHOD_ID,
        "method": METHOD_NAME, "layer": LAYER, "key": KEY, "bpm": BPM,
        "form": FORM, "harmonizer": HARMONIZER, "seed": SEED,
        "hz_seed": HZ_SEED,
        "scale_pcs": SCALE_PCS,
        "section_pools": [sorted(p) for p in SECTION_POOLS],
        "tensions": TENSIONS,
        "grid_perfect": grid_perfect,
        "grid_humanized": grid_humanized,
        "zero_drift": drift,
        "harmony_audit": harm,
        "humanize": hz,
        "renders": {k: {kk: vv for kk, vv in v.items() if kk != "rms_per_sec"}
                    for k, v in renders.items()},
    }
    (ANALYSIS_DIR / "summary.json").write_text(json.dumps(summary, indent=2,
                                                          default=str))

    # --- params.json ---
    (BASE / "params.json").write_text(json.dumps({
        "project": PROJECT, "proj_num": 344, "style": STYLE,
        "method_id": METHOD_ID, "layer": LAYER, "form": FORM, "key": KEY,
        "bpm": BPM, "harmonizer": HARMONIZER, "compose_order": COMPOSE_ORDER,
        "seed": SEED, "sections": list(zip(SECTION_NAMES, BARS_PER)),
        "voices": VOICES,
    }, indent=2))

    # --- grid visualization ---
    viz_lines = ["# Grid visualization — 344 classical PCFSC",
                 "Pitch-class Fourier trajectory, F natural minor.",
                 ""]
    for s, (name, pool) in enumerate(zip(SECTION_NAMES, SECTION_POOLS)):
        bar_row = "".join("█" if (i % 4) == 0 else "░" for i in range(16))
        viz_lines.append(f"{name}: pool={sorted(pool)}  16th-grid: {bar_row}")
    (ANALYSIS_DIR / "grid_visualization.txt").write_text("\n".join(viz_lines))

    print("\n=== DONE ===")
    return summary


if __name__ == "__main__":
    main()
