"""The map's moving signal follows the selected edge and the legend is always shown."""

import re
from xml.etree import ElementTree

from src.network_model import TOPOLOGY_V1, TOPOLOGY_V2, build_network
from webui.network_map import LABEL_OFFSETS, layout, node_label, render_map


def _edge_id(source, target):
    return f"e-{source}-{target}"


def test_signal_dot_follows_the_selected_edge():
    html = render_map(scenario="a_strong_b_weak", route=["attacker", "internet"],
                      selected_edge=("attacker", "internet"), selected_kind="NOT_DETECTED")

    assert f'id="{_edge_id("attacker", "internet")}"' in html
    assert f'<mpath href="#{_edge_id("attacker", "internet")}"/>' in html


def test_no_signal_dot_for_a_blocked_selection():
    html = render_map(scenario="a_strong_b_weak", route=["attacker", "internet"],
                      blocked_at="web_server", selected_edge=("internet", "web_server"),
                      selected_kind="BLOCKED")

    assert 'class="signal"' not in html


def test_legend_explains_the_colours_on_every_map():
    html = render_map(scenario="a_strong_b_weak", route=[])

    assert 'aria-label="Map legend"' in html
    assert "Blocked by the defense" in html
    assert re.search(r'<svg[^>]*role="img"', html)
    assert "Tie-break (not learned)" in html


def test_every_topology_entity_is_circular_and_edges_are_real_directed_edges():
    for topology in (TOPOLOGY_V1, TOPOLOGY_V2):
        graph = build_network(topology)
        markup = render_map(topology_id=topology)
        node_names = set(re.findall(r'data-node="([^"]+)"', markup))
        edge_pairs = set(re.findall(r'data-from="([^"]+)" data-to="([^"]+)"', markup))
        assert node_names == set(graph.nodes)
        assert edge_pairs == set(graph.edges)
        assert markup.count('class="body"') == graph.number_of_nodes()
        assert not re.search(r'<g class="node[^>]*>\s*<rect', markup)
        svg = re.search(r'<svg[\s\S]*?</svg>', markup).group(0)
        ElementTree.fromstring(svg)


def test_topology_labels_fit_canvas_without_overlapping_each_other():
    for topology in (TOPOLOGY_V1, TOPOLOGY_V2):
        graph = build_network(topology)
        positions, height, _ = layout(graph)
        labels = []
        for node in graph.nodes:
            x, y = positions[node]
            dx, dy = LABEL_OFFSETS[node]
            label = node_label(node)
            label_x, label_y = x + dx, y + dy
            label_width = max(38, len(label) * 6.8)
            assert label_x - label_width / 2 >= 0
            assert label_x + label_width / 2 <= graph.graph["layout_width"]
            assert 8 <= label_y <= height - 8
            labels.append((node, label_x, label_y, label_width))

        for index, first in enumerate(labels):
            for second in labels[index + 1:]:
                x_overlap = abs(first[1] - second[1]) < (first[3] + second[3]) / 2
                y_overlap = abs(first[2] - second[2]) < 16
                assert not (x_overlap and y_overlap), f"{first[0]} overlaps {second[0]}"


def test_blocked_destination_is_marked_with_a_yellow_x_not_as_entered():
    markup = render_map(route=["attacker", "internet", "web_server"],
                        blocked_at="internal_server", current="web_server")

    assert 'data-node="internal_server"' in markup
    assert "blocked_target shape-server" in markup
    assert 'class="blocked-marker"' in markup
    assert 'class="blocked-x"' in markup
    assert 'data-from="web_server" data-to="internal_server"' in markup


def test_a_blocked_retry_does_not_erase_a_prior_successful_entry():
    markup = render_map(route=["attacker", "internet", "web_server", "internal_server"],
                        blocked_at="internal_server", current="web_server")

    assert 'class="node blocked_target visited shape-server"' in markup
    assert "Previously entered; this transition was blocked" in markup


def test_pending_decision_highlights_only_its_real_edge():
    markup = render_map(route=["attacker"], current="attacker",
                        selected_edge=("attacker", "internet"), selected_kind="PENDING")

    assert re.search(
        r'<path class="edge inactive selected pending"[^>]*data-from="attacker" data-to="internet"',
        markup,
    )
    assert 'class="blocked-marker"' not in markup
