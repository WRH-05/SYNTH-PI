import random
import unittest

from music import DRUM_FEELS, KICK_GROOVES, SCALES, TECHNO_RIFFS, build_scale, generate_pattern, mutate_pattern, quantize_pattern


class MusicPatternTests(unittest.TestCase):
    def setUp(self):
        self.scale = build_scale(36, SCALES[0][1])

    def test_quantize_pattern_keeps_rests_and_uses_scale_notes(self):
        result = quantize_pattern([36, 38, 0, 50], self.scale)

        self.assertEqual(result[0], 36)
        self.assertEqual(result[2], 0)
        self.assertTrue(all(note == 0 or note in self.scale for note in result))

    def test_generated_pattern_is_scale_aware_and_starts_on_root(self):
        result = generate_pattern(self.scale, rng=random.Random(3))

        self.assertEqual(len(result), 16)
        self.assertEqual(result[0], self.scale[0])
        self.assertTrue(all(note == 0 or note in self.scale for note in result))

    def test_mutation_preserves_root_and_does_not_change_original(self):
        original = [36, 39, 0, 43, 46, 0, 48, 0] * 2
        result = mutate_pattern(original, self.scale, rng=random.Random(8))

        self.assertEqual(original[0], 36)
        self.assertEqual(result[0], 36)
        self.assertTrue(all(note == 0 or note in self.scale for note in result))
        self.assertNotEqual(result, original)

    def test_techno_riffs_are_sixteen_steps_in_the_default_phrygian_scale(self):
        scale = build_scale(36, SCALES[3][1])

        self.assertEqual(len(TECHNO_RIFFS), 8)
        for name, pattern in TECHNO_RIFFS:
            with self.subTest(riff=name):
                self.assertEqual(len(pattern), 16)
                self.assertIn(pattern[0], scale)
                self.assertTrue(all(note == 0 or note in scale for note in pattern))

    def test_selected_original_riffs_are_restored(self):
        riffs = dict(TECHNO_RIFFS)

        self.assertEqual(
            riffs["4 AM Octave Acid"],
            [36, 48, 36, 48, 39, 0, 41, 48, 36, 48, 43, 41, 48, 46, 43, 39],
        )
        self.assertEqual(
            riffs["90s Rave Euphoria"],
            [48, 46, 43, 41, 39, 41, 43, 46, 48, 51, 48, 46, 43, 39, 41, 36],
        )
        self.assertEqual(
            riffs["Cascading Arp"],
            [36, 39, 41, 43, 48, 43, 41, 39, 36, 39, 41, 43, 48, 51, 48, 43],
        )

    def test_drum_feels_use_only_sixteen_step_positions(self):
        self.assertEqual([feel[0] for feel in DRUM_FEELS], ["INDUSTRIAL", "HALF-TIME", "SPARSE"])
        for feel_name, *part_steps in DRUM_FEELS:
            with self.subTest(feel=feel_name):
                for steps in part_steps:
                    self.assertTrue(all(0 <= step < 16 for step in steps))

    def test_kick_grooves_include_pickup_variations_on_sixteen_step_grid(self):
        names = [name for name, _ in KICK_GROOVES]

        self.assertEqual(
            names,
            [
                "STRAIGHT 4/4",
                "HALF-TIME STOMP",
                "DOUBLE RAVE",
                "INDUSTRIAL MARCH",
                "HALF-TIME PICKUP",
            ],
        )
        for groove_name, steps in KICK_GROOVES:
            with self.subTest(groove=groove_name):
                self.assertTrue(all(0 <= step < 16 for step in steps))


if __name__ == "__main__":
    unittest.main()
