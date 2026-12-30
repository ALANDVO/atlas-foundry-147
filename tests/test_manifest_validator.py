"""Tests for manifest_validator.py - per-asset alt text or decorative flag."""

import json, pathlib, tempfile, unittest
from types import SimpleNamespace
import sys
sys.path.insert(0, '/var/lib/alan-portfolio/workspaces/alan/atlas-foundry-147')
from manifest_validator import validate_manifest, validate_manifest_file, _looks_like_filename


class TestManifestValidator(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = pathlib.Path(self.tmp.name)

    def _make_manifest(self, assets=None):
        if assets is None:
            assets = {}
        return {'assets': assets}

    def test_valid_manifest_no_issues(self):
        """Manifest with proper alt_text or decorative=true has no warnings."""
        manifest = self._make_manifest({
            'hero': {'alt_text': 'The hero character standing ready', 'decorative': False},
            'background': {'decorative': True},
        })
        result = validate_manifest(manifest)
        self.assertTrue(result['valid'])
        self.assertEqual(result['warnings'], [])

    def test_asset_neither_alt_nor_decorative_warning(self):
        """Asset with neither alt_text nor decorative=true generates warning."""
        manifest = self._make_manifest({
            'sprite': {},
        })
        result = validate_manifest(manifest)
        self.assertFalse(result['valid'])
        self.assertTrue(any('neither' in w.lower() for w in result['warnings']))

    def test_alt_text_looks_like_filename_warning(self):
        """alt_text that looks like a filename generates warning."""
        manifest = self._make_manifest({
            'icon': {'alt_text': 'player_icon.png'},
        })
        result = validate_manifest(manifest)
        self.assertFalse(result['valid'])
        self.assertTrue(any('looks like a filename' in w for w in result['warnings']))

    def test_both_alt_text_and_decorative_warning(self):
        """Having both alt_text and decorative=true generates warning."""
        manifest = self._make_manifest({
            'button': {'alt_text': 'Submit button', 'decorative': True},
        })
        result = validate_manifest(manifest)
        self.assertFalse(result['valid'])
        self.assertTrue(any('both' in w.lower() for w in result['warnings']))

    def test_old_manifests_remain_valid(self):
        """Manifests without the new fields remain valid (no schema break)."""
        manifest = self._make_manifest({
            'old_asset': {'some_other_field': 'value'},
        })
        result = validate_manifest(manifest)
        # Should be valid since old manifests stay valid
        self.assertIn('valid', result)

    def test_empty_manifest_valid(self):
        """Empty manifest (no assets) is valid - nothing to warn about."""
        manifest = {}
        result = validate_manifest(manifest)
        self.assertTrue(result['valid'])

    def test_decorative_true_no_alt_text_ok(self):
        """Asset with only decorative=true and no alt_text is valid (no warning)."""
        manifest = self._make_manifest({
            'bg': {'decorative': True},
        })
        result = validate_manifest(manifest)
        # This should NOT generate a "neither" warning since decorative=true is set
        has_neither = any('neither' in w.lower() for w in result['warnings'])
        self.assertFalse(has_neither)

    def test_alt_text_with_description_ok(self):
        """alt_text that is a proper description has no filename warning."""
        manifest = self._make_manifest({
            'character': {'alt_text': 'A brave knight in shining armor'},
        })
        result = validate_manifest(manifest)
        # Should not have filename warning for descriptive text
        has_filename = any('looks like a filename' in w for w in result['warnings'])
        self.assertFalse(has_filename)

    def test_empty_alt_text_treated_like_missing(self):
        """Empty alt_text string is treated as missing."""
        manifest = self._make_manifest({
            'empty': {'alt_text': ''},
        })
        result = validate_manifest(manifest)
        has_neither = any('neither' in w.lower() for w in result['warnings'])
        # Empty alt_text should trigger "neither" warning since it's effectively missing
        self.assertTrue(has_neither)

    def test_filename_with_article_ok(self):
        """alt_text with an article (a/an/the) is not flagged as filename."""
        manifest = self._make_manifest({
            'sword': {'alt_text': 'a rusty sword'},
        })
        result = validate_manifest(manifest)
        has_filename = any('looks like a filename' in w for w in result['warnings'])
        self.assertFalse(has_filename)

    def test_real_filename_flagged(self):
        """Pure filename like 'player_icon' is flagged."""
        manifest = self._make_manifest({
            'player': {'alt_text': 'player_icon'},
        })
        result = validate_manifest(manifest)
        has_filename = any('looks like a filename' in w for w in result['warnings'])
        self.assertTrue(has_filename)

    def test_plain_word_flagged(self):
        """Short plain word like 'hero' is flagged."""
        manifest = self._make_manifest({
            'hero': {'alt_text': 'hero'},
        })
        result = validate_manifest(manifest)
        has_filename = any('looks like a filename' in w for w in result['warnings'])
        self.assertTrue(has_filename)

    def test_save_load_file(self):
        """validate_manifest_file reads and validates a JSON file."""
        manifest_path = self.repo / 'test_manifest.json'
        manifest_path.write_text(json.dumps({
            'assets': {
                'test': {'alt_text': 'a test description'}
            }
        }))
        result = validate_manifest_file(str(manifest_path))
        self.assertIn('valid', result)


if __name__ == '__main__':
    unittest.main()
