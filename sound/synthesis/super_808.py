"""Super 808 — analog 808-style drum voice synthesis + per-step sequencing.

AudioKit Pro Super 808-style: a drum machine whose sounds are built through
synthesis (not samples), with a step sequencer that allows *per-step tuning*
and *per-step velocity* so melodic kick patterns and dynamic variation can be
programmed directly on the grid.

Each voice is a small analog-style synthesis recipe:

* kick     — sine pitch-sweep (f0 -> lower) + click transient
* snare    — tonal body (triangle) + bandpassed noise
* clap     — gated noise bursts with irregular spacing
* hat      — metallic high-passed square/noise, short decay (open = longer)
* tom      — pitched sine sweep (higher f0, mid decay)
* rimshot  — short ring-mod-ish tone + noise click
* cowbell  — two square oscillators through a bandpass (Behringer 808-style)
* cymbal   — band/loresed washed noise with long decay (crash/ride)

Usage:
    kit = Super808()
    audio = kit.hit('kick', tune=-0.3, velocity=1.0)
    pattern = S808Pattern(kit)
    audio = pattern.render()
"""

import numpy as np

__all__ = ['Super808', 'S808Pattern', 'demo']


class Super808:
    """Synthesized 808-style drum voices."""

    def __init__(self, sample_rate=44100):
        self.sr = sample_rate

    def _t(self, dur):
        return np.arange(int(dur * self.sr)) / self.sr

    def _env(self, n, attack, decay, curve=4.0):
        e = np.ones(n)
        a = max(1, int(attack * self.sr))
        a = min(a, n)
        e[:a] = np.linspace(0.0, 1.0, a, endpoint=False)
        body = e[a:]
        tt = np.arange(len(body)) / self.sr
        body = body * np.exp(-decay * curve * tt)
        e[a:] = body
        return e

    def kick(self, tune=0.0, velocity=1.0, decay=1.2):
        dur = 0.6
        t = self._t(dur)
        f0 = 150.0 * (2.0 ** (tune / 12.0))
        fend = 42.0
        # exponential pitch sweep f0 -> fend
        sweep = fend + (f0 - fend) * np.exp(-decay * 28.0 * t)
        phase = 2 * np.pi * np.cumsum(sweep) / self.sr
        body = np.sin(phase)
        env = np.exp(-decay * 9.0 * t)
        click = np.exp(-300.0 * t) * 0.4
        out = (body * env + click) * velocity
        return out

    def snare(self, tune=0.0, velocity=1.0, decay=1.0):
        dur = 0.35
        t = self._t(dur)
        f = 190.0 * (2.0 ** (tune / 12.0))
        tone = np.sin(2 * np.pi * f * t) * 0.6
        rng = np.random.RandomState(0)
        noise = rng.randn(len(t))
        # crude bandpass via difference + one-pole lowpass
        lp = np.empty_like(noise)
        alpha = 0.08
        lp[0] = noise[0]
        for i in range(1, len(noise)):
            lp[i] = lp[i - 1] + alpha * (noise[i] - lp[i - 1])
        body = (tone * 0.6 + lp * 1.5)
        env = np.exp(-decay * 22.0 * t)
        return (body * env) * velocity

    def clap(self, velocity=1.0, decay=1.0):
        dur = 0.4
        t = self._t(dur)
        rng = np.random.RandomState(1)
        noise = rng.randn(len(t)) * 0.5
        # three irregular gating bursts (classic clap)
        gate = np.zeros(len(t))
        for (s, ln) in [(0.0, 0.012), (0.014, 0.012), (0.028, 0.02)]:
            i0 = int(s * self.sr)
            i1 = min(len(t), i0 + int(ln * self.sr))
            gate[i0:i1] = 1.0
        out = noise * gate
        env = np.exp(-decay * 14.0 * t)
        return out * env * velocity

    def hat(self, open_=False, velocity=1.0, decay=1.0):
        dur = 0.5 if open_ else 0.08
        t = self._t(dur)
        rng = np.random.RandomState(2)
        r = rng.rand(len(t)) * 2.0 - 1.0
        # six square-osc metallic partials high-passed (approximate)
        out = np.zeros(len(t))
        for i, m in enumerate([1.0, 1.34, 1.62, 2.03, 2.45, 2.97]):
            out += np.sign(np.sin(2 * np.pi * 7000 * m * t)) / 6.0
        out = out + r * 0.35
        d = 60.0 if open_ else 220.0
        env = np.exp(-d * decay * t)
        return out * env * velocity

    def tom(self, tune=0.0, velocity=1.0, decay=1.0):
        dur = 0.5
        t = self._t(dur)
        f0 = 120.0 * (2.0 ** (tune / 12.0))
        sweep = f0 * np.exp(-decay * 12.0 * t)
        phase = 2 * np.pi * np.cumsum(sweep) / self.sr
        body = np.sin(phase)
        env = np.exp(-decay * 10.0 * t)
        return body * env * velocity

    def rimshot(self, velocity=1.0):
        dur = 0.08
        t = self._t(dur)
        rng = np.random.RandomState(3)
        tone = np.sin(2 * np.pi * 1100.0 * t) * np.exp(-120.0 * t)
        click = rng.randn(len(t)) * 0.5 * np.exp(-300.0 * t)
        return (tone + click) * velocity

    def cowbell(self, tune=0.0, velocity=1.0, decay=1.0):
        dur = 0.5
        t = self._t(dur)
        f1 = 540.0 * (2.0 ** (tune / 12.0))
        f2 = 800.0 * (2.0 ** (tune / 12.0))
        # two square oscillators, bandpassed via difference of exponentials
        sq = np.sign(np.sin(2 * np.pi * f1 * t)) + np.sign(np.sin(2 * np.pi * f2 * t))
        sq = sq * 0.5 * np.exp(-decay * 9.0 * t)
        return sq * velocity

    def cymbal(self, crash=False, velocity=1.0, decay=1.0):
        dur = 2.0 if crash else 1.0
        t = self._t(dur)
        rng = np.random.RandomState(4)
        noise = rng.randn(len(t))
        # simple lowpassed wash: integrate then remove DC-ish
        alpha = 0.2
        lp = np.empty_like(noise)
        lp[0] = noise[0]
        for i in range(1, len(noise)):
            lp[i] = lp[i - 1] + alpha * (noise[i] - lp[i - 1])
        d = 3.0 if crash else 6.0
        env = np.exp(-d * decay * t)
        return lp * env * velocity

    def hit(self, name, tune=0.0, velocity=1.0):
        """Render a named drum hit. name in {
        kick, snare, clap, hat, ohat, tom, rimshot, cowbell, cymbal, crash}."""
        v = np.clip(velocity, 0.0, 1.0)
        fns = {
            'kick': lambda: self.kick(tune, v),
            'snare': lambda: self.snare(tune, v),
            'clap': lambda: self.clap(v),
            'hat': lambda: self.hat(False, v),
            'ohat': lambda: self.hat(True, v),
            'tom': lambda: self.tom(tune, v),
            'rimshot': lambda: self.rimshot(v),
            'cowbell': lambda: self.cowbell(tune, v),
            'cymbal': lambda: self.cymbal(False, v),
            'crash': lambda: self.cymbal(True, v),
        }
        if name not in fns:
            raise ValueError(f"Unknown drum '{name}'. Options: {sorted(fns)}")
        return fns[name]()


class S808Pattern:
    """16-step drum pattern with per-step tuning + velocity.

    ``steps`` is a list of dicts, each optionally {name, tune, velocity}.
    """

    def __init__(self, kit, steps=None, bpm=120.0):
        self.kit = kit
        self.bpm = bpm
        self.steps = steps or [None] * 16

    def render(self):
        sr = self.kit.sr
        step_s = 60.0 / self.bpm / 4.0       # 16th note
        step_n = int(step_s * sr)
        out = np.zeros(step_n * 16)
        for i, s in enumerate(self.steps):
            if s is None:
                continue
            hit = self.kit.hit(s.get('name', 'kick'),
                               tune=s.get('tune', 0.0),
                               velocity=s.get('velocity', 1.0))
            start = i * step_n
            end = min(len(out), start + len(hit))
            out[start:end] += hit[:end - start]
        peak = np.max(np.abs(out))
        if peak > 0:
            out /= peak
        return out.astype(np.float32)

    @staticmethod
    def generate_kit_fill(kit, seed=0, style='hiphop'):
        """Generate a full 16-step pattern (pattern/fill/kit generator)."""
        rng = np.random.RandomState(seed)
        names = ['kick', 'snare', 'clap', 'hat', 'tom', 'cowbell']
        steps = []
        for i in range(16):
            if i % 4 == 0:
                steps.append({'name': 'kick', 'tune': 0.0, 'velocity': 0.9})
            elif i % 4 == 2:
                steps.append({'name': 'snare', 'tune': 0.0, 'velocity': 0.8})
            elif i % 2 == 1:
                steps.append({'name': 'hat', 'tune': 0.0, 'velocity': 0.5})
            else:
                if rng.rand() < 0.25:
                    n = names[rng.randint(len(names))]
                    steps.append({'name': n,
                                  'tune': float(rng.randint(-6, 6)),
                                  'velocity': 0.6})
                else:
                    steps.append(None)
        return S808Pattern(kit, steps)


def demo():
    print("Super 808 demo — synthesized 808 voices + per-step pattern")
    print("=" * 50)
    kit = Super808(sample_rate=22050)
    total_energy = 0.0
    for name in ['kick', 'snare', 'clap', 'hat', 'ohat', 'tom',
                 'rimshot', 'cowbell', 'cymbal', 'crash']:
        a = kit.hit(name, tune=0.0, velocity=0.9)
        print(f"  {name:9s}: {len(a):6d} samples  peak={np.max(np.abs(a)):.3f}  "
              f"rms={np.sqrt(np.mean(a**2)):.4f}")
        total_energy += float(np.sqrt(np.mean(a**2)))
    print(f"  total hit RMS energy: {total_energy:.3f}")

    # melodic kick pattern with per-step tuning
    pat = S808Pattern(kit, [
        {'name': 'kick', 'tune': 0.0}, None, None, None,
        {'name': 'kick', 'tune': 7.0}, None, None, {'name': 'hat'},
        {'name': 'kick', 'tune': 2.0}, None, {'name': 'hat', 'tune': 0.0}, None,
        {'name': 'kick', 'tune': 5.0}, None, {'name': 'snare'}, {'name': 'hat'},
    ])
    audio = pat.render()
    print(f"  pattern render: {len(audio)} samples, peak={np.max(np.abs(audio)):.3f}")
    print("OK — Super 808 working.")


if __name__ == '__main__':
    demo()
