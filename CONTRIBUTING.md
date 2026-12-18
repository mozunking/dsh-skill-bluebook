# Contributing

Thank you for considering a contribution. This project is a skill package and
reference implementation for printable A4 review books, so correctness and
privacy matter more than volume.

## Before opening a PR

1. Keep the change focused and describe the problem it solves.
2. Run the lightweight checks:

   ```bash
   python3 -m py_compile scripts/*.py data/*.py
   python3 scripts/validate_tables.py --selftest
   ```

3. If you change page HTML/CSS, check that tables still have equal cell counts
   in every row and that the layout stays within A4 margins.
4. Do not commit `__pycache__`, build caches, local paths, credentials, logs, or
   `.env` files.

## Content rules

- Do not submit copyrighted textbook passages, commercial exercise books,
  photographs, maps, or exam papers you do not have permission to redistribute.
- Remove student names, phone numbers, school-identifying details, and other
  personal information before submitting sample data.
- Mark uncertain facts (textbook edition, answer, source) as "待核" rather than
  guessing.
- Use the light-blue palette and the A4 / double-sided / even-page rules from
  `SKILL.md`.

## Issues

When reporting a bug or a content gap, include:

- the subject, grade, and textbook edition;
- the page or module where it fails;
- the expected behavior and what actually happened;
- a minimal reproduction if possible (do not include private student data).

For larger ideas, open an issue first so the scope can be discussed.
