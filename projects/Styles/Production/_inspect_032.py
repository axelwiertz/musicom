# -*- coding: utf-8 -*-
import mido
mf = mido.MidiFile('/opt/data/repos/musicom/projects/Styles/Experimental/032-lsystem-study/MIDI/lsystem_study.mid')
print('TPB', mf.ticks_per_beat, 'length', round(mf.length, 2), 's, tracks', len(mf.tracks))
for i, tr in enumerate(mf.tracks):
    pcs = set()
    chans = set()
    progs = set()
    n_on = 0
    t = 0
    mx = 0
    mn = None
    for m in tr:
        t += m.time
        if m.type == 'note_on' and m.velocity > 0:
            n_on += 1
            pcs.add(m.note % 12)
            chans.add(m.channel)
            mx = max(mx, t)
            mn = m.note if mn is None else min(mn, m.note)
        if m.type == 'program_change':
            progs.add(m.program)
    print('track%d: notes=%d chans=%s progs=%s end_tick=%d min_note=%s pcs=%s' %
          (i, n_on, sorted(chans), sorted(progs), mx, mn, sorted(pcs)))
