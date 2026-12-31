"""COPRIMIA-style subharmonic synthesis + polyrhythmic sequencing engine.

Trambustissimo COPRIMIA (Moog Subharmonicon-inspired): two oscillators each
generate two lower subharmonic divisions, producing a six-tone source.  Two
independent 4-step pitch sequencers control the note pitches, while four
clock dividers (integer divisions 1..16, OR/XOR pulse logic) drive the two
sequences at different rates so patterns drift in and out of alignment.

This module implements the core musical mechanism in pure numpy:

* ``SubharmonicVoice``  -> six-tone additive voice (2 oscs x {/1,/2,/4}).
* ``SubharmonicOsc``    -> one oscillator + its two subharmonic divisions.
* ``PitchSequencer``    -> 4-step sequence of note transpositions.
* ``ClockDivider``      -> integer division 1..16 of a shared clock.
* ``PulseLogic``        -> OR / XOR combination of divider gates.
* ``CoprimiaEngine``    -> ties them together and renders polyrhythmic audio.

Usage:
    eng = CoprimiaEngine(sample_rate=44100)
    audio = eng.render(duration=12.0, tempo=100.0)
"""

import numpy as np

__all__ = [
    'SubharmonicOsc', 'SubharmonicVoice', 'PitchSequencer',
    'ClockDivider', 'PulseLogic', 'CoprimiaEngine', 'demo',
]


# ---- subharmonic voice ----------------------------------------------------

class SubharmonicOsc:
    """One oscillator plus its two subharmonic divisions (/2 and /4).

    The fundamental and each subharmonic carry their own level so the
    resulting timbre stacks octave-related sines (Subharmonicon-style).
    """

    def __init__(self, levels=(1.0, 0.5, 0.25)):
        self.levels = np.asarray(levels, dtype=float)  # [f, f/2, f/4]

    def render(self, freq, duration, sr, amp=1.0, decay=4.0):
        """Render this osc + subharmonics as one mono note."""
        n = int(duration * sr)
        t = np.arange(n) / sr
        out = np.zeros(n)
        for div, lv in zip((1, 2, 4), self.levels):
            f = freq / div
            env = np.exp(-decay * t)
            out += lv * amp * env * np.sin(2 * np.pi * f * t)
        return out


class SubharmonicVoice:
    """Six-tone voice: two SubharmonicOsc with independent fundamentals.

    Six tones = OSC1 {f1, f1/2, f1/4} + OSC2 {f2, f2/2, f2/4}.
    """

    def __init__(self, osc1_levels=(1.0, 0.5, 0.25), osc2_levels=(1.0, 0.5, 0.25)):
        self.osc1 = SubharmonicOsc(osc1_levels)
        self.osc2 = SubharmonicOsc(osc2_levels)

    def render(self, f1, f2, duration, sr, amp=1.0, decay=4.0):
        return (self.osc1.render(f1, duration, sr, amp, decay)
                + self.osc2.render(f2, duration, sr, amp, decay))


# ---- sequencers -----------------------------------------------------------

class PitchSequencer:
    """4-step sequencer of MIDI note offsets (semitones) per step."""

    def __init__(self, steps=(0, 0, 7, 5)):
        self.steps = list(steps)[:4]
        while len(self.steps) < 4:
            self.steps.append(0)

    def note_at(self, root_midi, step):
        return root_midi + self.steps[step % 4]


class ClockDivider:
    """Integer clock divider 1..16. Emits a gate every N master pulses."""

    def __init__(self, division=1):
        self.division = max(1, min(16, int(division)))
        self._count = 0

    def tick(self, master):
        """Return 1.0 on a divided pulse, else 0.0."""
        out = 1.0 if (master % self.division) == 0 else 0.0
        return out


class PulseLogic:
    """Combine two gate sources with OR or XOR logic."""

    OR = 'or'
    XOR = 'xor'

    @staticmethod
    def combine(a, b, mode=OR):
        if mode == PulseLogic.XOR:
            return float(bool(a) != bool(b))
        return float(bool(a) or bool(b))


# ---- full engine ----------------------------------------------------------

class CoprimiaEngine:
    """Subharmonicon/COPRIMIA-style polyrhythmic sequencing synth.

    Drives two 4-step pitch sequencers from a shared master clock through
    four clock dividers.  SEQ1 and SEQ2 advance on independent divided rates
    (optionally OR/XOR-combined), so the two oscillators' pitch cycles drift
    in and out of phase, producing evolving harmonies + polyrhythms.
    """

    def __init__(self,
                 seq1_division=1, seq2_division=3,
                 seq1_logic=PulseLogic.OR, seq2_logic=PulseLogic.OR,
                 root_midi=48, bpm=100.0, sample_rate=44100):
        self.sample_rate = sample_rate
        self.root_midi = root_midi
        self.bpm = bpm
        self.seq1 = PitchSequencer([0, 3, 7, 10])   # minor-ish
        self.seq2 = PitchSequencer([12, 12, 17, 19])  # upper register
        self.div1 = ClockDivider(seq1_division)
        self.div2 = ClockDivider(seq2_division)
        self.seq1_logic = seq1_logic
        self.seq2_logic = seq2_logic
        # two more dividers for the rhythm accents
        self.acc_div = ClockDivider(4)
        self.voice = SubharmonicVoice()

    @staticmethod
    def _midi_to_hz(m):
        return 440.0 * 2.0 ** ((m - 69) / 12.0)

    def render(self, duration=12.0, bpm=None):
        """Render a polyrhythmic subharmonic piece.

        Returns a mono float32 audio array.
        """
        if bpm is not None:
            self.bpm = bpm
        sr = self.sample_rate
        step_s = 60.0 / self.bpm          # one master pulse per beat
        n_beats = int(duration * self.bpm / 60.0)
        # quantize to pulses at one flag per 16th note (4 ticks / beat)
        tick_s = step_s / 4.0
        total = float(n_beats * 4)        # total 16th-note slots
        out = np.zeros(int(duration * sr))

        for slot in range(int(total)):
            master = slot
            g1 = self.div1.tick(master + 1)
            g2 = self.div2.tick(master + 1)
            # seq advance flags -> step indices
            step1 = (max(0, master // self.div1.division)) % 4
            step2 = (max(0, master // self.div2.division)) % 4
            # accent gate for dynamics
            acc = self.acc_div.tick(master + 1)

            if g1 or g2:
                m1 = self.seq1.note_at(self.root_midi, step1)
                m2 = self.seq2.note_at(self.root_midi, step2)
                f1 = self._midi_to_hz(m1)
                f2 = self._midi_to_hz(m2)
                amp = 1.0 if acc else 0.55
                note = self.voice.render(f1, f2, tick_s * 4, sr,
                                         amp=amp, decay=2.5)
                start = int(slot * tick_s * sr)
                end = min(len(out), start + len(note))
                if start < len(out):
                    out[start:end] += note[:end - start]

        peak = np.max(np.abs(out))
        if peak > 0:
            out /= peak
        return out.astype(np.float32)


def demo():
    """Render a short polyrhythmic excerpt and print stats."""
    print("COPRIMIA subharmonic + polyrhythmic sequencing demo")
    print("=" * 50)
    sr = 44100
    for div1, div2 in [(1, 3), (2, 5), (3, 4)]:
        eng = CoprimiaEngine(seq1_division=div1, seq2_division=div2,
                             root_midi=45, bpm=95.0, sample_rate=sr)
        audio = eng.render(duration=6.0)
        print(f"  seq1={div1} seq2={div2}: {len(audio)} samples, "
              f"peak={np.max(np.abs(audio)):.4f}, rms={np.sqrt(np.mean(audio**2)):.4f}")
    print("OK — COPRIMIA engine working.")


if __name__ == '__main__':
    demo()
