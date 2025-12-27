#!/usr/bin/env python3
"""
Health Check Module for Chat Server Monitoring

This module provides functionality to perform health checks on the C++ TCP chat server.
It establishes TCP connections, sends health probes, and verifies server responsiveness.
"""

import socket
import time
import logging
from typing import Tuple, Optional

logger = logging.getLogger(__name__)


class HealthChecker:
    """Performs health checks on the chat server via TCP connection."""
    
    def __init__(self, host: str, port: int, timeout: int = 5):
        """
        Initialize the health checker.
        
        Args:
            host: Server hostname or IP address
            port: Server port number
            timeout: Connection timeout in seconds
        """
        self.host = host
        self.port = port
        self.timeout = timeout
        
    def check_health(self) -> Tuple[bool, Optional[float], Optional[str]]:
        """
        Perform a health check by sending PING command to the server.
        
        Returns:
            Tuple containing:
            - bool: True if server is healthy, False otherwise
            - float: Response time in milliseconds (None if failed)
            - str: Error message (None if successful)
        """
        start_time = time.time()
        sock = None
        
        try:
            # Create TCP socket
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(self.timeout)
            
            # Connect to server
            logger.debug(f"Connecting to {self.host}:{self.port}")
            sock.connect((self.host, self.port))
            
            # Send PING command
            ping_message = "PING\n"
            sock.sendall(ping_message.encode('utf-8'))
            logger.debug("Sent PING command")
            
            # Receive response
            response = sock.recv(1024).decode('utf-8').strip()
            logger.debug(f"Received response: {response}")
            
            # Calculate response time
            response_time = (time.time() - start_time) * 1000  # Convert to ms
            
            # Check if response is valid
            if response == "PONG" or "Welcome" in response or "username" in response.lower():
                logger.info(f"Health check passed - Response time: {response_time:.2f}ms")
                return True, response_time, None
            else:
                error_msg = f"Unexpected response: {response}"
                logger.warning(error_msg)
                return False, response_time, error_msg
                
        except socket.timeout:
            error_msg = f"Connection timeout after {self.timeout} seconds"
            logger.error(error_msg)
            return False, None, error_msg
            
        except ConnectionRefusedError:
            error_msg = f"Connection refused - Server may not be running on {self.host}:{self.port}"
            logger.error(error_msg)
            return False, None, error_msg
            
        except Exception as e:
            error_msg = f"Health check failed: {str(e)}"
            logger.error(error_msg)
            return False, None, error_msg
            
        finally:
            if sock:
                try:
                    sock.close()
                except Exception:
                    pass
                    
    def continuous_health_check(self, interval: int, max_retries: int = 3) -> None:
        """
        Perform continuous health checks at regular intervals.
        
        Args:
            interval: Time between health checks in seconds
            max_retries: Number of consecutive failures before alerting
        """
        consecutive_failures = 0
        
        logger.info(f"Starting continuous health checks every {interval} seconds")
        
        try:
            while True:
                is_healthy, response_time, error = self.check_health()
                
                if is_healthy:
                    consecutive_failures = 0
                    status = "HEALTHY"
                    details = f"Response time: {response_time:.2f}ms"
                else:
                    consecutive_failures += 1
                    status = "UNHEALTHY"
                    details = f"Error: {error}"
                    
                # Print status
                timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
                print(f"[{timestamp}] Status: {status} - {details}")
                
                # Alert if max retries exceeded
                if consecutive_failures >= max_retries:
                    alert_msg = f"ALERT: Server unhealthy for {consecutive_failures} consecutive checks"
                    logger.critical(alert_msg)
                    print(f"\n{alert_msg}\n")
                    
                # Wait for next check
                time.sleep(interval)
                
        except KeyboardInterrupt:
            logger.info("Health check monitoring stopped by user")
            print("\nHealth check monitoring stopped")
            

def get_server_status(host: str, port: int, timeout: int = 5) -> Tuple[bool, Optional[dict], Optional[str]]:
    """
    Get detailed status information from the server.
    
    Args:
        host: Server hostname or IP address
        port: Server port number
        timeout: Connection timeout in seconds
        
    Returns:
        Tuple containing:
        - bool: True if status retrieved successfully
        - dict: Status information (None if failed)
        - str: Error message (None if successful)
    """
    sock = None
    
    try:
        # Create TCP socket
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(timeout)
        
        # Connect to server
        sock.connect((host, port))
        
        # Send STATUS command
        status_message = "STATUS\n"
        sock.sendall(status_message.encode('utf-8'))
        logger.debug("Sent STATUS command")
        
        # Receive response
        response = sock.recv(1024).decode('utf-8').strip()
        logger.debug(f"Received response: {response}")
        
        # Parse response
        # Expected format: "ACTIVE_CLIENTS=N" or similar
        status_data = {}
        
        if "ACTIVE_CLIENTS" in response:
            try:
                # Parse ACTIVE_CLIENTS=N
                parts = response.split("=")
                if len(parts) == 2:
                    status_data["active_clients"] = int(parts[1])
            except ValueError:
                logger.warning(f"Failed to parse active clients from: {response}")
        else:
            # If server doesn't support STATUS command yet, just note connection works
            status_data["server_responding"] = True
            status_data["note"] = "Server connected but STATUS command not implemented"
            
        return True, status_data, None
        
    except socket.timeout:
        error_msg = f"Connection timeout after {timeout} seconds"
        logger.error(error_msg)
        return False, None, error_msg
        
    except ConnectionRefusedError:
        error_msg = f"Connection refused - Server may not be running on {host}:{port}"
        logger.error(error_msg)
        return False, None, error_msg
        
    except Exception as e:
        error_msg = f"Failed to get server status: {str(e)}"
        logger.error(error_msg)
        return False, None, error_msg
        
    finally:
        if sock:
            try:
                sock.close()
            except Exception:
                pass


if __name__ == "__main__":
    # Example usage
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    checker = HealthChecker("127.0.0.1", 8080, timeout=5)
    
    print("Performing single health check...")
    is_healthy, response_time, error = checker.check_health()
    
    if is_healthy:
        print(f"Server is HEALTHY - Response time: {response_time:.2f}ms")
    else:
        print(f"Server is UNHEALTHY - Error: {error}")
        
    print("\nGetting server status...")
    success, status, error = get_server_status("127.0.0.1", 8080)
    
    if success:
        print(f"Server status: {status}")
    else:
        print(f"Failed to get status: {error}")
