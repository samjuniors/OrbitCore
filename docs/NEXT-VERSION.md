# Orbit Core v0.36.0 — next release (2026-12-31; candidate, owner approval needed)

- **Why 0.36.0 and not 0.35.x:** `main` holds v0.36 work (#240, #257) on top of the v0.35.2 prerelease. v0.34.0 is the latest stable release.
- **In scope:** proof of done (#259), the second half of the write guard (#258), host hooks (#240), Windows preview containment and guarded mode (#257), and the fixes from the Windows test (#260).
- **Out of scope by the v0.36 plan's own gate:** more adoption work. Two rounds reached 1 of 6 unprompted runs against a target of 4, so v0.36 was narrowed to the write guard and proof of done.
- **Off by default and experimental:** guarded mode and the isolated Windows preview. The isolated preview shows no page, and the sandbox has had no independent security review ([#138](https://github.com/samjuniors/Orbit-Core/issues/138)).
- **What stands before `stable`:** [RELEASE-ACCEPTANCE-v0.36.0.md](RELEASE-ACCEPTANCE-v0.36.0.md). Every open row needs evidence or a written owner waiver.
- This page does not authorize a merge, tag or release.

## After v0.36.0 (not scheduled)

- Autopilot tasks with acceptance criteria; the local runner refuses them today.
- Codex `Stop` reminder and Antigravity portable hooks ([#242](https://github.com/samjuniors/Orbit-Core/issues/242)).
- A page in the isolated Windows preview, after the review in #138.

---

## Earlier release notes and roadmap

Everything from the v0.35.1 patch plan back to the original roadmap moved unchanged to [NEXT-VERSION-HISTORY.md](NEXT-VERSION-HISTORY.md). It is historical; open it only when a task needs a past gate or decision.
