import random


SCALES = [
    ("MINOR PENTATONIC", (0, 3, 5, 7, 10)),
    ("NATURAL MINOR", (0, 2, 3, 5, 7, 8, 10)),
    ("DORIAN", (0, 2, 3, 5, 7, 9, 10)),
    ("PHRYGIAN", (0, 1, 3, 5, 7, 8, 10)),
    ("BLUES", (0, 3, 5, 6, 7, 10)),
]

TECHNO_RIFFS = [
    ("Sub Pressure", [36, 0, 36, 0, 37, 0, 36, 39, 0, 36, 0, 37, 39, 0, 36, 0]),
    ("Static Teeth", [36, 0, 0, 37, 36, 0, 39, 0, 36, 0, 37, 0, 43, 0, 39, 36]),
    ("Redline", [36, 0, 39, 36, 0, 37, 0, 36, 39, 0, 36, 0, 43, 41, 39, 0]),
    ("Dark Circuit", [36, 36, 0, 37, 0, 36, 0, 39, 36, 0, 37, 36, 0, 43, 39, 0]),
    ("Concrete Pulse", [36, 0, 0, 0, 37, 0, 36, 0, 39, 0, 0, 36, 0, 37, 0, 36]),
    ("Blackout", [36, 0, 39, 0, 37, 36, 0, 0, 36, 39, 0, 37, 0, 43, 41, 36]),
    ("Fault Line", [36, 0, 36, 37, 0, 39, 36, 0, 37, 0, 36, 0, 43, 0, 41, 39]),
    ("Night Shift", [36, 37, 0, 39, 36, 0, 41, 0, 36, 37, 0, 39, 0, 43, 41, 37]),
]


def build_scale(root, intervals, octaves=2):
    return [
        root + octave * 12 + interval
        for octave in range(octaves)
        for interval in intervals
    ]


def quantize_note(note, scale):
    return min(scale, key=lambda candidate: (abs(candidate - note), candidate))


def quantize_pattern(pattern, scale):
    return [quantize_note(note, scale) if note else 0 for note in pattern]


def generate_pattern(scale, length=16, density=0.6, rng=random):
    pattern = [
        rng.choice(scale) if rng.random() < density else 0
        for _ in range(length)
    ]
    if pattern:
        pattern[0] = scale[0]
    return pattern


def mutate_pattern(pattern, scale, mutation_count=3, rng=random):
    mutated = list(pattern)
    candidate_steps = list(range(1, len(mutated)))
    for index in rng.sample(candidate_steps, min(mutation_count, len(candidate_steps))):
        mutated[index] = rng.choice(scale) if rng.random() >= 0.3 else 0
    return mutated
