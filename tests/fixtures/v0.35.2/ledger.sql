-- Written by the Orbit v0.35.2 runtime (tag v0.35.2), project root replaced.
BEGIN TRANSACTION;
CREATE TABLE browser_results(id INTEGER PRIMARY KEY AUTOINCREMENT,
    project TEXT NOT NULL,root TEXT NOT NULL,build_id TEXT NOT NULL,status TEXT NOT NULL,
    summary TEXT NOT NULL, created_at TEXT NOT NULL);
CREATE TABLE build_runs(
        project TEXT NOT NULL, root TEXT NOT NULL, build_id TEXT NOT NULL,
        stage TEXT NOT NULL, revision INTEGER NOT NULL, objective TEXT NOT NULL,
        evidence_json TEXT NOT NULL, updated_at TEXT NOT NULL,
        PRIMARY KEY(project,root,build_id));
CREATE TABLE memories (
        project TEXT NOT NULL, key TEXT NOT NULL, kind TEXT NOT NULL,
        summary TEXT NOT NULL, source TEXT NOT NULL, importance INTEGER NOT NULL,
        status TEXT NOT NULL DEFAULT 'ACTIVE', evidence TEXT NOT NULL DEFAULT '',
        created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
        archived_at TEXT, archive_reason TEXT,
        PRIMARY KEY (project, key));
CREATE TABLE orbit_agent_tasks (
        project TEXT NOT NULL, project_root TEXT NOT NULL, task_key TEXT NOT NULL,
        step TEXT NOT NULL, role TEXT NOT NULL, goal TEXT NOT NULL, reason TEXT NOT NULL,
        write_paths TEXT NOT NULL, depends_on TEXT NOT NULL,
        status TEXT NOT NULL, revision INTEGER NOT NULL DEFAULT 1,
        approval_reference TEXT NOT NULL DEFAULT '', reserved_at TEXT NOT NULL DEFAULT '', host_session TEXT NOT NULL DEFAULT '',
        evidence TEXT NOT NULL DEFAULT '', review_evidence TEXT NOT NULL DEFAULT '',
        changed_paths TEXT NOT NULL DEFAULT '[]', note TEXT NOT NULL DEFAULT '',
        created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
        PRIMARY KEY(project,project_root,task_key));
INSERT INTO "orbit_agent_tasks" VALUES('legacy','@PROJECT_ROOT@','accepted','accepted','backend','Legacy task written by Orbit v0.35.2','Upgrade fixture for the v0.36 ledger','["src/accepted.py"]','[]','REVIEW_ACCEPTED',5,'owner-approved-accepted','2026-12-31T09:10:48+00:00','session-accepted','Fixture evidence text','Reviewed in the v0.35.2 fixture','["src/accepted.py"]','HOST_TERMINAL_REPORTED:COMPLETED','2026-12-31T09:10:48+00:00','2026-12-31T09:10:48+00:00');
INSERT INTO "orbit_agent_tasks" VALUES('legacy','@PROJECT_ROOT@','reported','reported','backend','Legacy task written by Orbit v0.35.2','Upgrade fixture for the v0.36 ledger','["src/reported.py"]','[]','REPORTED_DONE',4,'owner-approved-reported','2026-12-31T09:10:48+00:00','session-reported','Fixture evidence text','','["src/reported.py"]','HOST_TERMINAL_REPORTED:COMPLETED','2026-12-31T09:10:48+00:00','2026-12-31T09:10:48+00:00');
INSERT INTO "orbit_agent_tasks" VALUES('legacy','@PROJECT_ROOT@','running','running','backend','Legacy task written by Orbit v0.35.2','Upgrade fixture for the v0.36 ledger','["src/running.py"]','[]','RUNNING',3,'owner-approved-running','2026-12-31T09:10:48+00:00','session-running','','','[]','','2026-12-31T09:10:48+00:00','2026-12-31T09:10:48+00:00');
INSERT INTO "orbit_agent_tasks" VALUES('legacy','@PROJECT_ROOT@','planned','planned','backend','Legacy task written by Orbit v0.35.2','Upgrade fixture for the v0.36 ledger','["src/planned.py"]','[]','PLANNED',1,'','','','','','[]','','2026-12-31T09:10:48+00:00','2026-12-31T09:10:48+00:00');
CREATE TABLE orbit_autopilot_events (
        project TEXT NOT NULL, project_root TEXT NOT NULL, mission_id TEXT NOT NULL,
        revision INTEGER NOT NULL, action TEXT NOT NULL,
        occurred_at TEXT NOT NULL, approval_sha256 TEXT,
        PRIMARY KEY (project, project_root, mission_id, revision)
    );
CREATE TABLE orbit_autopilot_missions (
        project TEXT NOT NULL, project_root TEXT NOT NULL, mission_id TEXT NOT NULL,
        state TEXT NOT NULL, revision INTEGER NOT NULL,
        charter_json TEXT NOT NULL, approval_reference TEXT NOT NULL,
        created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
        PRIMARY KEY (project, project_root, mission_id)
    );
CREATE TABLE orbit_host_lifecycle_events (
            event_id TEXT PRIMARY KEY,
            host TEXT NOT NULL,
            project_root TEXT NOT NULL,
            event_name TEXT NOT NULL,
            session_digest TEXT,
            occurred_at TEXT NOT NULL,
            schema_version INTEGER NOT NULL
        );
CREATE TABLE orbit_improvement_events (
        root TEXT NOT NULL, project TEXT NOT NULL, event_key TEXT NOT NULL,
        kind TEXT NOT NULL, result TEXT NOT NULL,
        lesson TEXT NOT NULL, evidence_ref TEXT NOT NULL,
        score_before INTEGER, score_after INTEGER,
        status TEXT NOT NULL DEFAULT 'ACTIVE',
        revision INTEGER NOT NULL DEFAULT 1, created_at TEXT NOT NULL,
        updated_at TEXT NOT NULL,
        PRIMARY KEY(root, project, event_key)
    );
CREATE TABLE orbit_practice_history(
        root TEXT NOT NULL, project TEXT NOT NULL, practice_key TEXT NOT NULL,
        revision INTEGER NOT NULL, action TEXT NOT NULL, status TEXT NOT NULL,
        practice_text TEXT NOT NULL, rationale TEXT NOT NULL, evidence_json TEXT NOT NULL,
        created_at TEXT NOT NULL, PRIMARY KEY(root,project,practice_key,revision));
CREATE TABLE orbit_practices(
        root TEXT NOT NULL, project TEXT NOT NULL, practice_key TEXT NOT NULL,
        status TEXT NOT NULL, practice_text TEXT NOT NULL, rationale TEXT NOT NULL,
        evidence_json TEXT NOT NULL, revision INTEGER NOT NULL,
        created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
        PRIMARY KEY(root,project,practice_key));
CREATE TABLE orbit_project_findings (
        project TEXT NOT NULL,
        project_root TEXT NOT NULL,
        finding_id TEXT NOT NULL,
        category TEXT NOT NULL,
        severity TEXT NOT NULL,
        confidence TEXT NOT NULL,
        summary TEXT NOT NULL,
        evidence TEXT NOT NULL,
        recommendation TEXT NOT NULL,
        lifecycle TEXT NOT NULL,
        disposition TEXT NOT NULL DEFAULT 'UNREVIEWED',
        first_seen TEXT NOT NULL,
        last_seen TEXT NOT NULL,
        last_snapshot TEXT NOT NULL,
        evidence_sha256 TEXT NOT NULL,
        occurrence_count INTEGER NOT NULL DEFAULT 1,
        revision INTEGER NOT NULL DEFAULT 1,
        linked_task_ids TEXT NOT NULL DEFAULT '[]',
        audit_scope TEXT NOT NULL DEFAULT 'STRUCTURAL',
        PRIMARY KEY(project, project_root, finding_id)
    );
CREATE TABLE orbit_project_intake(
      project TEXT NOT NULL, root TEXT NOT NULL, revision INTEGER NOT NULL,
      status TEXT NOT NULL, profile_json TEXT NOT NULL, questions_json TEXT NOT NULL,
      answers_json TEXT NOT NULL, autonomy TEXT NOT NULL, approval_reference TEXT NOT NULL,
      updated_at TEXT NOT NULL, PRIMARY KEY(project,root));
CREATE TABLE orbit_project_readiness (
        project TEXT NOT NULL,
        project_root TEXT NOT NULL,
        status TEXT NOT NULL,
        audit_version TEXT NOT NULL,
        scan_started_at TEXT NOT NULL,
        scan_completed_at TEXT,
        last_snapshot_sha256 TEXT,
        last_scan_complete INTEGER NOT NULL DEFAULT 0,
        last_error TEXT,
        file_count INTEGER NOT NULL DEFAULT 0,
        directory_count INTEGER NOT NULL DEFAULT 0,
        finding_count INTEGER NOT NULL DEFAULT 0,
        scan_count INTEGER NOT NULL DEFAULT 0,
        revision INTEGER NOT NULL DEFAULT 1,
        source_status TEXT NOT NULL DEFAULT 'SCAN_REQUIRED',
        source_audit_version TEXT NOT NULL DEFAULT 'source-static-v1',
        source_scan_started_at TEXT,
        source_scan_completed_at TEXT,
        source_snapshot_sha256 TEXT,
        source_scan_complete INTEGER NOT NULL DEFAULT 0,
        source_last_error TEXT,
        source_file_count INTEGER NOT NULL DEFAULT 0,
        source_bytes_read INTEGER NOT NULL DEFAULT 0,
        source_finding_count INTEGER NOT NULL DEFAULT 0,
        source_scan_count INTEGER NOT NULL DEFAULT 0,
        source_revision INTEGER NOT NULL DEFAULT 0,
        PRIMARY KEY(project, project_root)
    );
CREATE TABLE orbit_research_sources(
        root TEXT NOT NULL, project TEXT NOT NULL, source_key TEXT NOT NULL,
        url TEXT NOT NULL, title TEXT NOT NULL, tags_json TEXT NOT NULL,
        note TEXT NOT NULL, revision INTEGER NOT NULL DEFAULT 1,
        status TEXT NOT NULL DEFAULT 'REFERENCE_ONLY',
        created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
        PRIMARY KEY(root, project, source_key));
CREATE TABLE orbit_shared_lessons (
        lesson_sha256 TEXT PRIMARY KEY, lesson TEXT NOT NULL,
        status TEXT NOT NULL DEFAULT 'ACTIVE', revision INTEGER NOT NULL DEFAULT 1,
        created_at TEXT NOT NULL, updated_at TEXT NOT NULL
    );
CREATE TABLE orbit_task_approval_refs (
        project TEXT NOT NULL, project_root TEXT NOT NULL, task_key TEXT NOT NULL,
        approval_sha256 TEXT NOT NULL,
        PRIMARY KEY(project,project_root,task_key,approval_sha256));
INSERT INTO "orbit_task_approval_refs" VALUES('legacy','@PROJECT_ROOT@','accepted','fb1db8b4f61dc7ca49e7eafdfe29505d290f8eeea5214a48297d72f43359a9bd');
INSERT INTO "orbit_task_approval_refs" VALUES('legacy','@PROJECT_ROOT@','reported','599799f5b41dcbc7531ecd738065cc46929a042305a567a65f5b9acb26a8af87');
INSERT INTO "orbit_task_approval_refs" VALUES('legacy','@PROJECT_ROOT@','running','8810947df1692b143a7fbdb4f874d7e387c578f6fc63baee5569e3e13da0eda5');
CREATE TABLE orbit_task_attempts (
        project TEXT NOT NULL, project_root TEXT NOT NULL, task_key TEXT NOT NULL,
        attempt_number INTEGER NOT NULL, step TEXT NOT NULL,
        reserved_at TEXT NOT NULL, disposition TEXT NOT NULL,
        host_session TEXT NOT NULL DEFAULT '', updated_at TEXT NOT NULL,
        PRIMARY KEY(project,project_root,task_key,attempt_number));
INSERT INTO "orbit_task_attempts" VALUES('legacy','@PROJECT_ROOT@','accepted',1,'accepted','2026-12-31T09:10:48+00:00','HOST_REPORTED_REPORTED_DONE','session-accepted','2026-12-31T09:10:48+00:00');
INSERT INTO "orbit_task_attempts" VALUES('legacy','@PROJECT_ROOT@','reported',1,'reported','2026-12-31T09:10:48+00:00','HOST_REPORTED_REPORTED_DONE','session-reported','2026-12-31T09:10:48+00:00');
INSERT INTO "orbit_task_attempts" VALUES('legacy','@PROJECT_ROOT@','running',1,'running','2026-12-31T09:10:48+00:00','HOST_REPORTED_STARTED','session-running','2026-12-31T09:10:48+00:00');
CREATE INDEX idx_orbit_research_scope ON orbit_research_sources(root, project, status);
CREATE INDEX idx_orbit_agent_tasks_scope ON orbit_agent_tasks(project_root,status);
CREATE INDEX idx_orbit_attempt_step ON orbit_task_attempts(project,project_root,step,disposition);
CREATE INDEX idx_orbit_attempt_day ON orbit_task_attempts(project_root,reserved_at,disposition);
CREATE UNIQUE INDEX orbit_autopilot_unique_approval
        ON orbit_autopilot_events(project_root, approval_sha256)
        WHERE approval_sha256 IS NOT NULL;
CREATE INDEX idx_orbit_improvement_scope
        ON orbit_improvement_events(root, project, status);
CREATE INDEX idx_orbit_findings_scope
                    ON orbit_project_findings(project, project_root, audit_scope, lifecycle);
CREATE INDEX idx_orbit_host_lifecycle_root_time
           ON orbit_host_lifecycle_events(project_root, occurred_at DESC);
DELETE FROM "sqlite_sequence";
COMMIT;
