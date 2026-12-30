"""Manifest validator for per-asset alt text or decorative flag.

Validates browser game asset manifests for accessibility metadata.
Fields per asset:
  - alt_text: optional string for screen reader alt text
  - decorative: optional boolean flag when image is purely decorative

Validation warnings:
  - Asset has neither alt_text nor decorative=true
  - alt_text looks like a filename (no article, no sentence)
  - Both alt_text and decorative are set (conflicting)
Old manifests without these fields remain valid (no schema break).
"""

import re
from typing import Any, Dict, List, Optional


def _looks_like_filename(text: str) -> bool:
    """Return True if *text* appears to be a filename rather than a description.

    Heuristics:
      - Single word with no article (a/an/the)
      - Looks like a path fragment (contains '/' or '.')
      - All alphanumeric/underscore, very short
    """
    t = text.strip()
    if not t:
        return True
    # Remove surrounding quotes if present
    if (t.startswith('"') and t.endswith('"')) or (
        t.startswith("'") and t.endswith("'")):
        t = t[1:-1].strip()
    if not t:
        return True
    # Single word (no spaces)
    words = t.split()
    if len(words) == 1:
        word = words[0]
        # Very short tokens (likely filenames)
        if len(word) <= 8 and word.isalnum() or '_' in word:
            return True
        # Starts with common filename patterns (digit, underscore, capital)
        if word[0].isdigit() or word[0] in ('_',) or word[0].isupper():
            return True
    # Contains path-like separator
    if '/' in t or '\\' in t:
        return True
    # Contains file extension
    if '.' in t.split()[-1]:
        return True
    # No vowels and very short (likely a technical name)
    if len(t) <= 5 and not re.search(r'[aeiou]', t, re.I):
        return True
    return False


def validate_manifest(
    manifest: Dict[str, Any],
    *,
    require_warnings: bool = True,
) -> Dict[str, str]:
    """Validate a game asset manifest for accessibility metadata.

    Args:
        manifest: The manifest dict, expected to have an 'assets' key
                  mapping asset IDs to asset dicts.
        require_warnings: If True, include warning messages in output.

    Returns:
        Dict with keys:
        - 'valid': bool indicating if no hard errors
        - 'warnings': list of warning strings (empty if require_warnings=False)
        - 'errors': list of error strings (always empty for now; future)

    Warnings generated (if require_warnings True):
      1. Asset has neither alt_text nor decorative=true
      2. alt_text looks like a filename
      3. Both alt_text and decorative are set
    """
    warnings: List[str] = []
    assets = manifest.get('assets', {})

    if not isinstance(assets, dict):
        if require_warnings:
            return {'valid': False, 'warnings': ['manifest missing or invalid assets dict'], 'errors': []}
        return {'valid': False, 'warnings': [], 'errors': []}

    for asset_id, asset in assets.items():
        if not isinstance(asset, dict):
            continue

        has_alt_text = isinstance(asset.get('alt_text'), str) and asset['alt_text'].strip() != ''
        has_decorative = asset.get('decorative') is True

        # Warning: asset has neither alt_text nor decorative=true
        if not has_alt_text and not has_decorative:
            warnings.append(
                f'Asset "{asset_id}": has neither alt_text nor decorative=true'
            )

        # Warning: alt_text looks like a filename
        if has_alt_text and _looks_like_filename(asset['alt_text']):
            warnings.append(
                f'Asset "{asset_id}": alt_text looks like a filename: "{asset["alt_text"]}"'
            )

        # Warning: both alt_text and decorative are set
        if has_alt_text and has_decorative:
            warnings.append(
                f'Asset "{asset_id}": both alt_text and decorative are set'
            )

    valid = len([w for w in warnings if 'neither' in w.lower() or 'looks like a filename' in w.lower() or 'both' in w.lower()]) == 0 if warnings else True

    result: Dict[str, Any] = {'valid': valid}
    if require_warnings:
        result['warnings'] = warnings
    else:
        result['warnings'] = []
    result['errors'] = []
    return result


def validate_manifest_file(
    path: str,
) -> Dict[str, Any]:
    """Validate a manifest file at the given path.

    Convenience wrapper that reads JSON from *path* and calls
    :func:`validate_manifest`.
    """
    import json
    try:
        with open(path, 'r') as f:
            manifest = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        return {'valid': False, 'warnings': [f'Cannot read manifest: {e}'], 'errors': []}
    return validate_manifest(manifest)


__all__ = ['validate_manifest', 'validate_manifest_file', '_looks_like_filename']
