
import unittest

from src.network_model import build_network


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


if __name__ == "__main__":
    unittest.main()
