
# Network Design — Initial Simulation Graph

## Purpose

Define the abstract graph used by the Adaptive Attack Evolution simulation.

## Nodes

- attacker: simulated agent
- internet: abstract network node
- web_server: simulated server
- internal_server: simulated server with Sensor A
- server_b: simulated server with Sensor B
- database: simulated target node

## Edges

- e1: attacker -> internet
- e2: internet -> web_server
- e3: web_server -> internal_server
- e4: web_server -> server_b
- e5: internal_server -> database
- e6: server_b -> database

## Graph Rules

1. Only explicitly defined edges are valid transitions.
2. Each transition is a simulated event.
3. The defense simulator determines the outcome of each relevant event.
4. The graph does not represent a real network.
5. A displayed path must match the recorded simulation events.

## Initial Scope

The graph structure is fixed for the first prototype. Agent decisions and defense outcomes determine the sequence of simulated events.

## Open Questions

- Should a blocked transition terminate the episode immediately?
- Can the agent choose another available abstract route after a blocked transition?
- What conditions terminate an episode?
- Should multiple sensors produce different simulated detection outcomes?
