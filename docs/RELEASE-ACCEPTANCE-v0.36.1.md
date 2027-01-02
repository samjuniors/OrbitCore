# Orbit Core v0.36.0 — Release Acceptance (`PRERELEASE PUBLISHED` / `STABLE NOT AUTHORIZED`)

**Reconciled:** 2027-01-01
**Repository:** samjuniors/OrbitCore since 2026-12-31. It replaces samjuniors/Orbit-Core, which GitHub has locked. #1 to #7 are pull requests here; every higher number is an issue or pull request of the previous repository. Its `main` `0a7e927` has the same files as `563a6e6` here.
**Merged candidate:** PR #5 merged 2026-12-31 as `39674d4c9c77bcc1009c4cef47a05a015366049f`; it included the complete v0.36.0 candidate and PRs #1–#4.
**Published prerelease:** annotated tag `v0.36.0` points to `39674d4c9c77bcc1009c4cef47a05a015366049f`; GitHub Release published 2026-12-31 as a prerelease with assets and checksums. PR #6 then merged as current main HEAD `3169048bda63bd770081917b040e4e36ebfa2eed`.
**`VERSION`:** `0.36.0` · **`NEXT_VERSION`:** `0.37.0`
**Release status:** **PRERELEASE PUBLISHED; STABLE NOT AUTHORIZED.** The published prerelease is not a stable release. A marketplace install and an update check from the new address passed in a disposable profile; an install by a real user has not been observed. Stable promotion requires each open gate below to pass or have a dated, scoped owner waiver and explicit stable-release approval.

A row is PASS only with evidence. No waiver is recorded here: the owner has not given one for v0.36.0.

## Scope

| Change | Pull request | State |
| --- | --- | --- |
| New repository address; CI pins the commits of earlier versions | #1 | Merged in #5 |
| Proof of done | #3 | Merged in #5 |
| Write guard, second half: git compared with the report, Codex edits | #2 | Merged in #5 |
| Fixes from the Windows test | #4 | Merged in #5 |
| Complete v0.36.0 candidate | #5 | Merged 2026-12-31 as `39674d4` |
| Orbit Lite links to the new repository | #6 | Merged 2026-12-31 as `3169048` |
| Host hooks, off by default | #240 | On `main` |
| Windows preview containment; guarded mode and isolated preview, off by default | #257 | On `main` |

The v0.36 plan stopped further adoption work: two rounds reached 1 of 6 unprompted runs against a target of 4. The owner requested stable promotion on 2026-12-31. The prerelease was subsequently published as `v0.36.0`; this does not waive the open acceptance gates below. Stable promotion remains blocked until every row is PASS or has a dated, scoped owner waiver, followed by explicit stable-release approval.

## Automated evidence

| Check | Where | Result |
| --- | --- | --- |
| Every test module | Linux, Python 3.13.18 | PASS — 1,368 tests, 123 skipped |
| `node --test` on the hook and launcher tests | Linux | PASS — 26/26 |
| `prepare_release_candidate.py`, `check_release_readiness.py`, `check_version.py --strict-bundle` | Linux | PASS |
| `build_release.py --verify`, `build_plugin_suite.py --check` | Linux | PASS |
| `smoke_release_zip.py` | Linux | PASS — `DISPOSABLE_INSTALL_AND_STDIO_SMOKE_PASS`, 61 tools |
| Disposable upgrades from 16 versions, v0.24.1 to v0.35.2 (`codex`; `antigravity` too from v0.31.0) | Linux | PASS 16/16 |
| Database written by the v0.35.2 runtime, opened and finished by v0.36.0 | Linux; CI also runs it on Windows | PASS |
| `claude plugin validate --strict --profile directory`, marketplace validate (Claude Code 2.1.358) | Linux | PASS, nothing to report |
| Previous repository, CI on the write guard (#258 there) | GitHub, Linux and Windows | PASS |
| Previous repository, CI on proof of done (#259 there) | GitHub | Linux PASS. Windows: all 1,358 tests PASS (48 skipped); the upgrade rehearsals NOT RUN, because GitHub refused to fetch the old tags |
| Previous repository, CI on the Windows fixes (#260 there), first version | GitHub | Linux PASS. Windows FAIL: 1,330 tests, the new F3 test failed in all three rounds. Fixed after that run; the fix passed in the candidate's CI below |
| F3 fix, only `orbit_windows_job.py` with a small probe | `DESKTOP-4MRHICM`, Python 3.13 | PASS: port free after stop 10 of 10, against 0 of 10 with the first version of the fix |
| GitHub CI on the candidate `18fb2b1` (#5) | GitHub, Linux and Windows | PASS 14/14. Windows: 1,368 tests, 49 skipped, and 16/16 upgrade rehearsals |
| Release workflow run [52990896872](https://github.com/samjuniors/OrbitCore/actions/runs/52990896872) | GitHub | PASS on `39674d4`, started by the owner; the account check ran for real. 8 assets; checksums match and the 3 ZIPs equal a local build |
| Marketplace install and update check from the new address | Linux, disposable profile | PASS: v0.36.0, files equal to `main`, 61 tools |
| GitHub CI on merged main | GitHub | Latest observed main run [#52993359211](https://github.com/samjuniors/OrbitCore/actions/runs/52993359211) SUCCESS on `3169048`; this is not host acceptance |

## Windows test of `main` `0a7e927` (2026-12-31, `DESKTOP-4MRHICM`, Python 3.13.17)

Run before #1 to #4, so it does not cover them. Real previews with npm and Python stopped with every child, also when the host quit or crashed, where v0.35.2 left processes running. 17 of 18 hook cases passed. Guarded mode passed apart from the folder-spelling finding. 50 of 50 MCP stress runs passed (#188). One signed-in Codex 0.174.0 run (resume, preview start and stop, checkpoint preview) passed with Orbit named in the prompt.

| Finding | Decision |
| --- | --- |
| F1 a browser opened by a preview closes with it | Reduced (`BROWSER=none`); the rest is documented as a known limitation. The browser case itself is inferred, not reproduced |
| F2 arguments interpreted by `cmd.exe` | Fixed, with tests. The same cause in the Autopilot runner is fixed too |
| F3 `STOPPED` before the server is gone | Fixed on the second try, with a Windows test; see the evidence table |
| F4 locked project under another path spelling | Fixed for the lock. Separate task ledgers for one folder written two ways are not changed |
| F5 home folder missing in previews | Fixed |
| F6 `py -3.12` in the Codex example | Documented |
| F7 `http.server` and `--host` on every interface | Fixed for the command line; a project's own script can still do it |
| F8 test hygiene | One test fixed and the v0.35.2 rehearsal added to CI. Temp folders that tests leave behind remain |
| F9 smaller limits | Documented in LOCAL-PREVIEW.md, except that previews with an exited launcher do not count toward the limit of three |

## Open before `stable`

| Row | Status | What is left |
| --- | --- | --- |
| New repository | PASS for v0.36.0 | Marketplace install, update check and the release workflow's account check all ran against the new address (table above). Copies up to v0.35.2 keep asking the old, locked repository for updates |
| #138 independent security review | NOT DONE | Claude wrote part of this code, so its own reading does not count. The sandbox stays off and experimental |
| #219 Antigravity Autopilot mission | NOT RUN | The owner first removes the Antigravity allow rules, then runs one mission in a normal terminal |
| #236 signed-in multi-step work in all three hosts | NOT RUN | One Codex run above covers tool calls only |
| #72 Antigravity permission denial | NOT RUN | Needs the signed-in app |
| #90 / #91 / #92 live specialists, learning and security review | NOT RUN | Source tests pass; live Codex and Antigravity runs are missing |
| #234 second account, administrator and UAC | NOT RUN | Needs a second Windows account |
| #235 fresh Windows profile install | NOT RUN | Needs a new Windows user |
| #188 MCP subprocess crash | OWNER DECISION | Not seen again since #216; never reproduced, so no root cause |
| #237 plugin directory | CLI PASS; portal NOT RUN | The portal scan needs the owner's sign-in |
| Proof of done with a live model on any host | NOT RUN | Tests and a run through the packaged MCP server only |
| Host hooks and Codex write guard in a live session | NOT RUN | Headless Claude Code ran the session-start note; Codex and Antigravity have not run any |
| Real browser and a preview on Windows (F1) | NOT RUN | |

Gate C of [RELEASE-PROCESS.md](RELEASE-PROCESS.md) asks the owner to approve every remaining unverified risk. For `stable`, each row above needs PASS or a waiver with its date and scope in this table.

## Decisions recorded

- 2026-12-13: the owner chose the four v0.36 must-haves.
- 2026-12-20: the owner stopped adoption work at 1 of 6.
- 2026-12-31: the owner asked to finish the remaining work and release stable. This is a go to build and prepare. It is not a waiver of any row, a merge or a publication approval.

## Reconciliation note — 2027-01-01

The earlier copy of this file incorrectly said no tag/release existed and that the candidate had not merged. Live GitHub evidence now confirms PR #5 merged as `39674d4`, tag `v0.36.0` points to that commit, and the GitHub Release is published as a prerelease. PR #6 subsequently merged as main HEAD `3169048`. The open stable acceptance gates above remain in force; this correction does not authorize stable publication or waive any risk.
