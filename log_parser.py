#!/usr/bin/env python3
"""
Log Parser Module for Chat Server Monitoring

This module provides functionality to parse and analyze log files from the C++ chat server.
It extracts meaningful information about connections, disconnections, messages, and errors.
"""

import os
import re
from datetime import datetime
from typing import List, Dict, Optional
from collections import defaultdict
import logging

logger = logging.getLogger(__name__)


class LogEntry:
    """Represents a single log entry from the server."""
    
    def __init__(self, timestamp: Optional[datetime], level: str, message: str, raw_line: str):
        """
        Initialize a log entry.
        
        Args:
            timestamp: Timestamp of the log entry
            level: Log level (INFO, WARNING, ERROR, etc.)
            message: Log message content
            raw_line: Original raw log line
        """
        self.timestamp = timestamp
        self.level = level
        self.message = message
        self.raw_line = raw_line
        
    def __repr__(self):
        ts = self.timestamp.strftime("%Y-%m-%d %H:%M:%S") if self.timestamp else "No timestamp"
        return f"<LogEntry {ts} [{self.level}] {self.message[:50]}>"


class LogParser:
    """Parses and analyzes server log files."""
    
    # Regular expressions for parsing different log patterns
    PATTERNS = {
        'connection': re.compile(r'(Client|New connection)\s+(.+?)\s+(connected|from)', re.IGNORECASE),
        'disconnection': re.compile(r'Client\s+(.+?)\s+disconnected', re.IGNORECASE),
        'message': re.compile(r'^([^:]+):\s+(.+)$'),
        'error': re.compile(r'(Error|Failed|Exception)', re.IGNORECASE),
        'listening': re.compile(r'Listening on port\s+(\d+)', re.IGNORECASE),
        'timestamp': re.compile(r'\[?(\d{4}-\d{2}-\d{2}\s+\d{2}:\d{2}:\d{2})\]?'),
    }
    
    def __init__(self, log_file_path: str):
        """
        Initialize the log parser.
        
        Args:
            log_file_path: Path to the server log file
        """
        self.log_file_path = log_file_path
        
    def file_exists(self) -> bool:
        """Check if the log file exists."""
        return os.path.isfile(self.log_file_path)
        
    def read_last_lines(self, n: int = 100) -> List[str]:
        """
        Read the last N lines from the log file.
        
        Args:
            n: Number of lines to read
            
        Returns:
            List of log lines
        """
        if not self.file_exists():
            logger.warning(f"Log file not found: {self.log_file_path}")
            return []
            
        try:
            with open(self.log_file_path, 'r', encoding='utf-8', errors='ignore') as f:
                lines = f.readlines()
                return lines[-n:] if len(lines) > n else lines
        except Exception as e:
            logger.error(f"Error reading log file: {e}")
            return []
            
    def parse_line(self, line: str) -> LogEntry:
        """
        Parse a single log line.
        
        Args:
            line: Raw log line
            
        Returns:
            LogEntry object
        """
        line = line.strip()
        
        # Try to extract timestamp
        timestamp = None
        ts_match = self.PATTERNS['timestamp'].search(line)
        if ts_match:
            try:
                timestamp = datetime.strptime(ts_match.group(1), "%Y-%m-%d %H:%M:%S")
            except ValueError:
                pass
                
        # Determine log level
        level = "INFO"
        if self.PATTERNS['error'].search(line):
            level = "ERROR"
        elif "warning" in line.lower():
            level = "WARNING"
            
        return LogEntry(timestamp, level, line, line)
        
    def parse_logs(self, lines: List[str]) -> List[LogEntry]:
        """
        Parse multiple log lines.
        
        Args:
            lines: List of raw log lines
            
        Returns:
            List of LogEntry objects
        """
        return [self.parse_line(line) for line in lines if line.strip()]
        
    def analyze_logs(self, lines: Optional[List[str]] = None, last_n: int = 100) -> Dict:
        """
        Analyze log file and extract statistics.
        
        Args:
            lines: Optional list of log lines (will read from file if not provided)
            last_n: Number of lines to analyze if reading from file
            
        Returns:
            Dictionary containing log analysis statistics
        """
        if lines is None:
            lines = self.read_last_lines(last_n)
            
        if not lines:
            return {
                'total_lines': 0,
                'error': 'No log data available'
            }
            
        entries = self.parse_logs(lines)
        
        # Initialize counters
        stats = {
            'total_lines': len(entries),
            'connections': 0,
            'disconnections': 0,
            'messages': 0,
            'errors': 0,
            'warnings': 0,
            'clients': set(),
            'error_messages': [],
            'recent_events': []
        }
        
        # Analyze each entry
        for entry in entries:
            # Count connections
            if self.PATTERNS['connection'].search(entry.message):
                stats['connections'] += 1
                match = self.PATTERNS['connection'].search(entry.message)
                if match and len(match.groups()) > 1:
                    client = match.group(2).strip()
                    stats['clients'].add(client)
                    stats['recent_events'].append(f"Connected: {client}")
                    
            # Count disconnections
            elif self.PATTERNS['disconnection'].search(entry.message):
                stats['disconnections'] += 1
                match = self.PATTERNS['disconnection'].search(entry.message)
                if match:
                    client = match.group(1).strip()
                    stats['recent_events'].append(f"Disconnected: {client}")
                    
            # Count messages
            elif self.PATTERNS['message'].search(entry.message) and "Server:" not in entry.message:
                stats['messages'] += 1
                
            # Count errors and warnings
            if entry.level == "ERROR":
                stats['errors'] += 1
                stats['error_messages'].append(entry.message)
            elif entry.level == "WARNING":
                stats['warnings'] += 1
                
        # Limit recent events to last 10
        stats['recent_events'] = stats['recent_events'][-10:]
        
        # Convert set to list for JSON serialization
        stats['clients'] = list(stats['clients'])
        
        # Limit error messages
        stats['error_messages'] = stats['error_messages'][-10:]
        
        return stats
        
    def get_connection_timeline(self, last_n: int = 100) -> List[Dict]:
        """
        Get a timeline of connection events.
        
        Args:
            last_n: Number of log lines to analyze
            
        Returns:
            List of connection events with timestamps
        """
        lines = self.read_last_lines(last_n)
        entries = self.parse_logs(lines)
        
        timeline = []
        
        for entry in entries:
            event = None
            
            # Connection event
            conn_match = self.PATTERNS['connection'].search(entry.message)
            if conn_match and len(conn_match.groups()) > 1:
                event = {
                    'timestamp': entry.timestamp.isoformat() if entry.timestamp else None,
                    'type': 'connection',
                    'client': conn_match.group(2).strip(),
                    'message': entry.message
                }
                
            # Disconnection event
            disconn_match = self.PATTERNS['disconnection'].search(entry.message)
            if disconn_match:
                event = {
                    'timestamp': entry.timestamp.isoformat() if entry.timestamp else None,
                    'type': 'disconnection',
                    'client': disconn_match.group(1).strip(),
                    'message': entry.message
                }
                
            if event:
                timeline.append(event)
                
        return timeline
        
    def search_logs(self, pattern: str, last_n: int = 100, case_sensitive: bool = False) -> List[LogEntry]:
        """
        Search for a pattern in the log files.
        
        Args:
            pattern: Search pattern (supports regex)
            last_n: Number of lines to search
            case_sensitive: Whether the search is case-sensitive
            
        Returns:
            List of matching LogEntry objects
        """
        lines = self.read_last_lines(last_n)
        entries = self.parse_logs(lines)
        
        flags = 0 if case_sensitive else re.IGNORECASE
        regex = re.compile(pattern, flags)
        
        matching_entries = [entry for entry in entries if regex.search(entry.message)]
        
        return matching_entries


def format_log_analysis(stats: Dict) -> str:
    """
    Format log analysis statistics into a readable string.
    
    Args:
        stats: Statistics dictionary from analyze_logs()
        
    Returns:
        Formatted string
    """
    if 'error' in stats:
        return f"Error: {stats['error']}"
        
    output = []
    output.append("=== Log Analysis Summary ===")
    output.append(f"Total lines analyzed: {stats['total_lines']}")
    output.append(f"Connections: {stats['connections']}")
    output.append(f"Disconnections: {stats['disconnections']}")
    output.append(f"Messages exchanged: {stats['messages']}")
    output.append(f"Unique clients: {len(stats['clients'])}")
    output.append(f"Errors: {stats['errors']}")
    output.append(f"Warnings: {stats['warnings']}")
    
    if stats['clients']:
        output.append(f"\nClients seen: {', '.join(stats['clients'])}")
        
    if stats['recent_events']:
        output.append("\nRecent events:")
        for event in stats['recent_events']:
            output.append(f"  - {event}")
            
    if stats['error_messages']:
        output.append("\nRecent errors:")
        for error in stats['error_messages'][:5]:
            output.append(f"  - {error[:80]}")
            
    return "\n".join(output)


if __name__ == "__main__":
    # Example usage
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Example: Parse logs from C++ server
    log_path = "../Cpp-Multi-client-Chat-Server/server.log"
    
    parser = LogParser(log_path)
    
    if not parser.file_exists():
        print(f"Log file not found: {log_path}")
        print("Please ensure the C++ chat server has been run and generated logs.")
    else:
        print(f"Analyzing logs from: {log_path}\n")
        
        # Analyze logs
        stats = parser.analyze_logs(last_n=50)
        print(format_log_analysis(stats))
        
        # Show connection timeline
        print("\n=== Connection Timeline ===")
        timeline = parser.get_connection_timeline(last_n=50)
        for event in timeline[-10:]:
            ts = event.get('timestamp', 'Unknown time')
            print(f"{ts} - {event['type'].upper()}: {event['client']}")
