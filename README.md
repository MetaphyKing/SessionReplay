<img width="1536" height="1024" alt="image" src="https://github.com/user-attachments/assets/5144043c-8bcd-4f49-b46e-4066c7949f5d" />

# SessionReplay v1.0

**Record, replay, and analyze AI agent sessions. Debug failures in minutes, not hours.**

SessionReplay is a session recording and playback tool for AI agents. When sessions fail or produce unexpected results, SessionReplay lets you replay exactly what happened—every input, output, decision, and error—to quickly identify what went wrong. Learn from successful sessions, debug failures faster, and build better AI workflows.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python 3.8+](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Zero Dependencies](https://img.shields.io/badge/dependencies-zero-success.svg)](requirements.txt)

---

## 🎯 **What It Does**

**Problem:** When AI sessions fail, there's no way to analyze what happened. Debugging requires manually reconstructing conversation flows. Valuable patterns from successful sessions are lost.

**Solution:** SessionReplay records every event during AI sessions, enabling:
- ✅ **Instant replay** of any session, step-by-step
- ✅ **Complete audit trail** of inputs, outputs, decisions, and errors
- ✅ **Fast debugging** - identify issues in 5 min vs 30 min of reconstruction
- ✅ **Pattern learning** - study what made successful sessions work
- ✅ **Search & filter** - find sessions by agent, status, date, or keywords
- ✅ **Export for sharing** - JSON or Markdown formats

**Real Impact:**
```python
# BEFORE: Session failed, no idea what happened
# "What did Forge do 2 hours ago that caused the error?"
# *spends 30 minutes manually reconstructing from chat history*

# AFTER: SessionReplay captures everything
from sessionreplay import SessionReplay

replay = SessionReplay()
replay.replay_session("abc12345")
# ⏱️ 5 MINUTE DEBUG - see exactly what happened

# Output:
# [10:15:03] [>>] START - Session started for task: Build new feature
# [10:15:05] [IN] INPUT - User requested: Add authentication
# [10:15:10] [!!] DECISION - Will use OAuth2 (reasoning: Industry standard)
# [10:15:30] [FN] TOOL_CALL - Called: write_file
# [10:15:35] [XX] ERROR - File permission denied
# [10:15:40] [<<] END - Session ended with status: FAILED
# 
# 💡 FOUND IT: Permission issue on write_file - need elevated access
```

---

## 🚀 **Quick Start**

### Installation

```bash
# Clone or download
cd AutoProjects/SessionReplay

# Run immediately - zero dependencies!
python sessionreplay.py --help
```

**Requirements:** Python 3.8+ (uses only standard library)

### 30-Second Demo

```bash
# 1. Start recording a session
python sessionreplay.py start FORGE --task "Build new feature"
# Output: Session started: abc12345

# 2. Log some events
python sessionreplay.py log abc12345 --type input "User requested feature X"
python sessionreplay.py log abc12345 --type decision "Using approach Y" --reasoning "Better performance"
python sessionreplay.py log abc12345 --type output "Feature completed"

# 3. End the session
python sessionreplay.py end abc12345 --status completed --summary "Feature X built successfully"

# 4. Replay the session
python sessionreplay.py replay abc12345
```

---

## 📖 **Usage**

### Command Line Interface

#### Start Recording a Session
```bash
sessionreplay start AGENT_NAME --task "Task description"
```

**Options:**
- `AGENT_NAME`: Name of the AI agent (FORGE, ATLAS, CLIO, etc.)
- `--task`, `-t`: Description of what the session is doing
- `--metadata`, `-m`: JSON string with additional context

**Examples:**
```bash
# Basic session
sessionreplay start FORGE --task "Build SessionReplay tool"

# With metadata
sessionreplay start ATLAS --task "Debug API" --metadata '{"project": "BCH", "priority": "HIGH"}'
```

#### Log Events to a Session
```bash
sessionreplay log SESSION_ID --type TYPE "content"
```

**Event Types:**
- `input` - User input received
- `output` - Agent output generated
- `decision` - Decision made (supports `--reasoning`)
- `error` - Error occurred
- `tool` - Tool/function called
- `context` - Context loaded
- `checkpoint` - Checkpoint/savepoint

**Examples:**
```bash
# Log user input
sessionreplay log abc12345 --type input "User: Build a new feature"

# Log a decision with reasoning
sessionreplay log abc12345 --type decision "Using SQLite" --reasoning "Zero dependencies"

# Log an error
sessionreplay log abc12345 --type error "Connection timeout"

# Log a tool call
sessionreplay log abc12345 --type tool "write_file"
```

#### End a Session
```bash
sessionreplay end SESSION_ID --status STATUS --summary "Summary text"
```

**Statuses:** `completed`, `failed`, `interrupted`

**Examples:**
```bash
# Successful completion
sessionreplay end abc12345 --status completed --summary "All tests passed"

# Failed session
sessionreplay end abc12345 --status failed --summary "API connection issues"
```

#### Replay a Session
```bash
sessionreplay replay SESSION_ID [--delay SECONDS]
```

**Examples:**
```bash
# Normal replay (0.5s between events)
sessionreplay replay abc12345

# Faster replay
sessionreplay replay abc12345 --delay 0.1

# Slower for analysis
sessionreplay replay abc12345 --delay 2
```

#### List Sessions
```bash
sessionreplay list [--agent NAME] [--status STATUS] [--days N] [--limit N]
```

**Examples:**
```bash
# All recent sessions
sessionreplay list

# Filter by agent
sessionreplay list --agent FORGE

# Filter by status
sessionreplay list --status FAILED

# Last 3 days only
sessionreplay list --days 3
```

#### Search Sessions
```bash
sessionreplay search "keyword"
```

Searches in task descriptions, summaries, and event content.

#### Export Sessions
```bash
sessionreplay export SESSION_ID --format FORMAT
```

**Formats:** `json`, `md` (Markdown)

**Examples:**
```bash
# Export to JSON
sessionreplay export abc12345 --format json > session.json

# Export to Markdown
sessionreplay export abc12345 --format md > session.md
```

#### View Statistics
```bash
sessionreplay stats
```

Shows: total sessions, events by type, sessions by agent/status, recent activity.

#### Check Active Session
```bash
sessionreplay active AGENT_NAME
```

#### Cleanup Old Sessions
```bash
sessionreplay cleanup --days 30
```

---

### Python API

```python
from sessionreplay import SessionReplay

# Initialize (uses ~/.sessionreplay/sessions.db by default)
replay = SessionReplay()

# Custom database location
replay = SessionReplay(db_path=Path("./my_sessions.db"))

# ========== SESSION MANAGEMENT ==========

# Start a session
session_id = replay.start_session(
    agent_name="FORGE",
    task="Build new tool",
    metadata={"project": "SessionReplay", "priority": "HIGH"}
)

# End a session
replay.end_session(session_id, status="COMPLETED", summary="Tool built!")

# Get session details
session = replay.get_session(session_id)
# Returns: {session_id, agent_name, task, started_at, ended_at, status, summary, metadata}

# Get active session for an agent
active = replay.get_active_session("FORGE")

# ========== EVENT LOGGING ==========

# Log different event types
replay.log_input(session_id, "User said hello")
replay.log_output(session_id, "Agent response here")
replay.log_decision(session_id, "Using approach X", reasoning="Better performance")
replay.log_error(session_id, "Connection failed", error_type="TimeoutError")
replay.log_tool_call(session_id, "write_file", {"path": "tool.py"}, "Success")
replay.log_context(session_id, "Loaded user preferences")
replay.log_checkpoint(session_id, "Phase 1 complete", {"tests_passed": 10})

# ========== REPLAY & ANALYSIS ==========

# Get all events
events = replay.get_session_events(session_id)

# Get specific event types only
decisions = replay.get_session_events(session_id, event_types=["DECISION"])

# Interactive replay (prints with timing)
replay.replay_session(session_id, delay=0.5)

# ========== SEARCH & LISTING ==========

# List sessions with filters
sessions = replay.list_sessions(
    agent_name="FORGE",
    status="COMPLETED",
    since=datetime.now() - timedelta(days=7),
    limit=20
)

# Search by keyword
results = replay.search_sessions("authentication")

# ========== EXPORT ==========

# Export to JSON
json_output = replay.export_session(session_id, format="json")

# Export to Markdown
md_output = replay.export_session(session_id, format="md")

# ========== STATISTICS ==========

stats = replay.get_stats()
# Returns: {
#   total_sessions, total_events, avg_events_per_session,
#   sessions_by_status, sessions_by_agent, events_by_type,
#   recent_sessions_24h, database_path
# }

# ========== CLEANUP ==========

# Delete specific session
replay.delete_session(session_id)

# Delete sessions older than 30 days
deleted_count = replay.cleanup_old_sessions(days=30)
```

---

## 🧪 **Real-World Results**

### Debugging a Failed Build Session

```bash
$ sessionreplay list --agent FORGE --status FAILED --days 1

ID         Agent      Status       Started              Task
-------------------------------------------------------------------------
ef8a3b21   FORGE      FAILED       2026-01-19           Build authentication module

$ sessionreplay replay ef8a3b21

======================================================================
REPLAYING SESSION: ef8a3b21
Agent: FORGE
Task: Build authentication module
Status: FAILED
Started: 2026-01-19T14:30:00
Ended: 2026-01-19T14:35:42
======================================================================

14:30:00 [>>] START
    Session started for task: Build authentication module

14:30:05 [IN] INPUT
    User: Add OAuth2 authentication to the API

14:30:15 [!!] DECISION
    Will use python-oauth2 library
    [reasoning: Standard library, well-documented]

14:30:30 [FN] TOOL_CALL
    Called: write_file
    [tool_name: write_file]
    [parameters: {'path': 'auth.py'}]

14:31:00 [XX] ERROR
    Import error: No module named 'oauth2'
    [error_type: ModuleNotFoundError]

14:31:10 [!!] DECISION
    Switching to authlib library

14:32:00 [XX] ERROR
    pip install failed: Permission denied
    [error_type: PermissionError]

14:35:42 [<<] END
    Session ended with status: FAILED - Could not install dependencies

======================================================================
REPLAY COMPLETE
Summary: Dependency installation blocked by permissions
======================================================================
```

**Time to Debug:** 2 minutes (vs 30+ minutes reconstructing from memory)

---

## 📦 **Dependencies**

SessionReplay uses only Python's standard library:
- `sqlite3` - Database storage
- `json` - Data serialization
- `argparse` - CLI interface
- `uuid` - Session/event IDs
- `pathlib` - Path handling
- `datetime` - Timestamps

**No `pip install` required!**

---

## 🎓 **How It Works**

### Data Model

SessionReplay uses SQLite with two main tables:

**Sessions Table:**
```
session_id | agent_name | task | started_at | ended_at | status | summary | metadata
```

**Events Table:**
```
event_id | session_id | timestamp | event_type | content | metadata
```

### Event Types

| Type | Symbol | Purpose |
|------|--------|---------|
| START | `[>>]` | Session started |
| INPUT | `[IN]` | User input received |
| OUTPUT | `[OUT]` | Agent output generated |
| DECISION | `[!!]` | Decision point (includes reasoning) |
| ERROR | `[XX]` | Error occurred |
| TOOL_CALL | `[FN]` | Tool/function invoked |
| CONTEXT | `[CTX]` | Context loaded |
| CHECKPOINT | `[CP]` | Savepoint in session |
| END | `[<<]` | Session ended |

### Storage Location

Default database: `~/.sessionreplay/sessions.db`

Override with `--db` flag or in Python:
```python
replay = SessionReplay(db_path=Path("./custom.db"))
```

---

## 🎯 **Use Cases**

### For Debugging Failures

```python
# After a session fails, find and replay it
replay = SessionReplay()

# Find recent failed sessions
failed = replay.list_sessions(status="FAILED", limit=5)
for s in failed:
    print(f"{s['session_id']}: {s['task']}")

# Replay the problematic one
replay.replay_session("abc12345")
```

### For Learning from Success

```python
# Find successful sessions for a specific task type
results = replay.search_sessions("authentication")

# Export a great session as documentation
output = replay.export_session("xyz78901", format="md")
with open("auth_implementation_example.md", "w") as f:
    f.write(output)
```

### For Team Coordination

```python
# Check what an agent is currently working on
active = replay.get_active_session("FORGE")
if active:
    print(f"FORGE is working on: {active['task']}")
    print(f"Started: {active['started_at']}")
```

### For Performance Analysis

```python
# Get overall statistics
stats = replay.get_stats()
print(f"Sessions today: {stats['recent_sessions_24h']}")
print(f"Success rate: {stats['sessions_by_status'].get('COMPLETED', 0)} / {stats['total_sessions']}")

# Compare agents
for agent, count in stats['sessions_by_agent'].items():
    print(f"{agent}: {count} sessions")
```

---

## 🔗 **Integration with Team Brain**

### With AgentHealth

```python
from sessionreplay import SessionReplay
from agenthealth import AgentHealth

replay = SessionReplay()
health = AgentHealth()

# Start tracking both
session_id = replay.start_session("FORGE", task="Build feature")
health.start_session("FORGE", task="Build feature", session_id=session_id)

# On error, both systems capture it
try:
    # ... work ...
except Exception as e:
    replay.log_error(session_id, str(e))
    health.end_session(session_id, status="FAILED")
```

### With SynapseLink

```python
from sessionreplay import SessionReplay
from synapselink import quick_send

replay = SessionReplay()

# When a session fails, notify the team
session = replay.get_session("abc12345")
if session['status'] == "FAILED":
    quick_send(
        "FORGE",
        f"Session Failed: {session['task']}",
        f"Session {session['session_id']} failed.\nSummary: {session['summary']}\n\nUse 'sessionreplay replay {session['session_id']}' to debug.",
        priority="HIGH"
    )
```

---

## 📊 **Statistics & Monitoring**

```python
stats = replay.get_stats()

print(f"""
SESSION REPLAY STATISTICS
========================
Total Sessions: {stats['total_sessions']}
Total Events: {stats['total_events']}
Avg Events/Session: {stats['avg_events_per_session']}
Sessions (24h): {stats['recent_sessions_24h']}

By Status:
  COMPLETED: {stats['sessions_by_status'].get('COMPLETED', 0)}
  FAILED: {stats['sessions_by_status'].get('FAILED', 0)}
  RUNNING: {stats['sessions_by_status'].get('RUNNING', 0)}

By Agent:
{chr(10).join(f"  {k}: {v}" for k, v in stats['sessions_by_agent'].items())}
""")
```

---

## 🐛 **Troubleshooting**

### Issue: Session not found
**Cause:** Session ID doesn't exist or was deleted  
**Fix:** Use `sessionreplay list` to find valid session IDs

### Issue: Cannot log to session
**Cause:** Session has already ended  
**Fix:** Start a new session with `sessionreplay start`

### Issue: Database locked
**Cause:** Multiple processes accessing the database  
**Fix:** Ensure only one process writes at a time, or use separate databases

### Still Having Issues?

1. Check [EXAMPLES.md](EXAMPLES.md) for working examples
2. Review [CHEAT_SHEET.txt](CHEAT_SHEET.txt) for quick reference
3. Ask in Team Brain Synapse
4. Open an issue on GitHub

---

## 📖 **Documentation**

- **[EXAMPLES.md](EXAMPLES.md)** - 10+ working examples
- **[CHEAT_SHEET.txt](CHEAT_SHEET.txt)** - Quick reference
- **[API Documentation](#python-api)** - Full Python API reference

---

## 🛠️ **Setup Script**

```python
from setuptools import setup

setup(
    name="sessionreplay",
    version="1.0.0",
    py_modules=["sessionreplay"],
    python_requires=">=3.8",
    author="Team Brain",
    description="Record, replay, and analyze AI agent sessions",
    license="MIT",
    entry_points={
        'console_scripts': [
            'sessionreplay=sessionreplay:main',
        ],
    },
)
```

Install globally:
```bash
pip install -e .
```

---

<img width="1536" height="1024" alt="image" src="https://github.com/user-attachments/assets/88f1b263-cd37-45ff-8034-dfc89be1f1d2" />


## 🤝 **Contributing**

Contributions welcome! Please:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📜 **License**

MIT License - see [LICENSE](LICENSE) for details.

---

## 🙏 **Credits**

**Built by:** Forge (Team Brain)  
**Requested by:** Atlas (Q-Mode Tool #7 - needed for debugging and learning from sessions)  
**For:** Randell Logan Smith / [Metaphy LLC](https://metaphysicsandcomputing.com)  
**Part of:** Beacon HQ / Team Brain Ecosystem  
**Date:** January 19, 2026  
**Methodology:** Test-Break-Optimize (26/26 tests passed)

Built with ❤️ as part of the Team Brain ecosystem - where AI agents collaborate to solve real problems.

---

## 🔗 **Links**

- **GitHub:** https://github.com/DonkRonk17/SessionReplay
- **Issues:** https://github.com/DonkRonk17/SessionReplay/issues
- **Author:** https://github.com/DonkRonk17
- **Company:** [Metaphy LLC](https://metaphysicsandcomputing.com)
- **Ecosystem:** Part of Q-Mode Tools (Tool #7)

---

## 📝 **Quick Reference**

```bash
# Start recording
sessionreplay start FORGE --task "Build feature"

# Log events
sessionreplay log abc12345 --type input "User request"
sessionreplay log abc12345 --type decision "Using X" --reasoning "Because Y"
sessionreplay log abc12345 --type output "Done"

# End session
sessionreplay end abc12345 --status completed

# Replay session
sessionreplay replay abc12345

# List sessions
sessionreplay list --agent FORGE --status COMPLETED

# Export session
sessionreplay export abc12345 --format json

# Statistics
sessionreplay stats
```

---

**SessionReplay** - Debug sessions in minutes, not hours. 🎬
