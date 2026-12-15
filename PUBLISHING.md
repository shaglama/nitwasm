# Before this repository goes public

Every box must be ticked, each with its evidence, before the visibility changes. The decision to publish is the author's. Management gates the push.

**Amended by the author, 2026-12-15:** publish under review, with the faults showing honestly. The first two boxes may be open at publication if every unfixed finding is listed in the README's Known issues; the fixes then land in public.

- [ ] **Review round 1 is merged:** Savant, Duet, Muse and Gemini, plus Codex's partial. Every finding is either fixed with a test, or listed in Known issues.
- [ ] **The fix round has landed** (rounds 1 and 2 and packages A1 to R, yes; package F, the final review's 22 confirmed faults, is open and listed in Known issues), each fix with a test that fails before it and passes after.
- [x] **A suite regeneration script** builds every claimed suite from pinned sources (the spec repo tags, the wast2json version). README's table comes from its output.
- [x] **Final deep review** by as many model families as are available, with every finding closed or listed. (2026-12-14: five reads by Claude Fable 5.2 and Claude Opus 5.5, every finding reproduced against V8; all listed in Known issues.)
- [x] **A self-contained build** (`build.sh NITPICK_DIR`, pinned to Nitpick `df875329`; it rebuilds the tested binary byte for byte, sha256 `cfa0a7f18d25649c…`, 2026-12-15): a pinned Nitpick commit (or submodule) and one build command, with no relative path outside the repo.
- [x] **A scrub,** with the grep output kept (2026-12-15: the tree is clean; the history is rewritten in the published copy, with its census kept by management):
  - no local paths, user names or e-mail addresses in any blob of the history;
  - no private repo names;
  - `output/` either regenerated or removed.
- [x] **xAI's terms read** (Consumer ToS of 2026-10-27, §4; Brand Guidelines of 2025-02-14; read 2026-12-13):
  - the user owns the Output;
  - "Written with Grok" must be shown wherever it's published (in README);
  - an AI-generated disclosure (in README);
  - no xAI mark in the name.
- [x] **Any supplemental terms for Grok Build** checked (§3 allows them). (2026-12-15: none exist. The Acceptable Use Policy of 2026-08-14 bars using output to build products that compete with SpaceXSI; an interpreter isn't one.)
- [x] **A similarity read against kanaka/wac** (2026-12-15, wac 8c9da26: no translated code; the shared names are spec terms or generic, the distinctive algorithms differ), to confirm no translated code (names, comments, structure), and the credit line kept.
- [ ] **The license holder line and the credit lines confirmed by the author.**
- [x] **README states limits plainly:** what's out, the known issues, no promises.
