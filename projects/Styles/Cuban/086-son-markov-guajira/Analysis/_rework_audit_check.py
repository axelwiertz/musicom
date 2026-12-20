import mido, json, os

proj = '/opt/data/projects/Styles/Cuban/086-son-markov-guajira'
mid_path = os.path.join(proj, 'MIDI/086-son-markov-guajira.mid')
phase1_path = os.path.join(proj, 'MIDI/086-son-markov-guajira-phase1.mid')

mid = mido.MidiFile(mid_path)
print('== phase2 ==')
print('tracks (incl conductor):', len(mid.tracks))
print('tpb:', mid.ticks_per_beat)
track_lens = []
for i, t in enumerate(mid.tracks):
    total = sum(m.time for m in t)
    track_lens.append(total)
    notes = sum(1 for m in t if m.type == 'note_on' and m.velocity > 0)
    prog = [m.program for m in t if m.type == 'program_change']
    ch = set(m.channel for m in t if hasattr(m, 'channel') and m.type == 'note_on')
    print(f'  track {i}: len={total} notes={notes} program={prog} ch={sorted(ch)} name={t.name!r}')

print('voice track lens (tracks[1:]):', track_lens[1:])
print('all equal?', len(set(track_lens[1:])) == 1)

# grid audit: exclude ch9, check onset % 120 == 0 or % 240 == 0
off16 = []
off8 = []
total_onsets = 0
for i, t in enumerate(mid.tracks[1:]):
    if i == len(mid.tracks) - 2:  # not reliable; do per-channel below
        pass
# better: iterate all non-conductor tracks, exclude channel 9 notes
abs_tick = 0
channel9 = set()
for t in mid.tracks[1:]:
    abs_tick = 0
    for m in t:
        abs_tick += m.time
        if m.type == 'note_on' and m.velocity > 0:
            total_onsets += 1
            if m.channel == 9:
                channel9.add(m.note)
                continue
            if abs_tick % 120 != 0 and abs_tick % 240 != 0:
                off16.append((m.note, abs_tick))
print('total pitched onsets (excl ch9):', total_onsets, 'ch9 notes seen:', sorted(channel9))
print('off-grid (16th or 8th) count:', len(off16), 'sample:', off16[:10])

# phase1
p1 = mido.MidiFile(phase1_path)
print('== phase1 ==')
print('tracks:', len(p1.tracks), 'tpb:', p1.ticks_per_beat)
p1_lens = [sum(m.time for m in t) for t in p1.tracks]
print('phase1 track lens:', p1_lens, 'all equal?', len(set(p1_lens[1:])) == 1)

# index.html + provenance
print('index.html exists:', os.path.exists(os.path.join(proj, 'index.html')))
print('provenance phase2:', os.path.exists(os.path.join(proj, 'MIDI/086-son-markov-guajira.mid.provenance.json')))
print('provenance phase1:', os.path.exists(os.path.join(proj, 'MIDI/086-son-markov-guajira-phase1.mid.provenance.json')))
