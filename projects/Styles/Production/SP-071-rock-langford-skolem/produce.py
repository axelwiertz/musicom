#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SP-071 Severance production pass: ZERO9-style gated reverb + dual-engine
delay + glitch chain + parallel band compression on 322-rock-langford-skolem.
Absolute-layer discipline: whole mix processed by the full severance chain.
"""

import os, sys, json, subprocess
import numpy as np
from pathlib import Path

SRC_WAV = os.environ.get(
    "SRC_WAV",
    "/opt/data/repos/musicom/projects/Styles/Production/SP-071-rock-langford-skolem/Audio/322-rock-langford-skolem-perfect-dry.wav",
)
SRC_MIDI = os.environ.get(
    "SRC_MIDI",
    "/opt/data/repos/musicom/projects/Styles/Rock/322-rock-langford-skolem/MIDI/322-rock-langford-skolem-perfect.mid",
)
OUT_DIR = Path(SRC_WAV).parent

def read_wav(path):
    import wave
    with wave.open(str(path), "rb") as wf:
        sr = wf.getframerate()
        nch = wf.getnchannels()
        nf = wf.getnframes()
        raw = wf.readframes(nf)
    audio = np.frombuffer(raw, dtype=np.int16).astype(np.float64) / 32768.0
    if nch > 1:
        audio = audio.reshape(-1, nch)
    return audio, sr

def write_wav(path, audio, sr):
    import wave
    audio = np.asarray(audio, dtype=np.float64)
    if audio.ndim == 1:
        audio = audio.reshape(-1, 1)
    nch = audio.shape[1]
    audio = np.clip(audio, -1.0, 1.0)
    audio_int16 = (audio * 32767.0).astype(np.int16)
    os.makedirs(os.path.dirname(str(path)), exist_ok=True)
    with wave.open(str(path), "wb") as wf:
        wf.setnchannels(nch)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(audio_int16.tobytes())

def extract_midi_triggers(midi_path, ticks_per_beat=480, bpm=120):
    """Extract note-on times (in seconds) from MIDI, excluding channel 9 drums."""
    import mido
    mid = mido.MidiFile(midi_path)
    ticks_per_beat_real = mid.ticks_per_beat or ticks_per_beat
    sec_per_tick = 60.0 / bpm / ticks_per_beat_real
    triggers = []
    for track in mid.tracks:
        abs_tick = 0
        for msg in track:
            abs_tick += msg.time
            if msg.type == 'note_on' and msg.velocity > 0 and msg.channel != 9:
                t_sec = abs_tick * sec_per_tick
                triggers.append(round(t_sec, 4))
    # Deduplicate and sort
    triggers = sorted(set(triggers))
    # Thin: keep max one trigger per 80ms
    thinned = []
    last = -1.0
    for t in triggers:
        if t - last >= 0.08:
            thinned.append(t)
            last = t
    return thinned

print("=== SP-071 Severance Production ===")

# 1. Read dry render
audio, sr = read_wav(SRC_WAV)
print(f"Dry render: {audio.shape}, sr={sr}, peak={np.max(np.abs(audio)):.4f}")
duration = len(audio) / sr
print(f"  Duration: {duration:.2f}s")

# Convert to mono for effects chain
if audio.ndim > 1 and audio.shape[1] > 1:
    mono = np.mean(audio[:, :2], axis=1)
else:
    mono = audio.ravel().copy()
print(f"Mono: {mono.shape}")

# 2. Extract MIDI triggers for gated reverb
triggers = extract_midi_triggers(SRC_MIDI, bpm=120)
print(f"MIDI note-on triggers: {len(triggers)} (first 10: {triggers[:10]})")

# 3. Apply severance effects chain
from sound.effects.severance import (
    GatedReverb, DualEngineDelay, RhythmicGlitchChain,
    ParallelBandCompressor, spectral_declash,
)

print("Applying GatedReverb...")
gr = GatedReverb(sample_rate=sr)
gr.declash = 0.35
gr.movement = 0.5
gr.tail_gain = 0.65
gated = gr.process(mono, triggers=triggers, gate_len=0.15, decay=0.62)
print(f"  Gated: peak={np.max(np.abs(gated)):.4f}, finite={np.all(np.isfinite(gated))}")

print("Applying DualEngineDelay...")
dd = DualEngineDelay(sample_rate=sr, max_delay=2.0)
delay_out = dd.process(gated, time_cont=0.15, time_gran=0.22,
                       pitch_cont=1.0, pitch_gran=1.0,
                       splice=4, feedback=0.30, routing="parallel",
                       grain_len=512)
delayed = (1.0 - 0.35) * gated + 0.35 * delay_out
print(f"  Delayed: peak={np.max(np.abs(delayed)):.4f}")

print("Applying RhythmicGlitchChain...")
gc = RhythmicGlitchChain(sample_rate=sr)
glitched = gc.process(delayed, bpm=120.0, steps=16)
processed = (1.0 - 0.15) * delayed + 0.15 * glitched
print(f"  Glitched: peak={np.max(np.abs(processed)):.4f}")

print("Applying Spectral Declash...")
declashed = spectral_declash(processed, sr, threshold_db=-6.0, ratio=3.0)
processed2 = (1.0 - 0.25) * processed + 0.25 * declashed
print(f"  Declashed: peak={np.max(np.abs(processed2)):.4f}")

print("Applying ParallelBandCompressor...")
pc = ParallelBandCompressor(sample_rate=sr)
compressed = pc.process(processed2, down_threshold_db=-18.0, down_ratio=4.0,
                         up_threshold_db=-42.0, up_amount=0.35, parallel_mix=0.5)
print(f"  Compressed: peak={np.max(np.abs(compressed)):.4f}")

# 4. Light mastering: normalize to -11 LUFS + limiter (faster than full master())
print("Mastering (LUFS normalize + limiter)...")
stereo = np.column_stack([compressed, compressed])

# Use the faster LUFS normalizer + limiter
from sound.effects.mastering import normalize_to_lufs, true_peak_limit

# normalize_to_lufs requires the audio + target
try:
    normalized, lufs_report = normalize_to_lufs(stereo, target_lufs=-11.0, sample_rate=sr)
except Exception as e:
    print(f"  normalize_to_lufs failed: {e}, using peak normalize")
    peak = np.max(np.abs(stereo))
    normalized = stereo * (0.89 / max(peak, 1e-9))
    lufs_report = {"integrated_lufs": "unknown", "input_lufs": "unknown"}

limited = true_peak_limit(normalized, ceiling_db=-1.0, sample_rate=sr)
print(f"  LUFS: {lufs_report.get('integrated_lufs', 'N/A')}, peak: {np.max(np.abs(limited)):.4f}")

mastered = limited

# 5. Silence analysis
mastered_mono = mastered[:, 0]
silent = float(np.sum(np.abs(mastered_mono) < 0.001) / len(mastered_mono))
print(f"  Silence ratio: {silent:.2%}")

seg_len = sr
rms_per_sec = []
for start in range(0, len(mastered_mono), seg_len):
    seg = mastered_mono[start:start+seg_len]
    rms_per_sec.append(float(np.sqrt(np.mean(seg**2))))
mid_gap_count = sum(1 for r in rms_per_sec[1:-1] if r < 0.01) if len(rms_per_sec) > 2 else 0
print(f"  Mid-track gaps (RMS < 0.01): {mid_gap_count} / {max(0, len(rms_per_sec)-2)}")

# 6. Write output WAV
PROJ = "SP-071-rock-langford-skolem"
out_wav = OUT_DIR / f"{PROJ}.wav"
write_wav(out_wav, mastered, sr)
print(f"Wrote: {out_wav} ({out_wav.stat().st_size} bytes)")

# 7. Convert to OGG
out_ogg = OUT_DIR / f"{PROJ}.ogg"
subprocess.run([
    "ffmpeg", "-y", "-i", str(out_wav),
    "-codec:a", "libopus", "-application", "voip", "-b:a", "48k",
    str(out_ogg)
], check=True, capture_output=True)
print(f"Wrote: {out_ogg} ({out_ogg.stat().st_size} bytes)")

# 8. Pitch verification
print("Pitch verification...")
win = int(0.5 * sr)
hop = int(0.25 * sr)
pitch_classes = []
last_fft = None
for start in range(0, len(mastered_mono) - win + 1, hop):
    seg = mastered_mono[start:start+win] * np.hanning(win)
    fft = np.abs(np.fft.rfft(seg))
    last_fft = fft
    freqs = np.fft.rfftfreq(win, 1.0/sr)
    band = (freqs >= 50) & (freqs <= 1000)
    if np.any(band):
        idx = np.argmax(fft[band])
        peak_freq = float(freqs[band][idx])
        if peak_freq > 0:
            midi = 69 + 12 * np.log2(peak_freq / 440.0)
            pitch_classes.append(round(midi) % 12)

pc_counts = {}
for pc in pitch_classes:
    pc_counts[pc] = pc_counts.get(pc, 0) + 1

e_major_pcs = {4, 6, 8, 9, 11, 1, 3}
in_key = sum(c for pc, c in pc_counts.items() if pc in e_major_pcs)
total = len(pitch_classes)
pct = 100.0 * in_key / max(1, total)
print(f"  Pitch frames: {total}, in E major: {in_key} ({pct:.1f}%)")
print(f"  PC histogram: {dict(sorted(pc_counts.items()))}")

# 9. Harmonic energy
if last_fft is not None:
    h_ratio = float(np.sum(last_fft[:16]**2) / max(np.sum(last_fft**2), 1e-12))
else:
    h_ratio = 0.0
print(f"  Harmonic energy ratio: {h_ratio:.3f}")

# 10. Provenance
import time as _time
prov = {
    "method": "SP-071",
    "description": "ZERO9-style severance: onset-gated reverb + dual-engine delay + rhythmic glitch chain + parallel band compression",
    "source_composition": "322-rock-langford-skolem",
    "source_midi": "322-rock-langford-skolem-perfect.mid",
    "style": "rock",
    "key": "E major",
    "bpm": 120,
    "target_lufs": -11.0,
    "integrated_lufs": lufs_report.get("integrated_lufs", "unknown"),
    "true_peak_db": round(float(np.max(np.abs(mastered))), 4) if mastered.size > 0 else 0,
    "silence_ratio": round(silent, 4),
    "duration_seconds": round(duration, 2),
    "sample_rate": sr,
    "pitch_frames_total": total,
    "pitch_frames_in_key": in_key,
    "pitch_frames_in_key_pct": round(pct, 1),
    "harmonic_energy_ratio": round(h_ratio, 4),
    "severance_params": {
        "gate_len": 0.15, "gate_decay": 0.62, "gate_declash": 0.35,
        "gate_movement": 0.5, "gate_tail_gain": 0.65,
        "delay_time_cont": 0.15, "delay_time_gran": 0.22,
        "delay_feedback": 0.30, "delay_routing": "parallel",
        "delay_blend": 0.35,
        "glitch_bpm": 120, "glitch_blend": 0.15,
        "declash_threshold_db": -6.0, "declash_ratio": 3.0,
        "declash_blend": 0.25,
        "comp_down_threshold_db": -18.0, "comp_down_ratio": 4.0,
        "comp_up_amount": 0.35, "comp_parallel_mix": 0.5,
    },
    "midi_triggers_count": len(triggers),
    "timestamp": _time.strftime("%Y-%m-%dT%H:%M:%S"),
}

prov_path = OUT_DIR / f"{PROJ}.provenance.json"
with open(prov_path, "w") as f:
    json.dump(prov, f, indent=2)
print(f"Provenance: {prov_path}")

print("\n=== DONE ===")
print(f"WAV: {out_wav} ({out_wav.stat().st_size} bytes)")
print(f"OGG: {out_ogg} ({out_ogg.stat().st_size} bytes)")
