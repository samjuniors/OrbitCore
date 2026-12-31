"""Proof of done: acceptance criteria, commit-bound evidence, findings and waivers.

A task may carry acceptance criteria from the moment it is planned. Each
criterion holds one evidence record (command, exit code, SHA-256 of its output
and the commit it ran on) and any number of review findings. orbit_tasks refuses
to report the task done, or to accept it, while a criterion is open.

Evidence is CALLER-REPORTED: Orbit does not run the command. What Orbit checks
itself is that the named commit is HEAD, and that the task's files are still the
ones the check ran on (see orbit_write_guard.source_state).

Waiving is for the owner. No MCP tool waives anything; the owner runs this file
in a terminal and types a confirmation:

    python orbit_proof.py --project-root DIR --project KEY --task TASK
    python orbit_proof.py --project-root DIR --project KEY --task TASK --waive c1 --reason "..."

That keeps a waiver out of a model's tool calls. It does not authenticate the
person: a host that lets an agent drive an interactive terminal lets it type too.
"""
from __future__ import annotations

import argparse
import json
import re
import sys

import orbit_tasks
import orbit_write_guard

MAX_CRITERIA = 10
MAX_CRITERION_CHARS = 240
MAX_FINDINGS = 20
FINISHED = ('REVIEW_ACCEPTED', 'CANCELLED')
SCOPE = 'project=? AND project_root=? AND task_key=?'
NO_WAIVER_NOTE = ('Only the owner can waive a criterion or finding, in a terminal with '
                  'orbit_proof.py --waive. No Orbit tool can do it.')


def setup(conn):
    conn.execute('''CREATE TABLE IF NOT EXISTS orbit_task_criteria (
        project TEXT NOT NULL, project_root TEXT NOT NULL, task_key TEXT NOT NULL,
        criterion_id TEXT NOT NULL, criterion TEXT NOT NULL,
        command TEXT NOT NULL DEFAULT '', exit_code INTEGER,
        output_sha256 TEXT NOT NULL DEFAULT '', commit_sha TEXT NOT NULL DEFAULT '',
        source_sha256 TEXT NOT NULL DEFAULT '', uncommitted INTEGER NOT NULL DEFAULT 0,
        recorded_at TEXT NOT NULL DEFAULT '',
        waiver_reason TEXT NOT NULL DEFAULT '', waived_at TEXT NOT NULL DEFAULT '',
        PRIMARY KEY(project,project_root,task_key,criterion_id))''')
    conn.execute('''CREATE TABLE IF NOT EXISTS orbit_criterion_findings (
        project TEXT NOT NULL, project_root TEXT NOT NULL, task_key TEXT NOT NULL,
        finding_id TEXT NOT NULL, criterion_id TEXT NOT NULL, summary TEXT NOT NULL,
        state TEXT NOT NULL DEFAULT 'OPEN', closed_reason TEXT NOT NULL DEFAULT '',
        created_at TEXT NOT NULL, closed_at TEXT NOT NULL DEFAULT '',
        PRIMARY KEY(project,project_root,task_key,finding_id))''')
    conn.commit()


def clean_criteria(value):
    """Validated criterion texts from a caller, or a ValueError."""
    if not isinstance(value, list) or len(value) > MAX_CRITERIA:
        raise ValueError(f'acceptance_criteria must be a list of at most {MAX_CRITERIA}')
    texts = [orbit_tasks.text({'acceptance_criteria': item}, 'acceptance_criteria',
                              MAX_CRITERION_CHARS, 8) for item in value]
    if len(set(texts)) != len(texts):
        raise ValueError('acceptance_criteria must not repeat')
    return texts


def add_criteria(conn, scope, texts):
    """Insert the criteria of a new task. The caller owns the transaction."""
    conn.executemany(
        'INSERT INTO orbit_task_criteria(project,project_root,task_key,criterion_id,criterion) VALUES(?,?,?,?,?)',
        [(*scope, f'c{number}', item) for number, item in enumerate(texts, 1)])


def add_finding(conn, scope, finding_id, criterion_id, summary_text):
    """Insert one open finding. The caller owns the transaction."""
    conn.execute('''INSERT INTO orbit_criterion_findings
        (project,project_root,task_key,finding_id,criterion_id,summary,created_at)
        VALUES(?,?,?,?,?,?,?)''',
        (*scope, finding_id, criterion_id, summary_text, orbit_tasks.utc_now()))


def _scope(task):
    return task['project'], task['project_root'], task['task_key']


def _number(row_id):
    return int(row_id[1:])


def load(conn, task):
    """Criteria of one task with their findings; empty for a task without any."""
    if not conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' "
                        "AND name='orbit_task_criteria'").fetchone():
        return []  # read-only hook on a database from an earlier version
    def rows(table, key):
        cursor = conn.execute(f'SELECT * FROM {table} WHERE {SCOPE}', _scope(task))
        names = [column[0] for column in cursor.description]
        return sorted((dict(zip(names, row)) for row in cursor), key=lambda r: _number(r[key]))
    criteria = rows('orbit_task_criteria', 'criterion_id')
    findings = rows('orbit_criterion_findings', 'finding_id') if criteria else []
    for criterion in criteria:
        criterion['findings'] = [f for f in findings if f['criterion_id'] == criterion['criterion_id']]
    return criteria


def _state(criterion, source):
    """MET, WAIVED or the reason the criterion is open. source None skips the file check."""
    if any(f['state'] == 'OPEN' for f in criterion['findings']):
        return 'FINDING_OPEN'
    if criterion['waived_at']:
        return 'WAIVED'
    if not criterion['recorded_at']:
        return 'NO_EVIDENCE'
    if criterion['exit_code'] != 0:
        return 'CHECK_FAILED'
    if source is not None and source != criterion['source_sha256']:
        return 'SOURCE_CHANGED'
    return 'MET'


def summary(conn, task, *, check_source=False):
    """What is proven and what is missing, or None for a task without criteria.

    With check_source, evidence counts only while the task's files are unchanged;
    if git cannot tell, every criterion that rests on evidence is open.
    """
    criteria = load(conn, task)
    if not criteria:
        return None
    source, problem = None, None
    if check_source:
        source, _, problem = orbit_write_guard.source_state(
            task['project_root'], json.loads(task['write_paths']))
        source = source or 'unreadable'
    out = []
    for c in criteria:
        item = {'criterion_id': c['criterion_id'], 'criterion': c['criterion'],
                'state': _state(c, source)}
        if c['recorded_at']:
            item['evidence'] = {
                'command': c['command'], 'exit_code': c['exit_code'],
                'output_sha256': c['output_sha256'], 'commit': c['commit_sha'],
                'commit_contains_tested_files': not c['uncommitted'],
                'recorded_at': c['recorded_at']}
        if c['waived_at']:
            item['waiver'] = {'reason': c['waiver_reason'], 'waived_at': c['waived_at']}
        if c['findings']:
            item['findings'] = [{'finding_id': f['finding_id'], 'summary': f['summary'],
                                 'state': f['state'], 'closed_reason': f['closed_reason']}
                                for f in c['findings']]
        out.append(item)
    result = {'criteria': out,
              'open': [i['criterion_id'] for i in out if i['state'] not in ('MET', 'WAIVED')],
              'source_checked': check_source, 'evidence': 'CALLER_REPORTED'}
    if problem:
        result['source_problem'] = problem
    return result


def missing(proof):
    """One line per open criterion, for hold messages and resume summaries."""
    return [f"{item['criterion_id']}: {item['state']}" for item in proof['criteria']
            if item['criterion_id'] in proof['open']] if proof else []


def open_tasks(conn, root, project, limit=5):
    """Unfinished tasks that still miss proof, newest first, for the resume summary."""
    if not conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' "
                        "AND name='orbit_agent_tasks'").fetchone():
        return []
    tasks = conn.execute(
        '''SELECT task_key,status FROM orbit_agent_tasks WHERE project=? AND project_root=?
           AND status NOT IN ('REVIEW_ACCEPTED','CANCELLED') ORDER BY updated_at DESC,task_key''',
        (project, str(root))).fetchall()
    out = []
    for task_key, status in tasks:
        lines = missing(summary(conn, {'project': project, 'project_root': str(root),
                                       'task_key': task_key}))
        if lines:
            out.append({'task_key': task_key, 'status': status, 'open': lines})
        if len(out) == limit:
            break
    return out


def require_closed(conn, task):
    """Backstop for every path that marks a task done, whatever called it."""
    proof = summary(conn, task)
    if proof and proof['open']:
        raise ValueError('Task has open acceptance criteria: ' + ', '.join(missing(proof)))


def _require_unfinished(task):
    if task['status'] in FINISHED:
        raise ValueError('Task is already ' + task['status'])


def _task(conn, a, root):
    task = orbit_tasks._row(conn, a, root)
    conflict = orbit_tasks._revision(a, task)
    if conflict is None:
        _require_unfinished(task)
    return task, conflict


def _find(rows, key, value, label):
    for row in rows:
        if row[key] == value:
            return row
    raise ValueError(f'Unknown {label} for this task')


def record_evidence(conn, a, root):
    command = orbit_tasks.text(a, 'command', 500)
    exit_code = a.get('exit_code')
    if type(exit_code) is not int or not -2**31 <= exit_code < 2**32:
        raise ValueError('exit_code must be the integer the command returned')
    output = a.get('output_sha256')
    if not isinstance(output, str) or not re.fullmatch(r'[0-9a-f]{64}', output):
        raise ValueError('output_sha256 must be the lowercase SHA-256 of the full output')
    commit = a.get('commit')
    if not isinstance(commit, str) or not re.fullmatch(r'[0-9a-f]{40}|[0-9a-f]{64}', commit):
        raise ValueError('commit must be a full lowercase commit ID')
    task, conflict = _task(conn, a, root)
    if conflict:
        return conflict
    criterion = _find(load(conn, task), 'criterion_id', a.get('criterion_id'), 'criterion_id')
    head = orbit_write_guard.head_commit(root)
    if head != commit:
        return {'status': 'HOLD_COMMIT_MISMATCH', 'head': head, 'state_written': False,
                'reason': 'The check must have run on the commit that is checked out now. '
                          'Run it again here and report the current commit.'}
    source, uncommitted, problem = orbit_write_guard.source_state(root, json.loads(task['write_paths']))
    if problem:
        return {'status': 'HOLD_SOURCE_UNREADABLE', 'git_problem': problem, 'state_written': False,
                'reason': 'Git could not read the task files, so the evidence cannot be tied to them.'}
    if a.get('confirm_write') is not True:
        return {'status': 'PREVIEW_ONLY', 'criterion_id': criterion['criterion_id'],
                'commit_contains_tested_files': not uncommitted}
    with conn:
        conn.execute(
            f'''UPDATE orbit_task_criteria SET command=?,exit_code=?,output_sha256=?,commit_sha=?,
                source_sha256=?,uncommitted=?,recorded_at=? WHERE {SCOPE} AND criterion_id=?''',
            (command, exit_code, output, commit, source, int(uncommitted), orbit_tasks.utc_now(),
             *_scope(task), criterion['criterion_id']))
    proof = summary(conn, task, check_source=True)
    return {'status': 'EVIDENCE_RECORDED', 'task_key': task['task_key'],
            'task_revision': task['revision'], 'proof_of_done': proof, 'command_run_by_orbit': False}


def finding(conn, a, root):
    action = a.get('action')
    if action not in ('add', 'resolve'):
        raise ValueError('action must be add or resolve; ' + NO_WAIVER_NOTE)
    words = orbit_tasks.text(a, 'text', 500, 10)
    task, conflict = _task(conn, a, root)
    if conflict:
        return conflict
    criteria = load(conn, task)
    if action == 'add':
        criterion = _find(criteria, 'criterion_id', a.get('criterion_id'), 'criterion_id')
        count = sum(len(c['findings']) for c in criteria)
        if count >= MAX_FINDINGS:
            raise ValueError(f'A task holds at most {MAX_FINDINGS} findings')
        found = f'f{count + 1}'
    else:
        found = _find([f for c in criteria for f in c['findings'] if f['state'] == 'OPEN'],
                      'finding_id', a.get('finding_id'), 'open finding_id')['finding_id']
    if a.get('confirm_write') is not True:
        return {'status': 'PREVIEW_ONLY', 'action': action, 'finding_id': found}
    with conn:
        if action == 'add':
            add_finding(conn, _scope(task), found, criterion['criterion_id'], words)
        else:
            _close_finding(conn, task, found, 'RESOLVED', words)
    return {'status': 'FINDING_ADDED' if action == 'add' else 'FINDING_RESOLVED',
            'finding_id': found, 'task_key': task['task_key'], 'task_revision': task['revision'],
            'proof_of_done': summary(conn, task), 'reviewer_identity_verified': False}


def _close_finding(conn, task, finding_id, state, reason):
    changed = conn.execute(
        f'''UPDATE orbit_criterion_findings SET state=?,closed_reason=?,closed_at=?
            WHERE {SCOPE} AND finding_id=? AND state='OPEN' ''',
        (state, reason, orbit_tasks.utc_now(), *_scope(task), finding_id)).rowcount
    if changed != 1:
        raise ValueError('Unknown open finding for this task')


def waive(conn, task, item, reason):
    """Record the owner's waiver of one criterion or finding. Only main() calls this."""
    reason = orbit_tasks.text({'reason': reason}, 'reason', 500, 10)
    _require_unfinished(task)
    with conn:
        if item.startswith('f'):
            _close_finding(conn, task, item, 'WAIVED', reason)
        elif conn.execute(
                f'''UPDATE orbit_task_criteria SET waiver_reason=?,waived_at=?
                    WHERE {SCOPE} AND criterion_id=?''',
                (reason, orbit_tasks.utc_now(), *_scope(task), item)).rowcount != 1:
            raise ValueError('Unknown criterion for this task')


def _describe(criteria, item):
    for c in criteria:
        if c['criterion_id'] == item:
            return c['criterion']
        for f in c['findings']:
            if f['finding_id'] == item and f['state'] == 'OPEN':
                return f"{f['summary']} (finding on {c['criterion_id']}: {c['criterion']})"
    raise ValueError('No such criterion or open finding on this task')


def main(argv=None):
    import orbit_mcp  # local import: orbit_mcp imports this module
    parser = argparse.ArgumentParser(description='Show what an Orbit task still needs before it is '
                                                 'done, or waive one item as the owner.')
    parser.add_argument('--project-root', required=True)
    parser.add_argument('--project', required=True, help='Orbit project key')
    parser.add_argument('--task', required=True, help='task key')
    parser.add_argument('--waive', metavar='ID', help='criterion (c1) or finding (f1) to waive')
    parser.add_argument('--reason', help='why the owner accepts it; kept with the task')
    args = parser.parse_args(argv)
    try:
        a = {'project_root': args.project_root, 'project': args.project, 'task_key': args.task}
        root = orbit_mcp.project_root(a)
        if not orbit_mcp.db_path().is_file():
            raise ValueError('No Orbit database here')
        conn = orbit_mcp.db_connect()
        try:
            task = orbit_tasks._row(conn, a, root)
            if args.waive is None:
                print(json.dumps({'task_key': args.task, 'status': task['status'],
                                  'proof_of_done': summary(conn, task, check_source=True)}, indent=2))
                return 0
            described = _describe(load(conn, task), args.waive)
            orbit_tasks.text({'reason': args.reason}, 'reason', 500, 10)
            if not sys.stdin.isatty() or not sys.stdout.isatty():
                raise ValueError('a waiver needs an interactive terminal')
            print(f'Task {args.task}, {args.waive}: {described}\nReason: {args.reason}')
            phrase = f'WAIVE {args.task} {args.waive}'
            if input(f'Type {phrase!r} to waive it as the owner: ') != phrase:
                raise ValueError('waiver not confirmed')
            waive(conn, task, args.waive, args.reason)
            print('Waived.')
            return 0
        finally:
            conn.close()
    except (EOFError, KeyboardInterrupt):
        print('BLOCKED: waiver cancelled', file=sys.stderr)
    except (OSError, ValueError) as exc:
        print('BLOCKED: ' + str(exc), file=sys.stderr)
    return 2


if __name__ == '__main__':
    raise SystemExit(main())
