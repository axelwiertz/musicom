# -*- coding: utf-8 -*-
"""346 — Ragtime self-avoiding-walk composition (method 160, SAWC).

Two-phase: phase 1 = self-avoiding-walk raw melody (unquantized pitch/onset,
single voice) -> phase 2 = realization spine (snap + grid + vary) + abstract
harmoniser subset walk + full ragtime-band texture. Dual-version export
(perfect + humanized), mastered to genre loudness.

Style: ragtime | Key: C major | 120 BPM | 4 x Verse (8 bars) = 32 bars.
Method 160: Self-Avoiding Walk Composition (stochastic, concrete layer).
"""
from __future__ import annotations

import json
import os
import random
import subprocess
from pathlib import Path

import numpy as np

from structures import MusicEvent, MusicUnit
from workflows.unitmatrix_composer import UnitMatrixComposer
from workflows.humanize import export_dual
from workflows.realize_spine import realize
from workflows.method_contract import RawNote
from workflows.pitch_audit import audit_voice
from workflows.provenance import write_provenance
from workflows.harmony_plan import HarmonyPlan
from workflows.harmony_method import voice_harmonizer, compose_order_for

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
STYLE = "ragtime"
METHOD_ID = "160"
METHOD_NAME = "Self-Avoiding Walk Composition (SAWC)"
LAYER = "concrete"
PARADIGM = "Stochastic"
SIGNATURE = "self-avoiding lattice walk @ 8th/16th (syncopated, non-retracing pitch contour, pivot-on-trap)"
KEY = "C"
PATTERN = "major"
KEY_LABEL = "C major"
BPM = 120
FORM = "strophic"
SECTION_NAMES = ["Verse", "Verse", "Verse", "Verse"]
# Unique column labels: fill_voice_section matches sections BY NAME, so four
# identical "Verse" names would all resolve to column 0 and overwrite each
# other. The engine needs distinct names; the strophic layout (same 8-bar
# verse repeated) is preserved, only the labels are disambiguated.
SECTION_LABELS = ["Verse1", "Verse2", "Verse3", "Verse4"]
BARS_PER = [8, 8, 8, 8]                  # 4 sections x 8 bars = 32 bars
HARMONIZER = "abstract"
COMPOSE_ORDER = compose_order_for(HARMONIZER)   # "harmony-first"
SEED = 2026121523
HZ_SEED = int(SEED) & 0x7FFFFFFF

BAR = 1920
GRID = 120                               # 16th-note grid lock

# C major pitch classes
SCALE_PCS = [0, 2, 4, 5, 7, 9, 11]
ROOT_PC = 0

# ragtime band: honky-tonk lead, clarinet counter, piano pad, acoustic bass,
# banjo arp, brushed drum kit
VOICES = [
    ("Lead",    "honky_tonk"),
    ("Counter", "clarinet"),
    ("Pad",     "piano"),
    ("Bass",    "acoustic_bass"),
    ("Arp",     "banjo"),
    ("Drums",   "drum_kit"),
]

# per-section lead (density, register) — the syncopated rag arc
SECTION_PROFILE = [
    (0.45, (60, 84)),   # Verse 1  (statement)
    (0.60, (62, 88)),   # Verse 2  (lift)
    (0.72, (64, 90)),   # Verse 3  (peak syncopation)
    (0.45, (60, 84)),   # Verse 4  (resolve)
]

PROJECT = "346-ragtime-sawc"
BASE = Path("/opt/data/projects/Styles/Ragtime") / PROJECT
MIDI_DIR = BASE / "MIDI"
AUDIO_DIR = BASE / "Audio"
ANALYSIS_DIR = BASE / "Analysis"
SRC_DIR = BASE / "src"
for d in (MIDI_DIR, AUDIO_DIR, ANALYSIS_DIR, SRC_DIR):
    d.mkdir(parents=True, exist_ok=True)

rng = random.Random(SEED)


# ============================================================================
# Method 160: Self-Avoiding Walk Composition — raw phase-1 generator
# ============================================================================
def saw_raw(section_len, register, rng, density):
    """Self-avoiding walk on a pitch ladder (lattice axis = pitch height).

    Each step moves to a *never-recently-visited* pitch level, so the contour
    never retraces; when trapped (all neighbours visited) the walk pivots to a
    fresh site — the SAW's entropic-bottleneck signature. Level -> pitch_index
    in [0,1]; onset on the 8th grid with a syncopated off-beat 16th bias for
    the rag "ragged" feel.
    """
    N_LEVELS = 14
    visited = []
    y = rng.randint(N_LEVELS // 3, 2 * N_LEVELS // 3)
    visited.append(y)
    raw = []
    t = 0
    step = 240                                    # 8th-note walk
    while t < section_len - step:
        if rng.random() < density:
            off = rng.choice([0, 0, 120, 120, 360])   # mostly on/off 8th
            raw.append(RawNote(pitch_index=y / (N_LEVELS - 1),
                               onset=float(t + off),
                               velocity=rng.randint(72, 100)))
        cands = [dy for dy in (-2, -1, 1, 2)
                 if 0 <= y + dy < N_LEVELS and (y + dy) not in visited]
        if not cands:                              # trapped -> pivot (TENSE->TURN)
            free = [l for l in range(N_LEVELS) if l not in visited]
            if not free:
                visited = visited[max(0, len(visited) - N_LEVELS // 2):]
                free = [l for l in range(N_LEVELS) if l not in visited]
            y = rng.choice(free) if free else min(N_LEVELS - 1, max(0, y + rng.choice([-1, 1])))
        else:
            y += rng.choice(cands)
        visited.append(y)
        if len(visited) > N_LEVELS:
            visited = visited[-N_LEVELS:]
        t += step
    return raw


def raw_to_events(raw, register, section_len):
    lo, hi = register
    evs = []
    for r in raw:
        pitch = int(round(lo + r.pitch_index * (hi - lo)))
        onset = int(round(r.onset))
        evs.append(MusicEvent(pitch, r.velocity, onset,
                              min(onset + GRID, section_len)))
    return evs


def export_phase1(all_raw, all_reg):
    composer = UnitMatrixComposer(bpm=BPM, ticks_per_beat=480, beats_per_bar=4)
    composer.create_matrix(num_voices=1, num_sections=len(SECTION_NAMES))
    composer.add_voice("RawLead",
                       program=_instr_by_name("honky_tonk").midi_program,
                       channel=0)
    for s, name in enumerate(SECTION_LABELS):
        composer.add_section(name, bars=BARS_PER[s])
    for s, name in enumerate(SECTION_LABELS):
        section_len = BARS_PER[s] * BAR
        evs = raw_to_events(all_raw[s], all_reg[s], section_len)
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


def re_lock_grid(unit, grid=120, section_len=None):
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


# ============================================================================
# Phase 2: rules post-processing + ragtime-band texture
# ============================================================================
def build_phase2(all_raw, all_reg, full_plan, counter_raw, counter_reg):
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
    for s, name in enumerate(SECTION_LABELS):
        composer.add_section(name, bars=BARS_PER[s])

    hv = voice_harmonizer(HARMONIZER)

    REG_LEAD = (60, 84)
    REG_COUNTER = (55, 79)
    REG_BASS = (36, 55)
    REG_ARP = (60, 84)

    bar_offset = 0
    for s, name in enumerate(SECTION_LABELS):
        section_bars = BARS_PER[s]
        section_len = section_bars * BAR
        plan_slice = full_plan.slice(bar_offset, section_bars)
        from workflows.cell_engine import CellContext

        def make_ctx(reg, vidx, iname):
            return CellContext(
                key=KEY, pattern=PATTERN,
                chord_tones=tuple(plan_slice.chord_at(0).chord_tones()),
                register=reg, density=1.0,
                root_midi=plan_slice.chord_at(0).root_midi,
                section_bars=section_bars, section_len=section_len,
                bar_ticks=BAR, seed=SEED, style=STYLE,
                harmony_plan=plan_slice, voice_idx=vidx,
                instrument_name=iname,
            )

        # --- Lead: realize raw SAW notes (snap + grid + vary) --------------
        lead_ctx = make_ctx((60, 84), 0, "honky_tonk")
        vseed = (SEED * 1009 + s)
        lead_unit = realize(all_raw[s], lead_ctx, "lead", grid=GRID,
                            scale_pcs=SCALE_PCS, variation="style",
                            method_id=METHOD_ID, variation_seed=vseed)
        lead_unit = re_lock_grid(lead_unit, grid=GRID, section_len=section_len)
        composer.fill_voice_section("Lead", name, lead_unit)

        # --- Counter: realize a second SAW walk (varied counterline) --------
        c_ctx = make_ctx((55, 79), 1, "clarinet")
        cseed = (SEED * 1013 + s)
        counter_unit = realize(counter_raw[s], c_ctx, "counter", grid=GRID,
                               scale_pcs=SCALE_PCS, variation="style",
                               method_id=METHOD_ID, variation_seed=cseed)
        counter_unit = re_lock_grid(counter_unit, grid=GRID,
                                    section_len=section_len)
        composer.fill_voice_section("Counter", name, counter_unit)

        # --- Pad: harmoniser-voiced subset block (lifted mid register) ------
        pad_events = hv.voice(plan_slice, key=KEY, seed=SEED, lead=None)
        pad_unit = MusicUnit()
        for e in pad_events:
            e.start_tick = max(0, min(e.start_tick, section_len - 1))
            e.end_tick = min(e.end_tick, section_len)
            e.pitch += 12
            pad_unit.add_event(e)
        pad_unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("Pad", name, pad_unit)

        # --- Bass: "oom-pah" stride from the chord's actual tones ------------
        bass_evs = []
        for b in range(section_bars):
            ch = plan_slice.chord_at(b)
            tones = list(ch.chord_tones())
            lo_t = tones[0]                         # bass "oom"
            while lo_t < REG_BASS[0]:
                lo_t += 12
            while lo_t > REG_BASS[1]:
                lo_t -= 12
            hi_t = tones[-1]                        # fifth/third "pah"
            while hi_t < REG_BASS[0]:
                hi_t += 12
            while hi_t > REG_BASS[1]:
                hi_t -= 12
            base = b * BAR
            bass_evs.append(MusicEvent(lo_t, 96, base, base + 840))           # 1
            bass_evs.append(MusicEvent(hi_t, 80, base + 480, base + 480 + 440))  # & of 1
            bass_evs.append(MusicEvent(lo_t, 92, base + 960, base + 960 + 840))  # 3
            bass_evs.append(MusicEvent(hi_t, 78, base + 1440, base + 1440 + 440))  # & of 3
        bass_unit = MusicUnit()
        for e in bass_evs:
            e.end_tick = min(e.end_tick, section_len)
            bass_unit.add_event(e)
        bass_unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("Bass", name, bass_unit)

        # --- Arp/banjo: syncopated off-beat chord stabs ----------------------
        arp_evs = []
        for b in range(section_bars):
            ch = plan_slice.chord_at(b)
            tones = list(ch.chord_tones())
            base = b * BAR
            # ragtime "chuck" on the off-beat 8ths
            for i, off in enumerate([480, 1440]):
                note = tones[i % len(tones)]
                while note < REG_ARP[0]:
                    note += 12
                while note > REG_ARP[1]:
                    note -= 12
                arp_evs.append(MusicEvent(note, 62, base + off, base + off + 200))
        arp_unit = MusicUnit()
        for e in arp_evs:
            arp_unit.add_event(e)
        arp_unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("Arp", name, arp_unit)

        # --- Drums: brushed ragtime kit (light, no crash) -------------------
        drum_unit = MusicUnit()
        for e in _drum_section(s, section_bars):
            drum_unit.add_event(e)
        drum_unit.add_event(MusicEvent(0, 0, section_len, section_len))
        composer.fill_voice_section("Drums", name, drum_unit)

        bar_offset += section_bars

    return composer, full_plan


def _drum_section(s, section_bars):
    """Brushed rag kit: kick 1&3, snare-brush 2&4, closed-hat off-beats."""
    tiers = {0: "med", 1: "med", 2: "dense", 3: "med"}
    tier = tiers[s]
    evs = []
    for bar in range(section_bars):
        t0 = bar * BAR
        evs.append(MusicEvent(35, 82, t0, t0 + 110))                     # kick 1
        evs.append(MusicEvent(35, 76, t0 + 960, t0 + 960 + 110))         # kick 3
        if tier in ("med", "dense"):
            # brush snare on 2 & 4 (light)
            evs.append(MusicEvent(38, 60, t0 + 480, t0 + 560))
            evs.append(MusicEvent(38, 56, t0 + 1440, t0 + 1520))
        # closed hi-hat off-beat 8ths (the "skuffle")
        for k in (240, 720, 1200, 1680):
            evs.append(MusicEvent(42, 44, t0 + k, t0 + k + 70))
        if tier == "dense":
            # ride bell on beat 1
            evs.append(MusicEvent(53, 40, t0, t0 + 90))
    return evs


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
    return {
        "wav_bytes": wav.stat().st_size,
        "ogg_bytes": ogg.stat().st_size,
        "lufs": rep["integrated_lufs"],
        "dbtp": rep["true_peak_db"],
        "silence_ratio": silent,
        "target_lufs": target,
        "duration": float(len(mono) / sr),
    }


# ============================================================================
# Audits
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
    for i, track in enumerate(mid.tracks[1:]):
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
        if ch in (0, 1):
            r = audit_voice(pitched, SCALE_PCS, chord_pcs_by_bar=None,
                            strong_grid=(0, 960), bar_ticks=BAR, grid=240)
        else:
            r = audit_voice(pitched, SCALE_PCS, chord_pcs_by_bar=chord_pcs_by_bar,
                            strong_grid=(0, 960), bar_ticks=BAR, grid=240)
        results[f"track{i+1}"] = {
            "audible": r.audible, "passes": r.passes, "channel": ch,
            "mode": "in-scale-only" if ch in (0, 1) else "in-chord",
            "untagged_out_of_scale": r.untagged_out_of_scale,
            "tagged_non_resolving": r.tagged_non_resolving,
            "strong_violations": r.strong_violations,
        }
    return results


def main():
    n_bars = sum(BARS_PER)

    print("=== Phase 1: raw SAW draft ===")
    all_raw, all_reg = [], []
    counter_raw, counter_reg = [], []
    crng = random.Random(SEED + 777)
    for s, name in enumerate(SECTION_NAMES):
        dens, reg = SECTION_PROFILE[s]
        section_len = BARS_PER[s] * BAR
        raw = saw_raw(section_len, reg, rng, dens)
        all_raw.append(raw)
        all_reg.append(reg)
        c_raw = saw_raw(section_len, (55, 79), crng, dens * 0.55)
        counter_raw.append(c_raw)
        counter_reg.append((55, 79))
        print(f"  {name}: lead {len(raw)} raw, counter {len(c_raw)} raw, dens={dens}")
    phase1_midi = export_phase1(all_raw, all_reg)
    print(f"  phase1.mid -> {phase1_midi.name}")

    # --- full harmony plan (abstract subset walk) ---------------------------
    from workflows.harmony_method import harmonizer_plan
    full_plan = harmonizer_plan(HARMONIZER, KEY, SECTION_NAMES, BARS_PER,
                                style=STYLE, seed=SEED)

    print("\n=== Phase 2: rules post-processing ===")
    composer, full_plan = build_phase2(all_raw, all_reg, full_plan,
                                       counter_raw, counter_reg)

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
    print(f"  perfect grid:   off16={grid_perfect['off_16']}/{grid_perfect['total']}")
    print(f"  humanized grid: off16={grid_humanized['off_16']}/{grid_humanized['total']}")
    drift = zero_drift_audit(perfect_path)
    print(f"  zero-drift: distinct track lengths = {drift['distinct_lengths']}")
    harm = harmony_audit(perfect_path, chord_pcs_by_bar)
    for t, r in harm.items():
        if r.get("audible", 0) == 0:
            continue
        status = "PASS" if r["passes"] else "FAIL"
        print(f"  harmony {t}: {status} untagged={r['untagged_out_of_scale']} "
              f"nonres={r['tagged_non_resolving']} strong={r['strong_violations']}")

    # --- render + master all three ------------------------------------------
    print("\n=== Render + master ===")
    renders = {}
    for midi, out in [(phase1_midi, f"{PROJECT}-phase1"),
                      (perfect_path, f"{PROJECT}-perfect"),
                      (humanized_path, f"{PROJECT}-humanized")]:
        rep = render_and_master(midi, out)
        renders[out] = rep
        print(f"  {out}: LUFS={rep['lufs']:.2f} dBTP={rep['dbtp']:.2f} "
              f"silence={rep['silence_ratio']*100:.1f}% dur={rep['duration']:.1f}s")

    # --- provenance sidecars -------------------------------------------------
    provenance_meta = {
        "style": STYLE, "method_id": METHOD_ID, "method": METHOD_NAME,
        "layer": LAYER, "paradigm": PARADIGM, "key": KEY_LABEL, "bpm": BPM,
        "form": FORM, "harmonizer": HARMONIZER,
        "compose_order": COMPOSE_ORDER, "seed": SEED, "hz_seed": HZ_SEED,
        "signature": SIGNATURE,
    }
    for midi in (phase1_midi, perfect_path, humanized_path):
        write_provenance(
            artifact_path=str(midi),
            classification="ai-generated",
            generator=f"musicom SAWC (method {METHOD_ID})",
            sources=[f"methods_db:{METHOD_ID}", f"style_registry:{STYLE}"],
            parameters=provenance_meta,
        )

    # --- summary + params ----------------------------------------------------
    summary = {
        "project": PROJECT, "style": STYLE, "method_id": METHOD_ID,
        "method": METHOD_NAME, "layer": LAYER, "paradigm": PARADIGM,
        "signature": SIGNATURE, "key": KEY_LABEL, "bpm": BPM,
        "form": FORM, "harmonizer": HARMONIZER, "compose_order": COMPOSE_ORDER,
        "seed": SEED, "hz_seed": HZ_SEED,
        "bars": n_bars, "sections": list(zip(SECTION_NAMES, BARS_PER)),
        "scale_pcs": SCALE_PCS, "root_pc": ROOT_PC,
        "chord_progression_pcs": [sorted(set(c.chord_tones()) % None) if False else
                                  sorted(set(t % 12 for t in c.chord_tones()))
                                  for c in full_plan.chords],
        "voices": [v[0] for v in VOICES],
        "grid_perfect": grid_perfect, "grid_humanized": grid_humanized,
        "zero_drift": drift, "harmony_audit": harm, "humanize": hz,
        "renders": renders,
    }
    (ANALYSIS_DIR / "summary.json").write_text(
        json.dumps(summary, indent=2, default=str))
    (BASE / "params.json").write_text(json.dumps({
        "project": PROJECT, "proj_num": 346, "style": STYLE,
        "method_id": METHOD_ID, "layer": LAYER, "form": FORM, "key": KEY_LABEL,
        "bpm": BPM, "harmonizer": HARMONIZER, "compose_order": COMPOSE_ORDER,
        "seed": SEED, "sections": list(zip(SECTION_NAMES, BARS_PER)),
        "voices": VOICES, "signature": SIGNATURE,
    }, indent=2))

    # grid visualization (ASCII rhythm dna)
    viz = ["# Grid visualization — 346 ragtime SAWC",
           "C major, 120 BPM, Self-Avoiding Walk, 4 x Verse (8 bars).",
           ""]
    for s, name in enumerate(SECTION_NAMES):
        dens, reg = SECTION_PROFILE[s]
        on = max(1, int(16 * dens))
        row = "".join("█" if i < on else "░" for i in range(16))
        viz.append(f"{name:8s} dens={dens:.2f} reg={reg[0]}-{reg[1]}  16th: {row}")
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
        f"- **Project:** {PROJECT} (346)",
        f"- **Style:** {STYLE}",
        f"- **Method:** {METHOD_ID} — {METHOD_NAME} (Layer: **{LAYER}**, Paradigm: {PARADIGM})",
        f"- **Generative signature:** {SIGNATURE}",
        f"- **Form:** {FORM} — {len(SECTION_NAMES)} x {BARS_PER[0]} bars = {n_bars} bars",
        f"- **Harmoniser:** `{HARMONIZER}` (source: template / 12TET subset walk), compose_order={COMPOSE_ORDER}",
        f"- **Key:** {KEY_LABEL} | **BPM:** {BPM}",
        f"- **Seed:** {SEED} | **Hz seed:** {HZ_SEED}",
        "",
        "## Selection",
        "- Method 160 (SAWC) is a *concrete, stochastic* method: a self-avoiding",
        "  walk on a pitch-lattice whose contour never retraces, pivoting to a",
        "  fresh site when trapped. Not used in the last 7 days.",
        "- Form `strophic` (folk/chanson ragtime hint) — 4 verses, NOT verse-chorus.",
        "- Harmoniser `abstract` (12TET subset walk under a tension curve) — the",
        "  four harmonisers produce four textures; abstract = register-spread",
        "  subset block, distinct from last night's functional close-triad pad.",
        "",
        "## Voices (instrument registry)",
    ]
    for vname, iname in VOICES:
        inst = _instr_by_name(iname)
        lines.append(f"- **{vname}** — {inst.name} (program {inst.midi_program})"
                     f"{' [ch 9 drums]' if iname == 'drum_kit' else ''}")
    lines += [
        "",
        "## Chord progression (per-bar pitch-class sets)",
    ]
    for b, ch in enumerate(full_plan.chords):
        pcs = sorted(set(t % 12 for t in ch.chord_tones()))
        lines.append(f"- bar {b:2d}: {pcs}  (tones {sorted(ch.chord_tones())})")
    lines += [
        "",
        "## Verification",
        f"- **Grid (perfect):** off-16th = {grid_perfect['off_16']}/{grid_perfect['total']}",
        f"- **Grid (humanized):** off-16th = {grid_humanized['off_16']}/{grid_humanized['total']} (must be > 0)",
        f"- **Zero-drift:** distinct track lengths = {drift['distinct_lengths']} (must be 1)",
        f"- **Harmony audit (perfect):**",
    ]
    for t, r in harm.items():
        if r.get("audible", 0) == 0:
            continue
        stat = "PASS" if r["passes"] else "FAIL"
        lines.append(f"  - {t} [{r['mode']}]: {stat} "
                     f"untagged={r['untagged_out_of_scale']} "
                     f"nonres={r['tagged_non_resolving']} "
                     f"strong={r['strong_violations']}")
    lines += [
        f"- **Humanization:** seed={HZ_SEED}, profiles={hz}",
        "",
        "## Renders (mastered)",
    ]
    for out, rep in renders.items():
        lines.append(f"- {out}: LUFS={rep['lufs']:.2f} dBTP={rep['dbtp']:.2f} "
                     f"silence={rep['silence_ratio']*100:.1f}% dur={rep['duration']:.1f}s")
    lines += [
        "",
        "## Variation",
        "- Lead + counter routed through the realization spine with",
        "  `variation=\"style\"` (ragtime + method 160 -> pc-preserving",
        "  transpose/octave_displace, stochastic paradigm). Pitch-changing",
        "  transforms are explicit-only and were NOT auto-applied.",
        "",
        "## Files",
        "- MIDI/: `-phase1.mid`, `-perfect.mid`, `-humanized.mid` (+ provenance)",
        "- Audio/: `-phase1.ogg`, `-perfect.ogg`, `-humanized.ogg` (+ WAV)",
        "- Analysis/: `summary.json`, `grid_visualization.txt`",
    ]
    (BASE / "REPORT.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
