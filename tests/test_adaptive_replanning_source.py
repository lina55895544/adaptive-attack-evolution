"""The saved adaptive-replanning experiment remains replayable and synchronized."""

import json
from pathlib import Path

from webui.network_map import render_map
from webui.replay_inspector import decision_evidence
from webui.runs import map_view
from webui.sources import load_source, source_options
from webui.timeline_graph import build_timeline_lanes


def test_seed_123_adaptive_trace_drives_source_timeline_map_and_inspector():
    source = next(option for option in source_options()
                  if option["kind"] == "adaptive_recorded"
                  and ":123:a_strong_b_weak" in option["key"])
    folder = Path(source["folder"])
    raw_events = json.loads((folder / "events.json").read_text(encoding="utf-8"))
    loaded = load_source(source)
    assert loaded["events"] == raw_events
    assert loaded["config"]["seed"] == 123
    assert loaded["config"]["adaptive_replanning"] is True

    blocked = next(event for event in raw_events
                   if event.get("attempt") == 1
                   and event.get("event_type") == "defense_responded"
                   and event.get("outcome") == "BLOCKED"
                   and event.get("from_node") == "file_server"
                   and event.get("requested_node") == "internal_server")
    replan = next(event for event in raw_events
                  if event.get("decision_id") == blocked["decision_id"]
                  and event.get("event_type") == "route_replanned")
    next_decision = next(event for event in raw_events
                         if event.get("attempt") == 1
                         and event.get("event_type") == "decision_made"
                         and event.get("event_index") > replan["event_index"])
    assert next_decision["from_node"] == "file_server"
    assert next_decision["to_node"] == "database"

    lane = next(row for row in build_timeline_lanes(loaded["events"], 1)
                if row["attempt"] == 1)
    blocked_group = next(group for group in lane["groups"]
                         if group["role"] == "decision"
                         and group["from"] == "file_server"
                         and group["to"] == "internal_server")
    assert blocked_group["kind"] == "blocked"
    assert blocked_group["i"] == replan["event_index"]
    assert blocked_group["replanned_route"] == ["file_server", "database"]
    assert blocked_group["replan_cause"] == "temporary_block_avoidance"

    view = map_view(loaded["events"], 1, replan["event_index"])
    assert view["selected_edge"] == ("file_server", "internal_server")
    assert view["selected_kind"] == "BLOCKED"
    assert view["planned_route"] == ["file_server", "database"]
    markup = render_map(
        topology_id="aae_v3_r2", route=view["route"],
        blocked_at=view["blocked_at"], selected_edge=view["selected_edge"],
        selected_kind=view["selected_kind"], current=view["current"],
        planned_route=view["planned_route"],
    )
    assert 'id="e-file_server-internal_server"' in markup
    assert 'id="e-file_server-database"' in markup
    assert 'class="edge blocked selected"' in markup
    assert 'class="edge inactive replanned"' in markup
    assert "REPLANNED ROUTE" in markup

    evidence = decision_evidence(loaded["events"], replan)
    assert evidence["blocked"] is True
    assert evidence["position"] == "File Server"
    assert evidence["learning"].startswith("Q ")
    assert evidence["replanned_route"] == "File Server → Database"
    assert evidence["replan_cause"] == "temporary_block_avoidance"
    assert evidence["next_action"] == "File Server → Database"
    assert evidence["next_detail"].startswith("Replanned route: File Server → Database")


def test_timeline_frontend_has_a_selectable_replan_marker_and_legend():
    component = (Path("webui/components/timeline/index.html")
                 .read_text(encoding="utf-8"))
    assert "class=\"replan-select\"" in component
    assert "symbol replan" in component
    assert ">Replan</span>" in component
