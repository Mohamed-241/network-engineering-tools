# network_traffic_simulator.py
# Network Traffic Simulator - Windows Compatible Version
# Author: Mohamed Ahmed

import random
import time
from collections import defaultdict


class NetworkNode:
    def __init__(self, name, node_type="router"):
        self.name = name
        self.node_type = node_type
        self.connections = {}
        self.packets_received = 0
        self.packets_dropped = 0

    def add_connection(self, node, latency_ms):
        self.connections[node.name] = latency_ms

    def __repr__(self):
        return "Node(" + self.name + ", type=" + self.node_type + ")"


class Packet:
    def __init__(self, source, destination, size_bytes=1024):
        self.source = source
        self.destination = destination
        self.size = size_bytes
        self.hops = 0
        self.dropped = False
        self.drop_reason = None

    def __repr__(self):
        status = "DROPPED" if self.dropped else "OK"
        return "Packet(" + self.source + "->" + self.destination + ", " + str(self.size) + "B, hops=" + str(self.hops) + ", " + status + ")"


class NetworkSimulator:
    def __init__(self, packet_loss_rate=0.05, jitter_ms=10):
        self.nodes = {}
        self.packet_loss_rate = packet_loss_rate
        self.jitter_ms = jitter_ms
        self.packets = []
        self.stats = defaultdict(int)

    def add_node(self, name, node_type="router"):
        node = NetworkNode(name, node_type)
        self.nodes[name] = node
        return node

    def add_link(self, node1_name, node2_name, latency_ms):
        if node1_name not in self.nodes or node2_name not in self.nodes:
            raise ValueError("Both nodes must exist in the network")
        self.nodes[node1_name].add_connection(self.nodes[node2_name], latency_ms)
        self.nodes[node2_name].add_connection(self.nodes[node1_name], latency_ms)

    def send_packet(self, source, destination):
        if source not in self.nodes or destination not in self.nodes:
            raise ValueError("Source or destination node not found")

        packet = Packet(source, destination)
        current = source
        visited = set()

        while current != destination:
            if current in visited:
                packet.dropped = True
                packet.drop_reason = "Routing loop detected"
                break

            visited.add(current)
            packet.hops += 1

            if random.random() < self.packet_loss_rate:
                packet.dropped = True
                packet.drop_reason = "Packet loss due to network congestion"
                break

            neighbors = self.nodes[current].connections
            if destination in neighbors:
                current = destination
            else:
                packet.dropped = True
                packet.drop_reason = "No route to destination"
                break

        self.packets.append(packet)

        if packet.dropped:
            self.stats['dropped'] += 1
        else:
            self.stats['delivered'] += 1
            self.stats['total_hops'] += packet.hops

        return packet

    def simulate_traffic(self, source, destination, num_packets=100):
        print("\nSimulating " + str(num_packets) + " packets from " + source + " to " + destination + "...")
        print("-" * 50)

        for i in range(num_packets):
            self.send_packet(source, destination)
            if (i + 1) % 20 == 0:
                print("  Progress: " + str(i + 1) + "/" + str(num_packets) + " packets sent")

        return self.get_statistics()

    def get_statistics(self):
        total = len(self.packets)
        if total == 0:
            return {}

        delivered = self.stats['delivered']
        dropped = self.stats['dropped']

        stats = {
            'total_packets': total,
            'delivered': delivered,
            'dropped': dropped,
            'delivery_rate': (delivered / total) * 100,
            'drop_rate': (dropped / total) * 100,
            'avg_hops': self.stats['total_hops'] / delivered if delivered > 0 else 0,
        }
        return stats

    def print_topology(self):
        print("\n" + "=" * 50)
        print("  NETWORK TOPOLOGY")
        print("=" * 50)
        for name, node in self.nodes.items():
            print("\n  " + name + " (" + node.node_type + ")")
            for conn, latency in node.connections.items():
                print("    --> " + conn + " : " + str(latency) + "ms latency")
        print("=" * 50)

    def print_statistics(self):
        stats = self.get_statistics()
        if not stats:
            print("No packets sent yet.")
            return

        print("\n" + "=" * 50)
        print("  NETWORK TRAFFIC STATISTICS")
        print("=" * 50)
        print("  Total Packets Sent:    " + str(stats['total_packets']))
        print("  Packets Delivered:     " + str(stats['delivered']) + " (" + str(round(stats['delivery_rate'], 1)) + "%)")
        print("  Packets Dropped:       " + str(stats['dropped']) + " (" + str(round(stats['drop_rate'], 1)) + "%)")
        print("  Average Hops:          " + str(round(stats['avg_hops'], 1)))
        print("  Packet Loss Rate:      " + str(self.packet_loss_rate * 100) + "%")
        print("=" * 50)


def demo():
    print("\n" + "=" * 60)
    print("  NETWORK TRAFFIC SIMULATOR")
    print("  Simulating Enterprise Network (10 Departments)")
    print("=" * 60)

    sim = NetworkSimulator(packet_loss_rate=0.05, jitter_ms=5)

    # Create nodes
    sim.add_node("Router-Main", "router")
    sim.add_node("Switch-Floor1", "switch")
    sim.add_node("Switch-Floor2", "switch")
    sim.add_node("Dept-IT", "endpoint")
    sim.add_node("Dept-HR", "endpoint")
    sim.add_node("Dept-Sales", "endpoint")
    sim.add_node("Dept-Finance", "endpoint")
    sim.add_node("Dept-Marketing", "endpoint")

    # Create links
    sim.add_link("Router-Main", "Switch-Floor1", 2)
    sim.add_link("Router-Main", "Switch-Floor2", 2)
    sim.add_link("Switch-Floor1", "Dept-IT", 5)
    sim.add_link("Switch-Floor1", "Dept-HR", 5)
    sim.add_link("Switch-Floor1", "Dept-Sales", 5)
    sim.add_link("Switch-Floor2", "Dept-Finance", 5)
    sim.add_link("Switch-Floor2", "Dept-Marketing", 5)

    sim.print_topology()
    sim.simulate_traffic("Dept-IT", "Dept-Finance", num_packets=100)
    sim.print_statistics()

    dropped = [p for p in sim.packets if p.dropped][:3]
    if dropped:
        print("\n  Sample Dropped Packets (for troubleshooting):")
        for p in dropped:
            print("    " + str(p) + " -- Reason: " + str(p.drop_reason))

    print("\n" + "=" * 60)


if __name__ == "__main__":
    demo()
    input("\nPress Enter to exit...")
