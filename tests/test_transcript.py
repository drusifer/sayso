"""The dictated text kept for copying."""

import unittest

from sayso.transcript import Transcript


class TestTranscript(unittest.TestCase):
    def test_words_join_and_can_be_replaced(self) -> None:
        transcript = Transcript()
        transcript.add("helo ")
        transcript.add("there ")
        transcript.replace("Hello there. ")
        self.assertEqual(transcript.text, "Hello there. ")

    def test_replace_does_not_fill_an_empty_box(self) -> None:
        """Words from a private field were never added, nor may their cleanup be."""
        transcript = Transcript()
        transcript.replace("secret")
        self.assertEqual(transcript.text, "")
        transcript.add("old ")
        transcript.clear()
        transcript.replace("gone")
        self.assertEqual(transcript.text, "")

    def test_draft_is_separate_and_clears_on_replace_and_clear(self) -> None:
        transcript = Transcript()
        self.assertEqual(transcript.draft, "")
        transcript.set_draft("pending words")
        self.assertEqual(transcript.text, "")
        self.assertEqual(transcript.draft, "pending words")
        # replace() clears stale draft even when text is empty.
        transcript.replace("ignored")
        self.assertEqual(transcript.text, "")
        self.assertEqual(transcript.draft, "")
        transcript.add("final ")
        transcript.set_draft("more")
        transcript.replace("Final.")
        self.assertEqual(transcript.text, "Final.")
        self.assertEqual(transcript.draft, "")
        transcript.set_draft("tail")
        transcript.clear()
        self.assertEqual(transcript.draft, "")
