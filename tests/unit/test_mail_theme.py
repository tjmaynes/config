"""Validate the Mutt theme directly from its source file."""

import unittest

from tests.support import ROOT


class MailThemeTests(unittest.TestCase):
    def test_dracula_theme_has_valid_email_and_emphasis_rules(self):
        theme = (ROOT / "modules/darwin/dracula.muttrc").read_text()
        self.assertRegex(theme, r"(?m)^color\s+status\s+color141\s+color236$")
        self.assertIn(
            r"color body color231 default [\-\.+_a-zA-Z0-9]+@[\-\.a-zA-Z0-9]+",
            theme.splitlines(),
        )
        self.assertIn(
            "color body color231 default (^|[[:space:]])[*][^[:space:]]+[*]([[:space:]]|$)",
            theme.splitlines(),
        )
        self.assertNotIn(r"\*[^[:space:]]+\*", theme)
