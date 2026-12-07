#!/usr/bin/env python3
"""Check GM37 in FluidR3."""
import sys
sys.path.insert(0, "/opt/data/repos/musicom")
from sound.render.fluidsynth import discover_soundfont
from sound.render.fluidsynth import FluidSynthRenderer
import subprocess, tempfile, os

sf2 = discover_soundfont()
print(f"SoundFont: {sf2}")

# Get preset info
import mido
mid = mido.MidiFile(ticks_per_beat=480)
track = mido.MidiTrack()
track.append(mido.MetaMessage('set_tempo', tempo=500000))
track.append(mido.Message('program_change', program=37, channel=0))
track.append(mido.Message('note_on', note=60, velocity=80, channel=0, time=0))
track.append(mido.Message('note_off', note=60, velocity=0, channel=0, time=480))
mid.tracks.append(track)

tmp_mid = tempfile.mktemp(suffix='.mid')
mid.save(tmp_mid)
print(f"MIDI: {tmp_mid}")

tmp_wav = tempfile.mktemp(suffix='.wav')
fs_bin = "/opt/data/micromamba/envs/musicom/bin/fluidsynth"
result = subprocess.run(
    [fs_bin, "-ni", "-g", "1.2", "-F", tmp_wav, sf2, tmp_mid],
    capture_output=True, text=True
)
print(f"FluidSynth stdout: {result.stdout[:200]}")
print(f"FluidSynth stderr: {result.stderr[:200]}")
print(f"Return code: {result.returncode}")

wav_size = os.path.getsize(tmp_wav) if os.path.exists(tmp_wav) else 0
print(f"WAV size: {wav_size} bytes")

# Get the SF2 preset listing
result2 = subprocess.run(
    [fs_bin, "-ni", "-g", "1.0", "-F", "/dev/null", sf2, tmp_mid],
    capture_output=True, text=True
)
print(f"\nFluidSynth info (stderr): {result2.stderr[:500]}")

os.unlink(tmp_mid)
if os.path.exists(tmp_wav):
    os.unlink(tmp_wav)