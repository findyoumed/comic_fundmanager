# Repository Guidelines

## Project Structure

This repository creates Korean investment study comics from scanned source material. `chapters/<NN-NN>/scroll/` holds vertical PNG masters, with episode manifests and review records alongside them. `upload_ready/naver_challenge/<NN-NN>/` holds exported JPGs, indexed by `upload_ready/NAVER_EXPORT_MANIFEST.csv`. Project plans, source crosswalks, and completion records live in `docs/`; reader pages are in `docs/readers/`. Source scans are under `책_투자자산운용사_p1476/` or `책_투자자산운용사_p1195/`. Record printed and physical page numbers separately. The shared character reference is `chapters/canonical_character_reference.png`; `scripts/` contains production utilities, and `.codex/hooks/` contains validation.

## Build and Review Commands

- `python scripts/01_대본준비_및_업로드JPG변환.py export 07-08` converts one episode’s ordered PNG masters to Naver JPGs and updates only that episode’s manifest rows. Use after all planned cuts exist and have been reviewed.
- `python .codex/hooks/book_hooks.py --scope 07- --release-episodes 07-08,07-09,07-10,07-11` checks this reviewed Chapter 7 publication batch, including current review hashes, JPGs, 390px derivatives, and manifest rows. Use the whole-chapter `--scope 07-` gate before declaring Chapter 7 complete.
- `python scripts/06_인쇄용_PDF_만들기.py 07-08 --pdf` creates printable HTML and PDF output; `--open` opens the HTML for inspection.
- `python scripts/05_만화보기_웹페이지_만들기.py 07` refreshes the Chapter 7 reader after episode changes. Only episodes already marked `complete` appear as finished.

There is no dedicated automated test suite. Review source pages and rendered art directly, including at 390px mobile width, then run the relevant scoped hook.

## Content, Style, and Naming

Read the cited source pages before writing. Map each cut to a source claim, learning purpose, dialogue, and storyboard action. Do not invent unreadable or absent content; leave affected cuts pending. Keep scripts, production metadata, chapter metadata, and visible art synchronized. Use UTF-8 Markdown/JSON and four-space Python indentation. Episode folders use `NN-NN`; cuts use ordered names such as `07-08-001.png`. Keep Korean lettering legible, vary composition when useful, and preserve approved character designs using `chapters/canonical_character_reference.png` and current per-cut character reviews. Fix roles before drawing: the orange-hoodie boyfriend is the student and asks; the beige-blazer sister is the teacher and explains. If the girlfriend is the learner in a cut, label that explicitly. For every cut, verify the exact text, character, dialogue order, and balloon-tail target together; reject any reversed attribution.

Follow `docs/GOAL.md` and `.codex/production_state.json` for the authorized scope. If a user explicitly restarts production, archive superseded files outside the repository and do not reuse their art, claims, or review marks. Keep temporary renders in the operating system temp directory. Never overwrite source scans.

## Commits and Pull Requests

Recent commit subjects use short update-oriented wording (for example, `Update comic project`). Keep changes scoped and summarize affected episodes and printed pages. For artwork changes, include mobile-width previews and report the relevant source and hook review. Do not describe an episode as complete until its content, visual, export, and review gates pass.
