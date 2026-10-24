


import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

input_file = Path("outputs/unseen_scenario_evaluation/results.csv")
output_dir = Path("outputs/unseen_scenario_evaluation/plots")
output_dir.mkdir(parents=True, exist_ok=True)

df = pd.read_csv(input_file)

# Average results across the three random seeds.
summary = (
    df.groupby(["scenario", "policy"], as_index=False)
    .mean(numeric_only=True)
)

# 1. Success-rate comparison.
success = summary.pivot(
    index="scenario",
    columns="policy",
    values="success_rate",
)

ax = success.plot(kind="bar", figsize=(10, 6))
ax.set_title("Success Rate by Test Scenario")
ax.set_xlabel("Test Scenario")
ax.set_ylabel("Success Rate (%)")
ax.set_ylim(0, 100)
ax.legend(title="Policy")
plt.xticks(rotation=20, ha="right")
plt.tight_layout()
plt.savefig(output_dir / "success_rate.png", dpi=200)
plt.close()

# 2. Average-reward comparison.
reward = summary.pivot(
    index="scenario",
    columns="policy",
    values="average_reward",
)

ax = reward.plot(kind="bar", figsize=(10, 6))
ax.set_title("Average Reward by Test Scenario")
ax.set_xlabel("Test Scenario")
ax.set_ylabel("Average Reward")
ax.legend(title="Policy")
plt.xticks(rotation=20, ha="right")
plt.tight_layout()
plt.savefig(output_dir / "average_reward.png", dpi=200)
plt.close()

print(f"Charts saved to: {output_dir}")
print(" - success_rate.png")
print(" - average_reward.png")



# 3. Detection-count comparison.
detection = summary.pivot(
    index="scenario",
    columns="policy",
    values="detection_count",
)

ax = detection.plot(kind="bar", figsize=(10, 6))
ax.set_title("Detection Count by Test Scenario")
ax.set_xlabel("Test Scenario")
ax.set_ylabel("Total Detection Events")
ax.legend(title="Policy")
plt.xticks(rotation=20, ha="right")
plt.tight_layout()
plt.savefig(output_dir / "detection_count.png", dpi=200)
plt.close()

# 4. Blocked-termination comparison.
blocked = summary.pivot(
    index="scenario",
    columns="policy",
    values="blocked_termination_rate",
)

ax = blocked.plot(kind="bar", figsize=(10, 6))
ax.set_title("Blocked Termination Rate by Test Scenario")
ax.set_xlabel("Test Scenario")
ax.set_ylabel("Blocked Termination Rate (%)")
ax.legend(title="Policy")
plt.xticks(rotation=20, ha="right")
plt.tight_layout()
plt.savefig(output_dir / "blocked_termination.png", dpi=200)
plt.close()

print(" - detection_count.png")
print(" - blocked_termination.png")
