#!/usr/bin/env python3
"""
Chat Server Monitoring Tool

Command-line interface for monitoring and managing the C++ TCP chat server.
Provides health checks, status retrieval, and log analysis capabilities.
"""

import argparse
import sys
import yaml
import logging
from pathlib import Path
from typing import Dict, Any

from health_check import HealthChecker, get_server_status
from log_parser import LogParser, format_log_analysis


# Default configuration
DEFAULT_CONFIG = {
    'server': {
        'host': '127.0.0.1',
        'port': 8080,
        'timeout': 5
    },
    'logging': {
        'level': 'INFO',
        'format': '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    },
    'server_logs': {
        'path': '../Cpp-Multi-client-Chat-Server/server.log',
        'parse_lines': 100
    }
}


def load_config(config_path: str = 'config.yaml') -> Dict[str, Any]:
    """
    Load configuration from YAML file.
    
    Args:
        config_path: Path to configuration file
        
    Returns:
        Configuration dictionary
    """
    try:
        with open(config_path, 'r') as f:
            config = yaml.safe_load(f)
            return config if config else DEFAULT_CONFIG
    except FileNotFoundError:
        logging.warning(f"Config file not found: {config_path}. Using defaults.")
        return DEFAULT_CONFIG
    except Exception as e:
        logging.error(f"Error loading config: {e}. Using defaults.")
        return DEFAULT_CONFIG


def setup_logging(config: Dict[str, Any]) -> None:
    """
    Set up logging based on configuration.
    
    Args:
        config: Configuration dictionary
    """
    log_config = config.get('logging', {})
    level = getattr(logging, log_config.get('level', 'INFO'))
    log_format = log_config.get('format', '%(asctime)s - %(levelname)s - %(message)s')
    
    logging.basicConfig(
        level=level,
        format=log_format
    )


def cmd_health(args, config: Dict[str, Any]) -> int:
    """
    Perform health check on the chat server.
    
    Args:
        args: Command arguments
        config: Configuration dictionary
        
    Returns:
        Exit code (0 for success, 1 for failure)
    """
    server_config = config.get('server', {})
    host = args.host or server_config.get('host', '127.0.0.1')
    port = args.port or server_config.get('port', 8080)
    timeout = server_config.get('timeout', 5)
    
    print(f"Performing health check on {host}:{port}...")
    
    checker = HealthChecker(host, port, timeout)
    
    if args.continuous:
        # Continuous monitoring
        interval = args.interval or config.get('health_check', {}).get('interval', 30)
        max_retries = config.get('health_check', {}).get('retries', 3)
        
        print(f"Starting continuous health monitoring (interval: {interval}s)")
        print("Press Ctrl+C to stop\n")
        
        try:
            checker.continuous_health_check(interval, max_retries)
        except KeyboardInterrupt:
            print("\nMonitoring stopped")
            return 0
    else:
        # Single health check
        is_healthy, response_time, error = checker.check_health()
        
        if is_healthy:
            print(f"Status: HEALTHY")
            print(f"Response time: {response_time:.2f}ms")
            return 0
        else:
            print(f"Status: UNHEALTHY")
            print(f"Error: {error}")
            return 1


def cmd_status(args, config: Dict[str, Any]) -> int:
    """
    Get server status information.
    
    Args:
        args: Command arguments
        config: Configuration dictionary
        
    Returns:
        Exit code (0 for success, 1 for failure)
    """
    server_config = config.get('server', {})
    host = args.host or server_config.get('host', '127.0.0.1')
    port = args.port or server_config.get('port', 8080)
    timeout = server_config.get('timeout', 5)
    
    print(f"Retrieving status from {host}:{port}...")
    
    success, status_data, error = get_server_status(host, port, timeout)
    
    if success:
        print("\nServer Status:")
        print("-" * 40)
        for key, value in status_data.items():
            print(f"{key.replace('_', ' ').title()}: {value}")
        return 0
    else:
        print(f"\nFailed to retrieve status: {error}")
        return 1


def cmd_logs(args, config: Dict[str, Any]) -> int:
    """
    Analyze server logs.
    
    Args:
        args: Command arguments
        config: Configuration dictionary
        
    Returns:
        Exit code (0 for success, 1 for failure)
    """
    log_config = config.get('server_logs', {})
    log_path = args.log_file or log_config.get('path', 'server.log')
    lines_to_parse = args.lines or log_config.get('parse_lines', 100)
    
    print(f"Analyzing logs from: {log_path}")
    print(f"Parsing last {lines_to_parse} lines...\n")
    
    parser = LogParser(log_path)
    
    if not parser.file_exists():
        print(f"Error: Log file not found: {log_path}")
        print("Please ensure the C++ chat server has been run and generated logs.")
        return 1
        
    if args.search:
        # Search for pattern
        print(f"Searching for pattern: {args.search}\n")
        results = parser.search_logs(args.search, lines_to_parse)
        
        if results:
            print(f"Found {len(results)} matching entries:\n")
            for entry in results[-20:]:  # Show last 20 matches
                ts = entry.timestamp.strftime("%Y-%m-%d %H:%M:%S") if entry.timestamp else "Unknown"
                print(f"[{ts}] {entry.message}")
        else:
            print("No matching entries found")
            
    elif args.timeline:
        # Show connection timeline
        timeline = parser.get_connection_timeline(lines_to_parse)
        
        if timeline:
            print("Connection Timeline:")
            print("-" * 60)
            for event in timeline:
                ts = event.get('timestamp', 'Unknown time')
                event_type = event['type'].upper()
                client = event['client']
                print(f"{ts} | {event_type:15} | {client}")
        else:
            print("No connection events found in logs")
            
    else:
        # Show analysis summary
        stats = parser.analyze_logs(last_n=lines_to_parse)
        output = format_log_analysis(stats)
        print(output)
        
    return 0


def cmd_watch(args, config: Dict[str, Any]) -> int:
    """
    Watch logs in real-time (tail -f style).
    
    Args:
        args: Command arguments
        config: Configuration dictionary
        
    Returns:
        Exit code
    """
    log_config = config.get('server_logs', {})
    log_path = args.log_file or log_config.get('path', 'server.log')
    
    print(f"Watching logs: {log_path}")
    print("Press Ctrl+C to stop\n")
    
    try:
        import time
        from pathlib import Path
        
        log_file = Path(log_path)
        
        if not log_file.exists():
            print(f"Error: Log file not found: {log_path}")
            return 1
            
        # Open file and seek to end
        with open(log_path, 'r') as f:
            # Go to end of file
            f.seek(0, 2)
            
            while True:
                line = f.readline()
                if line:
                    print(line, end='')
                else:
                    time.sleep(0.1)
                    
    except KeyboardInterrupt:
        print("\nStopped watching logs")
        return 0
    except Exception as e:
        print(f"Error: {e}")
        return 1


def main():
    """Main entry point for the monitor CLI."""
    
    # Create main parser
    parser = argparse.ArgumentParser(
        description='Chat Server Monitoring Tool',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog='''
Examples:
  %(prog)s health                    # Perform single health check
  %(prog)s health --continuous       # Continuous health monitoring
  %(prog)s status                    # Get server status
  %(prog)s logs                      # Analyze server logs
  %(prog)s logs --lines 200          # Analyze last 200 log lines
  %(prog)s logs --search "error"     # Search logs for pattern
  %(prog)s logs --timeline           # Show connection timeline
  %(prog)s watch                     # Watch logs in real-time
        '''
    )
    
    parser.add_argument(
        '--config',
        default='config.yaml',
        help='Path to configuration file (default: config.yaml)'
    )
    
    parser.add_argument(
        '--host',
        help='Server host (overrides config)'
    )
    
    parser.add_argument(
        '--port',
        type=int,
        help='Server port (overrides config)'
    )
    
    # Create subparsers for commands
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # Health check command
    health_parser = subparsers.add_parser('health', help='Perform health check')
    health_parser.add_argument(
        '--continuous',
        action='store_true',
        help='Run continuous health checks'
    )
    health_parser.add_argument(
        '--interval',
        type=int,
        help='Health check interval in seconds (for continuous mode)'
    )
    
    # Status command
    status_parser = subparsers.add_parser('status', help='Get server status')
    
    # Logs command
    logs_parser = subparsers.add_parser('logs', help='Analyze server logs')
    logs_parser.add_argument(
        '--lines',
        type=int,
        help='Number of log lines to analyze'
    )
    logs_parser.add_argument(
        '--log-file',
        help='Path to log file (overrides config)'
    )
    logs_parser.add_argument(
        '--search',
        help='Search for pattern in logs'
    )
    logs_parser.add_argument(
        '--timeline',
        action='store_true',
        help='Show connection timeline'
    )
    
    # Watch command
    watch_parser = subparsers.add_parser('watch', help='Watch logs in real-time')
    watch_parser.add_argument(
        '--log-file',
        help='Path to log file (overrides config)'
    )
    
    # Parse arguments
    args = parser.parse_args()
    
    # Load configuration
    config = load_config(args.config)
    setup_logging(config)
    
    # Execute command
    if args.command == 'health':
        return cmd_health(args, config)
    elif args.command == 'status':
        return cmd_status(args, config)
    elif args.command == 'logs':
        return cmd_logs(args, config)
    elif args.command == 'watch':
        return cmd_watch(args, config)
    else:
        parser.print_help()
        return 0


if __name__ == '__main__':
    sys.exit(main())
