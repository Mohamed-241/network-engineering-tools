# subnet_calculator.py
# IP Subnet Calculator - Windows Compatible Version
# Author: Mohamed Ahmed

import ipaddress


class SubnetCalculator:
    def __init__(self, network_str):
        try:
            self.network = ipaddress.ip_network(network_str, strict=False)
        except ValueError as e:
            raise ValueError("Invalid network address: " + str(e))

    def get_network_address(self):
        return str(self.network.network_address)

    def get_broadcast_address(self):
        return str(self.network.broadcast_address)

    def get_subnet_mask(self):
        return str(self.network.netmask)

    def get_wildcard_mask(self):
        return str(self.network.hostmask)

    def get_total_hosts(self):
        return self.network.num_addresses

    def get_usable_hosts(self):
        if self.network.prefixlen >= 31:
            return self.network.num_addresses
        return self.network.num_addresses - 2

    def get_host_range(self):
        if self.network.prefixlen >= 31:
            return str(self.network[0]), str(self.network[-1])
        return str(self.network[1]), str(self.network[-2])

    def get_binary_mask(self):
        mask = self.network.netmask
        return '.'.join(format(int(octet), '08b') for octet in str(mask).split('.'))

    def get_network_class(self):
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
        return self.network.is_private

    def display_summary(self):
        print("=" * 50)
        print("  SUBNET CALCULATION SUMMARY")
        print("=" * 50)
        print("  Network Address:     " + self.get_network_address())
        print("  Broadcast Address:   " + self.get_broadcast_address())
        print("  Subnet Mask:         " + self.get_subnet_mask())
        print("  Wildcard Mask:       " + self.get_wildcard_mask())
        print("  Binary Mask:         " + self.get_binary_mask())
        print("  CIDR Prefix:         /" + str(self.network.prefixlen))
        print("  Network Class:       " + self.get_network_class())
        print("  Total Hosts:         " + str(self.get_total_hosts()))
        print("  Usable Hosts:        " + str(self.get_usable_hosts()))
        first, last = self.get_host_range()
        print("  Usable Range:        " + first + " - " + last)
        print("  Private Network:     " + ('Yes' if self.is_private() else 'No'))
        print("=" * 50)


def demo():
    print("\n" + "=" * 50)
    print("  IP SUBNET CALCULATOR")
    print("  For Network Engineers & Students")
    print("=" * 50 + "\n")

    # Demo with multiple examples
    examples = [
        "192.168.1.0/24",
        "10.0.0.0/8",
        "172.16.0.0/16",
        "192.168.10.0/26"
    ]

    for net in examples:
        print("\nExample: " + net)
        try:
            calc = SubnetCalculator(net)
            calc.display_summary()
        except ValueError as e:
            print("Error: " + str(e))

    print("\nDemo completed successfully!")
    print("You can also use this as a module in your own code.")
    print("Example: calc = SubnetCalculator('192.168.1.0/24')")


if __name__ == "__main__":
    demo()
    input("\nPress Enter to exit...")
