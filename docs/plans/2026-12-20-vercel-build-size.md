# Vercel build size

Goal: Reduce the files copied into the static reader while preserving the full installation inventory, web experience and search metadata. Keep the current Vercel budgets and Git integration.

## Implementation and verification

1. Build with `VERCEL=1 python3 -B scripts/build_pages.py` before and after the change at the same catalog revision. Record the relative path, byte count and SHA-256 of each file in `_site/`.
2. Generate manifests from complete skill sources first. Omit only recognized installation payloads with immutable GitHub URLs and SHA-256 records. Leave the existing large-media URL map intact.
3. Keep linked files, runbooks, notices, examples and interactive packages. Keep the Android helper package in play-policy-insights available beside its runbook for direct browser requests. The two named Editonny models run in Python outside the web template. Preserve them locally if a page links to them. Check newly introduced dynamic dependencies before extending this list.
4. Compare retained bytes, render runbooks in both languages, verify manifest downloads and exercise both CLI install modes in temporary directories. Run the publication and browser checks. Keep this change local for review.

## Local measurement

Both builds used catalog revision `d4e28fcc`. The totals measure static output, not browser transfer or retained account storage.

| Output | Before | After |
| --- | ---: | ---: |
| Files | 44,327 | 40,427 |
| Bytes | 599,821,293 | 495,066,575 |
| Bytes under skills/ | 532,355,018 | 427,600,300 |

All 40,427 retained files matched byte for byte. The 3,900 omitted files remain in Git and in installation manifests. Direct, unlinked URLs for those files under the website's /skills/ path may stop working after deployment. Use the revision-specific manifest URL for installation.

To restore a file required by a demo, add a reader reference or narrow the filter in `scripts/site_builder/assets.py`. Reverting this change and rebuilding restores the previous publication policy without migrating skill data.
