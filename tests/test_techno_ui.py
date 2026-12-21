import re
import unittest

from techno_ui import drum_channel_row, level_meter


class TechnoDashboardTests(unittest.TestCase):
    def test_level_meters_cover_full_range_and_track_values(self):
        self.assertEqual(level_meter(0), "░" * 21)
        self.assertEqual(level_meter(80), "█" * 13 + "░" * 8)
        self.assertEqual(level_meter(127), "█" * 21)

    def test_drum_rows_align_and_show_808_like_other_channels(self):
        rows = [
            drum_channel_row("SPACE", "KICK (SIDECHAIN)", True, "[V] NUMBERS STATION"),
            drum_channel_row("C", "CLAP", False, "[W] AIR-RAID SIREN"),
            drum_channel_row("E", "GRIT 808", True, "[J] KICK GROOVE"),
        ]
        plain_rows = [re.sub(r"\033\[[0-9;]*m", "", row) for row in rows]

        self.assertEqual(len({row.index("|") for row in plain_rows}), 1)
        self.assertIn("[E]     GRIT 808:", plain_rows[2])
        self.assertIn("[ON]", plain_rows[2])
        self.assertIn("[·]", plain_rows[1])


if __name__ == "__main__":
    unittest.main()
