# Investment Comic Textbook Skill

Read `docs/GOAL.md`, `.codex/production_state.json`, `chapters/canonical_character_reference.png`, and scoped hook instructions before production. Treat source maps, OCR, inventories, and proposed corrections as navigation clues, not evidence. Verify claims against source scans.

## No-new-art finish workflow

When the active goal says to finish using existing art, freeze all PNG masters. Do not invoke image generation, redraw, overwrite, or retouch artwork. Identify active episodes only in directories matching `NN-NN`; suffix folders such as `04-01b` are backups and must not enter inventories.

For each episode, reconcile the actual ordered PNG cut IDs with the current script and storyboard. Backfill missing non-art records only from visible current artwork, existing production records, and verified source material. Do not invent missing dialogue, claims, source checks, or review evidence. Keep source printed and physical page numbers separately. Preserve the script, production metadata, review files, chapter manifest, export manifest, and reader in sync.

Generate mobile previews and JPG exports only from the existing approved PNGs. Export eligible episodes individually; never use a whole-repository export command for a scoped finish. Preserve unrelated rows in `upload_ready/NAVER_EXPORT_MANIFEST.csv`. Refresh each supported chapter reader from its root `CHAPTER_NN_PLAN.md`. A reader may list only completed sequential-prefix episodes.

Set an episode to `complete` only when its source/content evidence, current review evidence, export files, manifest rows, and sequential order all pass. Missing source pages, unresolved claims, stale hashes, or failed reviews keep the episode pending. Historical review labels can support frozen-art packaging only when their scope is clear and files/hashes still match; do not fabricate claim-level, story, visual, or mobile audits. Distinguish release-ready packaged chapters from unfinished future source or production work.

## Source and character requirements

Before generating any future art, verify every relevant source claim directly against the selected scan. Leave uncertain claims pending. For each planned cut, record exact source support, learning purpose, dialogue, and storyboard action before art generation. Never reuse archived or explicitly rejected assets as current evidence.

For any future new art, keep comic dialogue in-world and do not mention a textbook or source. Generate Korean lettering and illustration together in one image. Preserve approved designs using `chapters/canonical_character_reference.png` and current per-cut character reviews. The orange-hoodie boyfriend is the student who asks; the beige-blazer sister is the teacher who explains. Verify exact text, speaker, dialogue order, balloon tail, and reading sequence together.

## Source-first production gate

Before image generation, write one source-backed claim and one learning purpose for every planned cut. Draft matching dialogue and storyboard actions. Verify that every story beat teaches the named claim without adding unsupported financial facts. Explain symbols, conditions, exceptions, and results in plain Korean. Store this in `chapters/<episode>/preproduction_gate.json`, listing all planned cut IDs in order, printed and physical source pages, source claim, learning purpose, script/storyboard alignment, and direct verification. Do not generate art until approved.

For comic episodes, plan sequential visual beats with character action and interaction. Labels and teaching boards should support the scene rather than replace it. Lock exact dialogue and line breaks, shape balloons around the text, then compose characters and scene around that layout. If lettering or attribution fails, correct the whole cut; do not patch balloons or text onto finished art.

## Records, validation, and publication

Use UTF-8 Markdown and JSON. Validate JSON after every metadata edit. Keep review hooks scoped to actual active episode folders and evidence already present; a hook must not demand preproduction records for frozen legacy art unless those records are an explicit release condition for that episode. Do not weaken a source or review gate merely to obtain a pass.

Before publication, verify current platform requirements. Keep temporary renders outside the repository. Never overwrite source scans. Do not describe an episode as complete until its source, content, visual review, export, and relevant scoped hook gates pass. Git remains user-managed unless explicitly requested.
