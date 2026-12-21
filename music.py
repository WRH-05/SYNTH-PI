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
    ("4 AM Octave Acid", [36, 48, 36, 48, 39, 0, 41, 48, 36, 48, 43, 41, 48, 46, 43, 39]),
    ("Redline", [36, 0, 39, 36, 0, 37, 0, 36, 39, 0, 36, 0, 43, 41, 39, 0]),
    ("Dark Circuit", [36, 36, 0, 37, 0, 36, 0, 39, 36, 0, 37, 36, 0, 43, 39, 0]),
    ("Concrete Pulse", [36, 0, 0, 0, 37, 0, 36, 0, 39, 0, 0, 36, 0, 37, 0, 36]),
    ("90s Rave Euphoria", [48, 46, 43, 41, 39, 41, 43, 46, 48, 51, 48, 46, 43, 39, 41, 36]),
    ("Fault Line", [36, 0, 36, 37, 0, 39, 36, 0, 37, 0, 36, 0, 43, 0, 41, 39]),
    ("Cascading Arp", [36, 39, 41, 43, 48, 43, 41, 39, 36, 39, 41, 43, 48, 51, 48, 43]),
]

DRUM_FEELS = [
    (
        "INDUSTRIAL",
        (4, 12),
        (2, 6, 10, 14),
        tuple(range(1, 16, 2)),
        (0, 7, 12),
    ),
    ("HALF-TIME", (8,), (4, 12), (2, 6, 10, 14), (0, 10)),
    ("SPARSE", (12,), (6, 14), (7, 15), (0,)),
]

KICK_GROOVES = [
    ("STRAIGHT 4/4", (0, 4, 8, 12)),
    ("HALF-TIME STOMP", (0, 8)),
    ("DOUBLE RAVE", (0, 4, 8, 12, 14, 15)),
    ("INDUSTRIAL MARCH", (0, 4, 8, 12, 14)),
    ("HALF-TIME PICKUP", (0, 8, 14)),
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
