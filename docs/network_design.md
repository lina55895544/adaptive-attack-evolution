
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

## AAE v3 r2 topology

`aae_v3_r2` is a separate, approved revision. It uses the same nine nodes and Sensor A, B and C configuration as v3, while preserving the existing v1, v2 and v3 graphs and experiment outputs. Every listed edge is an attacker movement option. The two directions in a reciprocal pair are separate transitions; protocol replies do not imply an edge.

The graph has 24 directed edges:

- attacker -> internet
- internet -> web_server, mail_server
- web_server -> authentication_server, mail_server, application_server
- mail_server -> authentication_server, file_server
- authentication_server -> application_server, internal_server, mail_server, file_server
- application_server -> internal_server, file_server, database
- internal_server -> database, file_server, authentication_server, application_server
- file_server -> database, mail_server, authentication_server, application_server, internal_server

`web_server -> internal_server` is absent. Database is terminal, with no outgoing edges. The directed graph contains seven reciprocal pairs and has 79 simple attacker-to-database paths. Simple-path count is a structural graph property; a run can revisit nodes through cycles, with the configured maximum decision count bounding every attempt.

Experiments use topology ID `aae_v3_r2` and are written under `outputs/experiments_v3_r2`, including separate Sensor C condition folders. The output writer refuses to reuse an existing seed folder.

## Implemented Environment Semantics

A blocked transition rejects that edge, increments the decision count, and leaves
the current node and successful-movement count unchanged. The attempt can continue
from the same node until it reaches the database, a dead end, or the configured
decision cap. Sensor-specific outcomes are generated from configured scenario
probabilities; the graph and sensors are entirely simulated.
