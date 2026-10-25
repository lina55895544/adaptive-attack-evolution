


import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # headless: plots are written to files

import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch


EVENT_LOG = Path("outputs/training_1000/event_log.json")
OUTPUT_DIR = Path("outputs/attack_timeline")


def main():
    if not EVENT_LOG.exists():
        raise FileNotFoundError(
            f"Event log not found: {EVENT_LOG}"
        )

    with EVENT_LOG.open("r", encoding="utf-8") as file:
        events = json.load(file)

    if not events:
        raise ValueError("The event log contains no events.")

    # Select the first episode that has recorded events.
    first_episode = events[0]["episode"]
    episode_events = [
        event for event in events
        if event["episode"] == first_episode
    ]

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    fig, ax = plt.subplots(figsize=(14, 5))
    ax.set_xlim(0, len(episode_events) + 1)
    ax.set_ylim(0, 5)
    ax.axis("off")

    for index, event in enumerate(episode_events, start=1):
        source = event.get("from_node", "?")
        target = event.get("to_node", "?")
        outcome = event.get("outcome", "?")
        reward = event.get("reward", "?")
        sensor = event.get("sensor_id") or "No sensor"
        allowed = event.get("transition_allowed", "?")

        box_text = (
            f"Step {event.get('step', index)}\n"
            f"{source} → {target}\n"
            f"Defense: {outcome}\n"
            f"Sensor: {sensor}\n"
            f"Allowed: {allowed}\n"
            f"Reward: {reward}"
        )

        box = FancyBboxPatch(
            (index - 0.42, 1.55),
            0.84,
            2.1,
            boxstyle="round,pad=0.04",
            linewidth=1.2,
            facecolor="white",
            edgecolor="black",
        )
        ax.add_patch(box)

        ax.text(
            index,
            2.6,
            box_text,
            ha="center",
            va="center",
            fontsize=8,
            wrap=True,
        )

        if index < len(episode_events):
            ax.annotate(
                "",
                xy=(index + 0.55, 2.6),
                xytext=(index + 0.43, 2.6),
                arrowprops={"arrowstyle": "->", "lw": 1.4},
            )

    ax.text(
        0.5,
        4.35,
        f"Attack Timeline — Episode {first_episode}",
        fontsize=15,
        weight="bold",
    )
    ax.text(
        0.5,
        0.65,
        "Action → Defense feedback → Updated state → Next action",
        fontsize=11,
    )

    fig.tight_layout()
    output_file = OUTPUT_DIR / "attack_timeline.png"
    fig.savefig(output_file, dpi=200, bbox_inches="tight")
    plt.close(fig)

    print(f"Timeline saved to: {output_file}")


if __name__ == "__main__":
    main()
