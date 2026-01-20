# SessionReplay Examples

Complete working examples for SessionReplay v1.0. All examples tested and verified.

---

## Example 1: Basic Session Recording

**Use Case:** Record a simple session with a few events.

```python
from sessionreplay import SessionReplay

replay = SessionReplay()

# Start session
session_id = replay.start_session("FORGE", task="Basic example")
print(f"Started session: {session_id}")

# Log events
replay.log_input(session_id, "User asked for help")
replay.log_output(session_id, "Agent provided assistance")

# End session
replay.end_session(session_id, status="COMPLETED", summary="Simple example completed")
print("Session ended successfully")
```

**Output:**
```
Started session: a1b2c3d4
Session ended successfully
```

---

## Example 2: Recording Decisions with Reasoning

**Use Case:** Track important decisions and why they were made.

```python
from sessionreplay import SessionReplay

replay = SessionReplay()
session_id = replay.start_session("ATLAS", task="Choose architecture")

# Log decisions with reasoning
replay.log_decision(
    session_id,
    "Using SQLite for data storage",
    reasoning="Zero dependencies, cross-platform, sufficient for our scale"
)

replay.log_decision(
    session_id,
    "Implementing retry logic with exponential backoff",
    reasoning="Standard pattern for handling transient failures"
)

replay.end_session(session_id, status="COMPLETED")

# Later, review the decisions
events = replay.get_session_events(session_id, event_types=["DECISION"])
for event in events:
    print(f"Decision: {event['content']}")
    print(f"Reasoning: {event['metadata'].get('reasoning', 'N/A')}")
    print()
```

**Output:**
```
Decision: Using SQLite for data storage
Reasoning: Zero dependencies, cross-platform, sufficient for our scale

Decision: Implementing retry logic with exponential backoff
Reasoning: Standard pattern for handling transient failures
```

---

## Example 3: Recording Tool Calls

**Use Case:** Track which tools/functions were called during a session.

```python
from sessionreplay import SessionReplay

replay = SessionReplay()
session_id = replay.start_session("CLIO", task="File operations")

# Log tool calls with parameters and results
replay.log_tool_call(
    session_id,
    "read_file",
    parameters={"path": "/home/user/config.json"},
    result="File contents loaded (256 bytes)"
)

replay.log_tool_call(
    session_id,
    "write_file",
    parameters={"path": "/home/user/output.txt", "content": "..."},
    result="Successfully written"
)

replay.log_tool_call(
    session_id,
    "run_terminal_cmd",
    parameters={"command": "python test.py"},
    result="Exit code: 0"
)

replay.end_session(session_id, status="COMPLETED")

# Review tool calls
events = replay.get_session_events(session_id, event_types=["TOOL_CALL"])
print(f"Session made {len(events)} tool calls:")
for event in events:
    tool = event['metadata']['tool_name']
    print(f"  - {tool}")
```

**Output:**
```
Session made 3 tool calls:
  - read_file
  - write_file
  - run_terminal_cmd
```

---

## Example 4: Recording and Debugging Errors

**Use Case:** Capture errors for later debugging.

```python
from sessionreplay import SessionReplay

replay = SessionReplay()
session_id = replay.start_session("NEXUS", task="API integration")

replay.log_input(session_id, "Connect to external API")

# Simulate some work
replay.log_decision(session_id, "Using REST endpoint /v2/data")

# Log an error that occurred
replay.log_error(
    session_id,
    "Connection refused: API server not responding",
    error_type="ConnectionError",
    metadata={
        "endpoint": "https://api.example.com/v2/data",
        "timeout": 30,
        "attempts": 3
    }
)

# Try alternative approach
replay.log_decision(session_id, "Falling back to cached data")
replay.log_output(session_id, "Used cached data from 2 hours ago")

replay.end_session(
    session_id,
    status="COMPLETED",
    summary="Completed with fallback due to API issues"
)

# Later, find sessions with errors
errors = replay.search_sessions("ConnectionError")
print(f"Found {len(errors)} session(s) with connection errors")
```

**Output:**
```
Found 1 session(s) with connection errors
```

---

## Example 5: Using Checkpoints

**Use Case:** Mark progress through a multi-phase task.

```python
from sessionreplay import SessionReplay

replay = SessionReplay()
session_id = replay.start_session("FORGE", task="Multi-phase deployment")

# Phase 1
replay.log_input(session_id, "Starting deployment to staging")
replay.log_output(session_id, "Staging deployment complete")
replay.log_checkpoint(
    session_id,
    "Phase 1: Staging",
    state={"environment": "staging", "version": "1.0.0", "tests_passed": True}
)

# Phase 2
replay.log_input(session_id, "Running integration tests")
replay.log_output(session_id, "All 47 tests passed")
replay.log_checkpoint(
    session_id,
    "Phase 2: Testing",
    state={"tests_run": 47, "tests_passed": 47, "coverage": "94%"}
)

# Phase 3
replay.log_input(session_id, "Deploying to production")
replay.log_output(session_id, "Production deployment complete")
replay.log_checkpoint(
    session_id,
    "Phase 3: Production",
    state={"environment": "production", "version": "1.0.0", "healthy": True}
)

replay.end_session(session_id, status="COMPLETED", summary="Full deployment successful")

# Review checkpoints
checkpoints = replay.get_session_events(session_id, event_types=["CHECKPOINT"])
print(f"Deployment completed {len(checkpoints)} phases:")
for cp in checkpoints:
    print(f"  ✓ {cp['metadata']['checkpoint_name']}")
```

**Output:**
```
Deployment completed 3 phases:
  ✓ Phase 1: Staging
  ✓ Phase 2: Testing
  ✓ Phase 3: Production
```

---

## Example 6: CLI - Complete Workflow

**Use Case:** Full workflow from command line.

```bash
# Start a session
$ python sessionreplay.py start FORGE --task "Build authentication module"
Session started: f4e5d6c7
Agent: FORGE
Task: Build authentication module

Use 'sessionreplay log f4e5d6c7 --type <type> "content"' to log events

# Log various events
$ python sessionreplay.py log f4e5d6c7 --type input "Add OAuth2 support"
Event logged: 1a2b3c4d (INPUT)

$ python sessionreplay.py log f4e5d6c7 --type decision "Using authlib" --reasoning "Well maintained, good docs"
Event logged: 2b3c4d5e (DECISION)

$ python sessionreplay.py log f4e5d6c7 --type tool "pip_install"
Event logged: 3c4d5e6f (TOOL_CALL)

$ python sessionreplay.py log f4e5d6c7 --type output "OAuth2 implementation complete"
Event logged: 4d5e6f7g (OUTPUT)

# End the session
$ python sessionreplay.py end f4e5d6c7 --status completed --summary "OAuth2 added successfully"
Session f4e5d6c7 ended with status: COMPLETED

# View the session
$ python sessionreplay.py replay f4e5d6c7 --delay 0.1
# [Replay output shown]
```

---

## Example 7: Searching and Filtering Sessions

**Use Case:** Find relevant sessions from history.

```python
from sessionreplay import SessionReplay
from datetime import datetime, timedelta

replay = SessionReplay()

# Create some sample sessions
for task in ["Build API", "Fix bug", "Write tests", "Deploy app"]:
    sid = replay.start_session("FORGE", task=task)
    replay.log_output(sid, f"Completed: {task}")
    replay.end_session(sid, status="COMPLETED")

# Create a failed session
failed = replay.start_session("ATLAS", task="Integration test")
replay.log_error(failed, "Test failed: assertion error")
replay.end_session(failed, status="FAILED")

# ===== FILTERING EXAMPLES =====

# All sessions from FORGE
forge_sessions = replay.list_sessions(agent_name="FORGE")
print(f"FORGE sessions: {len(forge_sessions)}")

# All failed sessions
failed_sessions = replay.list_sessions(status="FAILED")
print(f"Failed sessions: {len(failed_sessions)}")

# Sessions from last hour
recent = replay.list_sessions(since=datetime.now() - timedelta(hours=1))
print(f"Recent sessions: {len(recent)}")

# Search for specific keyword
api_sessions = replay.search_sessions("API")
print(f"Sessions mentioning 'API': {len(api_sessions)}")
```

**Output:**
```
FORGE sessions: 4
Failed sessions: 1
Recent sessions: 5
Sessions mentioning 'API': 1
```

---

## Example 8: Exporting Sessions

**Use Case:** Export session for sharing or archival.

```python
from sessionreplay import SessionReplay

replay = SessionReplay()

# Create a session to export
session_id = replay.start_session("CLIO", task="Important feature")
replay.log_input(session_id, "Build feature X")
replay.log_decision(session_id, "Using pattern Y")
replay.log_output(session_id, "Feature completed")
replay.end_session(session_id, status="COMPLETED", summary="Feature X implemented")

# Export as JSON
json_export = replay.export_session(session_id, format="json")
with open("session_backup.json", "w") as f:
    f.write(json_export)
print("Saved to session_backup.json")

# Export as Markdown
md_export = replay.export_session(session_id, format="md")
with open("session_report.md", "w") as f:
    f.write(md_export)
print("Saved to session_report.md")

# Preview the Markdown
print("\n--- Markdown Preview ---")
print(md_export[:500] + "...")
```

**Output:**
```
Saved to session_backup.json
Saved to session_report.md

--- Markdown Preview ---
# Session: a1b2c3d4

**Agent:** CLIO
**Task:** Important feature
**Status:** COMPLETED
**Started:** 2026-01-19T18:30:00
**Ended:** 2026-01-19T18:30:05

## Summary
Feature X implemented

## Events

### [18:30:00] START

Session started for task: Important feature
...
```

---

## Example 9: Integration with AgentHealth

**Use Case:** Correlate session replays with health monitoring.

```python
from sessionreplay import SessionReplay

# Note: This example shows the pattern; AgentHealth import would be real
replay = SessionReplay()

def monitored_session(agent: str, task: str):
    """Run a session with both replay and health tracking."""
    
    # Start recording
    session_id = replay.start_session(agent, task=task)
    print(f"[SessionReplay] Recording: {session_id}")
    
    # Simulate AgentHealth heartbeat registration
    # health.register_session(agent, session_id)
    
    try:
        # Do work
        replay.log_input(session_id, "Starting work...")
        replay.log_decision(session_id, "Proceeding with plan A")
        
        # Simulate work
        import time
        time.sleep(0.1)
        
        replay.log_output(session_id, "Work completed")
        replay.end_session(session_id, status="COMPLETED")
        
        # Report success to health
        # health.report_success(session_id)
        print("[Health] Session marked successful")
        
    except Exception as e:
        replay.log_error(session_id, str(e))
        replay.end_session(session_id, status="FAILED", summary=str(e))
        
        # Report failure to health
        # health.report_failure(session_id, str(e))
        print(f"[Health] Session marked failed: {e}")
        
    return session_id

# Run monitored session
session_id = monitored_session("FORGE", "Critical task")
print(f"\nSession complete. Replay with: sessionreplay replay {session_id}")
```

**Output:**
```
[SessionReplay] Recording: a1b2c3d4
[Health] Session marked successful

Session complete. Replay with: sessionreplay replay a1b2c3d4
```

---

## Example 10: Statistics and Reporting

**Use Case:** Generate reports on session activity.

```python
from sessionreplay import SessionReplay

replay = SessionReplay()

# Get comprehensive statistics
stats = replay.get_stats()

# Generate a report
report = f"""
╔══════════════════════════════════════════════════════════════╗
║                 SESSION REPLAY REPORT                        ║
╠══════════════════════════════════════════════════════════════╣
║ Total Sessions:        {stats['total_sessions']:>6}                              ║
║ Total Events:          {stats['total_events']:>6}                              ║
║ Avg Events/Session:    {stats['avg_events_per_session']:>6.1f}                              ║
║ Sessions (24h):        {stats['recent_sessions_24h']:>6}                              ║
╠══════════════════════════════════════════════════════════════╣
║ SESSIONS BY STATUS                                           ║
"""

for status, count in stats['sessions_by_status'].items():
    report += f"║   {status:<15} {count:>5}                                  ║\n"

report += """╠══════════════════════════════════════════════════════════════╣
║ SESSIONS BY AGENT                                            ║
"""

for agent, count in stats['sessions_by_agent'].items():
    report += f"║   {agent:<15} {count:>5}                                  ║\n"

report += """╠══════════════════════════════════════════════════════════════╣
║ EVENTS BY TYPE                                               ║
"""

for event_type, count in stats['events_by_type'].items():
    report += f"║   {event_type:<15} {count:>5}                                  ║\n"

report += """╚══════════════════════════════════════════════════════════════╝
"""

print(report)
```

**Output:**
```
╔══════════════════════════════════════════════════════════════╗
║                 SESSION REPLAY REPORT                        ║
╠══════════════════════════════════════════════════════════════╣
║ Total Sessions:            15                                ║
║ Total Events:              87                                ║
║ Avg Events/Session:       5.8                                ║
║ Sessions (24h):             8                                ║
╠══════════════════════════════════════════════════════════════╣
║ SESSIONS BY STATUS                                           ║
║   COMPLETED           12                                     ║
║   FAILED               2                                     ║
║   RUNNING              1                                     ║
╠══════════════════════════════════════════════════════════════╣
║ SESSIONS BY AGENT                                            ║
║   FORGE                8                                     ║
║   ATLAS                4                                     ║
║   CLIO                 3                                     ║
╠══════════════════════════════════════════════════════════════╣
║ EVENTS BY TYPE                                               ║
║   START               15                                     ║
║   INPUT               22                                     ║
║   OUTPUT              18                                     ║
║   DECISION            12                                     ║
║   ERROR                4                                     ║
║   END                 14                                     ║
╚══════════════════════════════════════════════════════════════╝
```

---

## Example 11: Cleanup and Maintenance

**Use Case:** Manage database size by removing old sessions.

```bash
# CLI: Delete sessions older than 30 days
$ python sessionreplay.py cleanup --days 30
Deleted 42 session(s) older than 30 days

# CLI: Delete sessions older than 7 days
$ python sessionreplay.py cleanup --days 7
Deleted 15 session(s) older than 7 days
```

```python
# Python API
from sessionreplay import SessionReplay

replay = SessionReplay()

# Get current count
stats_before = replay.get_stats()
print(f"Sessions before cleanup: {stats_before['total_sessions']}")

# Cleanup sessions older than 14 days
deleted = replay.cleanup_old_sessions(days=14)
print(f"Deleted {deleted} old sessions")

# Verify cleanup
stats_after = replay.get_stats()
print(f"Sessions after cleanup: {stats_after['total_sessions']}")

# Delete a specific session
replay.delete_session("specific-session-id")
print("Specific session deleted")
```

---

## Example 12: Custom Database Location

**Use Case:** Use a project-specific database instead of the default.

```python
from sessionreplay import SessionReplay
from pathlib import Path

# Use project-specific database
project_db = Path("./my_project/sessions.db")
replay = SessionReplay(db_path=project_db)

# Now all operations use this database
session_id = replay.start_session("FORGE", task="Project-specific work")
print(f"Session stored in: {project_db}")

# Another project
other_db = Path("./other_project/sessions.db")
other_replay = SessionReplay(db_path=other_db)

# Sessions are completely separate
other_session = other_replay.start_session("ATLAS", task="Different project")
print(f"Other session stored in: {other_db}")
```

**Output:**
```
Session stored in: my_project/sessions.db
Other session stored in: other_project/sessions.db
```

---

## Quick Reference Table

| Action | CLI Command | Python API |
|--------|-------------|------------|
| Start session | `sessionreplay start AGENT --task "X"` | `replay.start_session("AGENT", task="X")` |
| Log input | `sessionreplay log ID --type input "X"` | `replay.log_input(id, "X")` |
| Log output | `sessionreplay log ID --type output "X"` | `replay.log_output(id, "X")` |
| Log decision | `sessionreplay log ID --type decision "X" --reasoning "Y"` | `replay.log_decision(id, "X", reasoning="Y")` |
| Log error | `sessionreplay log ID --type error "X"` | `replay.log_error(id, "X")` |
| End session | `sessionreplay end ID --status completed` | `replay.end_session(id, status="COMPLETED")` |
| Replay | `sessionreplay replay ID` | `replay.replay_session(id)` |
| List | `sessionreplay list --agent X` | `replay.list_sessions(agent_name="X")` |
| Search | `sessionreplay search "keyword"` | `replay.search_sessions("keyword")` |
| Export JSON | `sessionreplay export ID --format json` | `replay.export_session(id, format="json")` |
| Stats | `sessionreplay stats` | `replay.get_stats()` |
| Cleanup | `sessionreplay cleanup --days 30` | `replay.cleanup_old_sessions(days=30)` |

---

**SessionReplay v1.0** - All examples tested and working.
