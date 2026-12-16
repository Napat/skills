# Verify the location and the proposed edit

## Point to the right code

Follow the symptom back to the earliest incorrect decision or write. Combine locations when they coincide. Otherwise identify each role explicitly.

| What the reader needs | Evidence |
|---|---|
| จุดที่เห็นอาการ | The caller or reader and what the user or next service observed. |
| ต้นเหตุ | The expression or branch that turns the input into the wrong result. Anchor the inline comment on the closest relevant **changed** line. |
| จุดแก้ | The file that owns the behavior, symbol, inclusive lines on the unpatched revision and operation (replace, insert before/after or remove). Include any other required imports, call sites, tests, generated copies and how to refresh them. |

- Read the numbered lines at the exact reviewed commit. Use the correct repository for each link, especially for services, submodules and generated files. Patch the maintained source. A rendered chart or bundle may only show the symptom.
- Include a file permalink with full commit SHA and line range plus the PR conversation or decision thread if available. For an added line use the new path and right-side SHA. For a deletion verify the left-side SHA and old path, then point separately to where the replacement belongs on the current head. Do not use line numbers from the trial patch.
- A cause outside the diff can still be material. Link it from the changed caller that introduced the problem. If there is no relevant inline location, use a draft summary if authorized and supported, otherwise chat. Never anchor to an unrelated line.
- If no remote is available, use `SHA · path:line–line · symbol` or a truthful local snapshot reference. Check context again just before delivery. Recheck the actual host diff, especially on renames or rebases.

### Optional local check

From the repository under review, set `SKILL_DIR` to this skill's folder. Python 3.10+ and Git are sufficient. The first command locates a source fragment. The second also checks that at least one line of the selected range changed. Supply the actual old-side revision of the PR diff, usually the merge base. The previous review SHA serves a different purpose.

```sh
python3 "$SKILL_DIR/scripts/locate_code.py" "$HEAD_SHA" "$FILE" --text "$FRAGMENT"
python3 "$SKILL_DIR/scripts/locate_code.py" "$HEAD_SHA" "$FILE" --text "$FRAGMENT" --diff-base "$DIFF_BASE" --inline
```

`--side LEFT` selects the old file. Add `--github OWNER/REPO` only for a verified repository on github.com. For multiple matches include more context (pipe literal lines on stdin instead of `--text`) or confirm a numbered source line with `--at N`. Use a reported `changed_lines` entry for an inline candidate. This reads committed UTF-8 source without switching branches. It cannot verify host visibility, the correct remote, or whether the patch works. When Git objects or the helper are unavailable, inspect the host's numbered source and diff directly.

## Test the edit the reader will receive

1. **Observe the failure.** In an isolated snapshot of the exact head, validate fixture values and preconditions, run the smallest reproduction and read back an observable result. For a regression also compare the base. For a test-only fix, demonstrate the old test passes with a deliberately broken behavior, then show the revised test catches it while normal behavior passes.
2. **Try the narrowest complete change.** Use real symbols, imports, data types, query parameters and execution path. Keep the reproduction harness separate from production edits. Include all dependencies of the fix. Test independent remedies separately, then together if they interact. Keep unrelated hardening out of the primary patch. Run relevant compile, type, lint or database checks. If a full test is blocked, pursue a meaningful narrower check and limit the claim to that boundary.
3. **Replay the final version.** Extract the exact proposed diff. On a fresh copy or after verifying the isolated diff contains only those edits, run the same fixture, a working control and an affected neighbor through the changed code. For a transferable patch, check and apply the final diff in a clean copy (e.g. `git apply --check` then `git apply`) before replay. Verify final values or side effects. A clean patch application, successful build, stand-alone rewrite or mock of the changed function alone cannot establish correctness.
4. **Match the comment to the run.** Copy the tested lines directly. If shortening, label the excerpt and link the complete tested change. Never present a call to a new helper without its implementation or a link to the full patch. Rerun after changing any recommended code, revision or dependency. Record the command, environment, fixture, observed before/after values, control and untested scope. State that the candidate is local and distinct from a fix already in the PR.

If the reproduction, control or relevant execution is missing or fails, omit replacement code and SQL. Show the relevant existing line as evidence when useful. Explain the intended behavior and a concrete next test without inventing results. Keep each recommendation scoped to the path actually tested. Avoid declaring a proposal production-ready from a local replay.
