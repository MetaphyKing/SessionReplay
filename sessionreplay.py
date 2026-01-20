#!/usr/bin/env python3
"""
SessionReplay v1.0 - AI Session Recording & Replay for Debugging

Record, replay, and analyze AI agent sessions. Debug failures in minutes
instead of hours. Learn from successful patterns. Integrate with AgentHealth.

Author: Forge (Team Brain)
Created: January 19, 2026
Version: 1.0.0
License: MIT
"""

import os
import sys
import json
import sqlite3
import argparse
import uuid
from pathlib import Path
from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any, Tuple

# ============== CONSTANTS ==============
VERSION = "1.0.0"
DEFAULT_DB_PATH = Path.home() / ".sessionreplay" / "sessions.db"

# Event types
EVENT_TYPES = {
    "START": "Session started",
    "INPUT": "User input received",
    "OUTPUT": "Agent output generated",
    "DECISION": "Decision made",
    "ERROR": "Error occurred",
    "CHECKPOINT": "Checkpoint saved",
    "TOOL_CALL": "Tool/function called",
    "CONTEXT": "Context loaded",
    "END": "Session ended"
}

# Session statuses
SESSION_STATUSES = ["RUNNING", "COMPLETED", "FAILED", "INTERRUPTED", "PAUSED"]


# ============== SESSION REPLAY CLASS ==============
class SessionReplay:
    """
    Record and replay AI agent sessions for debugging and learning.
    
    Features:
    - Record session events (inputs, outputs, decisions, errors)
    - Replay sessions step-by-step for analysis
    - Search sessions by agent, date, status, keywords
    - Export sessions in JSON or Markdown format
    - Integration with AgentHealth for monitoring correlation
    
    Example:
        replay = SessionReplay()
        
        # Start recording
        session_id = replay.start_session("FORGE", task="Build new tool")
        
        # Log events
        replay.log_input(session_id, "User requested feature X")
        replay.log_decision(session_id, "Using approach Y", reasoning="Because Z")
        replay.log_output(session_id, "Generated code successfully")
        
        # End session
        replay.end_session(session_id, status="COMPLETED")
        
        # Replay later
        events = replay.get_session_events(session_id)
        for event in events:
            print(f"[{event['timestamp']}] {event['event_type']}: {event['content']}")
    """
    
    def __init__(self, db_path: Optional[Path] = None):
        """
        Initialize SessionReplay.
        
        Args:
            db_path: Path to SQLite database. Defaults to ~/.sessionreplay/sessions.db
        """
        self.db_path = db_path or DEFAULT_DB_PATH
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_database()
    
    def _init_database(self):
        """Initialize SQLite database with sessions and events tables."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Sessions table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                session_id TEXT PRIMARY KEY,
                agent_name TEXT NOT NULL,
                task TEXT,
                started_at TEXT NOT NULL,
                ended_at TEXT,
                status TEXT DEFAULT 'RUNNING',
                summary TEXT,
                metadata TEXT DEFAULT '{}',
                created_at TEXT NOT NULL
            )
        """)
        
        # Events table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS events (
                event_id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL,
                timestamp TEXT NOT NULL,
                event_type TEXT NOT NULL,
                content TEXT,
                metadata TEXT DEFAULT '{}',
                FOREIGN KEY (session_id) REFERENCES sessions(session_id)
            )
        """)
        
        # Indexes for faster queries
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_events_session ON events(session_id)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_sessions_agent ON sessions(agent_name)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_sessions_status ON sessions(status)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_sessions_started ON sessions(started_at)")
        
        conn.commit()
        conn.close()
    
    # ============== SESSION MANAGEMENT ==============
    
    def start_session(self, agent_name: str, task: Optional[str] = None,
                      metadata: Optional[Dict[str, Any]] = None) -> str:
        """
        Start recording a new session.
        
        Args:
            agent_name: Name of the AI agent (e.g., "FORGE", "ATLAS")
            task: Description of the task being performed
            metadata: Additional context (project, priority, etc.)
        
        Returns:
            session_id: Unique identifier for the session
        
        Example:
            session_id = replay.start_session("FORGE", task="Build SessionReplay tool")
        """
        if not agent_name or not agent_name.strip():
            raise ValueError("agent_name cannot be empty")
        
        session_id = str(uuid.uuid4())[:8]  # Short readable ID
        now = datetime.now().isoformat()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            INSERT INTO sessions (session_id, agent_name, task, started_at, status, metadata, created_at)
            VALUES (?, ?, ?, ?, 'RUNNING', ?, ?)
        """, (session_id, agent_name.upper().strip(), task, now, json.dumps(metadata or {}), now))
        
        # Log START event automatically
        event_id = str(uuid.uuid4())[:8]
        start_content = f"Session started for task: {task}" if task else "Session started"
        cursor.execute("""
            INSERT INTO events (event_id, session_id, timestamp, event_type, content, metadata)
            VALUES (?, ?, ?, 'START', ?, '{}')
        """, (event_id, session_id, now, start_content))
        
        conn.commit()
        conn.close()
        
        return session_id
    
    def end_session(self, session_id: str, status: str = "COMPLETED",
                    summary: Optional[str] = None) -> bool:
        """
        End a recording session.
        
        Args:
            session_id: The session to end
            status: Final status (COMPLETED, FAILED, INTERRUPTED)
            summary: Optional summary of what happened
        
        Returns:
            True if session was ended, False if not found
        """
        if status.upper() not in SESSION_STATUSES:
            raise ValueError(f"Invalid status. Must be one of: {SESSION_STATUSES}")
        
        now = datetime.now().isoformat()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Update session
        cursor.execute("""
            UPDATE sessions SET ended_at = ?, status = ?, summary = ?
            WHERE session_id = ? AND status = 'RUNNING'
        """, (now, status.upper(), summary, session_id))
        
        if cursor.rowcount == 0:
            conn.close()
            return False
        
        # Log END event
        event_id = str(uuid.uuid4())[:8]
        end_content = f"Session ended with status: {status.upper()}"
        if summary:
            end_content += f" - {summary}"
        
        cursor.execute("""
            INSERT INTO events (event_id, session_id, timestamp, event_type, content, metadata)
            VALUES (?, ?, ?, 'END', ?, ?)
        """, (event_id, session_id, now, end_content, json.dumps({"status": status.upper()})))
        
        conn.commit()
        conn.close()
        return True
    
    def get_session(self, session_id: str) -> Optional[Dict[str, Any]]:
        """Get session details by ID."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT session_id, agent_name, task, started_at, ended_at, status, summary, metadata
            FROM sessions WHERE session_id = ?
        """, (session_id,))
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
        
        return {
            "session_id": row[0],
            "agent_name": row[1],
            "task": row[2],
            "started_at": row[3],
            "ended_at": row[4],
            "status": row[5],
            "summary": row[6],
            "metadata": json.loads(row[7]) if row[7] else {}
        }
    
    def get_active_session(self, agent_name: str) -> Optional[Dict[str, Any]]:
        """Get the currently running session for an agent."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT session_id, agent_name, task, started_at, ended_at, status, summary, metadata
            FROM sessions 
            WHERE agent_name = ? AND status = 'RUNNING'
            ORDER BY started_at DESC LIMIT 1
        """, (agent_name.upper(),))
        
        row = cursor.fetchone()
        conn.close()
        
        if not row:
            return None
        
        return {
            "session_id": row[0],
            "agent_name": row[1],
            "task": row[2],
            "started_at": row[3],
            "ended_at": row[4],
            "status": row[5],
            "summary": row[6],
            "metadata": json.loads(row[7]) if row[7] else {}
        }
    
    # ============== EVENT LOGGING ==============
    
    def _log_event(self, session_id: str, event_type: str, content: str,
                   metadata: Optional[Dict[str, Any]] = None) -> str:
        """Internal method to log an event."""
        if event_type not in EVENT_TYPES:
            raise ValueError(f"Invalid event_type. Must be one of: {list(EVENT_TYPES.keys())}")
        
        event_id = str(uuid.uuid4())[:8]
        now = datetime.now().isoformat()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Verify session exists and is running
        cursor.execute("SELECT status FROM sessions WHERE session_id = ?", (session_id,))
        row = cursor.fetchone()
        
        if not row:
            conn.close()
            raise ValueError(f"Session {session_id} not found")
        
        if row[0] != "RUNNING":
            conn.close()
            raise ValueError(f"Session {session_id} is not running (status: {row[0]})")
        
        cursor.execute("""
            INSERT INTO events (event_id, session_id, timestamp, event_type, content, metadata)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (event_id, session_id, now, event_type, content, json.dumps(metadata or {})))
        
        conn.commit()
        conn.close()
        
        return event_id
    
    def log_input(self, session_id: str, content: str,
                  metadata: Optional[Dict[str, Any]] = None) -> str:
        """Log user input received."""
        return self._log_event(session_id, "INPUT", content, metadata)
    
    def log_output(self, session_id: str, content: str,
                   metadata: Optional[Dict[str, Any]] = None) -> str:
        """Log agent output generated."""
        return self._log_event(session_id, "OUTPUT", content, metadata)
    
    def log_decision(self, session_id: str, content: str,
                     reasoning: Optional[str] = None,
                     metadata: Optional[Dict[str, Any]] = None) -> str:
        """Log a decision made by the agent."""
        meta = metadata or {}
        if reasoning:
            meta["reasoning"] = reasoning
        return self._log_event(session_id, "DECISION", content, meta)
    
    def log_error(self, session_id: str, content: str,
                  error_type: Optional[str] = None,
                  metadata: Optional[Dict[str, Any]] = None) -> str:
        """Log an error that occurred."""
        meta = metadata or {}
        if error_type:
            meta["error_type"] = error_type
        return self._log_event(session_id, "ERROR", content, meta)
    
    def log_tool_call(self, session_id: str, tool_name: str,
                      parameters: Optional[Dict[str, Any]] = None,
                      result: Optional[str] = None) -> str:
        """Log a tool/function call."""
        content = f"Called: {tool_name}"
        meta = {"tool_name": tool_name}
        if parameters:
            meta["parameters"] = parameters
        if result:
            meta["result"] = result
        return self._log_event(session_id, "TOOL_CALL", content, meta)
    
    def log_context(self, session_id: str, content: str,
                    metadata: Optional[Dict[str, Any]] = None) -> str:
        """Log context that was loaded."""
        return self._log_event(session_id, "CONTEXT", content, metadata)
    
    def log_checkpoint(self, session_id: str, checkpoint_name: str,
                       state: Optional[Dict[str, Any]] = None) -> str:
        """Log a checkpoint (savepoint) in the session."""
        meta = {"checkpoint_name": checkpoint_name}
        if state:
            meta["state"] = state
        return self._log_event(session_id, "CHECKPOINT", f"Checkpoint: {checkpoint_name}", meta)
    
    # ============== REPLAY & ANALYSIS ==============
    
    def get_session_events(self, session_id: str,
                           event_types: Optional[List[str]] = None) -> List[Dict[str, Any]]:
        """
        Get all events for a session.
        
        Args:
            session_id: The session to get events for
            event_types: Optional filter for specific event types
        
        Returns:
            List of events in chronological order
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        if event_types:
            placeholders = ",".join(["?" for _ in event_types])
            cursor.execute(f"""
                SELECT event_id, session_id, timestamp, event_type, content, metadata
                FROM events
                WHERE session_id = ? AND event_type IN ({placeholders})
                ORDER BY timestamp
            """, [session_id] + event_types)
        else:
            cursor.execute("""
                SELECT event_id, session_id, timestamp, event_type, content, metadata
                FROM events WHERE session_id = ?
                ORDER BY timestamp
            """, (session_id,))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [{
            "event_id": row[0],
            "session_id": row[1],
            "timestamp": row[2],
            "event_type": row[3],
            "content": row[4],
            "metadata": json.loads(row[5]) if row[5] else {}
        } for row in rows]
    
    def replay_session(self, session_id: str, delay: float = 0.5) -> None:
        """
        Replay a session interactively, printing events with timestamps.
        
        Args:
            session_id: The session to replay
            delay: Seconds to wait between events (for readability)
        """
        import time
        
        session = self.get_session(session_id)
        if not session:
            print(f"Session {session_id} not found")
            return
        
        events = self.get_session_events(session_id)
        
        print("=" * 70)
        print(f"REPLAYING SESSION: {session_id}")
        print(f"Agent: {session['agent_name']}")
        print(f"Task: {session['task'] or 'N/A'}")
        print(f"Status: {session['status']}")
        print(f"Started: {session['started_at']}")
        print(f"Ended: {session['ended_at'] or 'Still running'}")
        print("=" * 70)
        print()
        
        for event in events:
            ts = event['timestamp'].split('T')[1].split('.')[0]  # HH:MM:SS
            event_type = event['event_type']
            content = event['content']
            
            # Color/format based on event type
            type_symbol = {
                "START": "[>>]",
                "INPUT": "[IN]",
                "OUTPUT": "[OUT]",
                "DECISION": "[!!]",
                "ERROR": "[XX]",
                "CHECKPOINT": "[CP]",
                "TOOL_CALL": "[FN]",
                "CONTEXT": "[CTX]",
                "END": "[<<]"
            }.get(event_type, "[--]")
            
            print(f"{ts} {type_symbol} {event_type}")
            print(f"    {content}")
            
            # Show metadata if present and interesting
            if event['metadata']:
                for key, value in event['metadata'].items():
                    if key not in ['status']:  # Skip boring keys
                        print(f"    [{key}: {value}]")
            
            print()
            time.sleep(delay)
        
        print("=" * 70)
        print("REPLAY COMPLETE")
        if session['summary']:
            print(f"Summary: {session['summary']}")
        print("=" * 70)
    
    # ============== SEARCH & LISTING ==============
    
    def list_sessions(self, agent_name: Optional[str] = None,
                      status: Optional[str] = None,
                      since: Optional[datetime] = None,
                      limit: int = 20) -> List[Dict[str, Any]]:
        """
        List sessions with optional filters.
        
        Args:
            agent_name: Filter by agent name
            status: Filter by status
            since: Only sessions started after this datetime
            limit: Maximum number of sessions to return
        
        Returns:
            List of session summaries
        """
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        query = "SELECT session_id, agent_name, task, started_at, ended_at, status, summary FROM sessions WHERE 1=1"
        params = []
        
        if agent_name:
            query += " AND agent_name = ?"
            params.append(agent_name.upper())
        
        if status:
            query += " AND status = ?"
            params.append(status.upper())
        
        if since:
            query += " AND started_at >= ?"
            params.append(since.isoformat())
        
        query += " ORDER BY started_at DESC LIMIT ?"
        params.append(limit)
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        return [{
            "session_id": row[0],
            "agent_name": row[1],
            "task": row[2],
            "started_at": row[3],
            "ended_at": row[4],
            "status": row[5],
            "summary": row[6]
        } for row in rows]
    
    def search_sessions(self, keyword: str, limit: int = 20) -> List[Dict[str, Any]]:
        """Search sessions by keyword in task, summary, or event content."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Search in sessions
        cursor.execute("""
            SELECT DISTINCT s.session_id, s.agent_name, s.task, s.started_at, s.ended_at, s.status, s.summary
            FROM sessions s
            LEFT JOIN events e ON s.session_id = e.session_id
            WHERE s.task LIKE ? OR s.summary LIKE ? OR e.content LIKE ?
            ORDER BY s.started_at DESC
            LIMIT ?
        """, (f"%{keyword}%", f"%{keyword}%", f"%{keyword}%", limit))
        
        rows = cursor.fetchall()
        conn.close()
        
        return [{
            "session_id": row[0],
            "agent_name": row[1],
            "task": row[2],
            "started_at": row[3],
            "ended_at": row[4],
            "status": row[5],
            "summary": row[6]
        } for row in rows]
    
    # ============== EXPORT ==============
    
    def export_session(self, session_id: str, format: str = "json") -> str:
        """
        Export a session in the specified format.
        
        Args:
            session_id: The session to export
            format: Output format ("json" or "md" for Markdown)
        
        Returns:
            Formatted string representation of the session
        """
        session = self.get_session(session_id)
        if not session:
            raise ValueError(f"Session {session_id} not found")
        
        events = self.get_session_events(session_id)
        
        if format == "json":
            return json.dumps({
                "session": session,
                "events": events
            }, indent=2)
        
        elif format == "md":
            lines = [
                f"# Session: {session_id}",
                "",
                f"**Agent:** {session['agent_name']}",
                f"**Task:** {session['task'] or 'N/A'}",
                f"**Status:** {session['status']}",
                f"**Started:** {session['started_at']}",
                f"**Ended:** {session['ended_at'] or 'Still running'}",
                "",
                "## Summary",
                session['summary'] or "_No summary provided_",
                "",
                "## Events",
                ""
            ]
            
            for event in events:
                ts = event['timestamp'].split('T')[1].split('.')[0]
                lines.append(f"### [{ts}] {event['event_type']}")
                lines.append("")
                lines.append(event['content'])
                
                if event['metadata']:
                    lines.append("")
                    lines.append("**Metadata:**")
                    for key, value in event['metadata'].items():
                        lines.append(f"- {key}: `{value}`")
                
                lines.append("")
            
            return "\n".join(lines)
        
        else:
            raise ValueError(f"Unsupported format: {format}. Use 'json' or 'md'")
    
    # ============== STATISTICS ==============
    
    def get_stats(self) -> Dict[str, Any]:
        """Get overall statistics."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Total sessions
        cursor.execute("SELECT COUNT(*) FROM sessions")
        total_sessions = cursor.fetchone()[0]
        
        # Sessions by status
        cursor.execute("""
            SELECT status, COUNT(*) FROM sessions GROUP BY status
        """)
        status_counts = dict(cursor.fetchall())
        
        # Sessions by agent
        cursor.execute("""
            SELECT agent_name, COUNT(*) FROM sessions GROUP BY agent_name ORDER BY COUNT(*) DESC
        """)
        agent_counts = dict(cursor.fetchall())
        
        # Total events
        cursor.execute("SELECT COUNT(*) FROM events")
        total_events = cursor.fetchone()[0]
        
        # Events by type
        cursor.execute("""
            SELECT event_type, COUNT(*) FROM events GROUP BY event_type ORDER BY COUNT(*) DESC
        """)
        event_type_counts = dict(cursor.fetchall())
        
        # Average events per session
        avg_events = total_events / total_sessions if total_sessions > 0 else 0
        
        # Recent activity (last 24 hours)
        yesterday = (datetime.now() - timedelta(days=1)).isoformat()
        cursor.execute("SELECT COUNT(*) FROM sessions WHERE started_at >= ?", (yesterday,))
        recent_sessions = cursor.fetchone()[0]
        
        conn.close()
        
        return {
            "total_sessions": total_sessions,
            "total_events": total_events,
            "avg_events_per_session": round(avg_events, 1),
            "sessions_by_status": status_counts,
            "sessions_by_agent": agent_counts,
            "events_by_type": event_type_counts,
            "recent_sessions_24h": recent_sessions,
            "database_path": str(self.db_path)
        }
    
    # ============== CLEANUP ==============
    
    def delete_session(self, session_id: str) -> bool:
        """Delete a session and all its events."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Delete events first (FK constraint)
        cursor.execute("DELETE FROM events WHERE session_id = ?", (session_id,))
        cursor.execute("DELETE FROM sessions WHERE session_id = ?", (session_id,))
        
        deleted = cursor.rowcount > 0
        conn.commit()
        conn.close()
        
        return deleted
    
    def cleanup_old_sessions(self, days: int = 30) -> int:
        """Delete sessions older than specified days."""
        cutoff = (datetime.now() - timedelta(days=days)).isoformat()
        
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Get old session IDs
        cursor.execute("SELECT session_id FROM sessions WHERE started_at < ?", (cutoff,))
        old_sessions = [row[0] for row in cursor.fetchall()]
        
        if old_sessions:
            placeholders = ",".join(["?" for _ in old_sessions])
            cursor.execute(f"DELETE FROM events WHERE session_id IN ({placeholders})", old_sessions)
            cursor.execute(f"DELETE FROM sessions WHERE session_id IN ({placeholders})", old_sessions)
        
        deleted_count = len(old_sessions)
        conn.commit()
        conn.close()
        
        return deleted_count


# ============== CLI INTERFACE ==============
def main():
    """CLI entry point."""
    parser = argparse.ArgumentParser(
        description="SessionReplay - Record, replay, and analyze AI agent sessions",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Start recording a session
  sessionreplay start FORGE --task "Build new feature"
  
  # Log events to a session
  sessionreplay log abc12345 --type input "User requested feature X"
  sessionreplay log abc12345 --type decision "Using approach Y" --reasoning "Better performance"
  sessionreplay log abc12345 --type output "Feature completed"
  
  # End a session
  sessionreplay end abc12345 --status completed --summary "Feature X built successfully"
  
  # Replay a session
  sessionreplay replay abc12345
  
  # List recent sessions
  sessionreplay list --agent FORGE --status COMPLETED
  
  # Export a session
  sessionreplay export abc12345 --format json > session.json
  
  # Show statistics
  sessionreplay stats
        """
    )
    parser.add_argument("--version", action="version", version=f"SessionReplay v{VERSION}")
    parser.add_argument("--db", type=str, help="Path to database file")
    
    subparsers = parser.add_subparsers(dest="command", help="Commands")
    
    # Start command
    start_parser = subparsers.add_parser("start", help="Start recording a new session")
    start_parser.add_argument("agent", type=str, help="Agent name (e.g., FORGE, ATLAS)")
    start_parser.add_argument("--task", "-t", type=str, help="Task description")
    start_parser.add_argument("--metadata", "-m", type=str, help="JSON metadata")
    
    # Log command
    log_parser = subparsers.add_parser("log", help="Log an event to a session")
    log_parser.add_argument("session_id", type=str, help="Session ID")
    log_parser.add_argument("--type", "-t", type=str, required=True,
                           choices=["input", "output", "decision", "error", "tool", "context", "checkpoint"],
                           help="Event type")
    log_parser.add_argument("content", type=str, help="Event content")
    log_parser.add_argument("--reasoning", "-r", type=str, help="Reasoning (for decisions)")
    log_parser.add_argument("--metadata", "-m", type=str, help="JSON metadata")
    
    # End command
    end_parser = subparsers.add_parser("end", help="End a session")
    end_parser.add_argument("session_id", type=str, help="Session ID")
    end_parser.add_argument("--status", "-s", type=str, default="COMPLETED",
                           choices=["completed", "failed", "interrupted"],
                           help="Final status")
    end_parser.add_argument("--summary", type=str, help="Session summary")
    
    # Replay command
    replay_parser = subparsers.add_parser("replay", help="Replay a session")
    replay_parser.add_argument("session_id", type=str, help="Session ID to replay")
    replay_parser.add_argument("--delay", "-d", type=float, default=0.5,
                              help="Delay between events (seconds)")
    
    # List command
    list_parser = subparsers.add_parser("list", help="List sessions")
    list_parser.add_argument("--agent", "-a", type=str, help="Filter by agent")
    list_parser.add_argument("--status", "-s", type=str, help="Filter by status")
    list_parser.add_argument("--days", "-d", type=int, default=7, help="Only show sessions from last N days")
    list_parser.add_argument("--limit", "-l", type=int, default=20, help="Max sessions to show")
    
    # Search command
    search_parser = subparsers.add_parser("search", help="Search sessions by keyword")
    search_parser.add_argument("keyword", type=str, help="Keyword to search")
    search_parser.add_argument("--limit", "-l", type=int, default=20, help="Max results")
    
    # Export command
    export_parser = subparsers.add_parser("export", help="Export a session")
    export_parser.add_argument("session_id", type=str, help="Session ID to export")
    export_parser.add_argument("--format", "-f", type=str, default="json",
                              choices=["json", "md"], help="Output format")
    
    # Stats command
    subparsers.add_parser("stats", help="Show statistics")
    
    # Active command
    active_parser = subparsers.add_parser("active", help="Show active session for agent")
    active_parser.add_argument("agent", type=str, help="Agent name")
    
    # Cleanup command
    cleanup_parser = subparsers.add_parser("cleanup", help="Delete old sessions")
    cleanup_parser.add_argument("--days", "-d", type=int, default=30,
                               help="Delete sessions older than N days")
    
    args = parser.parse_args()
    
    if not args.command:
        parser.print_help()
        return
    
    # Initialize
    db_path = Path(args.db) if args.db else None
    replay = SessionReplay(db_path)
    
    try:
        if args.command == "start":
            metadata = json.loads(args.metadata) if args.metadata else None
            session_id = replay.start_session(args.agent, args.task, metadata)
            print(f"Session started: {session_id}")
            print(f"Agent: {args.agent.upper()}")
            if args.task:
                print(f"Task: {args.task}")
            print(f"\nUse 'sessionreplay log {session_id} --type <type> \"content\"' to log events")
        
        elif args.command == "log":
            metadata = json.loads(args.metadata) if args.metadata else None
            
            type_map = {
                "input": replay.log_input,
                "output": replay.log_output,
                "context": replay.log_context,
                "error": replay.log_error,
                "checkpoint": lambda s, c, m: replay.log_checkpoint(s, c, m),
            }
            
            if args.type == "decision":
                event_id = replay.log_decision(args.session_id, args.content, args.reasoning, metadata)
            elif args.type == "tool":
                event_id = replay.log_tool_call(args.session_id, args.content, metadata)
            else:
                event_id = type_map[args.type](args.session_id, args.content, metadata)
            
            print(f"Event logged: {event_id} ({args.type.upper()})")
        
        elif args.command == "end":
            success = replay.end_session(args.session_id, args.status, args.summary)
            if success:
                print(f"Session {args.session_id} ended with status: {args.status.upper()}")
            else:
                print(f"Session {args.session_id} not found or already ended")
        
        elif args.command == "replay":
            replay.replay_session(args.session_id, args.delay)
        
        elif args.command == "list":
            since = datetime.now() - timedelta(days=args.days) if args.days else None
            sessions = replay.list_sessions(args.agent, args.status, since, args.limit)
            
            if not sessions:
                print("No sessions found")
                return
            
            print(f"{'ID':<10} {'Agent':<10} {'Status':<12} {'Started':<20} {'Task':<30}")
            print("-" * 85)
            for s in sessions:
                started = s['started_at'].split('T')[0] if s['started_at'] else 'N/A'
                task = (s['task'] or 'N/A')[:28] + '..' if s['task'] and len(s['task']) > 30 else (s['task'] or 'N/A')
                print(f"{s['session_id']:<10} {s['agent_name']:<10} {s['status']:<12} {started:<20} {task:<30}")
        
        elif args.command == "search":
            sessions = replay.search_sessions(args.keyword, args.limit)
            
            if not sessions:
                print(f"No sessions found matching '{args.keyword}'")
                return
            
            print(f"Found {len(sessions)} session(s) matching '{args.keyword}':\n")
            for s in sessions:
                print(f"  {s['session_id']} - {s['agent_name']} - {s['status']}")
                if s['task']:
                    print(f"    Task: {s['task']}")
        
        elif args.command == "export":
            output = replay.export_session(args.session_id, args.format)
            print(output)
        
        elif args.command == "stats":
            stats = replay.get_stats()
            print("=" * 50)
            print("SESSION REPLAY STATISTICS")
            print("=" * 50)
            print(f"Total Sessions: {stats['total_sessions']}")
            print(f"Total Events: {stats['total_events']}")
            print(f"Avg Events/Session: {stats['avg_events_per_session']}")
            print(f"Sessions (24h): {stats['recent_sessions_24h']}")
            print()
            print("Sessions by Status:")
            for status, count in stats['sessions_by_status'].items():
                print(f"  {status}: {count}")
            print()
            print("Sessions by Agent:")
            for agent, count in stats['sessions_by_agent'].items():
                print(f"  {agent}: {count}")
            print()
            print("Events by Type:")
            for event_type, count in stats['events_by_type'].items():
                print(f"  {event_type}: {count}")
            print()
            print(f"Database: {stats['database_path']}")
        
        elif args.command == "active":
            session = replay.get_active_session(args.agent)
            if session:
                print(f"Active session for {args.agent.upper()}:")
                print(f"  ID: {session['session_id']}")
                print(f"  Task: {session['task'] or 'N/A'}")
                print(f"  Started: {session['started_at']}")
            else:
                print(f"No active session for {args.agent.upper()}")
        
        elif args.command == "cleanup":
            deleted = replay.cleanup_old_sessions(args.days)
            print(f"Deleted {deleted} session(s) older than {args.days} days")
    
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"Unexpected error: {e}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
