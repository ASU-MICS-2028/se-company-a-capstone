---
title: The live copy of Twɛn moves from the Google Cloud VM to the class Coolify
date: 2026-12-19
status: accepted
deciders: Joseph Etse (Scrum Master)
issue: "#113"
ai_used: yes
---

# The live copy of Twɛn moves from the Google Cloud VM to the class Coolify

Supersedes the hosting part of [the 17 Dec decision](2026-12-17-the-demo-runs-on-one-google-cloud-vm.md).

## Context

The talk is done and the project is submitted, but the VM costs money every hour it runs. The class has its own Coolify server, and Twɛn passed a full visit there on 19 Dec: web join, nurse login, check in, call and seen.

## Decision

- **Live copy:** https://se-a-twen.asumics.online, on the class Coolify, from `deploy/compose.coolify.yaml`.
- **The VM:** stopped, not deleted. Its disk and its database stay on Google Cloud.
- **USSD and texts:** not connected on Coolify. The class's `*920*260#` code still points at the VM, so choosing Twɛn there does not work while the VM is stopped.

## Options we rejected

- **Keep the VM running until grading is over:** it keeps everything working, USSD included, but it costs money for a site that Coolify can serve.

## Consequences

- The old address, https://34.155.161.246.sslip.io, stops answering. The `v1.0` release and the older records still show it.
- The Coolify copy starts with an empty database and has no backups yet. Set them up before real use.
- To bring USSD back, start the VM again, or point the class gateway at `https://se-a-twen.asumics.online/api/ussd/shared` and add the two `USSD_GATEWAY_*` keys to the Coolify app and its compose file.
- The class shares that server, so each service has a memory limit (704 MB in all).

## AI use

Claude Code wrote this file. Joseph Etse asked for the move and for the VM to be stopped.
