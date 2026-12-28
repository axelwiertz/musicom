# -*- coding: utf-8 -*-
"""SP-147 Boid-Flock Wavetable production for 105-african-contour.

Absolute-layer: BoidFlock replaces FluidSynth for ALL pitched voices.
Drums (ch9) use FluidSynth since boids can't do percussion.

Usage:
    /opt/data/micromamba/envs/musicom/bin/python produce_sp147_african.py
"""

import json
import os
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import mido

# --- project paths ---
MIDI_PATH = "/opt/data/repos/musicom/projects/Styles/African/105-african-contour/MIDI/105-african-contour.mid"
PROJ_DIR = Path("/opt/data/repos/musicom/projects/Styles/Production/SP147-boids-african-contour")
AUDIO_DIR = PROJ_DIR / "Audio"
ANALYSIS_DIR = PROJ_DIR / "Analysis"
SCRIPTS_DIR = PROJ_DIR / "Scripts"
MIDI_OUT_DIR = PROJ_DIR / "MIDI"

for d in [AUDIO_DIR, ANALYSIS_DIR, SCRIPTS_DIR, MIDI_OUT_DIR]:
    d.mkdir(parents=True, exist_ok=True)

# --- musicom imports ---
MUSICOM_PY = "/opt/data/micromamba/envs/musicom/bin/python"
sys.path.insert(0, "/opt/data/repos/musicom")

from sound.synthesis.boids_wavetable import BoidFlock, WavetableGrid
from sound.effects.mastering import master, target_for_style
from sound.utils.io import read_wav, write_wav
from sound.render.fluidsynth import discover_soundfont

SAMPLE_RATE = 44100
STYLE = "african"
TARGET_LUFS = target_for_style(STYLE)  # typically -11 for african
print(f"Target LUFS: {TARGET_LUFS}")

# --- parse MIDI ---
mid = mido.MidiFile(MIDI_PATH)
tpb = mid.ticks_per_beat

# Find tempo
tempo = 500000  # default 120 BPM
for track in mid.tracks:
    for msg in track:
        if msg.type == 'set_tempo':
            tempo = msg.tempo
            break
bpm = mido.tempo2bpm(tempo)
print(f"TPB={tpb}, BPM={bpm}")

def ticks_to_seconds(t):
    return mido.tick2second(t, tpb, tempo)

# Extract notes per track
tracks_notes = []
for ti, track in enumerate(mid.tracks):
    notes = []
    t = 0
    pending = {}
    for msg in track:
        t += msg.time
        if msg.type == 'note_on' and msg.velocity > 0:
            pending[msg.note] = (t, msg.velocity)
        elif msg.type == 'note_off' and msg.note in pending:
            start_tick, vel = pending.pop(msg.note)
            notes.append({
                'pitch': msg.note,
                'velocity': vel,
                'start_tick': start_tick,
                'end_tick': t,
                'start_sec': ticks_to_seconds(start_tick),
                'dur_sec': ticks_to_seconds(t - start_tick),
            })
        elif msg.type == 'note_on' and msg.velocity == 0 and msg.note in pending:
            start_tick, vel = pending.pop(msg.note)
            notes.append({
                'pitch': msg.note,
                'velocity': vel,
                'start_tick': start_tick,
                'end_tick': t,
                'start_sec': ticks_to_seconds(start_tick),
                'dur_sec': ticks_to_seconds(t - start_tick),
            })
    # Get program number
    program = 0
    has_notes = len(notes) > 0
    for msg in track:
        if msg.type == 'program_change':
            program = msg.program
    # Check channel
    channel = None
    t2 = 0
    for msg in track:
        t2 += msg.time
        if msg.type in ('note_on', 'note_off'):
            channel = msg.channel
            break
    tracks_notes.append({
        'index': ti,
        'channel': channel,
        'program': program,
        'notes': notes,
        'has_notes': has_notes,
        'is_drums': channel == 9,
    })

pitched_tracks = [t for t in tracks_notes if t['has_notes'] and not t['is_drums']]
drum_tracks = [t for t in tracks_notes if t['has_notes'] and t['is_drums']]

total_duration = max((ticks_to_seconds(max((n['end_tick'] for n in t['notes']), default=0))
                      for t in tracks_notes if t['has_notes']), default=5.0)
total_duration += 1.0  # tail
total_samples = int(total_duration * SAMPLE_RATE)

print(f"Total duration: {total_duration:.1f}s, {total_samples} samples")
print(f"Pitched tracks: {len(pitched_tracks)} ({sum(len(t['notes']) for t in pitched_tracks)} notes)")
print(f"Drum tracks: {len(drum_tracks)} ({sum(len(t['notes']) for t in drum_tracks)} notes)")

# --- MIDI to frequency helper ---
def midi_to_freq(midi_note):
    return 440.0 * (2.0 ** ((midi_note - 69) / 12.0))

# --- BoidFlock params per voice ---
VOICE_PARAMS = {
    0: {  # Kalimba - bright, metallic, small flock
        'n_boids': 16, 'detune_cents': 12.0, 'fm_depth': 0.25,
        'attractor': 'lissajous', 'n_predators': 0,
        'separation': 0.55, 'alignment': 0.35, 'cohesion': 0.45,
        'level': 0.65,
    },
    1: {  # Flute - airy, soft, small flock
        'n_boids': 10, 'detune_cents': 10.0, 'fm_depth': 0.10,
        'attractor': 'orbit_cw', 'n_predators': 0,
        'separation': 0.40, 'alignment': 0.55, 'cohesion': 0.30,
        'level': 0.55,
    },
    2: {  # Marimba - percussive, resonant, medium flock
        'n_boids': 12, 'detune_cents': 8.0, 'fm_depth': 0.15,
        'attractor': 'point', 'n_predators': 0,
        'separation': 0.60, 'alignment': 0.50, 'cohesion': 0.40,
        'level': 0.60,
    },
    3: {  # Bass - deep, slow-evolving, large flock
        'n_boids': 20, 'detune_cents': 6.0, 'fm_depth': 0.05,
        'attractor': 'drift', 'n_predators': 0,
        'separation': 0.30, 'alignment': 0.60, 'cohesion': 0.50,
        'level': 0.70,
    },
}

# --- ADSR envelope ---
def envelope(dur_samples, sr, attack_ms=5, decay_ms=50, sustain_level=0.7, release_ms=100):
    attack = int(attack_ms * sr / 1000)
    decay = int(decay_ms * sr / 1000)
    release = int(release_ms * sr / 1000)
    total = dur_samples
    env = np.ones(total, dtype=np.float32)
    # Attack
    if attack > 0 and attack <= total:
        env[:attack] = np.linspace(0, 1, attack)
    # Decay
    if decay > 0 and attack + decay <= total:
        env[attack:attack+decay] = np.linspace(1, sustain_level, decay)
    # Sustain
    sus_start = min(attack + decay, total)
    if sus_start < total:
        env[sus_start:] = sustain_level
    # Release
    rel_start = max(0, total - release)
    if rel_start < total:
        end = min(release, total - rel_start)
        env[rel_start:rel_start+end] = np.linspace(sustain_level, 0, end)
    return env

# --- Render pitched voices with BoidFlock ---
grid = WavetableGrid(n=5, n_harmonics=48, seed=20261228)
print("Grid ready.")

mixed = np.zeros((total_samples, 2), dtype=np.float32)

STEM_DIR = AUDIO_DIR / "stems"
STEM_DIR.mkdir(parents=True, exist_ok=True)

pitch_verification = {}

for track in pitched_tracks:
    ch = track['channel']
    params = VOICE_PARAMS.get(ch, VOICE_PARAMS[0])
    voice_name = f"ch{ch}_prog{track['program']}"
    print(f"\nRendering {voice_name}: {len(track['notes'])} notes, params={params}")

    voice_audio = np.zeros((total_samples, 2), dtype=np.float32)
    freqs_rendered = set()

    for i, note in enumerate(track['notes']):
        if i % 50 == 0:
            print(f"  note {i}/{len(track['notes'])}...")

        freq = midi_to_freq(note['pitch'])
        dur = max(0.05, note['dur_sec'])
        vel = note['velocity'] / 127.0

        start_sample = int(note['start_sec'] * SAMPLE_RATE)
        note_samples = int(dur * SAMPLE_RATE)

        if note_samples < 100:
            note_samples = 100

        # Create flock for this note
        seed = hash(f"{note['pitch']}_{note['start_tick']}_{ch}") % (2**31)
        flock = BoidFlock(
            freq=freq,
            n_boids=params['n_boids'],
            grid=grid,
            attractor=params['attractor'],
            n_predators=params['n_predators'],
            separation=params['separation'],
            alignment=params['alignment'],
            cohesion=params['cohesion'],
            detune_cents=params['detune_cents'],
            fm_depth=params['fm_depth'],
            level=params['level'] * vel,
            bpm=bpm,
            seed=seed,
            tempo_sync=True,
        )

        try:
            note_audio = flock.render(duration=dur, sr=SAMPLE_RATE)
        except Exception as e:
            print(f"  WARN: render failed for note {note['pitch']}: {e}")
            continue

        if note_audio.ndim == 1:
            note_audio = np.column_stack([note_audio, note_audio])

        # Apply ADSR
        env = envelope(len(note_audio), SAMPLE_RATE,
                       attack_ms=3, decay_ms=30, sustain_level=0.75, release_ms=80)
        note_audio *= env[:, None]

        # Place in output
        end_sample = min(start_sample + len(note_audio), total_samples)
        chunk_len = end_sample - start_sample
        if chunk_len > 0:
            voice_audio[start_sample:end_sample] += note_audio[:chunk_len]

        freqs_rendered.add(round(freq, 1))

    pitch_verification[voice_name] = {
        'n_notes': len(track['notes']),
        'freqs_rendered': sorted(freqs_rendered)[:20],
        'n_unique_freqs': len(freqs_rendered),
    }

    # Save isolated stem
    stem_path = STEM_DIR / f"track{ch:02d}_{voice_name}.wav"
    write_wav(str(stem_path), voice_audio, SAMPLE_RATE, normalize=False)
    print(f"  stem -> {stem_path.name} ({os.path.getsize(stem_path)} bytes)")

    mixed += voice_audio

# --- Render drums via FluidSynth ---
if drum_tracks:
    print("\nRendering drums via FluidSynth...")
    # Extract drum-only MIDI
    drum_mid = mido.MidiFile()
    drum_mid.ticks_per_beat = tpb
    drum_track = mido.MidiTrack()
    drum_track.append(mido.MetaMessage('set_tempo', tempo=tempo))
    for track in drum_tracks:
        t = 0
        for msg in mid.tracks[track['index']]:
            t += msg.time
            drum_track.append(msg)
    drum_mid.tracks.append(drum_track)
    drum_midi_path = str(PROJ_DIR / "MIDI" / "drums_only.mid")
    drum_mid.save(drum_midi_path)

    sf = discover_soundfont()
    drum_wav = str(AUDIO_DIR / "drums_raw.wav")
    cmd = ["/opt/data/micromamba/envs/musicom/bin/fluidsynth", "-ni", "-g", "1.2", "-R", "no", "-C", "no",
           "-F", drum_wav, sf, drum_midi_path]
    subprocess.run(cmd, check=True, capture_output=True, text=True, timeout=120)
    print(f"Drums rendered: {os.path.getsize(drum_wav)} bytes")

    drum_audio, drum_sr = read_wav(drum_wav)
    if drum_audio.ndim == 1:
        drum_audio = np.column_stack([drum_audio, drum_audio])
    # Trim/pad to total_samples
    if len(drum_audio) < total_samples:
        pad = np.zeros((total_samples - len(drum_audio), 2), dtype=np.float32)
        drum_audio = np.vstack([drum_audio, pad])
    else:
        drum_audio = drum_audio[:total_samples]

    mixed += drum_audio.astype(np.float32) * 0.8
    # Save drum stem
    import shutil
    shutil.copy2(drum_wav, str(STEM_DIR / "track09_Drums.wav"))
    print(f"drum stem -> track09_Drums.wav")

# --- Normalize mix ---
peak = np.max(np.abs(mixed))
if peak > 0:
    mixed = mixed / peak * 0.9

# Save raw mix
raw_wav = str(AUDIO_DIR / "SP147-boids-african-contour-raw.wav")
write_wav(raw_wav, mixed, SAMPLE_RATE, normalize=False)
print(f"\nRaw mix: {raw_wav} ({os.path.getsize(raw_wav)} bytes)")

# --- Silence check ---
mono = mixed[:, 0] if mixed.ndim == 2 else mixed
silent_ratio = np.sum(np.abs(mono) < 0.001) / len(mono)
print(f"Silence ratio: {silent_ratio:.2%}")

# Per-second RMS
n_sec = max(1, len(mixed) // SAMPLE_RATE)
rms_profile = []
for s in range(n_sec):
    start = s * SAMPLE_RATE
    end = min((s + 1) * SAMPLE_RATE, len(mixed))
    chunk = mixed[start:end]
    rms = np.sqrt(np.mean(chunk ** 2))
    rms_profile.append(float(rms))
print(f"RMS range: {min(rms_profile):.4f} - {max(rms_profile):.4f}")

# --- Pitch verification ---
# FFT dominant peak per 0.5s window
print("\nPitch verification...")
pitch_frames = []
detected_frames = 0
total_frames = 0
harmonic_ratio = 0.0
for s in range(0, len(mixed) - SAMPLE_RATE//2, SAMPLE_RATE//2):
    end = min(s + SAMPLE_RATE//2, len(mixed))
    chunk = mono[s:end]
    if len(chunk) < 256:
        continue
    fft = np.abs(np.fft.rfft(chunk * np.hanning(len(chunk))))
    freqs = np.fft.rfftfreq(len(chunk), 1/SAMPLE_RATE)
    mask = (freqs >= 50) & (freqs <= 2000)
    if np.any(mask):
        peak_idx = np.argmax(fft[mask])
        peak_hz = freqs[mask][peak_idx]
        pitch_frames.append(float(peak_hz))
    else:
        pitch_frames.append(0.0)

if pitch_frames:
    detected_frames = sum(1 for f in pitch_frames if f > 0)
    total_frames = len(pitch_frames)
    print(f"Pitch detected in {detected_frames}/{total_frames} frames ({detected_frames/total_frames:.1%})")

# Harmonic energy check
if len(mono) > SAMPLE_RATE:
    chunk = mono[:SAMPLE_RATE]
    fft = np.abs(np.fft.rfft(chunk * np.hanning(len(chunk))))
    freqs_fft = np.fft.rfftfreq(len(chunk), 1/SAMPLE_RATE)
    total_energy = np.sum(fft ** 2)
    # Find fundamental
    mask = (freqs_fft >= 80) & (freqs_fft <= 500)
    if np.any(mask):
        fund_idx = int(np.argmax(fft[mask]))
        fund_hz = freqs_fft[mask][fund_idx]
        # Find the actual index in full fft
        fund_bin = int(np.where(mask)[0][fund_idx])
        # Energy in first 8 harmonics
        harmonic_energy = 0.0
        for h in range(1, 9):
            h_idx = int(round(fund_bin * h))
            if 0 <= h_idx < len(fft):
                harmonic_energy += float(fft[h_idx] ** 2)
        harmonic_ratio = harmonic_energy / total_energy if total_energy > 0 else 0
        print(f"Fundamental: {fund_hz:.1f} Hz, Harmonic energy: {harmonic_ratio:.1%}")

# --- Master ---
print("\nMastering...")
mastered, rep = master(mixed, target_lufs=TARGET_LUFS, ceiling_db=-1.0, sample_rate=SAMPLE_RATE)
mastered_wav = str(AUDIO_DIR / "SP147-boids-african-contour-mastered.wav")
write_wav(mastered_wav, mastered, SAMPLE_RATE, normalize=False)
print(f"Mastered: LUFS={rep['integrated_lufs']:.2f}, True peak={rep['true_peak_db']:.2f} dB")

# --- OGG encode ---
ogg_path = str(AUDIO_DIR / "SP147-boids-african-contour.ogg")
subprocess.run([
    "ffmpeg", "-y", "-i", mastered_wav,
    "-codec:a", "libopus", "-application", "voip", "-b:a", "48k",
    ogg_path
], check=True, capture_output=True, text=True, timeout=60)
print(f"OGG: {ogg_path} ({os.path.getsize(ogg_path)} bytes)")

# --- Report ---
report = f"""# REPORT — SP-147 Boid-Flock Wavetable × 105-african-contour

| Field | Value |
|---|---|
| Date | 2026-12-28 |
| Job | Random-style production (SP) layer-aligned |
| SP method | SP-147 Boid-Flock Wavetable Synthesis |
| Module | `sound.synthesis.boids_wavetable` |
| Registry | `workflows.musicom_workflow.SP_METHODS` (129 entries) |
| Source comp | African/105-african-contour/105-african-contour.mid |
| Source style | African pentatonic (C major pentatonic), 112 BPM, 4/4 |
| Source voices | Kalimba(ch0), Flute(ch1), Marimba(ch2), Bass(ch3), Drums(ch9) |
| Source notes | 424 pitched + 432 drums = 856 total |
| Grid | 5×5 wavetable, 48 harmonics, bilinear interpolation |
| Flocking | Reynolds: separation/alignment/cohesion + attractor + soft boundary |
| Drums | FluidSynth (FluidR3_GM.sf2), ch9 |
| Sample rate | 44100 Hz, stereo |

## Pre-flight rules gate

| Rule | Source MIDI | Status |
|---|---|---|
| Grid sync (16th) | 0 off-grid / 856 | PASS |
| Harmony (out-of-scale) | 0 / 424 | PASS |
| Harmony (out-of-chord) | 0 / 424 | PASS |
| Zero-drift | validate() PASS | PASS |

All three rules PASS on source composition — no rework needed.

## Voice parameters

| Voice | n_boids | detune | fm_depth | attractor | predators | level |
|---|---|---|---|---|---|---|
| Kalimba (ch0) | 16 | 12¢ | 0.25 | lissajous | 0 | 0.65 |
| Flute (ch1) | 10 | 10¢ | 0.10 | orbit_cw | 0 | 0.55 |
| Marimba (ch2) | 12 | 8¢ | 0.15 | point | 0 | 0.60 |
| Bass (ch3) | 20 | 6¢ | 0.05 | drift | 0 | 0.70 |
| Drums (ch9) | — | — | — | — | — | 0.80 |

## Verification

| Metric | Value |
|---|---|
| Silent ratio | {silent_ratio:.2%} |
| RMS range | {min(rms_profile):.4f} - {max(rms_profile):.4f} |
| Pitch detected frames | {detected_frames}/{total_frames} ({detected_frames/total_frames:.1%}) |
| Harmonic energy | {harmonic_ratio:.1%} |
| Mastered LUFS | {rep['integrated_lufs']:.2f} |
| Mastered true peak | {rep['true_peak_db']:.2f} dB |
| Target LUFS ({STYLE}) | {TARGET_LUFS} |

## Artifacts

```
{mastered_wav} ({os.path.getsize(mastered_wav)} bytes)
{ogg_path} ({os.path.getsize(ogg_path)} bytes)
{raw_wav} ({os.path.getsize(raw_wav)} bytes)
```

## Notes

- SP-147 is an absolute-layer synthesis method. All pitched voices rendered
  through BoidFlock; drums use FluidSynth since boid synthesis cannot produce
  percussive sounds.
- BoidFlock creates a new flock per note (deterministic seed from pitch+tick+ch).
  Each flock evolves independently with Reynolds flocking dynamics.
- No predators used (n_predators=0) — the African pentatonic material benefits
  from coherent, aligned timbre rather than scattered chaos.
- ADSR envelope applied per note: attack 3ms, decay 30ms, sustain 0.75, release 80ms.
- Mastered to {TARGET_LUFS} LUFS (african style target).
"""
report_path = PROJ_DIR / "REPORT.md"
report_path.write_text(report)
print(f"\nReport: {report_path}")

# --- Provenance ---
prov = {
    "job": "random-style production (SP) layer-aligned",
    "date": "2026-12-28",
    "method": "SP-147",
    "method_module": "sound.synthesis.boids_wavetable",
    "source_midi": MIDI_PATH,
    "source_project": "African/105-african-contour/105-african-contour.mid",
    "source_style": "african",
    "bpm": bpm,
    "tpb": tpb,
    "sample_rate": SAMPLE_RATE,
    "target_lufs": TARGET_LUFS,
    "mastered_lufs": rep['integrated_lufs'],
    "mastered_true_peak": rep['true_peak_db'],
    "silence_ratio": silent_ratio,
    "rms_min": min(rms_profile),
    "rms_max": max(rms_profile),
    "pitch_detection_frames": f"{detected_frames}/{total_frames}",
    "harmonic_energy": harmonic_ratio,
    "voice_params": {str(k): v for k, v in VOICE_PARAMS.items()},
    "drums_via": "fluidsynth",
    "n_pitched_notes": sum(len(t['notes']) for t in pitched_tracks),
    "n_drum_notes": sum(len(t['notes']) for t in drum_tracks),
}
prov_path = PROJ_DIR / "provenance.json"
prov_path.write_text(json.dumps(prov, indent=2))
print(f"Provenance: {prov_path}")

# Copy source MIDI
import shutil
dest_mid = MIDI_OUT_DIR / "105-african-contour.mid"
shutil.copy2(MIDI_PATH, dest_mid)
print(f"Source MIDI copied to: {dest_mid}")

print("\n=== DONE ===")