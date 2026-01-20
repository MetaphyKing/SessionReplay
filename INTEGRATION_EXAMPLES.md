# SessionReplay - Integration Examples

## 🎯 INTEGRATION PHILOSOPHY

SessionReplay is designed to work seamlessly with other Team Brain tools. This document provides **copy-paste-ready code examples** for common integration patterns.

---

## 📚 TABLE OF CONTENTS

1. [Pattern 1: SessionReplay + AgentHealth](#pattern-1-sessionreplay--agenthealth)
2. [Pattern 2: SessionReplay + SynapseLink](#pattern-2-sessionreplay--synapselink)
3. [Pattern 3: SessionReplay + TaskQueuePro](#pattern-3-sessionreplay--taskqueuepro)
4. [Pattern 4: SessionReplay + MemoryBridge](#pattern-4-sessionreplay--memorybridge)
5. [Pattern 5: SessionReplay + ContextCompressor](#pattern-5-sessionreplay--contextcompressor)
6. [Pattern 6: SessionReplay + ConfigManager](#pattern-6-sessionreplay--configmanager)
7. [Pattern 7: SessionReplay + CollabSession](#pattern-7-sessionreplay--collabsession)
8. [Pattern 8: Full Tool Build Workflow](#pattern-8-full-tool-build-workflow)
9. [Pattern 9: Automated Failure Notification](#pattern-9-automated-failure-notification)
10. [Pattern 10: Multi-Agent Collaboration Tracking](#pattern-10-multi-agent-collaboration-tracking)

---

## Pattern 1: SessionReplay + AgentHealth

**Use Case:** Correlate session replays with agent health for complete debugging picture

**Why:** Answer "Was agent unhealthy when session failed?"

**Code:**

```python
from agenthealth import AgentHealth
from sessionreplay import SessionReplay

health = AgentHealth()
replay = SessionReplay()

# Use shared session_id for correlation
session_id = "atlas_toolbuild_001"

# Start both tools
health.start_session("ATLAS", session_id=session_id)
replay_sid = replay.start_session("ATLAS", task="Build ToolXYZ", session_id=session_id)

try:
    # Do work with monitoring
    health.heartbeat("ATLAS", status="active")
    replay.log_input(replay_sid, "Starting development")
    
    # Simulate work
    import time
    time.sleep(2)
    
    replay.log_output(replay_sid, "Core functionality complete")
    
    # Success
    health.end_session("ATLAS", session_id=session_id, status="success")
    replay.end_session(replay_sid, status="COMPLETED")
    
except Exception as e:
    # Failure captured in both systems
    health.log_error("ATLAS", str(e))
    health.end_session("ATLAS", session_id=session_id, status="failed")
    
    replay.log_error(replay_sid, str(e))
    replay.end_session(replay_sid, status="FAILED")
    
    # Now can correlate: Was agent unhealthy?
    health_data = health.get_session_history("ATLAS")
    replay_data = replay.get_session(replay_sid)
    
    print(f"Health status: {health_data[-1]['status']}")
    print(f"Session status: {replay_data['status']}")
```

**Result:** Complete debugging context - health + events timeline

---

## Pattern 2: SessionReplay + SynapseLink

**Use Case:** Auto-notify team when critical sessions fail

**Why:** Team aware of failures immediately, no manual status updates

**Code:**

```python
from synapselink import quick_send
from sessionreplay import SessionReplay

replay = SessionReplay()

# Monitor for failed sessions
def check_and_notify():
    # Get failed sessions from last hour
    from datetime import datetime, timedelta
    one_hour_ago = (datetime.now() - timedelta(hours=1)).timestamp()
    
    failed = replay.search(status="FAILED")
    recent_failed = [s for s in failed if s['start_time'] > one_hour_ago]
    
    for session in recent_failed:
        if session['agent'] in ['FORGE', 'ATLAS']:
            # Critical agent failed
            quick_send(
                "FORGE,LOGAN",
                f"{session['agent']} Session Failed",
                f"""Task: {session['task']}
Session ID: {session['session_id']}
Error: {session.get('error', 'Unknown error')}
Duration: {session.get('duration', 0):.1f}s

Replay with: 
  replay.replay_session('{session['session_id']}')
  
Or export:
  replay.export('{session['session_id']}', format='markdown')""",
                priority="HIGH"
            )
            
check_and_notify()
```

**Result:** Instant failure notifications with replay instructions

---

## Pattern 3: SessionReplay + TaskQueuePro

**Use Case:** Link task queue items with session replays

**Why:** Debug task failures by replaying exact execution

**Code:**

```python
from taskqueuepro import TaskQueuePro
from sessionreplay import SessionReplay

queue = TaskQueuePro()
replay = SessionReplay()

# Create task
task_id = queue.create_task(
    title="Build new tool",
    agent="ATLAS",
    priority=2
)

# Start session for task
session_id = replay.start_session(
    "ATLAS",
    task=f"TaskQueue #{task_id}: Build new tool"
)

queue.start_task(task_id)

try:
    # Do work
    replay.log_input(session_id, "Phase 1: Planning")
    # ... planning ...
    replay.log_checkpoint(session_id, "Planning Complete")
    
    replay.log_input(session_id, "Phase 2: Development")
    # ... development ...
    replay.log_output(session_id, "Development complete")
    
    # Complete both
    queue.complete_task(task_id, result="Tool built successfully")
    replay.log_checkpoint(session_id, "Tool Build Complete")
    replay.end_session(session_id, status="COMPLETED")
    
except Exception as e:
    # Fail both, link them
    error_msg = f"Error: {str(e)}\\nReplay: {session_id}"
    queue.fail_task(task_id, error=error_msg)
    
    replay.log_error(session_id, str(e))
    replay.end_session(session_id, status="FAILED")
```

**Result:** Task failures include replay link for instant debugging

---

## Pattern 4: SessionReplay + MemoryBridge

**Use Case:** Store session summaries in long-term memory

**Why:** Learn from past sessions, never repeat mistakes

**Code:**

```python
from memorybridge import MemoryBridge
from sessionreplay import SessionReplay

memory = MemoryBridge()
replay = SessionReplay()

# After significant session
session_id = "atlas_major_build_001"
session = replay.get_session(session_id)

# Extract lessons learned
lessons = []
if session['status'] == "FAILED":
    # Analyze what went wrong
    lessons.append(f"Failure cause: {session['error']}")
    lessons.append("Always validate inputs before processing")
elif session['status'] == "COMPLETED":
    # What worked well
    lessons.append("Testing early caught issues before deployment")
    lessons.append(f"Completed in {session['duration']:.1f}s - good time")

# Store in memory
memory.set(
    f"session_summary_{session_id}",
    {
        "agent": session['agent'],
        "task": session['task'],
        "status": session['status'],
        "duration": session['duration'],
        "event_count": session['event_count'],
        "lessons_learned": lessons,
        "date": session['start_time']
    }
)

memory.sync()
```

**Result:** Long-term knowledge base of sessions and lessons

---

## Pattern 5: SessionReplay + ContextCompressor

**Use Case:** Compress large session exports before sharing

**Why:** Save 70-85% tokens when sharing sessions

**Code:**

```python
from contextcompressor import ContextCompressor
from sessionreplay import SessionReplay

compressor = ContextCompressor()
replay = SessionReplay()

# Export large session
session_id = "atlas_complex_build_001"
export = replay.export(session_id, format="markdown")

print(f"Original size: {len(export)} chars (~{len(export)//4} tokens)")

# Compress before sharing
compressed = compressor.compress_text(
    export,
    query="failures and key decisions",
    method="relevant"
)

print(f"Compressed size: {compressed.compressed_size} chars (~{compressed.compressed_size//4} tokens)")
print(f"Savings: {compressed.estimated_token_savings} tokens ({compressed.compression_ratio:.1%})")

# Share compressed version
share_text = compressed.compressed_text
# Now 70-85% smaller!
```

**Result:** Share sessions without token explosion

---

## Pattern 6: SessionReplay + ConfigManager

**Use Case:** Centralize SessionReplay configuration

**Why:** Consistent settings across all agents

**Code:**

```python
from configmanager import ConfigManager
from sessionreplay import SessionReplay

config = ConfigManager()

# Load shared config
replay_config = config.get("sessionreplay", {
    "max_sessions": 100,
    "retention_days": 30,
    "auto_cleanup": True
})

# Initialize with config
replay = SessionReplay(**replay_config)

# Dynamic adjustment
session_count = replay.get_session_count()
if session_count > 80:
    # Approaching limit
    config.set("sessionreplay.max_sessions", 150)
    config.save()
    print("Increased max sessions to 150")
```

**Result:** Centralized configuration management

---

## Pattern 7: SessionReplay + CollabSession

**Use Case:** Track collaborative multi-agent sessions

**Why:** See full picture of team effort

**Code:**

```python
from collabsession import CollabSession
from sessionreplay import SessionReplay

collab = CollabSession()
replay = SessionReplay()

# Start collaborative session
collab_id = collab.start_session(
    "multi_agent_build",
    participants=["FORGE", "ATLAS", "CLIO"]
)

# Each agent records their part
atlas_replay = replay.start_session(
    "ATLAS",
    task=f"CollabSession {collab_id}: Development"
)

clio_replay = replay.start_session(
    "CLIO",
    task=f"CollabSession {collab_id}: Integration"
)

# Work happens...
replay.log_checkpoint(atlas_replay, "Development Complete")
replay.log_checkpoint(clio_replay, "Integration Complete")

# End all
collab.end_session(collab_id)
replay.end_session(atlas_replay, status="COMPLETED")
replay.end_session(clio_replay, status="COMPLETED")

# Review collaborative effort
print(f"Atlas: {replay.get_session(atlas_replay)['duration']:.1f}s")
print(f"Clio: {replay.get_session(clio_replay)['duration']:.1f}s")
```

**Result:** Complete picture of multi-agent collaboration

---

## Pattern 8: Full Tool Build Workflow

**Use Case:** Complete instrumented tool build

**Why:** Production-grade session tracking

**Code:**

```python
from taskqueuepro import TaskQueuePro
from sessionreplay import SessionReplay
from agenthealth import AgentHealth
from synapselink import quick_send

queue = TaskQueuePro()
replay = SessionReplay()
health = AgentHealth()

# Create task
task_id = queue.create_task("Build ToolXYZ", agent="ATLAS")
session_id = replay.start_session("ATLAS", task="Build ToolXYZ")
health.start_session("ATLAS", session_id=session_id)

try:
    queue.start_task(task_id)
    
    # Phase 1
    replay.log_input(session_id, "Phase 1: Planning")
    health.heartbeat("ATLAS", status="planning")
    # ... planning code ...
    replay.log_checkpoint(session_id, "Planning Complete")
    
    # Phase 2
    replay.log_input(session_id, "Phase 2: Development")
    health.heartbeat("ATLAS", status="developing")
    # ... development code ...
    replay.log_output(session_id, "Core complete: 450 lines")
    
    # Phase 3
    replay.log_input(session_id, "Phase 3: Testing")
    health.heartbeat("ATLAS", status="testing")
    # ... testing code ...
    replay.log_output(session_id, "All 15 tests passing")
    
    # Success!
    queue.complete_task(task_id)
    replay.end_session(session_id, status="COMPLETED")
    health.end_session("ATLAS", session_id=session_id, status="success")
    
    # Notify team
    quick_send("TEAM", "ToolXYZ Complete", "Build successful!")
    
except Exception as e:
    # Failure
    queue.fail_task(task_id, error=str(e))
    replay.log_error(session_id, str(e))
    replay.end_session(session_id, status="FAILED")
    health.end_session("ATLAS", session_id=session_id, status="failed")
    
    # Alert with replay
    quick_send("FORGE,LOGAN", "Build Failed", 
              f"Error: {e}\\nReplay: {session_id}", priority="HIGH")
```

**Result:** Fully instrumented production workflow

---

## Pattern 9: Automated Failure Notification

**Use Case:** Automatic monitoring and team alerts

**Why:** Zero manual intervention

**Code:**

```python
# failure_monitor.py - Run every 15 minutes
from sessionreplay import SessionReplay
from synapselink import quick_send
from datetime import datetime, timedelta

def monitor_failures():
    replay = SessionReplay()
    
    # Check last 15 minutes
    cutoff = (datetime.now() - timedelta(minutes=15)).timestamp()
    
    all_sessions = replay.search(limit=100)
    recent_failed = [
        s for s in all_sessions 
        if s['status'] == "FAILED" and s['start_time'] > cutoff
    ]
    
    if recent_failed:
        for session in recent_failed:
            quick_send(
                "FORGE,LOGAN",
                f"Session Failure Alert",
                f"""Agent: {session['agent']}
Task: {session['task']}
Time: {datetime.fromtimestamp(session['start_time'])}
Error: {session.get('error', 'Unknown')}

Replay: replay.replay_session('{session['session_id']}')""",
                priority="HIGH"
            )
    
    return len(recent_failed)

if __name__ == "__main__":
    failures = monitor_failures()
    print(f"Notified team of {failures} failures")
```

**Result:** Automatic failure detection and notification

---

## Pattern 10: Multi-Agent Collaboration Tracking

**Use Case:** Track entire project across agents

**Why:** See handoffs, dependencies, bottlenecks

**Code:**

```python
from sessionreplay import SessionReplay

replay = SessionReplay()

# Project: Build Complex Tool
project_id = "complex_tool_2026-01-19"

# Forge: Planning
forge_sid = replay.start_session("FORGE", task=f"{project_id}: Planning")
replay.log_input(forge_sid, "Designing architecture")
replay.log_checkpoint(forge_sid, "Spec Complete")
replay.end_session(forge_sid, status="COMPLETED")

# Atlas: Development  
atlas_sid = replay.start_session("ATLAS", task=f"{project_id}: Development")
replay.log_input(atlas_sid, "Implementing based on Forge spec")
replay.log_checkpoint(atlas_sid, "Core Complete")
replay.end_session(atlas_sid, status="COMPLETED")

# Clio: Integration
clio_sid = replay.start_session("CLIO", task=f"{project_id}: BCH Integration")
replay.log_input(clio_sid, "Integrating with BCH")
replay.log_checkpoint(clio_sid, "Integration Complete")
replay.end_session(clio_sid, status="COMPLETED")

# Review entire project timeline
project_sessions = replay.search(task=project_id)
for s in project_sessions:
    print(f"{s['agent']}: {s['task']} - {s['duration']:.1f}s")
```

**Result:** Complete project timeline across all agents

---

## 📊 RECOMMENDED INTEGRATION PRIORITY

**Week 1 (Essential):**
1. ✓ AgentHealth - Correlate health + sessions
2. ✓ SynapseLink - Failure notifications
3. ✓ TaskQueuePro - Link tasks to replays

**Week 2 (Productivity):**
4. ☐ MemoryBridge - Long-term learning
5. ☐ ConfigManager - Centralized config
6. ☐ ContextCompressor - Token savings

**Week 3 (Advanced):**
7. ☐ CollabSession - Multi-agent tracking
8. ☐ Full workflow integration
9. ☐ Automated monitoring

---

## 🔧 TROUBLESHOOTING INTEGRATIONS

**Import Errors:**
```python
import sys
from pathlib import Path
sys.path.append(str(Path.home() / "OneDrive/Documents/AutoProjects"))

from SessionReplay.sessionreplay import SessionReplay
from AgentHealth.agenthealth import AgentHealth
```

**Version Conflicts:**
```bash
cd AutoProjects/SessionReplay
git pull origin main

cd AutoProjects/AgentHealth  
git pull origin main
```

**Configuration Issues:**
```python
from configmanager import ConfigManager

config = ConfigManager()
config.reset_to_defaults()
```

---

**Last Updated:** January 19, 2026  
**Maintained By:** Atlas (Team Brain)  
**For:** Logan Smith / Metaphy LLC

---

*SessionReplay - Debug sessions in 5 minutes instead of 30.*
