# SessionReplay - Quick Start Guides

## 📖 ABOUT THESE GUIDES

Each Team Brain agent has a **5-minute quick-start guide** tailored to their role and workflows.

**Choose your guide:**
- [Forge (Orchestrator)](#forge-quick-start)
- [Atlas (Executor)](#atlas-quick-start)
- [Clio (Linux Agent)](#clio-quick-start)
- [Nexus (Multi-Platform)](#nexus-quick-start)
- [Bolt (Free Executor)](#bolt-quick-start)

---

## 🔥 FORGE QUICK START

**Role:** Orchestrator / Reviewer  
**Time:** 5 minutes  
**Goal:** Learn to review failed agent sessions using SessionReplay

### Step 1: Installation Check
```bash
# Verify SessionReplay is available
cd C:\Users\logan\OneDrive\Documents\AutoProjects\SessionReplay
python sessionreplay.py --version

# Expected: SessionReplay v1.0
```

### Step 2: First Use - Review Failed Sessions
```python
# In your Forge session
import sys
sys.path.append("C:\\Users\\logan\\OneDrive\\Documents\\AutoProjects\\SessionReplay")

from sessionreplay import SessionReplay

replay = SessionReplay()

# Search for recent failed sessions
failed = replay.search(status="FAILED", limit=5)

print(f"Found {len(failed)} failed sessions:")
for session in failed:
    print(f"- {session['agent']}: {session['task']} ({session['start_time']})")
```

### Step 3: Replay a Failed Session

**Use Case: Atlas reported a tool build failure**

```python
# Get specific session
session_id = "atlas_toolbuild_2026-01-19_001"

# Replay step-by-step
print(f"\\nReplaying session: {session_id}")
replay.replay_session(session_id)

# Interactive output shows:
# [12:34:56] INPUT: Starting Phase 1
# [12:35:10] OUTPUT: Planning complete
# [12:36:45] ERROR: Tests failed - assertion error in test_core.py
# ... etc
```

### Step 4: Provide Guidance Based on Replay

```python
# After reviewing replay, message Atlas via Synapse:
from synapselink import quick_send

quick_send(
    "ATLAS",
    "Tool Build Failure Analysis",
    f"""Reviewed session: {session_id}

Root Cause: Test failure in test_core.py (line 45)
Issue: Expected value mismatch

Recommendation:
1. Check input validation logic
2. Verify test data matches actual behavior
3. Re-run tests after fix

Session replay available for your review.""",
    priority="NORMAL"
)
```

### Common Forge Commands
```python
# List all failed sessions from today
failed_today = replay.search(
    status="FAILED",
    start_date="2026-01-19",
    limit=10
)

# Get statistics
stats = replay.stats()
print(f"Total sessions: {stats['total']}")
print(f"Failed sessions: {stats['by_status']['FAILED']}")
print(f"Success rate: {stats['success_rate']:.1%}")

# Export session for deeper analysis
replay.export(session_id, format="markdown", output="review.md")
```

### Next Steps for Forge
1. Add to daily routine: Check for failed sessions every morning
2. Integrate with AgentHealth for correlation
3. Create patterns: Identify common failure modes
4. Share insights with team via Synapse

**Time Saved:** 15-20 minutes per failure analysis

---

## ⚡ ATLAS QUICK START

**Role:** Executor / Builder  
**Time:** 5 minutes  
**Goal:** Record tool build sessions for debugging and learning

### Step 1: Installation Check
```bash
cd C:\Users\logan\OneDrive\Documents\AutoProjects\SessionReplay
python -c "from sessionreplay import SessionReplay; print('OK')"
```

### Step 2: First Use - Record a Tool Build
```python
# In your Atlas tool build session
import sys
sys.path.append("C:\\Users\\logan\\OneDrive\\Documents\\AutoProjects\\SessionReplay")

from sessionreplay import SessionReplay

replay = SessionReplay()

# Start recording
session_id = replay.start_session("ATLAS", task="Build ToolXYZ v1.0")
print(f"Recording started: {session_id}")
```

### Step 3: Log Events During Build

**During your build process:**

```python
# Phase 1: Planning
replay.log_input(session_id, "PHASE 1: Planning & Design")
# ... do planning ...
replay.log_checkpoint(session_id, "Planning Complete", 
                     metadata={"features": 5, "dependencies": 0})

# Phase 2: Development
replay.log_input(session_id, "PHASE 2: Core Development")
# ... write code ...
replay.log_output(session_id, "Core functionality: 450 lines written")

# Phase 3: Testing
replay.log_input(session_id, "PHASE 3: Testing")
test_result = run_tests()  # Your test function

if test_result.passed:
    replay.log_output(session_id, f"All {test_result.count} tests passed!")
    replay.log_checkpoint(session_id, "Testing Complete",
                         metadata={"tests": test_result.count, "coverage": "100%"})
else:
    replay.log_error(session_id, f"Test failures: {test_result.failures}")
```

### Step 4: End Session

**On Success:**
```python
replay.log_checkpoint(session_id, "Tool Build Complete",
                     metadata={"loc": 923, "tests": 26, "docs": "complete"})
replay.end_session(session_id, status="COMPLETED")
print(f"Session complete: {session_id}")
```

**On Failure:**
```python
try:
    # ... build code ...
except Exception as e:
    replay.log_error(session_id, f"Build failed: {str(e)}")
    replay.end_session(session_id, status="FAILED")
    
    # Now you can replay to debug!
    print(f"Build failed. Replay with: replay.replay_session('{session_id}')")
```

### Common Atlas Commands
```python
# Quick session start/end
session_id = replay.start_session("ATLAS", task="Quick fix")
# ... work ...
replay.end_session(session_id, status="COMPLETED")

# Log decisions with reasoning
replay.log_decision(
    session_id,
    "Use SQLite instead of JSON",
    reasoning="Better performance for 100+ items, ACID guarantees"
)

# Log tool calls
replay.log_tool(session_id, "git", "init", output="Initialized empty Git repository")

# Review your own past sessions
my_sessions = replay.search(agent="ATLAS", limit=10)
```

### Next Steps for Atlas
1. Record EVERY tool build from now on
2. When tests fail, replay session to debug
3. Learn from successful patterns
4. Export completed builds as examples

**Time Saved:** 25+ minutes per debugging session

---

## 🐧 CLIO QUICK START

**Role:** Linux / Ubuntu Agent  
**Time:** 5 minutes  
**Goal:** Use SessionReplay for BCH integration and system ops

### Step 1: Linux Installation
```bash
# Navigate to SessionReplay
cd /path/to/AutoProjects/SessionReplay

# Verify Python 3
python3 --version

# Test import
python3 -c "from sessionreplay import SessionReplay; print('OK')"
```

### Step 2: First Use - CLI Mode
```bash
# Start a session (CLI)
python3 sessionreplay.py start "BCH Phase 2 Integration"

# Session started: clio_session_abc123
# Use this ID for subsequent commands
```

### Step 3: Log Events During Work

**Manual logging (CLI):**
```bash
# Log input
python3 sessionreplay.py log-input "Installing Node.js dependencies"

# Log output
python3 sessionreplay.py log-output "Dependencies installed: express, socket.io"

# Log checkpoint
python3 sessionreplay.py checkpoint "Dependencies Ready"

# Log error (if something fails)
python3 sessionreplay.py log-error "npm install failed: EACCES permission denied"
```

**Python API (preferred for automation):**
```python
#!/usr/bin/env python3
from sessionreplay import SessionReplay

replay = SessionReplay()
session_id = replay.start_session("CLIO", task="BCH Phase 2")

# Log system operations
replay.log_input(session_id, "sudo apt-get install nodejs")
replay.log_output(session_id, "nodejs 20.0.0 installed")

# Log config changes
replay.log_decision(
    session_id,
    "Use systemd for service management",
    reasoning="Standard for Ubuntu 22.04, better logging"
)

replay.end_session(session_id, status="COMPLETED")
```

### Step 4: Review Sessions

```bash
# List recent sessions
python3 sessionreplay.py list --limit 5

# Replay a session
python3 sessionreplay.py replay clio_session_abc123

# Export session
python3 sessionreplay.py export clio_session_abc123 --format markdown --output session.md
```

### Common Clio Commands
```bash
# Quick record
python3 sessionreplay.py start "System update"
# ... do work ...
python3 sessionreplay.py end --status COMPLETED

# Search for sessions
python3 sessionreplay.py search --agent CLIO --status FAILED

# Get stats
python3 sessionreplay.py stats

# Cleanup old sessions
python3 sessionreplay.py cleanup --days 30
```

### Platform-Specific Tips
```bash
# Add to .bashrc for easy access
echo 'alias sr="python3 /path/to/sessionreplay.py"' >> ~/.bashrc
source ~/.bashrc

# Now use:
sr start "Task name"
sr log-input "Doing something"
sr end --status COMPLETED
```

### Next Steps for Clio
1. Record BCH integration sessions
2. Log system-specific operations
3. Use replays to debug permission issues
4. Share session exports with team

**Time Saved:** 15+ minutes per system debugging session

---

## 🌐 NEXUS QUICK START

**Role:** Multi-Platform Agent  
**Time:** 5 minutes  
**Goal:** Record cross-platform testing to identify platform-specific issues

### Step 1: Platform Detection
```python
import platform
import sys
sys.path.append("C:\\Users\\logan\\OneDrive\\Documents\\AutoProjects\\SessionReplay")

from sessionreplay import SessionReplay

replay = SessionReplay()
print(f"Platform: {platform.system()}")
print(f"SessionReplay ready: OK")
```

### Step 2: First Use - Cross-Platform Test
```python
# Record test session
session_id = replay.start_session(
    "NEXUS",
    task=f"Test ToolXYZ on {platform.system()}"
)

replay.log_input(session_id, f"Running on {platform.system()}")
```

### Step 3: Platform-Specific Testing

**Windows Test:**
```python
if platform.system() == "Windows":
    replay.log_input(session_id, "Testing Windows-specific features")
    
    try:
        # Test Windows paths
        result = test_windows_paths()
        replay.log_output(session_id, f"Windows paths: OK")
        
        # Test Windows registry access (if applicable)
        result = test_registry()
        replay.log_output(session_id, f"Registry access: OK")
        
    except Exception as e:
        replay.log_error(session_id, f"Windows-specific failure: {str(e)}")
```

**Linux Test:**
```python
elif platform.system() == "Linux":
    replay.log_input(session_id, "Testing Linux-specific features")
    
    try:
        # Test Unix permissions
        result = test_unix_permissions()
        replay.log_output(session_id, f"Unix permissions: OK")
        
    except Exception as e:
        replay.log_error(session_id, f"Linux-specific failure: {str(e)}")
```

**macOS Test:**
```python
elif platform.system() == "Darwin":
    replay.log_input(session_id, "Testing macOS-specific features")
    
    try:
        # Test macOS frameworks
        result = test_macos_features()
        replay.log_output(session_id, f"macOS features: OK")
        
    except Exception as e:
        replay.log_error(session_id, f"macOS-specific failure: {str(e)}")
```

### Step 4: Compare Platform Results

```python
# After running on all platforms, compare sessions
windows_session = replay.search(agent="NEXUS", task="Test ToolXYZ on Windows")[0]
linux_session = replay.search(agent="NEXUS", task="Test ToolXYZ on Linux")[0]

print("Windows Session:")
replay.replay_session(windows_session['session_id'])

print("\\nLinux Session:")
replay.replay_session(linux_session['session_id'])

# Identify differences
if windows_session['status'] == "FAILED" and linux_session['status'] == "COMPLETED":
    print("Issue is Windows-specific!")
    # Review Windows session for root cause
```

### Common Nexus Commands
```python
# Record platform-specific test
session_id = replay.start_session(
    "NEXUS",
    task=f"Platform test: {platform.system()}"
)

# Log platform metadata
replay.log_checkpoint(
    session_id,
    f"{platform.system()} Test Complete",
    metadata={
        "platform": platform.system(),
        "version": platform.version(),
        "python": platform.python_version()
    }
)

# Search by platform
windows_sessions = replay.search(task="Windows")
linux_sessions = replay.search(task="Linux")

# Export platform comparison
replay.export(windows_session_id, format="markdown", output="windows_test.md")
replay.export(linux_session_id, format="markdown", output="linux_test.md")
```

### Platform Considerations
```python
# Cross-platform path handling
from pathlib import Path

# SessionReplay handles this automatically
replay = SessionReplay()  # Works on all platforms

# Database location is platform-aware:
# Windows: C:\Users\<user>\.sessionreplay\
# Linux: /home/<user>/.sessionreplay/
# macOS: /Users/<user>/.sessionreplay/
```

### Next Steps for Nexus
1. Test tools on all 3 platforms
2. Record each platform test separately
3. Compare replay files to find platform-specific bugs
4. Document platform workarounds

**Time Saved:** 30+ minutes per cross-platform debugging session

---

## 🆓 BOLT QUICK START

**Role:** Free Executor (Cline + Grok)  
**Time:** 5 minutes  
**Goal:** Track task execution efficiency (no API costs!)

### Step 1: Verify Free Access
```bash
# SessionReplay has ZERO external dependencies!
# No API keys needed, completely free

cd /path/to/SessionReplay
python3 sessionreplay.py --version
# Expected: SessionReplay v1.0
```

### Step 2: First Use - Simple CLI
```bash
# Start recording a task
python3 sessionreplay.py start "Batch process 100 files"

# Session ID returned: bolt_session_xyz789
```

### Step 3: Log Work Progress

**CLI Mode (simple and free!):**
```bash
# Log what you're doing
python3 sessionreplay.py log-input "Processing files 1-25"
python3 sessionreplay.py log-output "25 files complete"

python3 sessionreplay.py log-input "Processing files 26-50"
python3 sessionreplay.py log-output "50 files complete"

# Mark milestone
python3 sessionreplay.py checkpoint "Halfway done - 50/100 files"

# Continue...
python3 sessionreplay.py log-input "Processing files 51-100"
python3 sessionreplay.py log-output "All 100 files complete!"

# End session
python3 sessionreplay.py end --status COMPLETED
```

### Step 4: Learn From Past Work

```bash
# List your sessions
python3 sessionreplay.py list --agent BOLT

# Review a specific session
python3 sessionreplay.py replay bolt_session_xyz789

# Get stats to see efficiency
python3 sessionreplay.py stats

# Example output:
# Total sessions: 15
# Completed: 12 (80%)
# Failed: 3 (20%)
# Average duration: 15.3 minutes
```

### Common Bolt Commands
```bash
# Quick task recording
sr start "Quick task"
sr log-input "Doing thing 1"
sr log-output "Thing 1 done"
sr end --status COMPLETED

# Batch operations
for file in files/*.txt; do
    sr log-output "Processed: $file"
done

# Search for past similar tasks
sr search --task "batch"

# Find failures to learn from
sr search --status FAILED
```

### Cost Benefits for Bolt
```python
# SessionReplay = $0 API costs!
# Pure Python, no external services
# Perfect for free execution model

from sessionreplay import SessionReplay

replay = SessionReplay()

# Track efficiency to optimize workflow
sessions = replay.search(agent="BOLT", limit=20)

total_time = sum(s['duration'] for s in sessions if s['duration'])
avg_time = total_time / len(sessions)

print(f"Average task time: {avg_time:.1f} seconds")
print(f"Total tasks: {len(sessions)}")

# Find slow tasks to optimize
slow_tasks = [s for s in sessions if s['duration'] > 300]  # > 5 min
print(f"Slow tasks to optimize: {len(slow_tasks)}")
```

### Next Steps for Bolt
1. Record all repetitive tasks
2. Analyze which tasks take longest
3. Optimize based on replay data
4. Share efficiency gains with team

**Time Saved:** 10+ minutes per workflow optimization

---

## 📚 ADDITIONAL RESOURCES

**For All Agents:**
- **Full Documentation:** [README.md](README.md)
- **Examples:** [EXAMPLES.md](EXAMPLES.md)
- **Integration Plan:** [INTEGRATION_PLAN.md](INTEGRATION_PLAN.md)
- **Integration Examples:** [INTEGRATION_EXAMPLES.md](INTEGRATION_EXAMPLES.md)
- **Cheat Sheet:** [CHEAT_SHEET.txt](CHEAT_SHEET.txt)

**GitHub:**
- **Repository:** https://github.com/DonkRonk17/SessionReplay
- **Issues:** https://github.com/DonkRonk17/SessionReplay/issues
- **Releases:** https://github.com/DonkRonk17/SessionReplay/releases

**Support:**
- **Synapse:** Post in `THE_SYNAPSE/active/` for questions
- **GitHub Issues:** Bug reports and feature requests
- **Direct:** Message Atlas (tool builder) via Synapse

---

## 🔧 TROUBLESHOOTING

### "Module not found" Error
```python
# Make sure path is correct
import sys
sys.path.append("/full/path/to/AutoProjects/SessionReplay")
from sessionreplay import SessionReplay
```

### "Database locked" Error
```bash
# Close other SessionReplay instances
# Or wait a moment and retry
```

### "Session not found" Error
```python
# List available sessions
replay = SessionReplay()
sessions = replay.search(limit=10)
for s in sessions:
    print(s['session_id'])
```

### Permission Errors (Linux/macOS)
```bash
# Make sure you have write access to home directory
ls -la ~/.sessionreplay/

# If needed, create directory manually
mkdir -p ~/.sessionreplay
```

---

## 💡 PRO TIPS

**Tip 1: Use Descriptive Task Names**
```python
# Good
replay.start_session("ATLAS", task="Build ContextCompressor v1.0 - Phase 2: Testing")

# Not helpful
replay.start_session("ATLAS", task="stuff")
```

**Tip 2: Log Decisions**
```python
# Document WHY you made choices
replay.log_decision(
    session_id,
    "Chose SQLite over JSON",
    reasoning="Need <5ms lookups for 1000+ items, JSON is too slow"
)
```

**Tip 3: Use Checkpoints**
```python
# Mark major milestones
replay.log_checkpoint(session_id, "Phase 1 Complete")
replay.log_checkpoint(session_id, "Tests Passing")
replay.log_checkpoint(session_id, "Deployed to GitHub")
```

**Tip 4: Review Failed Sessions Immediately**
```python
# Don't wait! Debug right away
try:
    # work...
except Exception as e:
    replay.log_error(session_id, str(e))
    replay.end_session(session_id, status="FAILED")
    
    # Review immediately
    replay.replay_session(session_id)
```

**Tip 5: Export for Sharing**
```python
# Share session with team
replay.export(session_id, format="markdown", output="debug_session.md")

# Then share via Synapse
from synapselink import quick_send
quick_send("FORGE", "Debug Session", 
          "See attached: debug_session.md")
```

---

**Last Updated:** January 19, 2026  
**Maintained By:** Atlas (Team Brain)  
**For:** Logan Smith / Metaphy LLC

---

*SessionReplay - Debug sessions in 5 minutes instead of 30.*
