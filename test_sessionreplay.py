#!/usr/bin/env python3
"""
Test Suite for SessionReplay v1.0

Comprehensive tests covering session management, event logging,
replay functionality, search, export, and statistics.

Tests: 20 total
Coverage: Core functionality + edge cases + error handling
"""

import os
import sys
import json
import tempfile
import unittest
from pathlib import Path
from datetime import datetime, timedelta

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sessionreplay import SessionReplay, VERSION, EVENT_TYPES, SESSION_STATUSES


class TestSessionReplayBasics(unittest.TestCase):
    """Test basic session operations."""
    
    def setUp(self):
        """Create a temporary database for each test."""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = Path(self.temp_dir) / "test_sessions.db"
        self.replay = SessionReplay(self.db_path)
    
    def tearDown(self):
        """Clean up temporary files."""
        if self.db_path.exists():
            os.remove(self.db_path)
        os.rmdir(self.temp_dir)
    
    def test_01_version(self):
        """Test version is defined."""
        self.assertEqual(VERSION, "1.0.0")
        print("[PASS] Version is 1.0.0")
    
    def test_02_database_initialization(self):
        """Test database is created on init."""
        self.assertTrue(self.db_path.exists())
        print("[PASS] Database created successfully")
    
    def test_03_start_session(self):
        """Test starting a new session."""
        session_id = self.replay.start_session("FORGE", task="Test task")
        
        self.assertIsNotNone(session_id)
        self.assertEqual(len(session_id), 8)  # UUID prefix
        
        session = self.replay.get_session(session_id)
        self.assertIsNotNone(session)
        self.assertEqual(session['agent_name'], "FORGE")
        self.assertEqual(session['task'], "Test task")
        self.assertEqual(session['status'], "RUNNING")
        
        print(f"[PASS] Session started: {session_id}")
    
    def test_04_start_session_with_metadata(self):
        """Test starting session with metadata."""
        metadata = {"project": "SessionReplay", "priority": "HIGH"}
        session_id = self.replay.start_session("ATLAS", task="Build tool", metadata=metadata)
        
        session = self.replay.get_session(session_id)
        self.assertEqual(session['metadata']['project'], "SessionReplay")
        self.assertEqual(session['metadata']['priority'], "HIGH")
        
        print("[PASS] Session with metadata created")
    
    def test_05_end_session(self):
        """Test ending a session."""
        session_id = self.replay.start_session("CLIO", task="Testing")
        
        success = self.replay.end_session(session_id, status="COMPLETED", summary="All tests passed")
        self.assertTrue(success)
        
        session = self.replay.get_session(session_id)
        self.assertEqual(session['status'], "COMPLETED")
        self.assertEqual(session['summary'], "All tests passed")
        self.assertIsNotNone(session['ended_at'])
        
        print("[PASS] Session ended correctly")
    
    def test_06_end_session_invalid_status(self):
        """Test ending session with invalid status raises error."""
        session_id = self.replay.start_session("NEXUS")
        
        with self.assertRaises(ValueError):
            self.replay.end_session(session_id, status="INVALID_STATUS")
        
        print("[PASS] Invalid status raises ValueError")
    
    def test_07_get_active_session(self):
        """Test getting active session for agent."""
        # Start session
        session_id = self.replay.start_session("FORGE", task="Active test")
        
        # Get active
        active = self.replay.get_active_session("FORGE")
        self.assertIsNotNone(active)
        self.assertEqual(active['session_id'], session_id)
        
        # End session
        self.replay.end_session(session_id)
        
        # No more active
        active = self.replay.get_active_session("FORGE")
        self.assertIsNone(active)
        
        print("[PASS] Active session tracking works")


class TestEventLogging(unittest.TestCase):
    """Test event logging functionality."""
    
    def setUp(self):
        """Create temporary database and session."""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = Path(self.temp_dir) / "test_events.db"
        self.replay = SessionReplay(self.db_path)
        self.session_id = self.replay.start_session("TEST_AGENT", task="Event testing")
    
    def tearDown(self):
        """Clean up."""
        if self.db_path.exists():
            os.remove(self.db_path)
        os.rmdir(self.temp_dir)
    
    def test_08_log_input(self):
        """Test logging input event."""
        event_id = self.replay.log_input(self.session_id, "User said hello")
        
        events = self.replay.get_session_events(self.session_id, event_types=["INPUT"])
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]['content'], "User said hello")
        self.assertEqual(events[0]['event_type'], "INPUT")
        
        print("[PASS] Input event logged")
    
    def test_09_log_output(self):
        """Test logging output event."""
        event_id = self.replay.log_output(self.session_id, "Agent response")
        
        events = self.replay.get_session_events(self.session_id, event_types=["OUTPUT"])
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]['content'], "Agent response")
        
        print("[PASS] Output event logged")
    
    def test_10_log_decision(self):
        """Test logging decision with reasoning."""
        event_id = self.replay.log_decision(
            self.session_id, 
            "Use SQLite for storage",
            reasoning="Zero dependencies, cross-platform"
        )
        
        events = self.replay.get_session_events(self.session_id, event_types=["DECISION"])
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]['metadata']['reasoning'], "Zero dependencies, cross-platform")
        
        print("[PASS] Decision with reasoning logged")
    
    def test_11_log_error(self):
        """Test logging error event."""
        event_id = self.replay.log_error(
            self.session_id,
            "File not found",
            error_type="FileNotFoundError"
        )
        
        events = self.replay.get_session_events(self.session_id, event_types=["ERROR"])
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]['metadata']['error_type'], "FileNotFoundError")
        
        print("[PASS] Error event logged")
    
    def test_12_log_tool_call(self):
        """Test logging tool call."""
        event_id = self.replay.log_tool_call(
            self.session_id,
            "read_file",
            parameters={"path": "test.py"},
            result="File contents..."
        )
        
        events = self.replay.get_session_events(self.session_id, event_types=["TOOL_CALL"])
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]['metadata']['tool_name'], "read_file")
        
        print("[PASS] Tool call logged")
    
    def test_13_log_checkpoint(self):
        """Test logging checkpoint."""
        event_id = self.replay.log_checkpoint(
            self.session_id,
            "Phase 1 complete",
            state={"tests_passed": 5}
        )
        
        events = self.replay.get_session_events(self.session_id, event_types=["CHECKPOINT"])
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]['metadata']['state']['tests_passed'], 5)
        
        print("[PASS] Checkpoint logged")
    
    def test_14_log_to_ended_session_fails(self):
        """Test that logging to ended session raises error."""
        self.replay.end_session(self.session_id)
        
        with self.assertRaises(ValueError) as ctx:
            self.replay.log_input(self.session_id, "Should fail")
        
        self.assertIn("not running", str(ctx.exception))
        print("[PASS] Cannot log to ended session")


class TestReplayAndExport(unittest.TestCase):
    """Test replay and export functionality."""
    
    def setUp(self):
        """Create database with sample session."""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = Path(self.temp_dir) / "test_replay.db"
        self.replay = SessionReplay(self.db_path)
        
        # Create a complete session
        self.session_id = self.replay.start_session("FORGE", task="Build feature")
        self.replay.log_input(self.session_id, "User: Build a new tool")
        self.replay.log_decision(self.session_id, "Will use Python", reasoning="Best language")
        self.replay.log_tool_call(self.session_id, "write_file", {"path": "tool.py"})
        self.replay.log_output(self.session_id, "Created tool.py")
        self.replay.end_session(self.session_id, status="COMPLETED", summary="Tool built!")
    
    def tearDown(self):
        """Clean up."""
        if self.db_path.exists():
            os.remove(self.db_path)
        os.rmdir(self.temp_dir)
    
    def test_15_get_session_events(self):
        """Test getting all events for a session."""
        events = self.replay.get_session_events(self.session_id)
        
        # START + 4 logged events + END = 6
        self.assertEqual(len(events), 6)
        
        # Check order
        self.assertEqual(events[0]['event_type'], "START")
        self.assertEqual(events[-1]['event_type'], "END")
        
        print(f"[PASS] Retrieved {len(events)} events")
    
    def test_16_export_json(self):
        """Test exporting session to JSON."""
        output = self.replay.export_session(self.session_id, format="json")
        
        data = json.loads(output)
        self.assertIn("session", data)
        self.assertIn("events", data)
        self.assertEqual(data['session']['agent_name'], "FORGE")
        self.assertEqual(len(data['events']), 6)
        
        print("[PASS] JSON export works")
    
    def test_17_export_markdown(self):
        """Test exporting session to Markdown."""
        output = self.replay.export_session(self.session_id, format="md")
        
        self.assertIn("# Session:", output)
        self.assertIn("**Agent:** FORGE", output)
        self.assertIn("## Events", output)
        self.assertIn("DECISION", output)
        
        print("[PASS] Markdown export works")
    
    def test_18_export_invalid_format_fails(self):
        """Test that invalid export format raises error."""
        with self.assertRaises(ValueError):
            self.replay.export_session(self.session_id, format="xml")
        
        print("[PASS] Invalid export format raises error")


class TestSearchAndStatistics(unittest.TestCase):
    """Test search and statistics functionality."""
    
    def setUp(self):
        """Create database with multiple sessions."""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = Path(self.temp_dir) / "test_search.db"
        self.replay = SessionReplay(self.db_path)
        
        # Create sessions for different agents
        s1 = self.replay.start_session("FORGE", task="Build API")
        self.replay.log_input(s1, "API development task")
        self.replay.end_session(s1, status="COMPLETED")
        
        s2 = self.replay.start_session("ATLAS", task="Debug issue")
        self.replay.log_error(s2, "Connection timeout")
        self.replay.end_session(s2, status="FAILED")
        
        s3 = self.replay.start_session("FORGE", task="Write tests")
        # Leave running
    
    def tearDown(self):
        """Clean up."""
        if self.db_path.exists():
            os.remove(self.db_path)
        os.rmdir(self.temp_dir)
    
    def test_19_list_sessions(self):
        """Test listing sessions with filters."""
        # All sessions
        all_sessions = self.replay.list_sessions()
        self.assertEqual(len(all_sessions), 3)
        
        # Filter by agent
        forge_sessions = self.replay.list_sessions(agent_name="FORGE")
        self.assertEqual(len(forge_sessions), 2)
        
        # Filter by status
        completed = self.replay.list_sessions(status="COMPLETED")
        self.assertEqual(len(completed), 1)
        
        running = self.replay.list_sessions(status="RUNNING")
        self.assertEqual(len(running), 1)
        
        print("[PASS] Session listing with filters works")
    
    def test_20_search_sessions(self):
        """Test searching sessions by keyword."""
        # Search for "API"
        results = self.replay.search_sessions("API")
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]['task'], "Build API")
        
        # Search for "timeout" (in event content)
        results = self.replay.search_sessions("timeout")
        self.assertEqual(len(results), 1)
        
        print("[PASS] Session search works")
    
    def test_21_get_stats(self):
        """Test getting statistics."""
        stats = self.replay.get_stats()
        
        self.assertEqual(stats['total_sessions'], 3)
        self.assertIn('sessions_by_status', stats)
        self.assertIn('sessions_by_agent', stats)
        self.assertIn('events_by_type', stats)
        
        # Check agent counts
        self.assertEqual(stats['sessions_by_agent']['FORGE'], 2)
        self.assertEqual(stats['sessions_by_agent']['ATLAS'], 1)
        
        print("[PASS] Statistics work correctly")


class TestCleanup(unittest.TestCase):
    """Test cleanup and deletion functionality."""
    
    def setUp(self):
        """Create database."""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = Path(self.temp_dir) / "test_cleanup.db"
        self.replay = SessionReplay(self.db_path)
    
    def tearDown(self):
        """Clean up."""
        if self.db_path.exists():
            os.remove(self.db_path)
        os.rmdir(self.temp_dir)
    
    def test_22_delete_session(self):
        """Test deleting a session."""
        session_id = self.replay.start_session("TEST", task="To delete")
        self.replay.log_input(session_id, "Some content")
        self.replay.end_session(session_id)
        
        # Verify exists
        self.assertIsNotNone(self.replay.get_session(session_id))
        
        # Delete
        deleted = self.replay.delete_session(session_id)
        self.assertTrue(deleted)
        
        # Verify gone
        self.assertIsNone(self.replay.get_session(session_id))
        
        # Events also gone
        events = self.replay.get_session_events(session_id)
        self.assertEqual(len(events), 0)
        
        print("[PASS] Session deletion works")


class TestEdgeCases(unittest.TestCase):
    """Test edge cases and error handling."""
    
    def setUp(self):
        """Create database."""
        self.temp_dir = tempfile.mkdtemp()
        self.db_path = Path(self.temp_dir) / "test_edge.db"
        self.replay = SessionReplay(self.db_path)
    
    def tearDown(self):
        """Clean up."""
        if self.db_path.exists():
            os.remove(self.db_path)
        os.rmdir(self.temp_dir)
    
    def test_23_empty_agent_name_fails(self):
        """Test that empty agent name raises error."""
        with self.assertRaises(ValueError):
            self.replay.start_session("")
        
        with self.assertRaises(ValueError):
            self.replay.start_session("   ")
        
        print("[PASS] Empty agent name rejected")
    
    def test_24_nonexistent_session_returns_none(self):
        """Test getting nonexistent session returns None."""
        result = self.replay.get_session("nonexistent")
        self.assertIsNone(result)
        print("[PASS] Nonexistent session returns None")
    
    def test_25_log_to_nonexistent_session_fails(self):
        """Test logging to nonexistent session raises error."""
        with self.assertRaises(ValueError) as ctx:
            self.replay.log_input("nonexistent", "test")
        
        self.assertIn("not found", str(ctx.exception))
        print("[PASS] Cannot log to nonexistent session")
    
    def test_26_case_insensitive_agent_names(self):
        """Test agent names are normalized to uppercase."""
        session_id = self.replay.start_session("forge", task="Test")
        
        session = self.replay.get_session(session_id)
        self.assertEqual(session['agent_name'], "FORGE")
        
        # Can retrieve by lowercase
        active = self.replay.get_active_session("forge")
        self.assertIsNotNone(active)
        
        print("[PASS] Agent names are case-insensitive")


def run_tests():
    """Run all tests and display summary."""
    print("=" * 60)
    print("SESSIONREPLAY v1.0 - TEST SUITE")
    print("=" * 60)
    print()
    
    # Create test suite
    loader = unittest.TestLoader()
    suite = unittest.TestSuite()
    
    # Add all test classes
    suite.addTests(loader.loadTestsFromTestCase(TestSessionReplayBasics))
    suite.addTests(loader.loadTestsFromTestCase(TestEventLogging))
    suite.addTests(loader.loadTestsFromTestCase(TestReplayAndExport))
    suite.addTests(loader.loadTestsFromTestCase(TestSearchAndStatistics))
    suite.addTests(loader.loadTestsFromTestCase(TestCleanup))
    suite.addTests(loader.loadTestsFromTestCase(TestEdgeCases))
    
    # Run tests
    runner = unittest.TextTestRunner(verbosity=2)
    result = runner.run(suite)
    
    print()
    print("=" * 60)
    print("TEST SUMMARY")
    print("=" * 60)
    print(f"Tests Run: {result.testsRun}")
    print(f"Passed: {result.testsRun - len(result.failures) - len(result.errors)}")
    print(f"Failed: {len(result.failures)}")
    print(f"Errors: {len(result.errors)}")
    print("=" * 60)
    
    if result.wasSuccessful():
        print("ALL TESTS PASSED!")
        return 0
    else:
        print("SOME TESTS FAILED")
        return 1


if __name__ == "__main__":
    sys.exit(run_tests())
