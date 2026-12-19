import random
import unittest

from music import SCALES, build_scale, generate_pattern, mutate_pattern, quantize_pattern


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


if __name__ == "__main__":
    unittest.main()
