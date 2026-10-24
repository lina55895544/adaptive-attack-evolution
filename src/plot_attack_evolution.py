
import csv
from pathlib import Path

import matplotlib.pyplot as plt


input_path = Path("outputs/attack_evolution/attempt_log.csv")
output_dir = Path("outputs/attack_evolution")
output_dir.mkdir(parents=True, exist_ok=True)

if not input_path.exists():
    raise FileNotFoundError(f"Results file not found: {input_path}")

with input_path.open("r", newline="", encoding="utf-8") as file:
    rows = list(csv.DictReader(file))

# Keep the route-choice event for each attempt.
route_rows = [
    row for row in rows
    if row["from_node"] == "web_server"
]

if not route_rows:
    raise ValueError("No route-choice records found in the CSV.")

attempts = [int(row["attempt"]) for row in route_rows]
routes = [row["to_node"] for row in route_rows]
outcomes = [row["outcome"] for row in route_rows]
q_values = [
    float(row["selected_q_before"])
    if row["selected_q_before"] else 0.0
    for row in route_rows
]

# Chart 1: route choices across attempts.
plt.figure(figsize=(10, 5))
route_y = [
    1 if route == "server_b" else 0
    for route in routes
]
plt.step(attempts, route_y, where="mid", marker="o")
plt.yticks([0, 1], ["internal_server", "server_b"])
plt.xticks(attempts)
plt.xlabel("Attempt")
plt.ylabel("Selected route")
plt.title("Route Selection Across Attempts")
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(output_dir / "route_selection.png", dpi=150)
plt.close()

# Chart 2: Q value of the route selected before each attempt.
plt.figure(figsize=(10, 5))
plt.plot(attempts, q_values, marker="o")
plt.xticks(attempts)
plt.xlabel("Attempt")
plt.ylabel("Selected route Q value before decision")
plt.title("Selected Route Q Value Across Attempts")
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(output_dir / "selected_q_values.png", dpi=150)
plt.close()

# Chart 3: defense outcome for each route choice.
outcome_codes = {
    "BLOCKED": 0,
    "DETECTED": 1,
    "NOT_DETECTED": 2,
}
plt.figure(figsize=(10, 5))
plt.scatter(
    attempts,
    [outcome_codes.get(outcome, -1) for outcome in outcomes],
)
plt.yticks(
    [0, 1, 2],
    ["BLOCKED", "DETECTED", "NOT_DETECTED"],
)
plt.xticks(attempts)
plt.xlabel("Attempt")
plt.ylabel("Defense outcome")
plt.title("Defense Outcome Across Attempts")
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(output_dir / "defense_outcomes.png", dpi=150)
plt.close()

print("Charts created:")
print(output_dir / "route_selection.png")
print(output_dir / "selected_q_values.png")
print(output_dir / "defense_outcomes.png")
