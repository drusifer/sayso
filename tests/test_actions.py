"""Shared microphone notification decisions; independent of action toolkits."""

import unittest

from sayso.controller import notice


class TestNotice(unittest.TestCase):
    def test_messages(self) -> None:
        self.assertIsNone(notice(None, False, None))  # at start-up
        self.assertEqual(notice(True, True, "no server"), "no server")
        self.assertIsNone(notice(True, True, "retrying", had_error=True))
        self.assertIsNone(notice(True, False, "no server", had_error=True))
        self.assertEqual(notice(False, True, None), "Mic on")
        self.assertEqual(notice(True, False, None), "Mic off")
        self.assertEqual(notice(True, False, "key rejected"), "key rejected")
        self.assertIsNone(notice(False, True, None, hold=True))
        self.assertEqual(notice(True, False, "lost", hold=True), "lost")


if __name__ == "__main__":
    unittest.main()
