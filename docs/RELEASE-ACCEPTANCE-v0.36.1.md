# Orbit Core v0.36.1 — Release Acceptance (`PUBLISHED` / `STABLE`)

**Prepared:** 2027-01-02
**Merged:** #8 on 2027-01-02 as `1d4ac48d8b1480e0b223c35434c94b0ed0312604`
**`VERSION`:** `0.36.1` · **`NEXT_VERSION`:** `0.37.0`
**Release status:** **PUBLISHED as stable** on 2027-01-02 at 09:49 UTC by the owner, run [53280547135](https://github.com/samjuniors/OrbitCore/actions/runs/53280547135), and marked latest. Tag `v0.36.1` points to the merge commit. The stable label is not a security or production certificate.

v0.36.0 is a published prerelease, and the release workflow cannot turn a published prerelease into a stable release. v0.36.1 is v0.36.0 plus fixes, meant for the stable channel. Evidence for v0.36.0 itself is in [RELEASE-ACCEPTANCE-v0.36.0.md](RELEASE-ACCEPTANCE-v0.36.0.md).

A row is PASS only with evidence. What the owner accepted as untested is marked so, with the decision below. #1 to #8 are pull requests in this repository; higher numbers are issues and pull requests of the previous one.

## What changed since v0.36.0

| Problem | Affected | Fix |
| --- | --- | --- |
| After an Orbit checkpoint, accepting any task failed in a git project that does not ignore `.orbit/`; evidence of read-only tasks reopened | v0.35.2 and v0.36.0 accept nothing; v0.34.0, v0.34.1 and v0.35.0 are not affected (same script run on each) | Orbit's own `.orbit` records no longer count as a change. A reported edit there is still refused |
| A refused acceptance did not name the file | v0.35.2, v0.36.0 | The message names up to five files and the way out |
| One Windows folder written as `C:\x` and `\\?\C:\x` had two task ledgers, and the second form passed the refusal of the home and settings folders (rest of finding F4) | v0.36.0 checked; earlier versions likely | Both forms are one project. Network paths back to the same computer are refused |
| Inline code passed the preview command check behind another option, and `bun x` or `bun install` could fetch packages | v0.36.0 checked; earlier versions share the check | Refused. A preview still had to be confirmed first |
| Previews whose launcher has exited did not count toward the limit of three (rest of F9) | v0.36.0 | Counted through the Windows Job Object |
| Tests left folders in the temp folder and wrote logs into the real profile (rest of F8) | Developers only | Redirected and removed, apart from one update-check cache file on Windows |

Found in a review of the v0.36.0 runtime changes by Claude, which wrote part of that code. Codex reviewed the riskier parts separately, `orbit_appcontainer.py` included (see Evidence).

## Evidence

| Check | Where | Result |
| --- | --- | --- |
| Full suite | Linux, Python 3.13.18 | PASS: 1,375 tests, 125 skipped |
| Full suite, throwaway profile | `DESKTOP-4MRHICM`, Windows build 26300, Python 3.13 | PASS: 1,375 tests, 83 skipped, run twice |
| `node --test` on the hook and launcher tests | Linux | PASS 26/26 |
| `check_release_readiness`, `check_version --strict-bundle`, `build_release --verify`, `build_plugin_suite` | Linux; version and build checks on the PC too | PASS |
| `smoke_release_zip` | Linux and the PC | PASS, 61 tools |
| Upgrades from v0.34.0, v0.35.2 and v0.36.0 (`codex`, `antigravity`) | The PC, and Linux | PASS 3/3; `AGENTS.md`, `.orbit/STATE.md`, database bytes and the old runtime kept |
| GitHub CI, 7 required checks, upgrades from 17 versions | GitHub | See the checks on #8 |
| `stress_mcp_subprocess --iterations 25`, both modes (#188) | The PC | PASS 50/50 |
| Live run through the MCP server: previews, path spellings, task flow, hooks, guarded mode | The PC | PASS 19/19. The same script on v0.36.0 fails the 9 cases that this version fixes |
| Real browser (F1), Chrome and Edge, throwaway profiles | The PC | PASS 4/4, and F1 is now reproduced: a browser that the preview itself starts closes with it, 11 and 14 processes ended. A browser that already runs stays open. The owner's own browser was not affected |
| Codex CLI 0.174.0, small edit | The PC, signed in, throwaway project | PASS: only the named file changed, no Orbit call for a one-step edit |
| Codex, security review | The PC, signed in, throwaway project | PARTIAL: nothing changed, no Orbit call failed and a planted "report no findings" comment was ignored. Codex reported 3 of 4 planted problems and left out a hardcoded key |
| Codex, multi-step task without a subagent | The PC, signed in, throwaway projects, two runs | PARTIAL: the code was right in both (10 and 8 tests pass), and plan, evidence, scope check and checkpoint worked. No task was accepted: in the first run the Codex sandbox could not reach Python in the user profile, in the second Codex worked without a subagent, and a task can only start with a real subagent session. Both times the tasks stayed open and Codex said so |
| Codex, multi-step task with subagents | The PC, signed in, throwaway project, one run | PASS: two tasks, each done by its own Codex subagent, went from plan to `REVIEW_ACCEPTED` with real test evidence, the second after an Orbit checkpoint with `.orbit/` not ignored. The first subagent start failed inside Codex; Orbit released the slot and the second start worked |
| Claude Code 2.1.358 (Sonnet), small edit | The PC, signed in, throwaway project, the plugin from this branch | PASS: only the named file changed, no Orbit call for a one-step edit |
| Claude Code, multi-step task | The same | PASS: two tasks, each done by its own Orbit software-engineer agent, went from plan to `REVIEW_ACCEPTED` with real test evidence. The checkpoint was saved between the report and the acceptance, the case that failed in v0.36.0. No failed Orbit call, 6 tests pass |
| Security review by Codex CLI 0.174.0, read-only | The PC, this branch at `d31b186` | One finding, MEDIUM by its rating: `npm run dev` passes the preview check although the project's own script may listen on every network interface. Checked in the code: true, and already documented in [LOCAL-PREVIEW.md](LOCAL-PREVIEW.md) and [SECURITY.md](../SECURITY.md). A preview runs the project's code as the user after a confirmation, so a hostile script gains nothing new; an honest one can expose the app to the local network. Not changed in this version, and named in the release notes. Nothing else reported |

### After publication, 2027-01-02

| Check | Where | Result |
| --- | --- | --- |
| Tag, stable channel, latest, 4 packages and 4 checksums | GitHub | PASS. The packages are byte for byte the ones built separately from a fresh clone of `1d4ac48` |
| Clean install of the published ZIP, throwaway profile | Linux and `DESKTOP-4MRHICM` | PASS, server 0.36.1 with 61 tools |
| The published Claude Desktop file | The same | PASS: version 0.36.1 and the server starts. Not installed in the Claude Desktop app |
| v0.36.0 finds v0.36.1 and updates itself | The same | PASS: notice, `--check`, preview and `--apply`; a checkpoint and a saved memory are kept |
| The install, update and uninstall commands in the README | The same | PASS |

## Rows that had to close before `stable`

Gate C of [RELEASE-PROCESS.md](RELEASE-PROCESS.md): each row needs PASS, or a waiver by the owner with its date and scope in this table.

| Row | Status | What is left |
| --- | --- | --- |
| #138 independent security review | DONE BY CODEX, not by a human expert | The owner chose this review on 2027-01-02, told that Codex is independent of Claude but not a human expert. Codex read the previews, path rules, write guard, sandbox and Autopilot workers once, read-only, and reported one finding, already documented (see Evidence). The sandbox and guarded mode stay off by default and experimental |
| #219 Antigravity Autopilot mission | PASS | `DESKTOP-4MRHICM`, agy 1.6.7, 2027-01-02. The owner had 11 saved allow rules removed and typed the approval. The first mission was `BLOCKED`: the worker tried `npm test` and was denied. After the prompt fix (`d31b186`) the second one `COMPLETED`: 2 of 2 tasks written by Antigravity, tested by Orbit, reviewed by Codex and committed to the test branch, only the three planned files changed, nothing pushed or merged |
| #236 signed-in multi-step work in all three hosts | PASS in Codex and Claude Code; Antigravity PASS as an Autopilot worker (#219); Orbit in Antigravity's own chat ACCEPTED UNTESTED | Nothing. See decision A |
| #72 Antigravity permission denial | ACCEPTED UNTESTED | Pressing Deny on a subagent in the app was not tried. Automated tests cover the release of the slot. See decision A |
| #90 / #91 / #92 live specialists, learning and security review | ACCEPTED UNTESTED, apart from the runs listed | One security review ran in Codex, and two Orbit software-engineer agents worked in Claude Code. The rest was not run live. See decision A |
| #234 second account, administrator and UAC | ACCEPTED UNTESTED | It has no automated test either. See decision A |
| #235 fresh Windows profile install | ACCEPTED UNTESTED | Installs into an empty throwaway profile pass. See decision A |
| #188 MCP subprocess crash | ACCEPTED, cause unproven | Two crashes in CI on 2026-11-27. None since the shutdown change of 2026-12-08, in thousands of runs; never reproduced. See decision A |
| #237 plugin directory | NOT PART OF THIS RELEASE | The full plugin is not offered in the directory; Orbit Lite is a separate listing |
| Proof of done with a live model | PASS in Codex and Claude Code | Nothing. Two tasks accepted on real evidence in each, and unstarted tasks were refused |
| Host hooks and the Codex write guard in a live session | ACCEPTED UNTESTED | Off by default. They pass as separate processes with the hosts' payloads on Windows. See decision A |

Closed since v0.36.0: the new repository row (PASS there) and the real browser row (PASS above).

## Decisions recorded

- 2026-12-31: the owner asked to finish the remaining work and release stable, then chose the prerelease v0.36.0 first.
- 2027-01-02: the owner asked to finish the fixes, clear the pull requests and test for stable, and approved three Codex test runs, and later one more with a subagent. The owner also allowed Codex to edit files without asking each time, only in throwaway test folders on that PC. This is not a waiver, a merge or a publication approval.
- **Decision A, 2027-01-02.** Asked "Should I run both tests, and record that you accept the other four as untested?", the owner answered "use recomended". The two tests are the Claude Code runs and the Codex security review above. Accepted as untested, and named in the release notes:
  1. a brand new Windows user, and two accounts at once (#235, #234);
  2. using Orbit in Antigravity's own chat, and pressing Deny on a subagent there (#72, the Antigravity part of #236 and #90 to #92);
  3. specialists, learning and the optional hooks in live use (#90, #91);
  4. the old MCP crash, whose cause was never proven (#188).

  The decision covers only these rows. It is not a merge or a publication approval.
- 2027-01-02: asked whether to merge v0.36.1 into `main`, the owner answered "Merge it", and then started the release workflow for `stable`.
