
import networkx as nx


def build_network():
    """Build the abstract network used by the simulation."""

    network = nx.DiGraph()

    nodes = [
        ("attacker", {"kind": "agent"}),
        ("internet", {"kind": "network"}),
        ("web_server", {"kind": "server"}),
        ("internal_server", {"kind": "server", "sensor": "Sensor A"}),
        ("server_b", {"kind": "server", "sensor": "Sensor B"}),
        ("database", {"kind": "target"}),
    ]

    network.add_nodes_from(nodes)

    edges = [
        ("attacker", "internet"),
        ("internet", "web_server"),
        ("web_server", "internal_server"),
        ("web_server", "server_b"),
        ("internal_server", "database"),
        ("server_b", "database"),
    ]

    network.add_edges_from(edges)

    return network


if __name__ == "__main__":
    graph = build_network()

    print("Network created successfully!")
    print(f"Number of nodes: {graph.number_of_nodes()}")
    print(f"Number of edges: {graph.number_of_edges()}")
    print("Nodes:", list(graph.nodes))
