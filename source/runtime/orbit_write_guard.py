"""Write guard: keep native edits inside the active Orbit task scope.

Two checks share one rule set (orbit_tasks.is_protected and the reserved
write_paths of RESERVED/RUNNING tasks):

* ``decide_write`` runs before a host file edit (the opt-in Claude Code
  or Codex PreToolUse hook). While any task is active for the project, an edit must
  stay inside the project, inside the union of active task scopes, and off
  protected control paths. With no active task it makes no decision.
* ``observe_changes`` runs when a task is reported done and again at review.
  It looks at the real files and at git, including commits made since the task
  started, instead of trusting the caller's list alone.

Limits: this guards file-edit tools only. A shell command, a package script
(for example an npm "postinstall" in package.json) or any other process can
still write anywhere the host lets it. It is a mistake guard, not a sandbox.
"""
from __future__ import annotations

import hashlib
import json
import os
import sqlite3
import subprocess
from pathlib import Path

import orbit_tasks

EDIT_TOOLS = {"Write", "Edit", "MultiEdit", "NotebookEdit"}
MAX_GIT_OUTPUT = 256 * 1024
MAX_GIT_LISTING = 32 * 1024 * 1024
GIT_TIMEOUT = 20


def active_scopes(conn):
    """All RESERVED/RUNNING tasks as (project_root, task_key, write_paths)."""
    try:
        rows = conn.execute(
            "SELECT project_root, task_key, write_paths FROM orbit_agent_tasks "
            "WHERE status IN ('RESERVED','RUNNING')"
        ).fetchall()
    except sqlite3.Error:
        return []
    result = []
    for root, task_key, paths in rows:
        try:
            scopes = json.loads(paths)
        except (TypeError, ValueError):
            scopes = []
        result.append((root, task_key, scopes if isinstance(scopes, list) else []))
    return result


def _inside(child, parent):
    try:
        child.relative_to(parent)
        return True
    except ValueError:
        return False


def _relative(target, root):
    """Both the literal and the symlink-resolved relative path, or None if outside."""
    literal = Path(os.path.abspath(target))
    resolved = Path(os.path.realpath(target))
    out = []
    for path, base in ((literal, Path(os.path.abspath(root))), (resolved, Path(os.path.realpath(root)))):
        if not _inside(path, base):
            return None
        rel = path.relative_to(base).as_posix()
        if rel in ("", "."):
            return None
        out.append(rel)
    return out


def _in_scope(rel, scopes):
    norm = orbit_tasks._norm(rel)
    return any(norm == orbit_tasks._norm(s) or
               (s.endswith("/") and norm.startswith(orbit_tasks._norm(s)))
               for s in scopes)


def decide_write(conn, cwd, target):
    """Return None (no decision) or a short deny reason for one file edit."""
    if not isinstance(target, str) or not target:
        return None
    base = Path(orbit_tasks.plain_path(cwd)) if isinstance(cwd, str) and cwd else Path.cwd()
    target_path = Path(orbit_tasks.plain_path(target))
    if not target_path.is_absolute():
        target_path = base / target_path
    cwd_real = Path(os.path.realpath(base))
    target_real = Path(os.path.realpath(target_path))
    groups = {}
    for root, task_key, scopes in active_scopes(conn):
        root_real = Path(os.path.realpath(root))
        if _inside(cwd_real, root_real) or _inside(target_real, root_real):
            entry = groups.setdefault(root, ([], []))
            entry[0].append(task_key)
            entry[1].extend(scopes)
    if not groups:
        return None
    for root, (keys, scopes) in sorted(groups.items()):
        names = ", ".join(sorted(keys)[:5])
        rel = _relative(target_path, root)
        if rel is None:
            return (f"Orbit write guard: an Orbit task is active here ({names}) and this file "
                    "is outside its project. Finish or release the task first.")
        if any(orbit_tasks.is_protected(r) for r in rel):
            return ("Orbit write guard: this is a protected control path (CI workflow, git "
                    "hook, agent or host settings, or credentials). Edit it yourself outside "
                    "an Orbit task.")
        if not all(_in_scope(r, scopes) for r in rel):
            return (f"Orbit write guard: this file is outside the write scope of the active "
                    f"Orbit task ({names}). Re-plan the task to include it, or finish the task first.")
    return None


def _git(root, *args, data=None, limit=None):
    """Raw stdout of one read-only git command as (bytes, None), or (None, reason).

    Repository config is not trusted to run code during the check: fsmonitor
    and the untracked cache are switched off for this one command.
    """
    try:
        done = subprocess.run(
            ["git", "-c", "core.fsmonitor=false", "-c", "core.untrackedCache=false",
             "-C", str(root), *args],
            capture_output=True, timeout=GIT_TIMEOUT, check=False,
            **({"stdin": subprocess.DEVNULL} if data is None else {"input": data}),
        )
    except subprocess.TimeoutExpired:
        return None, "GIT_TIMEOUT"
    except (OSError, subprocess.SubprocessError):
        return None, "GIT_UNAVAILABLE"
    if done.returncode != 0:
        return None, "GIT_STATUS_FAILED"
    if len(done.stdout) > (limit or MAX_GIT_OUTPUT):
        return None, "GIT_OUTPUT_TOO_LARGE"
    return done.stdout, None


def head_commit(root):
    """Full commit ID of HEAD, or None without git, a repository or a first commit."""
    out, problem = _git(root, "rev-parse", "--verify", "--quiet", "HEAD^{commit}")
    return None if problem else out.decode("ascii", "replace").strip()


def _orbit_record(path):
    """True for Orbit's own project records, such as .orbit/STATE.md.

    The checkpoint tool writes there while a task runs. The folder stays a
    protected path for edits and for reported changes; git showing it is normal.
    """
    return ".orbit" in path.split("/")[:-1]


def _git_changed(root, base_commit=None):
    """Changed and untracked paths as (paths, None), or (None, reason) when git could not tell.

    Paths are relative to the top of the repository. With base_commit, changes
    committed since that commit are included, so committing cannot hide them.
    Orbit's own .orbit records are left out.
    """
    out, problem = _git(root, "status", "--porcelain=v1", "-z",
                        "--untracked-files=all", "--no-renames")
    if problem:
        return None, problem
    paths = {os.fsdecode(entry[3:]) for entry in out.split(b"\0") if len(entry) > 3}
    if base_commit:
        out, problem = _git(root, "diff", "--no-ext-diff", "--no-textconv", "--no-renames",
                            "--name-only", "-z", base_commit, "HEAD", "--")
        if problem:
            return None, "GIT_BASE_UNAVAILABLE" if problem == "GIT_STATUS_FAILED" else problem
        paths.update(os.fsdecode(name) for name in out.split(b"\0") if name)
    return sorted(p for p in paths if not _orbit_record(p)), None


def _project_paths(root, git_paths):
    """The git paths inside the project folder, relative to it."""
    out, problem = _git(root, "rev-parse", "--show-prefix")
    if problem:
        return None, problem
    prefix = os.fsdecode(out).rstrip("\n")
    return [p[len(prefix):] for p in git_paths if p.startswith(prefix)], None


def source_state(root, write_paths):
    """Identity of a task's files as (sha256, uncommitted, None), or (None, None, reason).

    Hashes the git blob ID of every file in the task's scope as it is on disk
    now (the whole project for a read-only task). Committing the same content
    keeps the identity; any other change to those files gives a new one.
    ``uncommitted`` says whether HEAD lacks some of that content. Files that
    git ignores and Orbit's own .orbit records are not covered.
    """
    out, problem = _git(root, "rev-parse", "--show-toplevel", "--show-prefix")
    if problem:
        return None, None, problem
    top, prefix = (os.fsdecode(out).split("\n") + [""])[:2]
    top = Path(top)
    scopes = [prefix + p for p in write_paths] or [prefix or "."]
    listing, problem = _git(top, "--literal-pathspecs", "ls-files", "-s", "-z", "--", *scopes,
                            limit=MAX_GIT_LISTING)
    if problem:
        return None, None, problem
    status, problem = _git(top, "--literal-pathspecs", "status", "--porcelain=v1", "-z",
                           "--untracked-files=all", "--no-renames", "--", *scopes,
                           limit=MAX_GIT_LISTING)
    if problem:
        return None, None, problem
    files = {}
    for entry in listing.split(b"\0"):
        if entry:
            meta, name = entry.split(b"\t", 1)
            if not _orbit_record(os.fsdecode(name)):
                files[name] = meta.split()[1]
    dirty = [entry[3:] for entry in status.split(b"\0")
             if len(entry) > 3 and not _orbit_record(os.fsdecode(entry[3:]))]
    to_hash = []
    for name in dirty:
        path = top / os.fsdecode(name)
        try:
            if path.is_symlink():
                files[name] = b"link " + os.fsencode(os.readlink(path))
            elif path.is_file():
                # git reads one path per line and unquotes lines that start with ".
                if b"\n" in name or name.startswith(b'"'):
                    return None, None, "UNSUPPORTED_FILE_NAME"
                to_hash.append(name)
            elif path.exists():
                files[name] = b"directory"  # a nested repository; its content is not covered
            else:
                files.pop(name, None)
        except OSError:
            return None, None, "FILE_UNREADABLE"
    if to_hash:
        out, problem = _git(top, "hash-object", "--stdin-paths", data=b"\n".join(to_hash) + b"\n",
                            limit=MAX_GIT_LISTING)
        if problem:
            return None, None, problem
        files.update(zip(to_hash, out.split()))
    digest = hashlib.sha256()
    for name in sorted(files):
        digest.update(name + b"\0" + files[name] + b"\0")
    return digest.hexdigest(), bool(dirty), None


def observe_changes(root, changed_paths, write_paths=(), base_commit=None):
    """Independent look at reported changes; never raises.

    Returns which reported paths are protected or unsafe on disk, which
    protected paths git shows as changed even if nobody reported them, and
    which changes inside the task's own write_paths the caller left out.
    ``base_commit`` is HEAD when the task started, so work committed during
    the task is seen too. ``clean`` is true only when git inspection completed;
    otherwise ``git_problem`` names why and acceptance must hold.
    """
    root = Path(root)
    git_paths, git_problem = _git_changed(root, base_commit)
    in_scope = []
    if git_paths:
        project_paths, git_problem = _project_paths(root, git_paths)
        in_scope = [p for p in project_paths or [] if _in_scope(p, write_paths)]
    protected = [p for p in changed_paths if orbit_tasks.is_protected(p)]
    unsafe = []
    # A folder entry such as "src/" covers its files, so look at the files git
    # names there as well, not only at the entries the caller listed.
    for p in dict.fromkeys([*changed_paths, *in_scope]):
        candidate = root / p.rstrip("/")
        try:
            if candidate.is_symlink():
                unsafe.append(p)
                continue
            if not candidate.exists():
                continue  # a deletion; scope_report already covers where it was
            resolved_paths = _relative(candidate, root)
            if resolved_paths is None:
                unsafe.append(p)
            elif any(orbit_tasks.is_protected(rel) for rel in resolved_paths):
                # A path may be lexically ordinary while a parent symlink
                # redirects it into a protected control directory.
                unsafe.append(p)
            elif candidate.is_file() and candidate.stat().st_nlink > 1:
                unsafe.append(p)
        except OSError:
            unsafe.append(p)
    git_protected = sorted({p for p in (git_paths or []) if orbit_tasks.is_protected(p)})[:20]
    unreported = [p for p in in_scope if not _in_scope(p, changed_paths)]
    # An unavailable or incomplete Git inspection cannot prove the worktree clean:
    # missing git, a failed or timed-out status, oversized output or a folder
    # that is not a git worktree all leave unreported changes unknown. Keep the
    # acceptance path fail-closed even though the optional edit hook is
    # deliberately allowed to make no decision when its own inputs are unavailable.
    clean = git_problem is None and not protected and not unsafe and not git_protected
    return {
        "clean": clean,
        "git_problem": git_problem,
        "base_commit": base_commit or None,
        "protected_paths": sorted(protected)[:20],
        "unsafe_paths": sorted(unsafe)[:20],
        "unreported_protected_changes": [p for p in git_protected if p not in changed_paths],
        "git_protected_changes": git_protected,
        "unreported_scope_changes": unreported[:20],
        "unreported_scope_change_count": len(unreported),
        "git_checked": git_problem is None,
        "note": ("Point-in-time file check. Symlinks, hardlinks, paths leaving the project, "
                 "changed protected control files and changes in the task's scope that were "
                 "not reported are flagged; it does not prove who made a change."),
    }
