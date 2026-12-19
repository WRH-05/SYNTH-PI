import math
import os
import random
import struct
import wave


SAMPLE_RATE = 44100


def write_wave(filename, samples):
    peak = max(abs(sample) for sample in samples) or 1.0
    with wave.open(os.path.join(os.path.dirname(__file__), filename), "wb") as output:
        output.setnchannels(1)
        output.setsampwidth(2)
        output.setframerate(SAMPLE_RATE)
        frames = bytearray()
        for sample in samples:
            value = max(-1.0, min(1.0, sample * 0.9 / peak))
            frames.extend(struct.pack("<h", int(value * 32767)))
        output.writeframes(frames)


def shortwave_scan():
    duration = 2.2
    rng = random.Random(406)
    samples = []
    fast, slow, phase = 0.0, 0.0, 0.0
    fast_alpha = 1.0 - math.exp(-2.0 * math.pi * 4200 / SAMPLE_RATE)
    slow_alpha = 1.0 - math.exp(-2.0 * math.pi * 500 / SAMPLE_RATE)
    for index in range(int(duration * SAMPLE_RATE)):
        t = index / SAMPLE_RATE
        noise = rng.uniform(-1.0, 1.0)
        fast += fast_alpha * (noise - fast)
        slow += slow_alpha * (noise - slow)
        frequency = 340 + 1650 * t / duration + 90 * math.sin(2 * math.pi * 0.7 * t)
        phase += 2 * math.pi * frequency / SAMPLE_RATE
        carrier = math.sin(phase)
        gate = 0.5 + 0.5 * math.sin(2 * math.pi * 3.1 * t)
        fade = min(1.0, t * 10, (duration - t) * 8)
        samples.append(fade * (0.72 * (fast - slow) + 0.28 * carrier * gate))
    return samples


def transmitter_beacon():
    duration = 1.35
    rng = random.Random(512)
    pulses = ((0.08, 0.17), (0.29, 0.37), (0.49, 0.58), (0.73, 1.04))
    samples = []
    for index in range(int(duration * SAMPLE_RATE)):
        t = index / SAMPLE_RATE
        gate = 0.0
        for start, end in pulses:
            if start <= t <= end:
                edge = min(1.0, (t - start) * 80, (end - t) * 80)
                gate = max(gate, edge)
        carrier = (
            math.sin(2 * math.pi * 690 * t)
            + 0.62 * math.sin(2 * math.pi * 1037 * t)
            + 0.28 * math.sin(2 * math.pi * 1470 * t)
        )
        grit = rng.uniform(-1.0, 1.0) * gate * 0.16
        samples.append(math.tanh((carrier * gate * 0.55 + grit) * 2.3))
    return samples


def steel_impact():
    duration = 1.15
    rng = random.Random(909)
    samples = []
    for index in range(int(duration * SAMPLE_RATE)):
        t = index / SAMPLE_RATE
        envelope = math.exp(-4.2 * t)
        partials = (
            0.8 * math.sin(2 * math.pi * 312 * t)
            + 0.55 * math.sin(2 * math.pi * 517 * t)
            + 0.35 * math.sin(2 * math.pi * 863 * t)
            + 0.22 * math.sin(2 * math.pi * 1481 * t)
        )
        transient = rng.uniform(-1.0, 1.0) * math.exp(-42 * t) * 0.7
        samples.append(math.tanh((partials * envelope + transient) * 1.7))
    return samples


if __name__ == "__main__":
    write_wave("shortwave_scan.wav", shortwave_scan())
    write_wave("transmitter_beacon.wav", transmitter_beacon())
    write_wave("steel_impact.wav", steel_impact())
