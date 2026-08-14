#!/usr/bin/env python3
"""
VLAN Configuration Validator
Validates VLAN assignments for network devices to ensure
no conflicts, proper segmentation, and security compliance.

Author: Mohamed Ahmed
Date: 2026
"""

import json
from collections import defaultdict


class VLANValidator:
    """Validates VLAN configurations for enterprise networks."""

    # Standard VLAN security recommendations
    RESERVED_VLANS = {1, 1002, 1003, 1004, 1005}  # Cisco default/reserved
    MAX_VLAN_ID = 4094

    def __init__(self):
        self.vlans = {}  # {vlan_id: {'name': str, 'devices': [str], 'subnet': str}}
        self.devices = {}  # {device_name: {'vlan': int, 'ip': str, 'type': str}}
        self.errors = []
        self.warnings = []

    def add_vlan(self, vlan_id, name, subnet):
        """
        Add a VLAN to the configuration.

        Args:
            vlan_id (int): VLAN ID (1-4094)
            name (str): VLAN name
            subnet (str): IP subnet for the VLAN
        """
        if not 1 <= vlan_id <= self.MAX_VLAN_ID:
            self.errors.append(f"VLAN {vlan_id}: ID out of range (1-{self.MAX_VLAN_ID})")
            return False

        if vlan_id in self.RESERVED_VLANS:
            self.warnings.append(f"VLAN {vlan_id}: Using reserved VLAN ID (security risk)")

        if vlan_id in self.vlans:
            self.errors.append(f"VLAN {vlan_id}: Duplicate VLAN ID")
            return False

        self.vlans[vlan_id] = {
            'name': name,
            'devices': [],
            'subnet': subnet
        }
        return True

    def add_device(self, device_name, vlan_id, ip_address, device_type="workstation"):
        """
        Assign a device to a VLAN.

        Args:
            device_name (str): Unique device identifier
            vlan_id (int): VLAN ID to assign
            ip_address (str): Device IP address
            device_type (str): Type of device (workstation, printer, server, etc.)
        """
        if device_name in self.devices:
            self.errors.append(f"Device '{device_name}': Duplicate device name")
            return False

        if vlan_id not in self.vlans:
            self.errors.append(f"Device '{device_name}': VLAN {vlan_id} does not exist")
            return False

        # Check if IP is in VLAN subnet (simplified check)
        vlan_subnet = self.vlans[vlan_id]['subnet']
        if not self._ip_in_subnet(ip_address, vlan_subnet):
            self.warnings.append(
                f"Device '{device_name}': IP {ip_address} may not belong to VLAN {vlan_id} subnet {vlan_subnet}"
            )

        self.devices[device_name] = {
            'vlan': vlan_id,
            'ip': ip_address,
            'type': device_type
        }
        self.vlans[vlan_id]['devices'].append(device_name)
        return True

    def _ip_in_subnet(self, ip, subnet):
        """Simplified check if IP belongs to subnet."""
        # For demo purposes, just check first 3 octets match
        ip_parts = ip.split('.')[:3]
        subnet_parts = subnet.split('.')[:3]
        return ip_parts == subnet_parts

    def validate_security(self):
        """Run security validation checks."""
        # Check 1: Native VLAN (1) should not be used for production
        if 1 in self.vlans and len(self.vlans[1]['devices']) > 0:
            self.warnings.append(
                "SECURITY: VLAN 1 (Native) has assigned devices — "
                "consider using a dedicated management VLAN"
            )

        # Check 2: Servers should be in isolated VLANs
        servers = [d for d, info in self.devices.items() if info['type'] == 'server']
        server_vlans = defaultdict(list)
        for s in servers:
            server_vlans[self.devices[s]['vlan']].append(s)

        for vlan_id, srv_list in server_vlans.items():
            vlan_name = self.vlans[vlan_id]['name']
            if 'server' not in vlan_name.lower() and 'dmz' not in vlan_name.lower():
                self.warnings.append(
                    f"SECURITY: Servers {srv_list} in non-server VLAN '{vlan_name}' — "
                    f"consider isolating servers in dedicated VLANs"
                )

        # Check 3: VLANs should have reasonable device counts
        for vlan_id, info in self.vlans.items():
            device_count = len(info['devices'])
            if device_count > 254:
                self.warnings.append(
                    f"VLAN {vlan_id}: {device_count} devices exceed /24 subnet capacity"
                )
            elif device_count == 0:
                self.warnings.append(
                    f"VLAN {vlan_id}: No devices assigned — consider removing unused VLAN"
                )

        # Check 4: Guest/IoT isolation
        guest_devices = [d for d, info in self.devices.items() 
                          if 'guest' in info['type'].lower() or 'iot' in info['type'].lower()]
        for gd in guest_devices:
            vlan_id = self.devices[gd]['vlan']
            vlan_name = self.vlans[vlan_id]['name']
            if 'guest' not in vlan_name.lower() and 'iot' not in vlan_name.lower():
                self.warnings.append(
                    f"SECURITY: {info['type'].title()} device '{gd}' in '{vlan_name}' — "
                    f"isolation recommended for untrusted devices"
                )

        return len(self.errors) == 0

    def generate_report(self):
        """Generate a formatted validation report."""
        print("\n" + "=" * 60)
        print("  VLAN CONFIGURATION VALIDATION REPORT")
        print("=" * 60)

        # VLAN Summary
        print("\n📋 VLAN SUMMARY")
        print("-" * 40)
        for vlan_id, info in sorted(self.vlans.items()):
            status = "✓" if len(info['devices']) > 0 else "⚠"
            print(f"  {status} VLAN {vlan_id:4d}: {info['name']:20s} | "
                  f"{len(info['devices']):3d} devices | {info['subnet']}")

        # Device Summary
        print("\n💻 DEVICE ASSIGNMENTS")
        print("-" * 40)
        for device, info in sorted(self.devices.items()):
            print(f"  • {device:20s} → VLAN {info['vlan']:4d} | "
                  f"{info['ip']:15s} | {info['type']}")

        # Errors
        if self.errors:
            print("\n❌ ERRORS (Must Fix)")
            print("-" * 40)
            for i, err in enumerate(self.errors, 1):
                print(f"  {i}. {err}")
        else:
            print("\n✅ No errors found!")

        # Warnings
        if self.warnings:
            print("\n⚠️  WARNINGS (Review Recommended)")
            print("-" * 40)
            for i, warn in enumerate(self.warnings, 1):
                print(f"  {i}. {warn}")
        else:
            print("\n✅ No warnings!")

        # Final Status
        print("\n" + "=" * 60)
        if self.errors:
            print(f"  STATUS: FAILED — {len(self.errors)} error(s) must be resolved")
        elif self.warnings:
            print(f"  STATUS: PASSED WITH WARNINGS — {len(self.warnings)} warning(s)")
        else:
            print("  STATUS: PASSED — Configuration is valid and secure")
        print("=" * 60 + "\n")

    def export_config(self, filename="vlan_config.json"):
        """Export configuration to JSON file."""
        config = {
            'vlans': self.vlans,
            'devices': self.devices,
            'validation': {
                'errors': self.errors,
                'warnings': self.warnings,
                'timestamp': str(__import__('datetime').datetime.now())
            }
        }
        with open(filename, 'w') as f:
            json.dump(config, f, indent=2)
        print(f"Configuration exported to {filename}")


def demo():
    """Run a demonstration with a 10-department enterprise network."""
    print("\n" + "=" * 60)
    print("  VLAN CONFIGURATION VALIDATOR")
    print("  Enterprise Network (10 Departments Simulation)")
    print("=" * 60)

    validator = VLANValidator()

    # Create VLANs for different departments
    vlans = [
        (10, "VLAN-IT", "192.168.10.0/24"),
        (20, "VLAN-HR", "192.168.20.0/24"),
        (30, "VLAN-Sales", "192.168.30.0/24"),
        (40, "VLAN-Finance", "192.168.40.0/24"),
        (50, "VLAN-Marketing", "192.168.50.0/24"),
        (60, "VLAN-Operations", "192.168.60.0/24"),
        (70, "VLAN-Research", "192.168.70.0/24"),
        (80, "VLAN-Legal", "192.168.80.0/24"),
        (90, "VLAN-ServerFarm", "192.168.90.0/24"),
        (100, "VLAN-Guest", "192.168.100.0/24"),
        (999, "VLAN-Management", "192.168.99.0/24"),
    ]

    for vid, name, subnet in vlans:
        validator.add_vlan(vid, name, subnet)

    # Add devices
    devices = [
        ("PC-IT-01", 10, "192.168.10.11", "workstation"),
        ("PC-IT-02", 10, "192.168.10.12", "workstation"),
        ("PC-HR-01", 20, "192.168.20.11", "workstation"),
        ("PC-HR-02", 20, "192.168.20.12", "workstation"),
        ("PC-Sales-01", 30, "192.168.30.11", "workstation"),
        ("PC-Finance-01", 40, "192.168.40.11", "workstation"),
        ("PC-Marketing-01", 50, "192.168.50.11", "workstation"),
        ("Server-Web", 90, "192.168.90.10", "server"),
        ("Server-DB", 90, "192.168.90.11", "server"),
        ("Printer-HR", 20, "192.168.20.100", "printer"),
        ("Guest-WiFi", 100, "192.168.100.50", "guest"),
        ("IoT-Sensor", 100, "192.168.100.60", "iot"),
    ]

    for name, vlan, ip, dtype in devices:
        validator.add_device(name, vlan, ip, dtype)

    # Validate and report
    validator.validate_security()
    validator.generate_report()
    validator.export_config("vlan_config_demo.json")


if __name__ == "__main__":
    demo()
