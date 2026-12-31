"""WeatherGen — map live weather data into generative ambient music.

Synthtopia's WeatherGen (iPhone app) turns temperature, wind, humidity and
radar into melodies, rhythms and sound design.  This module implements the
mapping layer in pure numpy: a weather snapshot drives a generative ambient
engine via a table of domain mappings.

Mappings (all deterministic per weather snapshot):

* temperature  -> root pitch offset + scale mode (warm/cool temperament)
* wind speed   -> note-onset density + tempo + gate length (energy)
* humidity     -> filter brightness (cutoff) + pad detune (thickness)
* radar        -> probability of a percussive 'rain tick' + accent level

Usage:
    wg = WeatherGen()
    events = wg.generate(temp_c=18.5, wind_kph=7.0, humidity_pct=70.0, radar=0.4)
    audio = wg.render_ambient(events, duration=12.0)
"""

import numpy as np

__all__ = ['WeatherGen', 'demo']


class WeatherGen:
    """Generative ambient engine driven by a weather snapshot."""

    PENTATONIC = [0, 2, 4, 7, 9]
    DORIAN = [0, 2, 3, 5, 7, 9, 10]

    def __init__(self, sample_rate=44100, root_midi=60):
        self.sample_rate = sample_rate
        self.root_midi = root_midi

    # ---- parameter derivation ------------------------------------------

    def _params(self, temp_c, wind_kph, humidity_pct, radar):
        """Derive musical parameters from weather values."""
        temp = float(temp_c)
        wind = max(0.0, float(wind_kph))
        hum = float(np.clip(humidity_pct, 0.0, 100.0))
        rad = float(np.clip(radar, 0.0, 1.0))

        # temperature -> root pitch + scale (colder = lower/darker)
        root = self.root_midi + int(round(np.clip((temp - 20.0) / 8.0, -7, 7)))
        scale = self.DORIAN if temp < 15.0 else self.PENTATONIC

        # wind -> density/tempo/gate (more wind = more motion)
        tempo = 60.0 + wind * 6.0
        density = np.clip(wind / 40.0, 0.1, 1.0)

        # humidity -> brightness (higher humidity = warmer/denser pad)
        cutoff = 400.0 + hum * 60.0
        pad_detune = 0.5 + hum / 200.0       # cents

        # radar -> rain-tick probability + accent
        tick_prob = rad
        accent = 0.3 + rad * 0.7
        return dict(root=root, scale=scale, tempo=tempo, density=density,
                    cutoff=cutoff, pad_detune=pad_detune,
                    tick_prob=tick_prob, accent=accent)

    # ---- event generation ----------------------------------------------

    def generate(self, temp_c=18.5, wind_kph=7.0, humidity_pct=70.0,
                 radar=0.4, duration=12.0, seed=0):
        """Generate (time, midi, velocity, dur_s) note events."""
        p = self._params(temp_c, wind_kph, humidity_pct, radar)
        rng = np.random.RandomState(seed)
        events = []

        # pad events: whole notes cycling the scale slowly (temperature-mood)
        pad_dur = duration / 3.0
        t = 0.0
        step = 0
        while t < duration:
            note = p['root'] + p['scale'][step % len(p['scale'])] - 12
            events.append((t, note, int(0.5 * p['accent'] * 127), pad_dur))
            t += pad_dur
            step += 1

        # wind-driven melody: sparse plucked notes, density from wind
        beat = 60.0 / p['tempo']
        tick_t = 0.0
        while tick_t < duration:
            if rng.rand() < p['density'] * 0.4:
                note = p['root'] + rng.choice(p['scale']) + 12
                vel = int(rng.randint(60, 100))
                events.append((tick_t, note, vel, beat * 0.8))
            tick_t += beat / 2.0

        # radar-driven rain ticks (percussion)
        tick_t = 0.0
        while tick_t < duration:
            if rng.rand() < p['tick_prob'] * 0.5:
                vel = int(rng.randint(20, 60) * p['accent'])
                events.append((tick_t, p['root'] + 24, vel, 0.03))
            tick_t += beat / 4.0

        events.sort(key=lambda e: e[0])
        return events

    # ---- rendering ------------------------------------------------------

    def _pad_voice(self, midi, dur_s, cutoff, detune_cents, sr):
        """Detuned saw-ish pad via additive odd harmonics through one-pole LP."""
        f = 440.0 * 2.0 ** ((midi - 69) / 12.0)
        n = int(dur_s * sr)
        if n <= 0:
            return np.zeros(0)
        t = np.arange(n) / sr
        out = np.zeros(n)
        for h in (1, 3, 5):
            d = 2.0 ** (detune_cents / 1200.0)
            det = (d if h == 1 else 1.0 / d)
            out += (1.0 / (h ** 1.3)) * np.sin(2 * np.pi * f * h * det * t)
        # one-pole lowpass at cutoff (brightness)
        alpha = 1.0 - np.exp(-2 * np.pi * cutoff / sr)
        y = np.empty_like(out)
        y[0] = out[0]
        for i in range(1, n):
            y[i] = y[i - 1] + alpha * (out[i] - y[i - 1])
        env = np.minimum(1.0, t / 0.4) * np.minimum(1.0, (dur_s - t) / 0.8)
        env = np.clip(env, 0.0, 1.0)
        return y * env

    def render_ambient(self, events, duration=12.0, cutoff=4000.0,
                       pad_detune=1.0):
        """Render events to a mono ambient mix (pads + plucks + ticks)."""
        sr = self.sample_rate
        out = np.zeros(int(duration * sr))
        for (t, midi, vel, dur_s) in events:
            start = int(t * sr)
            a = vel / 127.0
            if dur_s > 0.5:
                seg = self._pad_voice(midi, dur_s, cutoff, pad_detune, sr) * a * 0.35
            elif dur_s > 0.1:
                seg = self._pluck(midi, dur_s, sr) * a
            else:
                seg = self._tick(sr) * a
            end = min(len(out), start + len(seg))
            if start < len(out):
                out[start:end] += seg[:end - start]
        peak = np.max(np.abs(out))
        if peak > 0:
            out /= peak
        return out.astype(np.float32)

    def _pluck(self, midi, dur_s, sr):
        f = 440.0 * 2.0 ** ((midi - 69) / 12.0)
        n = int(dur_s * sr)
        t = np.arange(n) / sr
        return np.sin(2 * np.pi * f * t) * np.exp(-6.0 * t)

    def _tick(self, sr):
        rng = np.random.RandomState(7)
        n = int(0.03 * sr)
        return rng.randn(n) * np.exp(-np.arange(n) / sr * 400.0)


def demo():
    print("WeatherGen demo — weather data -> generative ambient")
    print("=" * 50)
    wg = WeatherGen(sample_rate=22050)
    scenarios = [
        dict(temp_c=18.5, wind_kph=7.0, humidity_pct=70.0, radar=0.4),
        dict(temp_c=-2.0, wind_kph=25.0, humidity_pct=30.0, radar=0.9),
        dict(temp_c=30.0, wind_kph=1.0, humidity_pct=90.0, radar=0.05),
    ]
    for s in scenarios:
        ev = wg.generate(duration=6.0, seed=1, **s)
        audio = wg.render_ambient(ev, duration=6.0,
                                  cutoff=wg._params(**s)['cutoff'],
                                  pad_detune=wg._params(**s)['pad_detune'])
        print(f"  temp={s['temp_c']:+.1f}C wind={s['wind_kph']}kph "
              f"hum={s['humidity_pct']}% radar={s['radar']}: "
              f"{len(ev)} events, rms={np.sqrt(np.mean(audio**2)):.4f}")
    print("OK — WeatherGen working.")


if __name__ == '__main__':
    demo()
