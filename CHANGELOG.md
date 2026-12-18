# Changelog

Notable changes to the Antao Bluebook skill package. Dates are in 2026.

## v4.3 — 2026-12-16

- **Knowledge-card split**: concept definition is now a separate first card;
  worked examples keep only the full prompt and red "分步做" steps; variants,
  common mistakes, and the per-card self-test are separate cards.
- **Build-time table assertion**: every builder validates that each HTML table
  row has the same cell count and fails the build on mismatch; new
  `scripts/validate_tables.py` (with self-test).
- **English**: 70 short passages can be laid out at 3 passages per page
  (24 pages), plus an index and a review-record page; method cards and drills
  use local final-exam questions when available and label their source.
- **Chinese**: 24 lessons × 7 cards; 8 question types with check points,
  method card, variant, answer template, and self-test; 5 drills per type.
- **Low-fill pages**: fill with genuine self-tests / error-return blocks before
  reflowing; `fill_exempt` is only for structural whitespace.
- **Consistency boundary**: old 2024 history / ethics method books are marked
  "content complete, layout not unified" instead of claiming full alignment.
- **Builder fixes**: light-blue palette, system font stack (no OTF
  `@font-face`), legacy sample `tocpage` fallback.
- Added the 3-page A4 illustrated introduction PDF.
- Repository release: added the full 14-book final sample set (384 pages,
  including the reworked history/ethics method books), GitHub Actions CI, and
  a 1280×640 social preview image. The initial v4.3 verification snapshot was
  372 pages; the current final samples are 384 pages.
- CI actions upgraded to `actions/checkout@v7` and
  `actions/setup-python@v7` (Node 24); the previous v4/v5 runs emitted Node 20
  deprecation notices.
- Scope clarified: the skill applies to any textbook with a table of contents
  (primary through university, vocational and language learning), not only
  K-12. The validated sample set remains seven Grade-7 subjects.

## v4.2 — 2026-12-16

- Double-sided printing is the default: every book must have an even number of
  pages; odd counts add a useful final page (formula recall, review log, or
  self-assessment).
- Print list uses "A4, 100%, long-edge double-sided".
- Added `scripts/duplex_check.py`.

## v4.1 — 2026-12-16

- Method-card order fixed: question-type essence → worked example (with red
  step labels and mnemonic) → common mistakes → apply the mnemonic.
- Every learning card carries a `□会 □模糊 □不会` corner mark.
- English 70-passage / 1,600-word requirement formalized; history, geography,
  biology, and ethics have their own structure reference.
- Acceptance checklist consolidated in `references/蓝宝书验收标准-v4.3.md`
  (named v4.1 at release).

## v4.0 — 2026-12-16

- Added delivery closure: five quality gates, rebuilt `pageplan.json`, low-fill
  exemptions, and mandatory evidence in the delivery note.
- Added subject-specific English/Chinese rules and the AI-use red line.
- Added the source/evidence review and current research references.
