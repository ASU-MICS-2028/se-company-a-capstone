---
title: One system can combine architecture styles
tags: [architecture]
source: "Lecture 16"
---

# One system can combine architecture styles

An organisation rarely uses one architecture style everywhere. The lecture's examples:

- **Netflix:** microservices behind a load balancer and API gateway, with caches (Redis, Memcached), Kafka for streaming events, and search and analytics stores alongside.
- **A health kiosk project:** a **layered** core, because health systems need structured, well-documented designs and ethics approval makes rework slow (3 to 6 months), plus **IoT devices** and **event-driven** messaging around it.
- **Integrated transport** (trains, taxis, planes on old systems): **hexagonal** (ports and adapters), so modern REST services and legacy systems such as COBOL plug in through adapters.

The guidance: choose a style per part of the system, justify each choice by its quality attributes and cost, and name real systems that use it. Microservices also bring concurrency risks (race conditions, deadlock, livelock) when many services touch shared data, so they need ordering and coordination, which costs money. Many teams adopt them without counting that cost.

## Use it in the capstone

Twɛn is a modular monolith with a hexagonal core, plus a separate polling worker (event-driven via the outbox) and an offline-first PWA board. In the paper and interview, justify each part separately rather than naming one style.

## Related

- [Start with a modular monolith](start-with-a-modular-monolith.md)
- [Hexagonal architecture: ports and adapters](hexagonal-architecture-ports-and-adapters.md)
- [Architectural trade-off reasoning](architectural-trade-off-reasoning.md)
