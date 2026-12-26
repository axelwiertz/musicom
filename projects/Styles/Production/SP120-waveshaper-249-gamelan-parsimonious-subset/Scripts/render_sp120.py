# -*- coding: utf-8 -*-
"""SP-120 production driver — WaveShaperVoice absolute layer over
249-gamelan-parsimonious-subset.

Renders the *perfect* (grid-locked) source MIDI through the SP-120
Wavetable-Scan + Nonlinear Wave-Shaper voice, one voice-role per GM channel,
producing a full-mix WAV (mastered) + per-role stems + OGG.

Per the musicom contract: the source is already audited (preflight PASS).
"""
import json
import os
import time
import numpy as np
import mido

from sound.synthesis.waveshaper_voice import WaveShaperVoice, WAVESHAPERS
from sound.effects.mastering import master, target_for_style
from sound.utils.io import write_wav

SR = 44100
BPM = 108
TPB = 480
SPT = 60.0 / (BPM * TPB)          # seconds per tick
TAIL_SEC = 1.2

SRC = "/opt/data/repos/musicom/projects/Styles/Gamelan/249-gamelan-parsimonious-subset/MIDI/249-gamelan-parsimonious-subset-perfect.mid"
OUT = "/opt/data/repos/musicom/projects/Styles/Production/SP120-waveshaper-249-gamelan-parsimonious-subset"
AUDIO = os.path.join(OUT, "Audio")
MIDI_DIR = os.path.join(OUT, "MIDI")
ANALYSIS = os.path.join(OUT, "Analysis")

SEED = 120249
DRUM_FREQ = {35: 55.0, 36: 55.0, 37: 60.0, 38: 180.0, 40: 180.0,
             41: 130.0, 43: 140.0, 45: 150.0, 47: 120.0, 48: 110.0,
             50: 100.0, 42: 6000.0, 44: 6500.0, 46: 7000.0, 49: 8000.0,
             51: 9000.0}

ROLES = {
    0: dict(name="Balungan", kind="sine", shaper="cheby3", drive=1.3,
            base_gain=0.85, position=0.0, blend=0.42, spread_cents=6.0,
            release=0.20),
    1: dict(name="Gender", kind="saw", shaper="soft_clip", drive=1.0,
            base_gain=0.62, position=3.0, blend=0.60, spread_cents=10.0,
            release=0.22),
    2: dict(name="Kenong", kind="saw", shaper="tanh", drive=2.2,
            base_gain=0.60, position=9.0, blend=0.50, spread_cents=4.0,
            release=0.70),
    9: dict(name="Kendang", kind="noise", shaper="asym", drive=3.0,
            base_gain=0.55, position=0.0, blend=0.50, spread_cents=0.0,
            release=0.06),
}


def midi_freq(note):
    return 440.0 * (2.0 ** ((note - 69) / 12.0))


def read_notes(path):
    mid = mido.MidiFile(path)
    notes = {c: [] for c in ROLES}
    for tr in mid.tracks:
        ch = None
        for m in tr:
            if m.type == "program_change":
                ch = m.channel
        if ch is None or ch not in ROLES:
            continue
        t = 0
        active = {}
        for m in tr:
            t += m.time
            if m.type == "note_on" and m.velocity > 0 and m.note > 0:
                active[m.note] = (t, m.velocity)
            elif m.type == "note_off" or (m.type == "note_on" and m.velocity == 0):
                st = active.pop(m.note, None)
                if st is not None:
                    start_tick, vel = st
                    notes[ch].append((m.note, vel, start_tick * SPT,
                                      (t - start_tick) * SPT))
    return notes


def main():
    t0 = time.time()
    notes = read_notes(SRC)
    total_ticks = 61440
    total_sec = total_ticks * SPT + TAIL_SEC
    total_samples = int(total_sec * SR)

    voice = WaveShaperVoice(sample_rate=SR)

    stems = {}
    n_rendered = 0
    for ch, role in ROLES.items():
        wt = voice.build_wavetable(n_frames=16, wave_len=512,
                                   kind=role["kind"], seed=SEED + ch)
        stem = np.zeros((total_samples, 2), dtype=np.float64)
        for note, vel, st, dur in notes[ch]:
            if dur <= 0.0:
                continue
            if ch == 9:
                freq = DRUM_FREQ.get(note, midi_freq(note))
            else:
                freq = midi_freq(note)
            seg = voice.process(
                wt, freq=freq, dur_sec=dur, drive=role["drive"],
                shaper=role["shaper"], position=role["position"],
                blend=role["blend"], spread_cents=role["spread_cents"],
                gain=1.0)
            n = seg.shape[0]
            tt = np.arange(n) / SR
            env = np.minimum(tt / 0.008, 1.0) * np.exp(-tt / role["release"])
            g = role["base_gain"] * (0.3 + 0.7 * (vel / 127.0))
            seg = seg * env[:, None] * g
            s0 = int(round(st * SR))
            s1 = min(s0 + n, total_samples)
            if s1 > s0:
                stem[s0:s1] += seg[:s1 - s0]
            n_rendered += 1
        stems[ch] = stem
        print(f"ch{ch} {role['name']}: {len(notes[ch])} notes -> stem done "
              f"({time.time()-t0:.1f}s)")

    # full mix
    mix = np.zeros((total_samples, 2), dtype=np.float64)
    for stem in stems.values():
        mix += stem
    # safety normalize before master
    peak = np.max(np.abs(mix))
    if peak > 0:
        mix = mix / peak * 0.9

    print(f"rendered {n_rendered} notes in {time.time()-t0:.1f}s; mastering...")
    target = target_for_style("gamelan")
    mastered, rep = master(mix.astype(np.float32), target_lufs=target,
                           ceiling_db=-1.0, sample_rate=SR)
    print("master rep:", {k: round(rep[k], 3) for k in rep
                          if isinstance(rep[k], (int, float))})

    # write stems (per-role WAV, normalized independently)
    stem_paths = {}
    for ch, role in ROLES.items():
        p = os.path.join(AUDIO, f"stem_voice_ch{ch}_{role['name']}.wav")
        write_wav(p, stems[ch].astype(np.float32), SR, normalize=True)
        stem_paths[f"ch{ch}_{role['name']}"] = p

    mix_path = os.path.join(AUDIO, "SP120-waveshaper-249-gamelan-mix.wav")
    write_wav(mix_path, mastered, SR, normalize=False)

    # silence / RMS profile
    mono = np.mean(mastered, axis=1)
    silent = float(np.sum(np.abs(mono) < 0.001) / len(mono))
    rms_per_sec = []
    for i in range(0, len(mono) - SR, SR):
        rms_per_sec.append(float(np.sqrt(np.mean(mono[i:i+SR] ** 2))))
    n_gaps = sum(1 for r in rms_per_sec[2:-2] if r < 0.02 * (np.max(rms_per_sec) + 1e-9))

    # pitch verification (harmonic energy near D-pentatonic notes D E F# A B)
    PCS = {2, 4, 6, 9, 11}
    freqs = np.fft.rfftfreq(len(mono), 1 / SR)
    Y = np.abs(np.fft.rfft(mono))
    band_total = 0.0
    band_hit = 0.0
    for pc in PCS:
        for octave in range(2, 7):
            f0 = 440.0 * 2 ** ((pc + 12 * (octave - 5) - 9) / 12.0)
            for h in range(1, 4):
                f = f0 * h
                if f > SR / 2 or f < 40:
                    continue
                lo = np.argmin(np.abs(freqs - f * 0.97))
                hi = np.argmin(np.abs(freqs - f * 1.03))
                seg = Y[lo:hi+1]
                band_hit += float(np.sum(seg ** 2))
    band_total = float(np.sum(Y ** 2))
    harmonic_energy = band_hit / band_total if band_total > 0 else 0.0

    res = {
        "method": "SP-120",
        "source_midi": SRC,
        "n_notes_rendered": n_rendered,
        "sample_rate": SR,
        "total_sec": round(total_sec, 2),
        "target_lufs": target,
        "integrated_lufs": rep.get("integrated_lufs"),
        "true_peak_db": rep.get("true_peak_db"),
        "silence_ratio": round(silent, 4),
        "rms_per_sec": rms_per_sec[:8],
        "mid_track_gap_windows": n_gaps,
        "harmonic_energy_d_pentatonic": round(harmonic_energy, 4),
        "shapers": sorted(WAVESHAPERS),
        "stem_paths": stem_paths,
        "mix_path": mix_path,
        "elapsed_sec": round(time.time() - t0, 1),
    }
    with open(os.path.join(AUDIO, "render_result.json"), "w") as f:
        json.dump(res, f, indent=2)
    print(json.dumps(res, indent=2))
    return res


if __name__ == "__main__":
    main()
