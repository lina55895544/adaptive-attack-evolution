
import unittest

from src.network_model import build_network, TOPOLOGY_V2, TOPOLOGY_V3, topology_edges


class TestNetworkModel(unittest.TestCase):

    def test_network_has_expected_nodes(self):
        graph = build_network()

        self.assertEqual(graph.number_of_nodes(), 6)

    def test_network_has_expected_edges(self):
        graph = build_network()

        self.assertEqual(graph.number_of_edges(), 6)

    def test_network_has_two_server_branches(self):
        graph = build_network()

        self.assertIn(("web_server", "internal_server"), graph.edges)
        self.assertIn(("web_server", "server_b"), graph.edges)

    def test_both_servers_connect_to_database(self):
        graph = build_network()

        self.assertIn(("internal_server", "database"), graph.edges)
        self.assertIn(("server_b", "database"), graph.edges)

    def test_network_is_directed(self):
        graph = build_network()

        self.assertTrue(graph.is_directed())

    def test_v2_has_nine_nodes_and_directed_minimal_paths(self):
        graph = build_network(TOPOLOGY_V2)
        self.assertEqual(graph.number_of_nodes(), 9)
        self.assertEqual(graph.number_of_edges(), 10)
        self.assertTrue(graph.is_directed())
        self.assertEqual(set(graph.successors("internet")), {"web_server", "mail_server"})
        self.assertFalse(graph.has_edge("database", "file_server"))
        self.assertEqual(set(graph.successors("application_server")),
                         {"internal_server", "file_server"})

    def test_v3_adds_five_edges_without_changing_v1_or_v2(self):
        v1 = build_network()
        v2 = build_network(TOPOLOGY_V2)
        v3 = build_network(TOPOLOGY_V3)
        self.assertEqual(v1.number_of_edges(), 6)
        self.assertEqual(v2.number_of_edges(), 10)
        self.assertEqual(v3.number_of_nodes(), 9)
        self.assertEqual(v3.number_of_edges(), 15)
        self.assertEqual(set(v2.edges).issubset(set(v3.edges)), True)
        self.assertEqual(set(v3.edges) - set(v2.edges), {
            ("web_server", "internal_server"), ("mail_server", "file_server"),
            ("authentication_server", "internal_server"),
            ("application_server", "database"), ("internal_server", "file_server"),
        })
        self.assertEqual(v3.nodes["database"]["sensor"], "Sensor C")

    def test_v3_is_dag_with_fifteen_simple_attacker_to_database_paths(self):
        import networkx as nx
        graph = build_network(TOPOLOGY_V3)
        self.assertTrue(nx.is_directed_acyclic_graph(graph))
        paths = list(nx.all_simple_paths(graph, "attacker", "database"))
        self.assertEqual(len(paths), 15)


if __name__ == "__main__":
    unittest.main()
