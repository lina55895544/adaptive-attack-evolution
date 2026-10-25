"""The map's moving signal follows the selected edge and the legend is always shown."""

import re

from webui.network_map import render_map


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
