# Product development plan

Each round completes one feature or repair. Future items are planned, not implemented claims.

## Current round

accessibility-metadata

## Roadmap

### accessibility-metadata — Per-asset alt text or decorative flag for browser games

Status: done

Acceptance:
- Manifest schema includes optional alt_text (string) and decorative (boolean) fields per asset
- Validator warns when an asset has neither alt_text nor decorative=true
- Validator warns when alt_text looks like a filename
- Validator warns when both alt_text and decorative are set
- Old manifests remain valid (no schema break)

Implementation: `atlas-foundry-147/manifest_validator.py`

Tests: `atlas-foundry-147/tests/test_manifest_validator.py`

---

Alan Vo · [alanvo.net](https://alanvo.net) · [X: @alanvoasi](https://x.com/alanvoasi)
