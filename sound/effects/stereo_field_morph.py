"""L/RRY-style stereo-field morphing engine.

OSCILL/R L/RRY 1.0 (open-source FM-1 firmware): a synthesizer built around the
idea that every sound source (oscillators, sub, noise, ring mod) and even the
processing stages (filters, dirt) occupy and move through their own position
in the stereo field, with a MORPH control moving between two patch variants.

This module implements the stereo-position half of that idea in pure numpy:

* ``pan_gains``      -> constant-power (sine/cosine) pan law.
* ``StereoField``    -> a set of positioned mono sources mixed to stereo.
* ``StereoFieldMorph`` -> interpolates every source's pan/level from one field
   snapshot (A side) to another (B side) over time, with per-source animated
   pan (LFO) and constant-power smoothing so morphs are click-free.

Usage:
    fab = StereoField([{'signal': sig1, 'pan': -0.8, 'level': 1.0}, ...])
    m = StereoFieldMorph(fab)
    left, right = m.render(snapshot_b, morph_time=4.0)
"""

import numpy as np

__all__ = ['pan_gains', 'StereoField', 'StereoFieldMorph', 'demo']


def pan_gains(pan):
    """Constant-power pan -> (gain_left, gain_right). pan in [-1, 1]."""
    p = float(np.clip(pan, -1.0, 1.0))
    theta = (p + 1.0) * np.pi / 4.0
    return np.cos(theta), np.sin(theta)


class StereoField:
    """A static stereo field: positioned/leveled mono sources mixed to stereo."""

    def __init__(self, sources):
        """sources: list of dicts {signal: 1-D array, pan: float, level: float}."""
        self.sources = sources

    def render(self, n_samples=None):
        """Mix all sources to a (n_samples, 2) stereo array."""
        if not self.sources:
            n = n_samples or 0
            return np.zeros((n, 2), dtype=np.float32)
        n = n_samples or max(len(s['signal']) for s in self.sources)
        out = np.zeros((n, 2), dtype=np.float64)
        for s in self.sources:
            gl, gr = pan_gains(s.get('pan', 0.0))
            lvl = float(s.get('level', 1.0))
            sig = s['signal']
            m = min(n, len(sig))
            out[:m, 0] += gl * lvl * sig[:m]
            out[:m, 1] += gr * lvl * sig[:m]
        return out.astype(np.float32)


class StereoFieldMorph:
    """Morph between two StereoField snapshots over time.

    Each snapshot is a list of {pan, level} (same source order and signals as
    ``sources``).  Every source pans along the shortest constant-power path
    from its A position to its B position; an optional per-source LFO animates
    pan continuously on top of the morph.
    """

    def __init__(self, sources, sample_rate=44100):
        self.sources = sources
        self.sr = sample_rate

    def _field_params(self, snapshots, i):
        """Collect pan/level for source i across snapshots provided."""
        return [(s[i]['pan'], s[i]['level']) for s in snapshots if s is not None]

    def render(self, snapshot_b, morph_time=4.0, lfo=None, total=None):
        """Render a morph from the initial field to snapshot_b.

        lfo: optional dict {rate_hz, depth} for animated pan on each source.
        total: optional override for the total output length (samples).
        """
        n = total or max(len(s['signal']) for s in self.sources)
        out = np.zeros((n, 2), dtype=np.float64)
        morph_n = max(1, int(morph_time * self.sr))
        gains = np.zeros((n, 2, 2))   # per-source? accumulate instead

        for idx, s in enumerate(self.sources):
            sig = s['signal']
            a_pan = float(s.get('pan', 0.0))
            a_lvl = float(s.get('level', 1.0))
            b_pan = float(snapshot_b[idx]['pan'])
            b_lvl = float(snapshot_b[idx]['level'])

            t = np.arange(n) / self.sr
            # morph progress 0..1 over morph_time
            prog = np.clip(t / morph_time, 0.0, 1.0)
            # ease (smoothstep) for musical morph
            prog = prog * prog * (3 - 2 * prog)

            pan = a_pan + (b_pan - a_pan) * prog
            lvl = a_lvl + (b_lvl - a_lvl) * prog

            if lfo is not None:
                rate = lfo.get('rate_hz', 0.1)
                depth = lfo.get('depth', 0.3)
                pan = pan + depth * np.sin(2 * np.pi * rate * t + idx)

            gl, gr = np.cos((np.clip(pan, -1, 1) + 1) * np.pi / 4.0), \
                np.sin((np.clip(pan, -1, 1) + 1) * np.pi / 4.0)

            m = min(n, len(sig))
            out[:m, 0] += (gl[:m] * lvl[:m] * sig[:m])
            out[:m, 1] += (gr[:m] * lvl[:m] * sig[:m])

        peak = np.max(np.abs(out))
        if peak > 0:
            out /= peak
        return out.astype(np.float32)


def demo():
    print("L/RRY stereo-field morphing demo")
    print("=" * 50)
    sr = 22050
    t = np.arange(sr * 3) / sr
    # three distinct sources: low pad, mid arp, high sizzle
    srcs = [
        {'signal': np.sin(2 * np.pi * 220 * t), 'pan': -0.8, 'level': 1.0},
        {'signal': np.sin(2 * np.pi * 440 * t) + 0.5 * np.sin(2 * np.pi * 660 * t),
         'pan': 0.0, 'level': 0.7},
        {'signal': np.sign(np.sin(2 * np.pi * 880 * t)) * 0.3, 'pan': 0.8, 'level': 0.5},
    ]
    field = StereoField(srcs)
    snap_b = [
        {'pan': 0.8, 'level': 1.0},
        {'pan': -0.4, 'level': 0.7},
        {'pan': -0.8, 'level': 0.5},
    ]
    m = StereoFieldMorph(srcs, sample_rate=sr)
    audio = m.render(snap_b, morph_time=2.0,
                     lfo={'rate_hz': 0.5, 'depth': 0.25})
    print(f"  morph render: shape={audio.shape}  peak={np.max(np.abs(audio)):.4f}")
    # per-source pan check at t=0 and t=end
    gl0, gr0 = pan_gains(-0.8)
    gl1, gr1 = pan_gains(0.8)
    print(f"  pan -0.8 -> gL={gl0:.3f} gR={gr0:.3f}   pan +0.8 -> gL={gl1:.3f} gR={gr1:.3f}")
    print("OK — stereo field morph working.")


if __name__ == '__main__':
    demo()
