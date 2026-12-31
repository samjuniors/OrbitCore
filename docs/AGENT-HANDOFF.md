# Orbit Core — cross-agent continuity and handoff

> This file is read at the start of every agent session, so it holds only the newest dated snapshot and the handoff contract. Older dated snapshots, including the 2026-11-21 checkpoint that was section 2, moved unchanged to [AGENT-HANDOFF-HISTORY.md](AGENT-HANDOFF-HISTORY.md). Open that file only when a task needs a specific past entry. A dated snapshot can be stale: verify live GitHub state before acting.

## Current snapshot

### 2026-12-31 — open PR clean-up (owner request)

- The owner asked on 2026-12-31 to finish and close the open PRs one by one. Verify live state before relying on this list.
- #251 is CLOSED (2026-12-31, by owner approval, on the effective-tool evidence below). Lines below that call it open are older.
- #256 is merged and #250 is closed unmerged. #241 and #245 are closed unmerged: the snapshots on this page and in the history file replace them, and issue #242 holds their Antigravity portable-hook research. One finding of theirs was recorded nowhere else: the MCP 2026-07-28 tools specification says a server's tool list must not vary per connection or as a side effect of other requests, so keep the full catalog as the stable default and test any dynamic toolset against that revision ([source](https://modelcontextprotocol.io/specification/2026-07-28/server/tools), as read on 2026-12-24).
- #240 host hooks: the owner decided on 2026-12-31 that the `SessionStart` resume note is **off by default**. See [HOST-HOOKS.md](HOST-HOOKS.md). Interactive Claude Code, Codex and Antigravity runs are still NOT RUN.
- RAD #136, #137, #139, #140 and #143–#147 are replaced by one combined change, PR #257, merged on 2026-12-31 as `0c265b2`. The nine drafts are closed unmerged and their branches are kept. The manual Windows isolation harness passed all 25 checks in one configuration (`registryRead`), twice, on build 26300. Guarded mode and the isolated preview are off by default, and the isolated preview still requests no capabilities and shows no page. Independent security review is NOT DONE; #138 stays open. CLAUDE.md's release hold still applies: nothing here authorizes a release.
- #255 (Orbit Lite icon, 0.1.5): the owner lifted the 2026-12-30 hold on 2026-12-31. Lines below that call it on hold are older.

### 2026-12-30 — live reconciliation (Orbit Lite 0.1.4 live; 0.1.5 icon PR on hold), Orbit Lite lines updated 2026-12-31

- Canonical public repository reverified: [samjuniors/Orbit-Core](https://github.com/samjuniors/Orbit-Core), repository id 1433883357, default branch main. Live main ref is `80671d5486dd6a7614fed0b6f68943c773df85c0`. Main push CI [#52641674155](https://github.com/samjuniors/Orbit-Core/actions/runs/52641674155) completed successfully. Repository is not archived; connected GitHub permissions include push/admin.
- Latest release inventory rechecked through the GitHub releases API: v0.35.2 remains the latest prerelease (2026-12-26); v0.34.0 remains latest stable. v0.35.1 is historical/superseded, not a pending publication candidate. Do not promote v0.35.2 to stable without the outstanding host/security evidence.
- Live open PR search returned 14 PRs: #255, #250, #240, #241, #245, and RAD drafts #136, #137, #139, #140, #143–#147. Open issue search returned 14 issues: #251, #242, #236, #138, #92, #91, #90, #188, #72, #219, #237, #235, #234, #233. Branch search returned 28 names with continuation cursor; branch inventory is not exhaustive.
- Orbit Lite PR #254 [README restore / 0.1.4](https://github.com/samjuniors/Orbit-Core/pull/254) is CLOSED/MERGED. Main `plugins/claude-code/orbit-lite/.claude-plugin/plugin.json` verifies version 0.1.4. Exact PR-head workflow [#52640377404](https://github.com/samjuniors/Orbit-Core/actions/runs/52640377404) and main push workflow [#52641674155](https://github.com/samjuniors/Orbit-Core/actions/runs/52641674155) completed successfully. PR #254 restores README text after directory refusal; its author-reported full unit suite and strict checks are in the PR body. **0.1.4 is live in the directory:** the owner reported on 2026-12-30 that the portal check passed and the version went live, and on 2026-12-31 the directory copy installed in the owner's Claude account was version 0.1.4 and identical to `plugins/claude-code/orbit-lite` at `80671d5`.
- Security issue [#251](https://github.com/samjuniors/Orbit-Core/issues/251) remains OPEN, but live main now has the static least-privilege repair merged: PR #252 restored explicit tool lists on the seven agents that had lost them; PR #253 only removed a misleading design-tool string; PR #254 restored the README paragraph and raised the bundle to 0.1.4. Direct inspection of all 15 main-branch agent files confirms 7 read-only agents have `Read, Grep, Glob`; the writer has `Read, Grep, Glob, Edit, Write`; and 7 implementation agents have `Read, Grep, Glob, Edit, Bash, Write`. `tests/test_plugin_suite.py` contains `test_orbit_lite_agents_keep_tool_allowlists`. PR #252 reports a 1,150-test suite and strict validation PASS.
- Effective-tool evidence for #251 (2026-12-31, Linux cloud session, Claude Code 2.1.358, installed 0.1.4 copy): (a) all 15 agents were started against a local stand-in for the model API with a stub MCP server connected, and the tools offered were 7 read-only agents `Read, Grep, Glob`; writer `Read, Grep, Glob, Edit, Write`; 7 implementation agents `Read, Edit, Write, Bash`. No agent was offered web, Agent or MCP tools, although the parent session had them. (b) Signed in with a real model, `orbit-research-agent` and `orbit-backend-agent` reported the same tools about themselves, plus the harness's own `SubagentHandback`. `Grep` and `Glob` are listed for the implementation agents but were not offered as separate tools. Limits: 13 agents were not run with a real model, no forbidden call was attempted, and Windows was not tested. #251 stays OPEN for the owner to decide.
- PR #255 [Orbit Lite icon / 0.1.5](https://github.com/samjuniors/Orbit-Core/pull/255) is OPEN/DRAFT, head `7576f664dcfc34e13564d654d74cb16e58fae41d`, mergeable=true, base main. Exact-head workflow [#52648781346](https://github.com/samjuniors/Orbit-Core/actions/runs/52648781346) completed successfully. Diff is limited to icon, manifest version 0.1.5 and changelog. **HOLD by owner decision (2026-12-30):** the icon ships with the next real Orbit Lite change, so that users don't get a second update for an icon alone. The 0.1.4 listing is no longer what it waits for. Do not merge based only on CI.
- PR #250 handoff branch head `0287638c394156b28b090801d47754295c0fa687`; exact-head workflow [#52341210152](https://github.com/samjuniors/Orbit-Core/actions/runs/52341210152) is now completed SUCCESS (correcting the earlier queued status). On 2026-12-31 GitHub reports it mergeable but behind main (base `187e6bf...` versus `80671d5...`), and it edits the same handoff files as this branch. Do not merge it; this branch replaces its snapshot. Its v0.35.1 superseded note is now in [RELEASE-ACCEPTANCE-v0.35.1.md](RELEASE-ACCEPTANCE-v0.35.1.md). #240/#241/#245 remain open drafts; RAD #136–#147 remain HOLD.
- Public research checked 2026-12-30: current Claude Code subagent docs describe per-agent tool restrictions and inherited parent permission rules; Google Antigravity changelog/docs describe plugin hook/command review, manual trust confirmation and distinct native/portable hook surfaces. Orbit should never automate plugin trust confirmation. Sources: [Claude Code subagents](https://code.claude.com/docs/en/sub-agents), [Antigravity changelog](https://antigravity.google/docs/changelog/?tab=cli), [Antigravity hooks](https://antigravity.google/docs/hooks/?tab=cli). These vendor docs do not substitute for signed-in host tests.
- No suitable connected local execution checkout or signed-in host was available in the 2026-12-30 run. No effective-tool test, portal scan, Windows UAC/fresh-profile test, .orbit/SQLite inspection or three-host mission is claimed from that run. Orbit ChatGPT plugin connector is not exposed; GitHub and Notion integrations were used. No merge, release, installation, deployment, paid spend or host permission change occurred. Orbit Commander remains paused.
- Next: owner decides whether the evidence above closes #251 or a Windows check comes first; retain the static allowlist regression test. Keep #255 draft until the next real Orbit Lite change. Owner decides whether to close stale PR #250; preserve release and RAD holds.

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
Project: samjuniors/Orbit-Core (never another product)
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

> You are continuing **Orbit Core** only, repository https://github.com/samjuniors/Orbit-Core. First read AGENTS.md, docs/AGENT-HANDOFF.md, the current task PR and its exact-head acceptance record, plus the Orbit Core Notion decisions hub. Compare current GitHub branch/commit/CI with the handoff snapshot, then inspect local .orbit/SQLite checkpoint **only if connected and authorized**. Report discrepancies and verified vs not-verified work. Preserve uncommitted work, credentials and host permissions; do not touch paused Orbit Commander or other repositories. Continue the smallest approved next action on a draft branch, add regression evidence and update the handoff for the next ChatGPT/Claude Code switch. Never merge, install or release without explicit owner permission.

## 6. Updating the handoff itself

At the end of each meaningful task, update **this single handoff record** only for shared engineering summary and actionable pointers; preserve dated historical evidence instead of rewriting it as current. Put detailed version/host acceptance in the **existing** `docs/RELEASE-ACCEPTANCE-vX.Y.Z.md`, product decisions in the **existing** Notion hub, and ephemeral task/checkpoint data in **local** SQLite/`.orbit`. Link rather than duplicate. If a new agent can't access one source, record that constraint explicitly and do not infer its contents.

When you add a new dated snapshot, put it under **Current snapshot** and move the one it replaces to the top of [AGENT-HANDOFF-HISTORY.md](AGENT-HANDOFF-HISTORY.md) unchanged, so this file stays small enough to read in full every session.
