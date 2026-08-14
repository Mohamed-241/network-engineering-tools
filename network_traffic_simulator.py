#!/usr/bin/env python3
"""
Network Traffic Simulator
Simulates packet transmission between network nodes with 
latency, packet loss, and throughput analysis.

Author: Mohamed Ahmed
Date: 2026
"""

import random
import time
from datetime import datetime
from collections import defaultdict


class NetworkNode:
    """Represents a node in the network topology."""

    def __init__(self, name, node_type="router"):
        self.name = name
        self.node_type = node_type
        self.connections = {}  # {node_name: latency_ms}
        self.packets_received = 0
        self.packets_dropped = 0

    def add_connection(self, node, latency_ms):
        """Add a connection to another node with specified latency."""
        self.connections[node.name] = latency_ms

    def __repr__(self):
        return f"Node({self.name}, type={self.node_type})"


class Packet:
    """Represents a network packet."""

    def __init__(self, source, destination, size_bytes=1024):
        self.source = source
        self.destination = destination
        self.size = size_bytes
        self.timestamp = datetime.now()
        self.hops = 0
        self.dropped = False
        self.drop_reason = None

    def __repr__(self):
        status = "DROPPED" if self.dropped else "OK"
        return f"Packet({self.source}->{self.destination}, {self.size}B, hops={self.hops}, {status})"


class NetworkSimulator:
    """Simulates network traffic across a defined topology."""

    def __init__(self, packet_loss_rate=0.05, jitter_ms=10):
        """
        Initialize network simulator.

        Args:
            packet_loss_rate (float): Probability of packet loss (0.0 - 1.0)
            jitter_ms (int): Random latency variation in milliseconds
        """
        self.nodes = {}
        self.packet_loss_rate = packet_loss_rate
        self.jitter_ms = jitter_ms
        self.packets = []
        self.stats = defaultdict(int)

    def add_node(self, name, node_type="router"):
        """Add a node to the network topology."""
        node = NetworkNode(name, node_type)
        self.nodes[name] = node
        return node

    def add_link(self, node1_name, node2_name, latency_ms):
        """Create a bidirectional link between two nodes."""
        if node1_name not in self.nodes or node2_name not in self.nodes:
            raise ValueError("Both nodes must exist in the network")

        self.nodes[node1_name].add_connection(self.nodes[node2_name], latency_ms)
        self.nodes[node2_name].add_connection(self.nodes[node1_name], latency_ms)

    def send_packet(self, source, destination):
        """Simulate sending a packet from source to destination."""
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

            # Check for packet loss
            if random.random() < self.packet_loss_rate:
                packet.dropped = True
                packet.drop_reason = "Packet loss due to network congestion"
                break

            # Simple routing: pick next hop towards destination
            neighbors = self.nodes[current].connections
            if destination in neighbors:
                # Direct connection
                latency = neighbors[destination]
                jitter = random.randint(-self.jitter_ms, self.jitter_ms)
                time.sleep(max(0.001, (latency + jitter) / 1000.0))  # Simulate delay
                current = destination
            else:
                # No direct path - drop packet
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
        """Simulate sending multiple packets and return statistics."""
        print(f"\nSimulating {num_packets} packets from {source} to {destination}...")
        print("-" * 50)

        for i in range(num_packets):
            packet = self.send_packet(source, destination)
            if (i + 1) % 20 == 0:
                print(f"  Progress: {i + 1}/{num_packets} packets sent")

        return self.get_statistics()

    def get_statistics(self):
        """Calculate and return network statistics."""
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
        """Display the network topology."""
        print("\n" + "=" * 50)
        print("  NETWORK TOPOLOGY")
        print("=" * 50)
        for name, node in self.nodes.items():
            print(f"\n  {name} ({node.node_type})")
            for conn, latency in node.connections.items():
                print(f"    └──> {conn} : {latency}ms latency")
        print("=" * 50)

    def print_statistics(self):
        """Display formatted statistics."""
        stats = self.get_statistics()
        if not stats:
            print("No packets sent yet.")
            return

        print("\n" + "=" * 50)
        print("  NETWORK TRAFFIC STATISTICS")
        print("=" * 50)
        print(f"  Total Packets Sent:    {stats['total_packets']}")
        print(f"  Packets Delivered:     {stats['delivered']} ({stats['delivery_rate']:.1f}%)")
        print(f"  Packets Dropped:       {stats['dropped']} ({stats['drop_rate']:.1f}%)")
        print(f"  Average Hops:          {stats['avg_hops']:.1f}")
        print(f"  Packet Loss Rate:      {self.packet_loss_rate * 100:.1f}%")
        print(f"  Jitter:                ±{self.jitter_ms}ms")
        print("=" * 50)


def demo():
    """Run a demonstration of the network simulator."""
    print("\n" + "=" * 60)
    print("  NETWORK TRAFFIC SIMULATOR")
    print("  Simulating Enterprise Network (10 Departments)")
    print("=" * 60)

    # Create simulator with 5% packet loss
    sim = NetworkSimulator(packet_loss_rate=0.05, jitter_ms=5)

    # Add nodes representing the capstone project topology
    sim.add_node("Router-Main", "router")
    sim.add_node("Switch-Floor1", "switch")
    sim.add_node("Switch-Floor2", "switch")
    sim.add_node("Dept-IT", "endpoint")
    sim.add_node("Dept-HR", "endpoint")
    sim.add_node("Dept-Sales", "endpoint")
    sim.add_node("Dept-Finance", "endpoint")
    sim.add_node("Dept-Marketing", "endpoint")

    # Create links (simulating the two-story building)
    sim.add_link("Router-Main", "Switch-Floor1", 2)
    sim.add_link("Router-Main", "Switch-Floor2", 2)
    sim.add_link("Switch-Floor1", "Dept-IT", 5)
    sim.add_link("Switch-Floor1", "Dept-HR", 5)
    sim.add_link("Switch-Floor1", "Dept-Sales", 5)
    sim.add_link("Switch-Floor2", "Dept-Finance", 5)
    sim.add_link("Switch-Floor2", "Dept-Marketing", 5)

    # Display topology
    sim.print_topology()

    # Simulate traffic
    sim.simulate_traffic("Dept-IT", "Dept-Finance", num_packets=100)
    sim.print_statistics()

    # Show some dropped packets for analysis
    dropped = [p for p in sim.packets if p.dropped][:3]
    if dropped:
        print("\n  Sample Dropped Packets (for troubleshooting):")
        for p in dropped:
            print(f"    {p} — Reason: {p.drop_reason}")

    print("\n" + "=" * 60)


if __name__ == "__main__":
    demo()
