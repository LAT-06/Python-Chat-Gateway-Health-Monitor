# Python Chat Gateway & Health Monitor

A Python-based monitoring and gateway service designed to supervise a C++ TCP chat server in a Linux environment. This project demonstrates system-level scripting, networking, and service observability in a microservice-oriented architecture.

## Project Overview

**Project Type:** System Monitoring & Networking Utility

**Target Role:** Software Engineering Intern

**Current Phase:** Development

**Tech Stack:** Python 3, TCP Sockets, Docker, Linux

**Related Service:** [C++ Multi-client TCP Chat Server](../Cpp-Multi-client-Chat-Server)

## Problem Statement

In a real-world chat system, core services must be monitored to ensure availability, performance, and reliability. This project addresses the need for health checks, service status inspection, and operational visibility for a TCP-based chat service.

## Solution Overview

The Python service acts as a sidecar utility that communicates with the chat server via TCP sockets, performs health checks, retrieves runtime status, parses logs, and provides a CLI interface for developers or operators.

## Architecture

### Components

1. **C++ TCP Chat Server** (Core Service)

   - Language: C++
   - Responsibility: Handle client connections, message broadcasting, and chat logic
   - Protocol: TCP on port 8080

2. **Python Chat Monitor** (Sidecar Service)
   - Language: Python
   - Responsibility: Monitor availability, retrieve service metrics, and analyze logs
   - Protocol: TCP client connecting to chat server

### Communication Protocol

The monitor communicates with the chat server using TCP:

| Command  | Response           | Purpose                                         |
| -------- | ------------------ | ----------------------------------------------- |
| `PING`   | `PONG`             | Check service availability and response latency |
| `STATUS` | `ACTIVE_CLIENTS=N` | Retrieve runtime information                    |

## Features

### 1. Service Health Check

Establishes a TCP connection to the chat server, sends a health probe, and verifies responsiveness.

**Skills Demonstrated:**

- Python socket programming
- Networking fundamentals
- Error handling

### 2. Active Client Monitoring

Queries the chat server for the number of active client connections and displays the result.

**Skills Demonstrated:**

- Protocol design
- System interaction
- Data parsing

### 3. Log Aggregation and Parsing

Reads and analyzes server log files to summarize connections, disconnections, and errors.

**Skills Demonstrated:**

- File I/O
- Log analysis
- Regular expressions
- Linux system interaction

### 4. Command-line Interface

Provides a CLI tool for operators to check system status, health, and logs.

**Skills Demonstrated:**

- Python scripting
- argparse
- Developer tooling

## Requirements

- Python 3.7 or higher
- Linux operating system (or Docker)
- Access to C++ chat server (running or logs available)
- PyYAML library

## Installation

### Local Installation

1. Clone the repository:

```bash
cd /home/lat/Documents/self\ study/c++/Python-Chat-Gateway-Health-Monitor
```

2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Make the monitor script executable:

```bash
chmod +x monitor.py
```

### Docker Installation

Build the Docker image:

```bash
docker build -t chat-monitor .
```

Or use Docker Compose with the chat server:

```bash
docker-compose up
```

## Configuration

Edit `config.yaml` to customize settings:

```yaml
server:
  host: "127.0.0.1"
  port: 8080
  timeout: 5

health_check:
  enabled: true
  interval: 30
  retries: 3
  timeout: 3

server_logs:
  path: "../Cpp-Multi-client-Chat-Server/server.log"
  parse_lines: 100
```

## Usage

### CLI Commands

#### Health Check

Perform a single health check:

```bash
python monitor.py health
```

Continuous health monitoring:

```bash
python monitor.py health --continuous
```

With custom interval:

```bash
python monitor.py health --continuous --interval 60
```

#### Server Status

Retrieve active client count and server information:

```bash
python monitor.py status
```

#### Log Analysis

Analyze server logs (default: last 100 lines):

```bash
python monitor.py logs
```

Analyze more lines:

```bash
python monitor.py logs --lines 200
```

Search logs for a pattern:

```bash
python monitor.py logs --search "error"
python monitor.py logs --search "Alice"
```

Show connection timeline:

```bash
python monitor.py logs --timeline
```

#### Watch Logs

Watch logs in real-time (tail -f style):

```bash
python monitor.py watch
```

#### Custom Configuration

Use a different configuration file:

```bash
python monitor.py --config /path/to/config.yaml health
```

Override server settings:

```bash
python monitor.py --host 192.168.1.100 --port 9000 health
```

### Example Workflow

1. Start the C++ chat server:

```bash
cd ../Cpp-Multi-client-Chat-Server
./server
```

2. In another terminal, perform health check:

```bash
cd Python-Chat-Gateway-Health-Monitor
python monitor.py health
```

Expected output:

```
Performing health check on 127.0.0.1:8080...
Status: HEALTHY
Response time: 2.35ms
```

3. Get server status:

```bash
python monitor.py status
```

4. Analyze logs:

```bash
python monitor.py logs
```

Expected output:

```
=== Log Analysis Summary ===
Total lines analyzed: 100
Connections: 5
Disconnections: 3
Messages exchanged: 42
Unique clients: 5
Errors: 0
Warnings: 0

Clients seen: Alice, Bob, Charlie, Dave, Eve

Recent events:
  - Connected: Alice
  - Connected: Bob
  - Disconnected: Alice
```

## Docker Deployment

### Standalone Container

Run health check:

```bash
docker run --rm chat-monitor python monitor.py health --host host.docker.internal
```

Run continuous monitoring:

```bash
docker run --rm chat-monitor python monitor.py health --continuous --host host.docker.internal
```

### Docker Compose (Recommended)

Deploy both chat server and monitor together:

```bash
docker-compose up
```

The monitor will automatically:

- Connect to the chat server
- Perform continuous health checks every 30 seconds
- Log all monitoring activities

Stop the services:

```bash
docker-compose down
```

## Project Structure

```
Python-Chat-Gateway-Health-Monitor/
├── monitor.py              # Main CLI entry point
├── health_check.py         # Health check module
├── log_parser.py           # Log parsing module
├── config.yaml             # Configuration file
├── requirements.txt        # Python dependencies
├── Dockerfile              # Docker image definition
├── docker-compose.yml      # Multi-container setup
├── README.md               # This file
├── dev-log.md              # Development log
└── .github/
    └── copilot-instructions.md  # Development guidelines
```

## Development

This project follows a strict documentation-first workflow. See [dev-log.md](dev-log.md) for detailed development history and technical decisions.

### Development Workflow

1. Read [dev-log.md](dev-log.md) before making changes
2. Make your changes following coding standards
3. Test thoroughly
4. Update [dev-log.md](dev-log.md) with detailed documentation
5. Commit changes

### Testing

Test health check module:

```bash
python health_check.py
```

Test log parser module:

```bash
python log_parser.py
```

Test full CLI:

```bash
python monitor.py --help
```

## Learning Outcomes

This project demonstrates practical skills for software engineering internships:

1. **Python Scripting** - System-level automation and monitoring
2. **TCP Networking** - Socket programming and protocol design
3. **Service Monitoring** - Health checks and observability concepts
4. **Linux Environment** - File I/O, log analysis, system interaction
5. **Containerization** - Docker and Docker Compose deployment
6. **Microservices** - Sidecar pattern and service-to-service communication

## Alignment with Job Requirements

| Requirement       | How This Project Addresses It                    |
| ----------------- | ------------------------------------------------ |
| **C/C++**         | Monitors and integrates with C++ TCP chat server |
| **Python**        | Primary language for monitoring and automation   |
| **Linux**         | Designed and executed in Linux environment       |
| **Networking**    | Uses TCP sockets for inter-service communication |
| **Docker**        | Containerized for deployment and scalability     |
| **Microservices** | Acts as supporting sidecar service               |

## Troubleshooting

### Connection Refused

**Problem:** `Connection refused - Server may not be running`

**Solutions:**

- Ensure the C++ chat server is running
- Verify correct host and port in config.yaml
- Check firewall settings

### Log File Not Found

**Problem:** `Log file not found: ../Cpp-Multi-client-Chat-Server/server.log`

**Solutions:**

- Ensure the C++ server has been run at least once
- Update `server_logs.path` in config.yaml
- Check relative path is correct from monitor directory

### Module Not Found

**Problem:** `ModuleNotFoundError: No module named 'yaml'`

**Solutions:**

```bash
pip install -r requirements.txt
```

### Docker Host Connection

**Problem:** Cannot connect to host machine from Docker

**Solutions:**

- Use `host.docker.internal` instead of `localhost` or `127.0.0.1`
- Or use `--network host` flag

## Future Enhancements

- [ ] Implement email/Slack alerts for failures
- [ ] Add Prometheus metrics export
- [ ] Create web dashboard for visualization
- [ ] Add support for multiple server monitoring
- [ ] Implement historical data storage
- [ ] Add authentication for secure monitoring
- [ ] Create automated remediation actions
- [ ] Add performance metrics tracking
- [ ] Implement log aggregation to centralized system

## Security Considerations

- No authentication mechanism (monitoring is unauthenticated)
- Suitable for internal/trusted networks only
- Logs may contain sensitive information
- For production use, add proper authentication and encryption

## License

This is an educational project. Feel free to use and modify as needed.

## Contact

For questions or suggestions, please open an issue in the repository.

---

**Note:** This project is designed as a portfolio piece for software engineering internship applications, demonstrating practical skills in Python, networking, system administration, and DevOps practices.
