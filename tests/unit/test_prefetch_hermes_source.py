"""Hermes source prefetching retains the exact upstream revision."""

import unittest

from scripts.prefetch_hermes_source import direct_archive_url


class HermesSourceTests(unittest.TestCase):
    def test_direct_archive_url_preserves_revision(self):
        for revision in (
            "refs/tags/v1.0.3",
            "0d1146454c1f98757ec420f14ab480c29dc8367e",
        ):
            with self.subTest(revision=revision):
                source = f"https://github.com/NousResearch/hermes-agent/archive/{revision}.tar.gz"
                expected = f"https://codeload.github.com/NousResearch/hermes-agent/tar.gz/{revision}"
                self.assertEqual(direct_archive_url(source), expected)

    def test_unexpected_source_is_rejected(self):
        for source in (
            "https://example.com/NousResearch/hermes-agent/archive/v1.tar.gz",
            "https://github.com/NousResearch/hermes-agent/archive/../other.tar.gz",
            "https://github.com/NousResearch/hermes-agent/archive/.tar.gz",
        ):
            with self.subTest(source=source), self.assertRaises(ValueError):
                direct_archive_url(source)
