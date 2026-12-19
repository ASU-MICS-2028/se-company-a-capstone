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
- **The VM:** stopped on 19 Dec, to be deleted with its disk and its address. Its database is not kept: it held test and demo visits.
- **USSD and texts:** through a copy of the class toolkit on the same Coolify, https://kit.asumics.online. Twɛn is registered there as option 2. `USSD_GATEWAY_URL` tells the worker which toolkit to use.

## Options we rejected

- **Keep the VM running until grading is over:** it keeps everything working, USSD included, but it costs money for a site that Coolify can serve.
- **Keep using the toolkit at kit.mesorablocks.online:** changing our address there needs the app secret that was on the VM.

## Consequences

- The old address, https://34.155.161.246.sslip.io, stops answering for good. The `v1.0` release and the older records still show it.
- The Coolify copy starts with an empty database and has no backups yet. Set them up before real use.
- A real phone on `*920*260#` still reaches the old toolkit, whose entry for Twɛn points at the stopped VM. USSD works from a phone again once Nalo's callback points at the new toolkit, which must first hold the other groups' apps too.
- Texts need the toolkit admin to switch SMS on for Twɛn.
- The class shares that server, so each service has a memory limit (704 MB in all).

## AI use

Claude Code wrote this file. Joseph Etse asked for the move and for the VM to be stopped.
