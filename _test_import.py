"""Quick import smoke test for new modules."""
import sys
sys.path.insert(0, '/opt/data/repos/musicom')

from sound.effects.multiband_spatial import MultibandSpatialProcessor
import numpy as np
p = MultibandSpatialProcessor(44100)
x = np.random.randn(4410, 2) * 0.3
y = p.process(x)
print(f'multiband_spatial: import OK, process OK, out shape={y.shape}, L RMS={np.sqrt(np.mean(y[:,0]**2)):.4f}')

from sound.effects.cycle_wavetable import CycleWavetable
t = np.linspace(0, 0.5, 22050)
saw = 0.5 * (2 * (t * 110 % 1) - 1)
wt = CycleWavetable(frame_len=128)
n = wt.build_from_signal(saw, normalize=True)
out = wt.scan(110.0, 1.0, 44100.0, scan_rate=1.0)
print(f'cycle_wavetable: import OK, {n} cycles, out RMS={np.sqrt(np.mean(out**2)):.4f}')

print('ALL IMPORT TESTS PASSED')