import unittest

from versioning import is_test_release, parse_version, release_matches_channel


class VersionOrderingTests(unittest.TestCase):
    def test_numbered_alpha_and_beta_tags_are_ordered(self):
        self.assertLess(parse_version("1.0.14-alpha"), parse_version("1.0.14-alpha-2"))
        self.assertLess(parse_version("1.0.14-alpha-2"), parse_version("1.0.14-beta"))
        self.assertLess(parse_version("1.0.14-beta"), parse_version("1.0.14-beta-2"))
        self.assertLess(parse_version("1.0.14-beta-2"), parse_version("1.0.14"))
        self.assertLess(parse_version("1.0.9-beta-2"), parse_version("1.0.10-alpha"))

    def test_version_prefix_v_is_supported(self):
        self.assertEqual(parse_version("v1.0.9-beta-2"), parse_version("1.0.9-beta-2"))

    def test_numbered_pre_release_suffix_is_recognized(self):
        self.assertTrue(is_test_release("1.0.9-beta-2"))
        self.assertTrue(is_test_release("1.0.9-alpha-12"))
        self.assertFalse(is_test_release("1.0.9-rc-2"))
        self.assertFalse(is_test_release("1.0.9"))

    def test_alpha_and_beta_are_only_allowed_on_test_channel(self):
        self.assertFalse(release_matches_channel("1.0.14-alpha", True, "stable"))
        self.assertFalse(release_matches_channel("1.0.14-alpha-2", True, "stable"))
        self.assertFalse(release_matches_channel("1.0.14-beta-2", True, "stable"))
        self.assertTrue(release_matches_channel("1.0.14-alpha-2", True, "beta"))
        self.assertTrue(release_matches_channel("1.0.14-beta-2", True, "beta"))
        self.assertTrue(release_matches_channel("1.0.14", False, "stable"))
        self.assertTrue(release_matches_channel("1.0.14", False, "beta"))

    def test_mismatched_release_flag_is_rejected(self):
        self.assertFalse(release_matches_channel("1.0.14-alpha-2", False, "stable"))
        self.assertFalse(release_matches_channel("1.0.14", True, "beta"))


if __name__ == "__main__":
    unittest.main()
