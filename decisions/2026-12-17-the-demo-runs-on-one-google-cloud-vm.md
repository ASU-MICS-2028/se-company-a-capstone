---
title: The demo runs on one Google Cloud VM, and the dev tunnel was never needed
date: 2026-12-17
status: accepted
deciders: Joseph Etse (Scrum Master), recording what was built
issue: "#113"
ai_used: yes
---

# The demo runs on one Google Cloud VM, and the dev tunnel was never needed

## Context

The [24 Nov decision](2026-11-24-dev-tunnel-and-an-always-on-free-demo-host.md) chose an ngrok tunnel for development and an Oracle Cloud Always Free VM for the demo, with Azure for Students as the fallback. Neither was set up. On 16 Dec the VM went up on Google Cloud instead ([plan 113](../plans/113-deploy-to-one-cloud-vm.md)). The tunnel was for Africa's Talking callbacks, but the team never opened an Africa's Talking account: USSD and SMS reach us through the class's shared gateway ([USSD decision](2026-12-11-answer-the-shared-ussd-code-in-its-own-signed-format.md), [SMS decision](2026-12-15-send-texts-through-the-shared-class-gateway.md)).

## Decision

- **Demo host:** one Google Cloud VM running the same Docker Compose file the 24 Nov decision describes: Caddy, the API, the SMS worker and PostgreSQL 16, at https://34.155.161.246.sslip.io with a Let's Encrypt certificate.
- **No dev tunnel:** the class gateway calls the VM directly, so ngrok is not used.

The rest of the 24 Nov decision (one VM, Caddy in front, PostgreSQL on the VM, no hosted database) still describes what runs.

## Options we rejected

- **Oracle Cloud and Azure for Students:** not set up by the time the VM was needed; the Compose file runs the same on any of them.

## Consequences

- The runbook in `deploy/README.md` applies unchanged; only the cloud console steps differ.
- Moving to another host later means copying the env file and the nightly backup to a new VM.

## AI use

Claude Code wrote this file from plan 113 and the two earlier decisions. Joseph Etse asked for it while closing out the open decisions.
