# Network Engineering Tools

A collection of Python utilities for network engineers and students, built as part of my journey from Electronics & Communications Engineering graduate to IT professional.

## 🚀 Projects

### 1. IP Subnet Calculator (`subnet_calculator.py`)
A command-line tool for calculating subnet details from any IP address and CIDR notation.

**Features:**
- Network & broadcast address calculation
- Subnet mask in dotted decimal and binary formats
- Usable host range and total host count
- Network class detection (A, B, C, D, E)
- Private IP detection
- Interactive command-line interface

**Usage:**
```bash
python subnet_calculator.py
# Enter: 192.168.1.0/24
```

**Example Output:**
```
==================================================
  SUBNET CALCULATION SUMMARY
==================================================
  Network Address:     192.168.1.0
  Broadcast Address:   192.168.1.255
  Subnet Mask:         255.255.255.0
  Wildcard Mask:       0.0.0.255
  Binary Mask:         11111111.11111111.11111111.00000000
  CIDR Prefix:         /24
  Network Class:       C
  Total Hosts:         256
  Usable Hosts:        254
  Usable Range:        192.168.1.1 - 192.168.1.254
  Private Network:     Yes
==================================================
```

---

### 2. Network Traffic Simulator (`network_traffic_simulator.py`)
Simulates packet transmission across a multi-node network topology with latency, packet loss, and throughput analysis.

**Features:**
- Custom network topology creation (routers, switches, endpoints)
- Packet loss simulation with configurable rates
- Latency jitter simulation
- Multi-hop routing simulation
- Detailed traffic statistics and reporting
- Sample topology based on a 10-department enterprise network

**Usage:**
```bash
python network_traffic_simulator.py
```

**Technologies:** Object-oriented Python, network simulation concepts

---

### 3. VLAN Configuration Validator (`vlan_validator.py`)
Validates VLAN assignments for enterprise networks to ensure proper segmentation and security compliance.

**Features:**
- VLAN creation and device assignment validation
- Security checks (native VLAN usage, server isolation, guest/IoT separation)
- Duplicate detection and conflict resolution
- JSON configuration export
- Formatted validation reports with errors and warnings

**Usage:**
```bash
python vlan_validator.py
```

**Includes:** Demo configuration for a 10-department enterprise network

---

## 🛠️ Requirements

- Python 3.7+
- No external dependencies (uses Python standard library only)

## 📚 Background

These tools were developed as part of my capstone project: **"Enterprise Network Design & Security Implementation for a Two-Story Company (10 Departments)"** — which achieved an **Excellent** grade.

**Education:** Bachelor of Science in Electronics and Communications Engineering  
**Institution:** Higher Institute of Engineering and Technology, El-Tod, Egypt  
**GPA:** 3.4 / 4.0  
**Certifications:** Cisco Networking Basics, AWS Cloud Practitioner (In Progress)

## 🎯 Goals

- Practice Python programming for network automation
- Build a portfolio demonstrating practical networking skills
- Prepare for entry-level roles in IT Support, Network Engineering, and Cloud Operations

## 📫 Contact

- LinkedIn: [linkedin.com/in/yourprofile](www.linkedin.com/in/mohamed-sayed-ahmed-332356300)
- Email: mr9497986@gmail.com
- Open to remote opportunities worldwide

---

*Built with passion for network engineering and continuous learning.*
