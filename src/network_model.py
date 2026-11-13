
import hashlib
import json

import networkx as nx


TOPOLOGY_V1 = "aae_v1"
TOPOLOGY_V2 = "aae_v2"
TOPOLOGY_V3 = "aae_v3"
TOPOLOGY_V3_R2 = "aae_v3_r2"
TOPOLOGY_V3_FAMILY = (TOPOLOGY_V3, TOPOLOGY_V3_R2)
TOPOLOGY_IDS = (TOPOLOGY_V1, TOPOLOGY_V2, *TOPOLOGY_V3_FAMILY)


def _fingerprint_graph(graph):
    payload = {
        "topology_id": graph.graph["topology_id"],
        "nodes": sorted((name, dict(attrs)) for name, attrs in graph.nodes(data=True)),
        "directed_edges": sorted(graph.edges),
    }
    encoded = json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()


def topology_fingerprint(topology_id):
    """Deterministic SHA-256 over a topology's node metadata and directed edges."""
    return build_network(topology_id).graph["topology_fingerprint"]


def topology_edges(topology_id=TOPOLOGY_V1):
    """Return the directed edges belonging to a versioned simulation graph."""
    if topology_id == TOPOLOGY_V1:
        return [
            ("attacker", "internet"), ("internet", "web_server"),
            ("web_server", "internal_server"), ("web_server", "server_b"),
            ("internal_server", "database"), ("server_b", "database"),
        ]
    if topology_id == TOPOLOGY_V2:
        return [
            ("attacker", "internet"),
            ("internet", "web_server"), ("internet", "mail_server"),
            ("web_server", "authentication_server"),
            ("mail_server", "authentication_server"),
            ("authentication_server", "application_server"),
            ("application_server", "internal_server"),
            ("application_server", "file_server"),
            ("internal_server", "database"), ("file_server", "database"),
        ]
    if topology_id == TOPOLOGY_V3:
        return [
            ("attacker", "internet"),
            ("internet", "web_server"), ("internet", "mail_server"),
            ("web_server", "authentication_server"),
            ("mail_server", "authentication_server"),
            ("authentication_server", "application_server"),
            ("application_server", "internal_server"),
            ("application_server", "file_server"),
            ("internal_server", "database"), ("file_server", "database"),
            ("web_server", "internal_server"),
            ("mail_server", "file_server"),
            ("authentication_server", "internal_server"),
            ("application_server", "database"),
            ("internal_server", "file_server"),
        ]
    if topology_id == TOPOLOGY_V3_R2:
        # Approved cyclic topology revision. Edges represent attacker movement,
        # including the independently traversable return directions.
        return [
            ("attacker", "internet"),
            ("internet", "web_server"), ("internet", "mail_server"),
            ("web_server", "authentication_server"),
            ("mail_server", "authentication_server"),
            ("authentication_server", "application_server"),
            ("application_server", "internal_server"),
            ("application_server", "file_server"),
            ("internal_server", "database"), ("file_server", "database"),
            ("mail_server", "file_server"),
            ("authentication_server", "internal_server"),
            ("application_server", "database"),
            ("internal_server", "file_server"),
            ("web_server", "mail_server"),
            ("web_server", "application_server"),
            ("authentication_server", "mail_server"),
            ("file_server", "mail_server"),
            ("authentication_server", "file_server"),
            ("file_server", "authentication_server"),
            ("internal_server", "authentication_server"),
            ("internal_server", "application_server"),
            ("file_server", "application_server"),
            ("file_server", "internal_server"),
        ]
    raise ValueError(f"Unknown topology: {topology_id}")


def build_network(topology_id=TOPOLOGY_V1):
    """Build a versioned directed graph used by the simulation engine."""

    network = nx.DiGraph()

    if topology_id == TOPOLOGY_V1:
        nodes = [
            ("attacker", {"kind": "agent"}),
            ("internet", {"kind": "network"}),
            ("web_server", {"kind": "server"}),
            ("internal_server", {"kind": "server", "sensor": "Sensor A"}),
            ("server_b", {"kind": "server", "sensor": "Sensor B"}),
            ("database", {"kind": "target"}),
        ]
    elif topology_id in (TOPOLOGY_V2, TOPOLOGY_V3, TOPOLOGY_V3_R2):
        nodes = [
            ("attacker", {"kind": "agent"}),
            ("internet", {"kind": "network"}),
            ("web_server", {"kind": "server", "sensor": "Sensor A"}),
            ("internal_server", {"kind": "server", "sensor": "Sensor A"}),
            ("file_server", {"kind": "server", "sensor": "Sensor B"}),
            ("authentication_server", {"kind": "server"}),
            ("application_server", {"kind": "server"}),
            ("mail_server", {"kind": "server", "sensor": "Sensor B"}),
            ("database", {"kind": "target", **({"sensor": "Sensor C"} if topology_id in TOPOLOGY_V3_FAMILY else {})}),
        ]
    else:
        raise ValueError(f"Unknown topology: {topology_id}")

    network.add_nodes_from(nodes)

    network.graph["topology_id"] = topology_id
    network.add_edges_from(topology_edges(topology_id))
    network.graph["topology_fingerprint"] = _fingerprint_graph(network)

    return network


if __name__ == "__main__":
    graph = build_network()

    print("Network created successfully!")
    print(f"Number of nodes: {graph.number_of_nodes()}")
    print(f"Number of edges: {graph.number_of_edges()}")
    print("Nodes:", list(graph.nodes))
