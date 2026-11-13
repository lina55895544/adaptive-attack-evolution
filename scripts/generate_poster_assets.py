"""Build curated poster figures and evidence extracts from saved AAE results.

This script reads existing adaptive replanning output and the versioned topology.
It never runs or modifies an experiment. Run from the repository root:

    python scripts/generate_poster_assets.py
"""

import csv
import json
import sys
from collections import Counter
from pathlib import Path

import matplotlib.pyplot as plt
import networkx as nx
import pandas as pd
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src.network_model import TOPOLOGY_V3_R2, build_network


SOURCE = ROOT / "outputs/experiments_aae_adaptive_replanning_v1"
ASSETS = ROOT / "poster_assets"
FIGURES = ASSETS / "figures"
DATA = ASSETS / "data"
CAPTIONS = ASSETS / "captions"
SEEDS = (7, 42, 99, 123, 2026)
ARMS = (
    "q_learning_original", "adaptive_replanning_full", "adaptive_rule_only",
    "adaptive_feedback_ablation", "random", "fixed",
)
LABELS = {
    "q_learning_original": "Original Q-learning",
    "adaptive_replanning_full": "Adaptive replanning",
    "adaptive_rule_only": "Rule-only avoidance",
    "adaptive_feedback_ablation": "Feedback ablation",
    "random": "Random",
    "fixed": "Fixed",
}
COLORS = {
    "q_learning_original": "#3B5BDB",
    "adaptive_replanning_full": "#087E98",
    "adaptive_rule_only": "#6953B8",
    "adaptive_feedback_ablation": "#A64C91",
    "random": "#66758A",
    "fixed": "#16734F",
}
plt.rcParams.update({
    "font.family": "DejaVu Sans", "font.size": 10,
    "axes.titlesize": 15, "axes.labelsize": 11,
    "figure.facecolor": "white", "axes.facecolor": "white",
    "savefig.facecolor": "white", "svg.fonttype": "none",
})


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def save_figure(fig, stem):
    fig.savefig(FIGURES / f"{stem}.png", dpi=320, bbox_inches="tight")
    fig.savefig(FIGURES / f"{stem}.svg", bbox_inches="tight")
    plt.close(fig)


def prepare_evidence():
    FIGURES.mkdir(parents=True, exist_ok=True)
    DATA.mkdir(parents=True, exist_ok=True)
    CAPTIONS.mkdir(parents=True, exist_ok=True)
    source_summary = SOURCE / "comparison_summary.csv"
    if not source_summary.is_file():
        raise FileNotFoundError(f"Saved experiment summary missing: {source_summary}")
    frame = pd.read_csv(source_summary)
    frame.to_csv(DATA / "adaptive_comparison_summary.csv", index=False)
    rows = []
    for arm in ARMS:
        subset = frame[frame.model_variant == arm]
        n = int(subset.attempts.sum())
        rows.append({
            "model_variant": arm, "policy": LABELS[arm], "attempts": n,
            "successes": int(subset.successes.sum()),
            "success_rate": float(subset.successes.sum() / n) if n else None,
            "mean_reward": float((subset.mean_reward * subset.attempts).sum() / n) if n else None,
            "mean_decisions": float((subset.mean_decisions * subset.attempts).sum() / n) if n else None,
            "blocked_transitions": int(subset.blocked_transitions.sum()),
            "capped_attempts": int(subset.capped_attempts.sum()),
            "seeds": int(subset.seed.nunique()),
        })
    aggregate = pd.DataFrame(rows)
    aggregate.to_csv(DATA / "adaptive_comparison_by_policy.csv", index=False)

    run_dir = SOURCE / "seed_123/a_strong_b_weak/adaptive_replanning_full"
    events = read_json(run_dir / "events.json")
    attempt = [event for event in events if event.get("attempt") == 1]
    event_types = {"route_replanned", "action_selected", "decision_made",
                   "defense_responded", "feedback_observed", "q_updated",
                   "attempt_terminated", "attempt_end"}
    evidence = [event for event in attempt if event.get("event_type") in event_types]
    (DATA / "seed123_attempt1_event_evidence.json").write_text(
        json.dumps(evidence, ensure_ascii=False, indent=2), encoding="utf-8",
    )
    return frame, aggregate, evidence, run_dir


def fig_cycle():
    labels = ["ATTACK", "DEFENSE\nRESPONSE", "OBSERVE", "ANALYZE", "LEARN", "STRATEGY\nEVOLVES", "NEW PATH"]
    colors = ["#355FC4", "#B9364C", "#087E98", "#43536B", "#925700", "#6953B8", "#16734F"]
    fig, ax = plt.subplots(figsize=(13.5, 3.2))
    ax.set(xlim=(0, 13.5), ylim=(0, 3.1)); ax.axis("off")
    xs = [0.95, 2.85, 4.75, 6.65, 8.55, 10.45, 12.35]
    for i, (x, label, color) in enumerate(zip(xs, labels, colors)):
        patch = FancyBboxPatch((x-.72, 1.2), 1.44, .82,
                               boxstyle="round,pad=0.12,rounding_size=0.12",
                               facecolor=color, edgecolor=color, linewidth=1.2)
        ax.add_patch(patch)
        ax.text(x, 1.61, label, color="white", ha="center", va="center", weight="bold", fontsize=9)
        if i < len(xs)-1:
            ax.add_patch(FancyArrowPatch((x+.78,1.61),(xs[i+1]-.8,1.61),
                                         arrowstyle="-|>", mutation_scale=13,
                                         color="#66758A", linewidth=1.5))
    ax.add_patch(FancyArrowPatch((12.3,1.0),(1.05,1.0),connectionstyle="arc3,rad=-.40",
                                 arrowstyle="-|>", mutation_scale=14,color="#66758A",linewidth=1.5))
    ax.text(6.7,.08,"Continue until database reached, dead end, or decision limit",ha="center",color="#43536B")
    ax.set_title("Implemented AAE adaptive cycle", loc="left", weight="bold", color="#17243A", pad=10)
    save_figure(fig,"fig01_adaptive_cycle")


def fig_topology():
    graph = build_network(TOPOLOGY_V3_R2)
    pos = {
        "attacker": (0, 1), "internet": (1.3, 1), "web_server": (2.7, 1.8),
        "mail_server": (2.7, .2), "authentication_server": (4.2, .2),
        "internal_server": (5.8, 1.8), "application_server": (5.8, .2),
        "file_server": (7.4, .2), "database": (9, 1),
    }
    fig, ax = plt.subplots(figsize=(12.5,5.2))
    nx.draw_networkx_edges(graph,pos,ax=ax,arrows=True,arrowsize=13,width=1.0,
                           edge_color="#A4B0C0",connectionstyle="arc3,rad=0.06",
                           min_source_margin=20,min_target_margin=20)
    sensors={n for n,d in graph.nodes(data=True) if d.get("sensor")}
    node_colors=["#B9364C" if n in sensors else "#087E98" if n=="database" else "#355FC4" if n=="attacker" else "#E7EDF6" for n in graph]
    nx.draw_networkx_nodes(graph,pos,ax=ax,node_size=2450,node_color=node_colors,edgecolors="#40516A",linewidths=1.2)
    labels={n:n.replace("_","\n") for n in graph}
    label_colors={n:"#FFFFFF" if n in sensors else "#17243A" for n in graph}
    for node,(x,y) in pos.items():
        ax.text(x,y,labels[node],ha="center",va="center",fontsize=7,
                color=label_colors[node],fontweight="bold",linespacing=.9,zorder=4)
    for node in sensors:
        x,y=pos[node]; ax.text(x,y-.40,graph.nodes[node]["sensor"],ha="center",fontsize=8,color="#8E2D42",weight="bold")
    ax.text(0,2.3,"Blue: simulated entry",fontsize=9,color="#355FC4")
    ax.text(2.35,2.3,"Red: sensor on destination node",fontsize=9,color="#8E2D42")
    ax.text(7.15,2.3,"Teal: target",fontsize=9,color="#087E98")
    ax.set_title("Directed attack graph · aae_v3_r2",loc="left",weight="bold",color="#17243A")
    ax.text(0,-.55,"Edge set from src.network_model; arrow direction is simulated movement. Sensor C on Database is disabled in the cited experiment.",fontsize=9,color="#43536B")
    ax.margins(.10); ax.axis("off")
    save_figure(fig,"fig02_v3_r2_topology")


def fig_trace(evidence):
    selected=[]
    for e in evidence:
        if e.get("event_type")=="defense_responded":
            selected.append((int(e["step"] if "step" in e else e["decision_count"]),e))
    responses=sorted(selected)
    fig, ax=plt.subplots(figsize=(12.5,5.0))
    path=["attacker"]
    for step,e in responses:
        if e.get("transition_allowed"):
            path.append(e.get("entered_node") or e.get("requested_node"))
    for i,node in enumerate(path):
        if i < len(path)-1:
            ax.annotate("",xy=(i+1,0),xytext=(i,0),
                        arrowprops={"arrowstyle":"-|>","lw":2.5,"color":"#087E98"})
        ax.scatter(i,0,s=520,c="#087E98" if node=="database" else "#355FC4",edgecolors="white",linewidths=1.5,zorder=3)
        ax.text(i,-.42,node.replace("_","\n"),ha="center",va="top",color="#17243A",fontsize=8,weight="bold",zorder=4)
    ax.scatter(3.45,1.0,s=440,c="#FCE8EC",edgecolors="#B9364C",linewidths=2,zorder=3)
    ax.text(3.45,1.0,"blocked\ntarget",ha="center",va="center",color="#8E2D42",fontsize=7,weight="bold",zorder=4)
    ax.annotate("",xy=(3.4,.68),xytext=(3.1,.3),
                arrowprops={"arrowstyle":"-|>","lw":2.6,"color":"#B9364C","linestyle":"--"})
    ax.text(3.0,1.7,"Blocked attempt: file_server → internal_server\nPosition stays at file_server",ha="center",color="#8E2D42",weight="bold",fontsize=9)
    ax.text(3.0,-1.02,"Replanned continuation: file_server → database\nCause: temporary block avoidance",ha="center",color="#087E98",weight="bold",fontsize=9)
    ax.set_xlim(-.65,4.65); ax.set_ylim(-1.55,2.05)
    ax.set_title("Saved trace · seed 123, attempt 1",loc="left",weight="bold",color="#17243A")
    ax.text(-.6,-1.16,"Source events: :23 action · :25 defense block · :27 Q update · :29 replan · :30 action · :36 attempt end",fontsize=8,color="#43536B")
    ax.axis("off"); save_figure(fig,"fig03_seed123_attempt1_trace")


def fig_q_update(evidence):
    event=next(e for e in evidence if e.get("event_type")=="q_updated" and e.get("action")=="internal_server")
    values=[event["q_before"],event["target"],event["q_after"]]
    names=["Q before","TD target","Q after"]
    colors=["#66758A","#925700","#355FC4"]
    fig,ax=plt.subplots(figsize=(8.5,4.4))
    bars=ax.bar(names,values,color=colors,width=.58)
    ax.set_ylabel("Q value"); ax.set_ylim(0,6.2); ax.grid(axis="y",alpha=.2)
    for bar,value in zip(bars,values): ax.text(bar.get_x()+bar.get_width()/2,value+.12,f"{value:.4f}",ha="center",weight="bold")
    ax.set_title("Recorded Q update after a blocked transition",loc="left",weight="bold",color="#17243A")
    ax.text(.02,.94,"file_server → internal_server · reward −5 · α = 0.1 · γ = 0.95\nQ rose because the bootstrapped target (5.45) exceeded its previous value (3.43).",transform=ax.transAxes,va="top",fontsize=9,color="#43536B")
    ax.spines[["top","right"]].set_visible(False)
    save_figure(fig,"fig04_seed123_q_update")


def fig_policy_comparison(aggregate):
    fig,ax=plt.subplots(figsize=(11.5,5.2))
    data=aggregate.iloc[::-1]
    y=range(len(data))
    bars=ax.barh(list(y),data.success_rate*100,color=[COLORS[x] for x in data.model_variant],height=.62)
    ax.set_yticks(list(y),[LABELS[x] for x in data.model_variant]); ax.set_xlim(0,112)
    ax.set_xlabel("Database reached (%) · 200 attempts per arm")
    ax.grid(axis="x",alpha=.2); ax.set_axisbelow(True)
    for bar, row in zip(bars,data.itertuples()):
        ax.text(bar.get_width()+1,bar.get_y()+bar.get_height()/2,
                f"{row.successes}/{row.attempts}  ·  blocks {row.blocked_transitions}",va="center",fontsize=9,color="#43536B")
    ax.set_title("Recorded outcomes across five seeds",loc="left",weight="bold",color="#17243A")
    ax.text(0,-.19,"One scenario (a_strong_b_weak), topology aae_v3_r2, Sensor C off. Most policies are at the success ceiling.",transform=ax.transAxes,fontsize=9,color="#43536B")
    ax.spines[["top","right","left"]].set_visible(False); ax.tick_params(axis="y",length=0)
    save_figure(fig,"fig05_policy_success_and_blocks")


def fig_seed_matrix(frame):
    table=frame.pivot(index="model_variant",columns="seed",values="success_rate").loc[list(ARMS),list(SEEDS)]
    fig,ax=plt.subplots(figsize=(8.8,5.0))
    im=ax.imshow(table.values*100,cmap="Blues",vmin=50,vmax=100,aspect="auto")
    ax.set_xticks(range(len(SEEDS)),SEEDS); ax.set_yticks(range(len(ARMS)),[LABELS[a] for a in ARMS])
    for i in range(table.shape[0]):
        for j in range(table.shape[1]): ax.text(j,i,f"{table.iloc[i,j]*100:.0f}%",ha="center",va="center",color="#17243A",weight="bold")
    ax.set_xlabel("Experiment seed · 40 attempts per cell")
    ax.set_title("Success rate by saved seed and policy",loc="left",weight="bold",color="#17243A")
    fig.colorbar(im,ax=ax,label="Database reached (%)",shrink=.78)
    save_figure(fig,"fig06_success_by_seed")


def main():
    frame,aggregate,evidence,run_dir=prepare_evidence()
    fig_cycle(); fig_topology(); fig_trace(evidence); fig_q_update(evidence)
    fig_policy_comparison(aggregate); fig_seed_matrix(frame)
    print(f"Created 6 figure pairs from saved experiment: {SOURCE}")
    print(f"Curated attempt evidence: {DATA / 'seed123_attempt1_event_evidence.json'}")
    print(f"Source run: {run_dir}")


if __name__ == "__main__":
    main()
