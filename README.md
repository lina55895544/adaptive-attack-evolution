
# Adaptive Attack Evolution

## AI-Driven Cyber Attack Simulation

## Project Overview

Adaptive Attack Evolution is a research prototype designed to simulate how an AI-driven agent changes its decisions in response to defensive outcomes within an isolated cyber range.

## Core Idea

The agent is intended to learn from simulated defense outcomes rather than follow a fixed sequence of decisions. It observes the defense response, updates its simulation state, and selects its next action according to its decision policy.

## Feedback Loop

1. Simulated action
2. Simulated defense response
3. Observation of the defense outcome
4. Agent state update
5. Next decision
6. Next simulation step

## Planned Components

- Abstract network simulation
- Simulated defense model
- Reinforcement learning agent
- Event logging and simulation timeline
- Interactive visualization
- Experimental evaluation

## Safety

All network nodes, transitions, and defensive outcomes are simulated. The prototype is designed for an isolated environment and does not interact with real target systems.

## Current Status

The development environment and initial simulation components have been prepared.

The abstract network, defense model, and simulation environment have initial implementations. Fifteen automated tests have passed.

The Q-learning agent, training process, and experimental evaluation have not yet been implemented.

## Technology Stack

- Python
- NetworkX
- Streamlit
- Pandas
- Matplotlib
