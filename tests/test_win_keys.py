"""The Windows trial keys, and what may be typed (H1, SAYSO-19, 20.3)."""

import unicodedata
import unittest

from sayso.win import keys

BANNED = {"Cc", "Cf", "Cs", "Co", "Cn", "Zl", "Zp"}


class TestCandidates(unittest.TestCase):
    def test_three_keys_with_the_windows_virtual_key_codes(self):
        self.assertEqual(
            [(k.name, k.vk, k.modifiers) for k in keys.CANDIDATES],
            [
                ("F9", 0x78, 0),
                ("Pause", 0x13, 0),
                ("Ctrl+Alt+Space", 0x20, 0x0001 | 0x0002),
            ],
        )

    def test_no_candidate_uses_the_windows_logo_key(self):
        self.assertFalse(any(k.modifiers & 0x0008 for k in keys.CANDIDATES))

    def test_the_keys_that_must_stay_down(self):
        self.assertEqual(
            [k.held for k in keys.CANDIDATES], [(0x78,), (0x13,), (0x11, 0x12, 0x20)]
        )

    def test_modifiers_cover_both_windows_logo_keys(self):
        self.assertEqual(
            keys.MODIFIERS,
            {"Ctrl": (0x11,), "Alt": (0x12,), "Shift": (0x10,), "Win": (0x5B, 0x5C)},
        )


class TestClean(unittest.TestCase):
    def test_nothing_that_presses_a_key_or_reorders_text_survives(self):
        for text in (
            "a\nb",
            "a\r\nb",
            "a\tb",
            "a\x00b",
            "a\x1bb",
            "a\x7fb",
            "a\x85b",  # next line
            "a\u2028b",
            "a\u2029b",
            "a\u202eb",  # right-to-left override
            "a\u2066b",  # isolate
            "a\u200eb",
            "a\u200bb",  # zero width space
            "a\ufeffb",
            "a\ue000b",  # private use
            "a\ud800b",  # lone surrogate
            "a\u0378b",  # unassigned
        ):
            self.assertEqual(keys.clean(text), "ab", ascii(text))

    def test_every_character_of_a_banned_category_is_removed(self):
        for code in range(0x110000):
            char = chr(code)
            banned = unicodedata.category(char) in BANNED and char not in "\u200c\u200d"
            if (keys.clean(char) == "") != banned:
                self.fail(f"U+{code:04X}")

    def test_ordinary_text_is_untouched(self):
        text = "Caf\xe9, na\xefve \u201cit\u2019s\u201d \U0001f600 a\u200cb\u200dc 5%"
        self.assertEqual(keys.clean(text), text)

    def test_a_word_is_cut_at_256_characters(self):
        self.assertEqual(keys.clean("a" * 255 + "bc"), "a" * 255 + "b")
        self.assertEqual(keys.clean("\n" * 300 + "end"), "end")  # cut after filtering


class TestUnits(unittest.TestCase):
    def test_utf16_units(self):
        self.assertEqual(keys.units("a\xe9\u201c"), [0x61, 0xE9, 0x201C])

    def test_a_character_outside_the_basic_plane_is_a_surrogate_pair(self):
        self.assertEqual(keys.units("\U0001f600"), [0xD83D, 0xDE00])

    def test_units_are_always_filtered(self):
        self.assertEqual(keys.units("a\n\t\ud800"), [0x61])
        self.assertEqual(keys.units("\r"), [])


if __name__ == "__main__":
    unittest.main()
