#!/usr/bin/env python
"""Check GM 93 (Pad 6 metallic) in FluidR3 and pipeline."""
import os, sys, struct
sys.path.insert(0, "/opt/data/projects/Instruments")
from sound.render.fluidsynth import discover_soundfont

sf2 = discover_soundfont()
print(f"SoundFont: {sf2}")
print(f"Size: {os.path.getsize(sf2) / 1e6:.1f} MB")

# Read SF2 phdr chunk for preset names
data = open(sf2, "rb").read()
phdr_pos = data.find(b"phdr")
phdr_size = struct.unpack("<I", data[phdr_pos + 4:phdr_pos + 8])[0]
preset_names = {}
for i in range(phdr_size // 38):
    off = phdr_pos + 8 + i * 38
    name = data[off:off+20].split(b"\x00")[0].decode("latin1")
    preset_num, bank = struct.unpack("<HH", data[off + 20:off + 24])
    preset_names[(bank, preset_num)] = name

for pgm in [93, 94, 95, 96, 97, 98, 99, 100, 101, 102, 103]:
    sf2_name = preset_names.get((0, pgm), "MISSING")
    print(f"  GM {pgm:3d} -> SF2: {sf2_name!r}")

# Check the pipeline stem labels
from sound.render.pipeline import RenderPipeline
import inspect, re
src = inspect.getsource(RenderPipeline.render_stems)
m = re.search(r'GM_PROGRAMS = \[(.*?)\]', src, re.S)
labels = [x.strip().strip('"').strip("'") for x in m.group(1).split(',') if x.strip()]
for pgm in [93, 94, 95]:
    print(f"  Pipeline [{pgm}] = {labels[pgm]!r}")

# Quick fluidsynth test - render a C major chord with program 93
import subprocess, tempfile
from structures import MusicEvent, MusicUnit, UnitMatrix
from workflows.unitmatrix_composer import UnitMatrixComposer

comp = UnitMatrixComposer(bpm=120, ticks_per_beat=480, beats_per_bar=4)
comp.create_matrix(num_voices=1, num_sections=1)
comp.add_voice("Metallic", program=93, channel=0)
comp.add_section("A", bars=1)
BAR = 1920

# C4-E4-G4 chord sustained for 1 bar
u = MusicUnit()
for p in [60, 64, 67]:
    u.add_event(MusicEvent(p, 80, 0, BAR))
if u.len_ticks() < BAR:
    u.add_event(MusicEvent(0, 0, u.len_ticks(), BAR))
comp.set_unit(0, 0, u)

ok, msg = comp.validate()
print(f"Zero-drift: {ok} ({msg})")

midi_path = "/opt/data/projects/Instruments/_test/pgm93_test.mid"
comp.to_midi(midi_path)
print(f"MIDI: {midi_path} ({os.path.getsize(midi_path)} bytes)")

fluidsynth = "/opt/data/micromamba/envs/musicom/bin/fluidsynth"
wav = "/opt/data/projects/Instruments/_test/pgm93_test.wav"
r = subprocess.run([fluidsynth, "-ni", "-g", "1.2", "-F", wav, sf2, midi_path], capture_output=True)
if r.returncode == 0:
    print(f"WAV: {wav} ({os.path.getsize(wav)} bytes)")
else:
    print(f"FAILED: {r.stderr.decode()[-500:]}")