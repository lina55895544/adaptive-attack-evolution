
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

results = pd.read_csv("outputs/evaluation/evaluation_results.csv")

output_dir = Path("outputs/evaluation")
output_dir.mkdir(parents=True, exist_ok=True)

success_data = results.pivot(
    index="scenario",
    columns="policy",
    values="success_rate"
)

success_data = success_data[
    ["Random", "Fixed", "Q-learning"]
]

success_data = success_data.rename(index={
    "a_very_strong": "Sensor A Strong",
    "b_very_strong": "Sensor B Strong",
    "weak_both": "Both Sensors Weak",
    "tightening": "Adaptive Defense",
})

success_data.plot(
    kind="bar",
    figsize=(11, 6)
)

plt.title("Attack Success Rate by Strategy and Scenario")
plt.xlabel("Testing Scenario")
plt.ylabel("Success Rate (%)")
plt.ylim(0, 105)
plt.xticks(rotation=15)
plt.legend(title="Strategy")
plt.tight_layout()

plt.savefig(
    output_dir / "success_rate_comparison.png",
    dpi=300
)

plt.close()

print("Success rate graph saved successfully!")



reward_data = results.pivot(
    index="scenario",
    columns="policy",
    values="average_reward"
)

reward_data = reward_data[
    ["Random", "Fixed", "Q-learning"]
]

reward_data = reward_data.rename(index={
    "a_very_strong": "Sensor A Strong",
    "b_very_strong": "Sensor B Strong",
    "weak_both": "Both Sensors Weak",
    "tightening": "Adaptive Defense",
})

reward_data.plot(
    kind="bar",
    figsize=(11, 6)
)

plt.title("Average Reward by Strategy and Scenario")
plt.xlabel("Testing Scenario")
plt.ylabel("Average Reward")
plt.xticks(rotation=15)
plt.legend(title="Strategy")
plt.tight_layout()

plt.savefig(
    output_dir / "average_reward_comparison.png",
    dpi=300
)

plt.close()

print("Average reward graph saved successfully!")



detection_data = results.pivot(
    index="scenario",
    columns="policy",
    values="detection_count"
)

detection_data = detection_data[
    ["Random", "Fixed", "Q-learning"]
]

detection_data = detection_data.rename(index={
    "a_very_strong": "Sensor A Strong",
    "b_very_strong": "Sensor B Strong",
    "weak_both": "Both Sensors Weak",
    "tightening": "Adaptive Defense",
})

detection_data.plot(
    kind="bar",
    figsize=(11, 6)
)

plt.title("Detection Events by Strategy and Scenario")
plt.xlabel("Testing Scenario")
plt.ylabel("Number of Detection Events")
plt.xticks(rotation=15)
plt.legend(title="Strategy")
plt.tight_layout()

plt.savefig(
    output_dir / "detection_count_comparison.png",
    dpi=300
)

plt.close()

print("Detection count graph saved successfully!")



blocked_data = results.pivot(
    index="scenario",
    columns="policy",
    values="blocked_termination_rate"
)

blocked_data = blocked_data[
    ["Random", "Fixed", "Q-learning"]
]

blocked_data = blocked_data.rename(index={
    "a_very_strong": "Sensor A Strong",
    "b_very_strong": "Sensor B Strong",
    "weak_both": "Both Sensors Weak",
    "tightening": "Adaptive Defense",
})

blocked_data.plot(
    kind="bar",
    figsize=(11, 6)
)

plt.title("Blocked Termination Rate by Strategy and Scenario")
plt.xlabel("Testing Scenario")
plt.ylabel("Blocked Termination Rate (%)")
plt.ylim(0, 100)
plt.xticks(rotation=15)
plt.legend(title="Strategy")
plt.tight_layout()

plt.savefig(
    output_dir / "blocked_termination_comparison.png",
    dpi=300
)

plt.close()

print("Blocked termination graph saved successfully!")



steps_data = results.pivot(
    index="scenario",
    columns="policy",
    values="average_steps"
)

steps_data = steps_data[
    ["Random", "Fixed", "Q-learning"]
]

steps_data = steps_data.rename(index={
    "a_very_strong": "Sensor A Strong",
    "b_very_strong": "Sensor B Strong",
    "weak_both": "Both Sensors Weak",
    "tightening": "Adaptive Defense",
})

steps_data.plot(
    kind="bar",
    figsize=(11, 6)
)

plt.title("Average Steps by Strategy and Scenario")
plt.xlabel("Testing Scenario")
plt.ylabel("Average Steps per Episode")
plt.ylim(0, 5)
plt.xticks(rotation=15)
plt.legend(title="Strategy")
plt.tight_layout()

plt.savefig(
    output_dir / "average_steps_comparison.png",
    dpi=300
)

plt.close()

print("Average steps graph saved successfully!")
