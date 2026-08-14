# vlan_validator.py
# VLAN Configuration Validator - Windows Compatible Version
# Author: Mohamed Ahmed

import json
from collections import defaultdict


class VLANValidator:
    RESERVED_VLANS = {1, 1002, 1003, 1004, 1005}
    MAX_VLAN_ID = 4094

    def __init__(self):
        self.vlans = {}
        self.devices = {}
        self.errors = []
        self.warnings = []

    def add_vlan(self, vlan_id, name, subnet):
        if not 1 <= vlan_id <= self.MAX_VLAN_ID:
            self.errors.append("VLAN " + str(vlan_id) + ": ID out of range (1-" + str(self.MAX_VLAN_ID) + ")")
            return False

        if vlan_id in self.RESERVED_VLANS:
            self.warnings.append("VLAN " + str(vlan_id) + ": Using reserved VLAN ID (security risk)")

        if vlan_id in self.vlans:
            self.errors.append("VLAN " + str(vlan_id) + ": Duplicate VLAN ID")
            return False

        self.vlans[vlan_id] = {
            'name': name,
            'devices': [],
            'subnet': subnet
        }
        return True

    def add_device(self, device_name, vlan_id, ip_address, device_type="workstation"):
        if device_name in self.devices:
            self.errors.append("Device '" + device_name + "': Duplicate device name")
            return False

        if vlan_id not in self.vlans:
            self.errors.append("Device '" + device_name + "': VLAN " + str(vlan_id) + " does not exist")
            return False

        vlan_subnet = self.vlans[vlan_id]['subnet']
        if not self._ip_in_subnet(ip_address, vlan_subnet):
            self.warnings.append(
                "Device '" + device_name + "': IP " + ip_address + " may not belong to VLAN " + str(vlan_id) + " subnet " + vlan_subnet
            )

        self.devices[device_name] = {
            'vlan': vlan_id,
            'ip': ip_address,
            'type': device_type
        }
        self.vlans[vlan_id]['devices'].append(device_name)
        return True

    def _ip_in_subnet(self, ip, subnet):
        ip_parts = ip.split('.')[:3]
        subnet_parts = subnet.split('.')[:3]
        return ip_parts == subnet_parts

    def validate_security(self):
        # Check 1: Native VLAN
        if 1 in self.vlans and len(self.vlans[1]['devices']) > 0:
            self.warnings.append(
                "SECURITY: VLAN 1 (Native) has assigned devices -- consider using a dedicated management VLAN"
            )

        # Check 2: Servers isolation
        servers = [d for d, info in self.devices.items() if info['type'] == 'server']
        server_vlans = defaultdict(list)
        for s in servers:
            server_vlans[self.devices[s]['vlan']].append(s)

        for vlan_id, srv_list in server_vlans.items():
            vlan_name = self.vlans[vlan_id]['name']
            if 'server' not in vlan_name.lower() and 'dmz' not in vlan_name.lower():
                self.warnings.append(
                    "SECURITY: Servers " + str(srv_list) + " in non-server VLAN '" + vlan_name + "' -- consider isolating servers in dedicated VLANs"
                )

        # Check 3: Device counts
        for vlan_id, info in self.vlans.items():
            device_count = len(info['devices'])
            if device_count > 254:
                self.warnings.append(
                    "VLAN " + str(vlan_id) + ": " + str(device_count) + " devices exceed /24 subnet capacity"
                )
            elif device_count == 0:
                self.warnings.append(
                    "VLAN " + str(vlan_id) + ": No devices assigned -- consider removing unused VLAN"
                )

        # Check 4: Guest/IoT isolation
        for d, info in self.devices.items():
            if 'guest' in info['type'].lower() or 'iot' in info['type'].lower():
                vlan_id = info['vlan']
                vlan_name = self.vlans[vlan_id]['name']
                if 'guest' not in vlan_name.lower() and 'iot' not in vlan_name.lower():
                    self.warnings.append(
                        "SECURITY: " + info['type'].title() + " device '" + d + "' in '" + vlan_name + "' -- isolation recommended for untrusted devices"
                    )

        return len(self.errors) == 0

    def generate_report(self):
        print("\n" + "=" * 60)
        print("  VLAN CONFIGURATION VALIDATION REPORT")
        print("=" * 60)

        print("\nVLAN SUMMARY")
        print("-" * 40)
        for vlan_id, info in sorted(self.vlans.items()):
            status = "OK" if len(info['devices']) > 0 else "WARNING"
            print("  " + status + " VLAN " + str(vlan_id).rjust(4) + ": " + info['name'].ljust(20) + " | " + str(len(info['devices'])).rjust(3) + " devices | " + info['subnet'])

        print("\nDEVICE ASSIGNMENTS")
        print("-" * 40)
        for device, info in sorted(self.devices.items()):
            print("  * " + device.ljust(20) + " -> VLAN " + str(info['vlan']).rjust(4) + " | " + info['ip'].ljust(15) + " | " + info['type'])

        if self.errors:
            print("\nERRORS (Must Fix)")
            print("-" * 40)
            for i, err in enumerate(self.errors, 1):
                print("  " + str(i) + ". " + err)
        else:
            print("\nNo errors found!")

        if self.warnings:
            print("\nWARNINGS (Review Recommended)")
            print("-" * 40)
            for i, warn in enumerate(self.warnings, 1):
                print("  " + str(i) + ". " + warn)
        else:
            print("\nNo warnings!")

        print("\n" + "=" * 60)
        if self.errors:
            print("  STATUS: FAILED -- " + str(len(self.errors)) + " error(s) must be resolved")
        elif self.warnings:
            print("  STATUS: PASSED WITH WARNINGS -- " + str(len(self.warnings)) + " warning(s)")
        else:
            print("  STATUS: PASSED -- Configuration is valid and secure")
        print("=" * 60 + "\n")

    def export_config(self, filename="vlan_config.json"):
        config = {
            'vlans': self.vlans,
            'devices': self.devices,
            'validation': {
                'errors': self.errors,
                'warnings': self.warnings
            }
        }
        with open(filename, 'w') as f:
            json.dump(config, f, indent=2)
        print("Configuration exported to " + filename)


def demo():
    print("\n" + "=" * 60)
    print("  VLAN CONFIGURATION VALIDATOR")
    print("  Enterprise Network (10 Departments Simulation)")
    print("=" * 60)

    validator = VLANValidator()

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

    validator.validate_security()
    validator.generate_report()
    validator.export_config("vlan_config_demo.json")


if __name__ == "__main__":
    demo()
    input("\nPress Enter to exit...")
