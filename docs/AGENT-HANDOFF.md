# Orbit Core — cross-agent continuity and handoff

> This file is read at the start of every agent session, so it holds only the newest dated snapshot and the handoff contract. Older dated snapshots, including the 2026-11-21 checkpoint that was section 2, moved unchanged to [AGENT-HANDOFF-HISTORY.md](AGENT-HANDOFF-HISTORY.md). Open that file only when a task needs a specific past entry. A dated snapshot can be stale: verify live GitHub state before acting.

## Current snapshot

### 2027-01-02 — v0.36.1 published as stable

- PR #8 merged as `1d4ac48`: fixes on top of v0.36.0, no new features. The owner published `v0.36.1` from that commit as **stable**, and it is marked latest. The published files, a clean install and the update from v0.36.0 were checked on Linux and Windows.
- Worst bug fixed: after an Orbit checkpoint, no task could be accepted in a project that does not ignore `.orbit/` (v0.35.2 and v0.36.0).
- Evidence, and what the owner accepted as untested on 2027-01-02: [RELEASE-ACCEPTANCE-v0.36.1.md](RELEASE-ACCEPTANCE-v0.36.1.md). Live runs pass in Codex and Claude Code, and as an Antigravity Autopilot mission.
- `VERSION` stays 0.36.1 until the next release is prepared. Next: nothing scheduled, see [NEXT-VERSION.md](NEXT-VERSION.md).

### 2027-01-01 — v0.36.0 prerelease published; stable gates remain open

- **This repository, samjuniors/OrbitCore, replaces samjuniors/Orbit-Core**, which GitHub has locked. Files, commit texts and dates are the same. Author metadata was normalized in a few commits of 2026-12-08, so commits after that have new hashes: hashes and issue or PR numbers in older notes belong to the previous repository.
- PR #5 (the complete v0.36.0 candidate) merged on 2026-12-31 as `39674d4c9c77bcc1009c4cef47a05a015366049f`. PR #6 (Orbit Lite links to the new repository) merged as current main HEAD `3169048bda63bd770081917b040e4e36ebfa2eed`.
- GitHub confirms annotated tag `v0.36.0` points to `39674d4c9c77bcc1009c4cef47a05a015366049f`; the GitHub Release was published on 2026-12-31 as a **prerelease**, with release assets and checksums. It is not a stable release.
- Latest observed main CI: run [52993359211](https://github.com/samjuniors/OrbitCore/actions/runs/52993359211), SUCCESS on `3169048`. Green CI does not establish signed-in host acceptance or stable release readiness.
- `VERSION` 0.36.0, `NEXT_VERSION` 0.37.0, 61 MCP tools. The owner requested completion of remaining gates and stable promotion, but that request is not a waiver of open risks or authorization to publish stable.
- Evidence and open rows: [RELEASE-ACCEPTANCE-v0.36.0.md](RELEASE-ACCEPTANCE-v0.36.0.md). Scope: [NEXT-VERSION.md](NEXT-VERSION.md).
- Next: complete each remaining stable gate with exact evidence or a dated owner waiver. Do not publish stable without explicit authorization.

### 2026-12-31 — open PR clean-up in the previous repository (owner request)

- The owner asked on 2026-12-31 to finish and close the open PRs one by one. Verify live state before relying on this list.
- #251 is CLOSED (2026-12-31, by owner approval, on the effective-tool evidence below). Lines below that call it open are older.
- #256 is merged and #250 is closed unmerged. #241 and #245 are closed unmerged: the snapshots on this page and in the history file replace them, and issue #242 holds their Antigravity portable-hook research. One finding of theirs was recorded nowhere else: the MCP 2026-07-28 tools specification says a server's tool list must not vary per connection or as a side effect of other requests, so keep the full catalog as the stable default and test any dynamic toolset against that revision ([source](https://modelcontextprotocol.io/specification/2026-07-28/server/tools), as read on 2026-12-24).
- #240 host hooks: the owner decided on 2026-12-31 that the `SessionStart` resume note is **off by default**. See [HOST-HOOKS.md](HOST-HOOKS.md). Interactive Claude Code, Codex and Antigravity runs are still NOT RUN.
- RAD #136, #137, #139, #140 and #143–#147 are replaced by one combined change, PR #257, merged on 2026-12-31 as `0c265b2`. The nine drafts are closed unmerged and their branches are kept. The manual Windows isolation harness passed all 25 checks in one configuration (`registryRead`), twice, on build 26300. Guarded mode and the isolated preview are off by default, and the isolated preview still requests no capabilities and shows no page. Independent security review is NOT DONE; #138 stays open. CLAUDE.md's release hold still applies: nothing here authorizes a release.
- #255 (Orbit Lite icon, 0.1.5): the owner lifted the 2026-12-30 hold on 2026-12-31. Lines below that call it on hold are older.

## 1. Source of truth and handoff limits

| Source | Owns | Never assume |
| --- | --- | --- |
| GitHub | Exact implementation, branch/commit, open PRs/issues, CI, acceptance evidence, release tags/assets | An unmerged PR is installed; green CI means host/release approval |
| [Orbit Core Notion decisions hub](https://app.notion.com/p/4074f681d48881a7a407c3bdc2054409) | Product intent, decisions, rationale, research, approved priorities | A Notion proposal is implemented or released |
| Local project SQLite and ignored .orbit directory | Project-specific tasks, checkpoints, revisions, recovery and host-operational state | The database or local files automatically follow a Git clone, another computer, or another AI session |

Provider switching transfers **explicit records and source evidence**, not hidden conversations, model context, credentials, host permissions, in-memory processes or uncommitted work. A new agent **must verify actual state**, not silently replay actions. Private/local databases stay local; use the existing Orbit project scan/resume/task/checkpoint MCP tools when the authorized host exposes them. Never upload SQLite/WAL, approval tokens, private host settings, log secrets or unrelated project memory to Git/Notion.

**Agent reading order:** [AGENTS.md](../AGENTS.md) → this document → relevant task branch and PR → relevant code/tests → [Notion decisions hub](https://app.notion.com/p/4074f681d48881a7a407c3bdc2054409). For releases, [RELEASE-PROCESS.md](RELEASE-PROCESS.md) and the exact version acceptance document are mandatory. For Claude Code, [CLAUDE.md](../CLAUDE.md) is a short entry point, **not** another source of truth.

## 2. Dated active engineering snapshot

The newest dated snapshot is under **Current snapshot** above. Earlier snapshots, including the 2026-11-21 checkpoint, are in [AGENT-HANDOFF-HISTORY.md](AGENT-HANDOFF-HISTORY.md).

## 3. Switching protocol (ChatGPT → Claude Code → ChatGPT)

### Before yielding control — outgoing agent

1. Read actual repository/branch/PR state and working tree. Record **branch, full HEAD SHA, base PR and dirty/untracked file counts**. Never hide pending local edits or overwrite another agent's work.
2. Capture objective and scope, approved decisions, changes made, paths touched, tests actually run (commands, environment, exact commit, results), evidence links, blockers, release/host gates, pending processes and the **single next safe action**.
3. If Orbit MCP is connected and authorized, read/resume the correct project and record its existing revisioned checkpoint/task/ledger state **using its real APIs**. Do not fabricate a checkpoint or treat tool discovery as a successful write. Leave local SQLite/WAL intact.
4. Save **private operational detail** in project-local ignored `.orbit/` using existing project checkpoint conventions. Publish only a **redacted summary** via the current GitHub draft branch/PR and append durable **product decisions** to the existing Orbit Notion hub. Do not copy an entire session transcript, raw credentials, local filesystem paths, host approval tokens or private evidence into a public commit.
5. Confirm any issued write completed. Report **NOT VERIFIED** for any attempted but unconfirmed action. Stop issuing writes after handing over ownership; never allow two agents to mutate the same files/checkpoint concurrently.

### On taking control — incoming agent

1. Read this file, AGENTS.md, the task's PR/evidence and the Notion hub. Requery live GitHub status and verify source HEAD, actual working tree, existing local Orbit state and host/permission availability.
2. Compare the prior handoff's exact SHA/branch/revision to what is truly present. On mismatch, **pause writes, reconcile and preserve both versions**; do not replay uncertain installs, approvals, merges or irreversible actions.
3. Restore only **the relevant project's** state. If local `.orbit` or SQLite isn't accessible, work from sanitized shared records and mark local revision/host checks **BLOCKED or NOT VERIFIED** rather than pretending to have loaded them.
4. Continue one bounded authorized action on an appropriate branch. Re-run impacted tests and record evidence. Do not inherit permission grants from an earlier model/host.

### Minimal read-only terminal checks

```bash
git status --short
git branch --show-current
git rev-parse HEAD
git log -1 --format='%H %s'
```

Use the connected host's approved read-only GitHub/Notion tools when no terminal is available. Commands above do not prove that ignored SQLite or other local state has been recovered.

## 4. Handoff record template (fill at every meaningful milestone)

Keep one **current handoff per workstream**, linked from the active draft PR or its comment. Update/supersede the prior handoff instead of spawning competing files. This template is intentionally plain text and works in GitHub, Notion, Claude Code and ChatGPT.

```text
ORBIT CORE HANDOFF — YYYY-MM-DD HH:MM timezone
From agent/host:                 To agent/host:
Project: samjuniors/OrbitCore (never another product)
Objective and scope:
Branch / base / full HEAD SHA:
Open PR(s) / issue(s):
Working tree: clean | dirty (counts only); unpushed work:
Version / published baseline (verified with URL and date):
Completed changes (IMPLEMENTED vs VERIFIED):
Checks: command + platform + source SHA + PASS/FAIL/BLOCKED/NOT RUN:
Native IDE / permission / browser acceptance:
Local Orbit project key + checkpoint/task revision (no secrets):
Local-only/private evidence location (reference, not contents):
Notion decision page / approved vs proposed:
Outstanding bugs, risks, blockers and owner decisions:
Pending processes / unresolved side effects / cleanup:
Next single safe action + expected acceptance evidence:
Explicit limits (no merge/release/install/credential change unless approved):
Handoff saved where / receiving agent verification result:
```

**Status vocabulary:** PROPOSED, APPROVED, IMPLEMENTED, VERIFIED for decisions/implementation; **PASS, FAIL, BLOCKED, SKIPPED, NOT RUN, NOT VERIFIED** for tests/gates. A PR comment, model statement, checklist or agent-generated receipt is **not** evidence of a host action without independent confirmation.

## 5. Ready-to-use resume prompt

> You are continuing **Orbit Core** only, repository https://github.com/samjuniors/OrbitCore. First read AGENTS.md, docs/AGENT-HANDOFF.md, the current task PR and its exact-head acceptance record, plus the Orbit Core Notion decisions hub. Compare current GitHub branch/commit/CI with the handoff snapshot, then inspect local .orbit/SQLite checkpoint **only if connected and authorized**. Report discrepancies and verified vs not-verified work. Preserve uncommitted work, credentials and host permissions; do not touch paused Orbit Commander or other repositories. Continue the smallest approved next action on a draft branch, add regression evidence and update the handoff for the next ChatGPT/Claude Code switch. Never merge, install or release without explicit owner permission.

## 6. Updating the handoff itself

At the end of each meaningful task, update **this single handoff record** only for shared engineering summary and actionable pointers; preserve dated historical evidence instead of rewriting it as current. Put detailed version/host acceptance in the **existing** `docs/RELEASE-ACCEPTANCE-vX.Y.Z.md`, product decisions in the **existing** Notion hub, and ephemeral task/checkpoint data in **local** SQLite/`.orbit`. Link rather than duplicate. If a new agent can't access one source, record that constraint explicitly and do not infer its contents.

When you add a new dated snapshot, put it under **Current snapshot** and move the one it replaces to the top of [AGENT-HANDOFF-HISTORY.md](AGENT-HANDOFF-HISTORY.md) unchanged, so this file stays small enough to read in full every session.
