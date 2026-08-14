#!/usr/bin/env python3
"""
IP Subnet Calculator
A Python tool for network engineers to calculate subnet masks, 
broadcast addresses, and available host ranges.

Author: Mohamed Ahmed
Date: 2026
"""

import ipaddress


class SubnetCalculator:
    """Calculate subnet details from an IP address and CIDR notation."""

    def __init__(self, network_str):
        """
        Initialize with network string (e.g., '192.168.1.0/24').

        Args:
            network_str (str): IP address with CIDR notation
        """
        try:
            self.network = ipaddress.ip_network(network_str, strict=False)
        except ValueError as e:
            raise ValueError(f"Invalid network address: {e}")

    def get_network_address(self):
        """Return the network address."""
        return str(self.network.network_address)

    def get_broadcast_address(self):
        """Return the broadcast address."""
        return str(self.network.broadcast_address)

    def get_subnet_mask(self):
        """Return the subnet mask in dotted decimal notation."""
        return str(self.network.netmask)

    def get_wildcard_mask(self):
        """Return the wildcard mask."""
        return str(self.network.hostmask)

    def get_total_hosts(self):
        """Return total number of hosts in the subnet."""
        return self.network.num_addresses

    def get_usable_hosts(self):
        """Return number of usable hosts (excluding network and broadcast)."""
        if self.network.prefixlen >= 31:
            return self.network.num_addresses
        return self.network.num_addresses - 2

    def get_host_range(self):
        """Return the first and last usable host addresses."""
        if self.network.prefixlen >= 31:
            return str(self.network[0]), str(self.network[-1])
        return str(self.network[1]), str(self.network[-2])

    def get_binary_mask(self):
        """Return subnet mask in binary format."""
        mask = self.network.netmask
        return '.'.join(format(int(octet), '08b') for octet in str(mask).split('.'))

    def get_network_class(self):
        """Determine the network class (A, B, C, D, or E)."""
        first_octet = int(str(self.network.network_address).split('.')[0])
        if 1 <= first_octet <= 126:
            return 'A'
        elif 128 <= first_octet <= 191:
            return 'B'
        elif 192 <= first_octet <= 223:
            return 'C'
        elif 224 <= first_octet <= 239:
            return 'D (Multicast)'
        else:
            return 'E (Experimental)'

    def is_private(self):
        """Check if the network is a private (RFC 1918) address."""
        return self.network.is_private

    def display_summary(self):
        """Display a formatted summary of the subnet."""
        print("=" * 50)
        print(f"  SUBNET CALCULATION SUMMARY")
        print("=" * 50)
        print(f"  Network Address:     {self.get_network_address()}")
        print(f"  Broadcast Address:   {self.get_broadcast_address()}")
        print(f"  Subnet Mask:         {self.get_subnet_mask()}")
        print(f"  Wildcard Mask:       {self.get_wildcard_mask()}")
        print(f"  Binary Mask:         {self.get_binary_mask()}")
        print(f"  CIDR Prefix:         /{self.network.prefixlen}")
        print(f"  Network Class:       {self.get_network_class()}")
        print(f"  Total Hosts:         {self.get_total_hosts()}")
        print(f"  Usable Hosts:        {self.get_usable_hosts()}")
        first, last = self.get_host_range()
        print(f"  Usable Range:        {first} - {last}")
        print(f"  Private Network:     {'Yes' if self.is_private() else 'No'}")
        print("=" * 50)


def main():
    """Main function to run the subnet calculator interactively."""
    print("\n" + "=" * 50)
    print("  IP SUBNET CALCULATOR")
    print("  For Network Engineers & Students")
    print("=" * 50 + "\n")

    while True:
        user_input = input("Enter network (e.g., 192.168.1.0/24) or 'q' to quit: ").strip()

        if user_input.lower() == 'q':
            print("\nGoodbye!\n")
            break

        try:
            calc = SubnetCalculator(user_input)
            calc.display_summary()
        except ValueError as e:
            print(f"Error: {e}")
            print("Please use format: IP_ADDRESS/CIDR (e.g., 192.168.1.0/24)\n")


if __name__ == "__main__":
    main()
