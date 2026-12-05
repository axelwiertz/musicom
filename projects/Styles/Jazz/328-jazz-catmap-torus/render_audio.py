import os
import subprocess
import json

BASE = "/opt/data/projects/Styles/Jazz/328-jazz-catmap-torus"
MIDI_DIR = os.path.join(BASE, "MIDI")
AUDIO_DIR = os.path.join(BASE, "Audio")
SF = "/opt/data/micromamba/envs/musicom/share/soundfonts/FluidR3_GM.sf2"
FLUID = "/opt/data/micromamba/envs/musicom/bin/fluidsynth"

from sound.effects.mastering import master, target_for_style
from sound.utils.io import read_wav, write_wav

PROJECT = "328-jazz-catmap-torus"
STYLE = "jazz"
target = target_for_style(STYLE)

for label in ["phase1", "perfect", "humanized"]:
    midi = os.path.join(MIDI_DIR, f"{PROJECT}-{label}.mid")
    wav = os.path.join(AUDIO_DIR, f"{PROJECT}-{label}.wav")
    # 1. Render via FluidSynth
    cmd = [FLUID, "-ni", "-g", "1.2", "-F", wav, SF, midi]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"[{label}] fluidsynth FAILED:\n{r.stderr}")
        continue
    # 2. Master to jazz target
    audio, sr = read_wav(wav)
    mastered, rep = master(audio, target_lufs=target, ceiling_db=-1.0, sample_rate=sr)
    write_wav(wav, mastered, sr, normalize=False)
    print(f"[{label}] mastered: target={target} LUFS, integrated={rep['integrated_lufs']:.2f} LUFS, "
          f"true_peak={rep['true_peak_db']:.2f} dBTP, sr={sr}")
    # 3. Convert to OGG
    ogg = os.path.join(AUDIO_DIR, f"{PROJECT}-{label}.ogg")
    c = ["ffmpeg", "-y", "-i", wav, "-codec:a", "libopus",
         "-application", "voip", "-b:a", "48k", ogg]
    r2 = subprocess.run(c, capture_output=True, text=True)
    if r2.returncode != 0:
        print(f"[{label}] ffmpeg FAILED:\n{r2.stderr}")
        continue
    print(f"[{label}] OGG written: {ogg} ({os.path.getsize(ogg)} bytes)")

print("DONE rendering + mastering.")
