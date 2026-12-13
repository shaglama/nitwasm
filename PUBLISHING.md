# Before this repository goes public

Every box must be ticked, each with its evidence, before the visibility changes. The decision to publish is the author's. Management gates the push.

- [ ] **Review round 1 is merged:** Savant, Duet, Muse and Gemini, plus Codex's partial. Every finding is either fixed with a test, or listed in Known issues.
- [ ] **The fix round has landed,** each fix with a test that fails before it and passes after.
- [ ] **A suite regeneration script** builds every claimed suite from pinned sources (the spec repo tags, the wast2json version). README's table comes from its output.
- [ ] **Final deep review** by as many model families as are available, with every finding closed or listed.
- [ ] **A self-contained build:** a pinned Nitpick commit (or submodule) and one build command, with no relative path outside the repo.
- [ ] **A scrub,** with the grep output kept:
  - no local paths, user names or e-mail addresses in any blob of the history;
  - no private repo names;
  - `output/` either regenerated or removed.
- [ ] **xAI's terms read** for publishing Grok Build output under MIT. Record the clause.
- [ ] **A similarity read against kanaka/wac,** to confirm no translated code (names, comments, structure), and the credit line kept.
- [ ] **The license holder line and the credit lines confirmed by the author.**
- [ ] **README states limits plainly:** what's out, the known issues, no promises.
