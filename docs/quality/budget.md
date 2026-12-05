# Pilot budget: one district hospital OPD for 12 months

**Owner:** Joseph Etse. **Status:** v1, 3 Dec 2026. The lecturer asked for "a budget, in case the idea gets implemented". No issue owns this, so it sits under quality, next to the [availability calculation](availability-and-reliability.md) that uses the same pilot design.

**What is being costed:** the design we are building, run for real at one OPD. One paid cloud VM runs the Compose file (Caddy, API, outbox worker, PostgreSQL 16), the same as the [hosting decision](../../decisions/2026-11-24-dev-tunnel-and-an-always-on-free-demo-host.md) but on a host with an SLA. Africa's Talking provides a live USSD code and SMS. The clinic gets one laptop and a UPS for the offline staff board. Free tiers and the sandbox are fine for the demo, but not for a hospital.

**Markings:** **S** = sourced (link and date given). **A** = assumed (our estimate, to confirm). **D** = derived from other lines.
**Exchange rate (A):** GHS 12.00 = USD 1. The Bank of Ghana interbank rate was about GHS 11.62–11.67 in early November 2026, forex bureaus sold at about GHS 12.25–12.35, and Fitch Solutions projects an average of GHS 12.40 for 2027 ([GNA, Nov 2026](https://gna.org.gh/2026/11/cedi-remains-relatively-stable-over-one-week-trading-window/); [Modern Ghana, 13 Nov 2026](https://www.modernghana.com/news/1544278/november-13-cedi-sells-at-ghs1235-on-forex-marke.amp)). USD prices are converted at 12.00, and GHS prices are divided by 12.00.

## Volume assumptions

| Item | Value | Basis |
|---|---:|---|
| Patients a day | 150 | **S/A:** survey B1, two public-hospital staff reported 50–150 before noon ([findings](../ux/research/findings.md)). We take the top of the range for a district hospital. |
| Clinic days a year | 260 | **A:** Monday to Friday. Weekend clinics would add to the variable costs only. |
| Patient visits a year | 39,000 | **D:** 150 × 260 |
| Share who give a phone and wait off-site | 70 % | **A:** 40 % USSD, 20 % web, 10 % desk tickets with a phone. The other 30 % are desk tickets who stay. |
| Share who use USSD | 40 % | **A:** USSD reaches button phones, so it is the main channel. |
| Texts per phone patient | 1.2 | **D/A:** the contract sends one "come now" SMS per ticket (`ussdCallback`, outbox). We add 0.2 for resends, failed deliveries and two-part messages. Messages are English only, so there is no translation cost. |
| USSD sessions per USSD patient | 1.5 | **A:** one session to join, and one "check my ticket" for every second patient. |
| SMS a year | 32,760 | **D:** 39,000 × 70 % × 1.2 |
| USSD sessions a year | 23,400 | **D:** 39,000 × 40 % × 1.5 |

## Budget, 12 months, one OPD

| # | Item | Working | GHS | USD | Basis |
|---|---|---|---:|---:|---|
| 1 | Cloud server (API, worker, Caddy) | DigitalOcean Basic Droplet, 2 vCPU / 4 GB, USD 24 a month × 12 | 3,456 | 288 | **S:** [DigitalOcean Droplet pricing](https://www.digitalocean.com/pricing/droplets), read 3 Dec 2026. The 99.99 % SLA is used in the availability calculation. |
| 2 | Backups | Daily Droplet backups, 30 % of the Droplet price = USD 7.20 a month × 12 | 1,037 | 86 | **S:** same page |
| 3 | Database | PostgreSQL 16 in the same VM, as in the hosting decision, backed up by line 2 | 0 | 0 | **S:** hosting decision. A managed single-node PostgreSQL is USD 15 a month ([DigitalOcean PostgreSQL pricing](https://docs.digitalocean.com/products/databases/postgresql/details/pricing/), read 3 Dec 2026), but its SLA aim is 99.5 % without a standby, below the VM's, so we don't choose it. |
| 4 | Domain name | One `.com` a year | 180 | 15 | **A** |
| 5 | SMS | 32,760 × GHS 0.053 | 1,736 | 145 | **S:** GHS 0.053 a message ([helloduty, Ghana](https://helloduty.com/country/ghana), updated 15 Jun 2026). Africa's Talking's own Ghana page says "from as low as GHS 0.018" ([ghana.africastalking.com](https://ghana.africastalking.com/), read 3 Dec 2026). A retail index lists GHS 0.065–0.09 ([eSMS Africa](https://esmsafrica.io/sms-pricing), Nov 2026). We use the middle figure. |
| 6 | USSD sessions | 23,400 × GHS 0.03 | 702 | 59 | **S:** GHS 0.03 a session, flat across networks, cited as Africa's Talking's 2026 rate card ([ussdbet, Ghana USSD cost](https://ussdbet-africa.pages.dev/tools/ghana/ussd-cost/), updated 27 Apr 2026; [helloduty](https://helloduty.com/country/ghana), 15 Jun 2026) |
| 7 | USSD code, setup | Dedicated code, one-off | 3,000 | 250 | **S:** [helloduty](https://helloduty.com/country/ghana), 15 Jun 2026 |
| 8 | USSD code, monthly | GHS 340 a month per telco × 3 telcos (MTN, Telecel, AT) × 12 | 12,240 | 1,020 | **S:** same page ("charged per telco"). **A:** that all three networks are needed. |
| 9 | Staff laptop for the offline board | Lenovo IdeaPad Slim 3i, Core i3, 8 GB, 256 GB SSD | 5,800 | 483 | **S:** [Jumia Ghana listing](https://www.jumia.com.gh/lenovo-ideapad-slim-3i-15.6-fhd-laptop-intel-core-i3-n305-8-core-cpu-8gb-lpddr5-ram-256gb-ssd-windows-11-300661855.html), read 3 Dec 2026. A laptop, not a tablet: survey B8 and F14 say desktop browser first, and its battery is part of the offline path. |
| 10 | UPS for the laptop and the router | APC Easy UPS 1000 VA | 1,950 | 163 | **S:** [Aedkit listing](https://aedkit.com/?p=8757), read 3 Dec 2026. Cheaper 1000 VA units sell for GHS 750–990. The router on the UPS is what keeps both board paths alive in a power cut (availability doc). |
| 11 | 4G router | One mobile-data router, so the board doesn't depend on hospital Wi-Fi | 450 | 38 | **A** |
| 12 | Clinic data bundle | GHS 150 a month × 12 | 1,800 | 150 | **A:** the board polls small JSON. Check against a week of real use. |
| 13 | Training | Two half-day sessions for about 10 OPD staff: trainer's travel, refreshments, printed one-page guide | 4,000 | 333 | **A** |
| 14 | Patient information | Posters with the USSD code and the web address, and chit pads for desk codes (F13) | 1,500 | 125 | **A** |
| 15 | Support staff time | 0.2 of a support officer (phone and on-site help, monitoring, cost alerts), at GHS 10,000 a month gross | 24,000 | 2,000 | **A:** salary to confirm. Monitoring belongs in the contract ([monitoring and maintenance](../../knowledge/monitoring-and-maintenance.md)). |
| 16 | Maintenance | 0.1 of a developer (security updates, fixes, the six-day certificate check, backups tested), at GHS 12,000 a month gross | 14,400 | 1,200 | **A:** salary to confirm |
| | **Subtotal** | | **76,251** | **6,354** | **D** |
| 17 | Contingency | 15 % of the subtotal: exchange rate, telco price changes, a replacement device | 11,438 | 953 | **A** |
| | **Total, 12 months** | | **87,689** | **7,307** | **D** |

USD figures are rounded line by line, so they add up to within USD 1 of the totals.

### What it comes to

- **About GHS 87,700 (USD 7,300) for the year**, or **GHS 2.25 (USD 0.19) per patient visit**.
- **One-off costs:** GHS 16,700 (lines 7, 9, 10, 11, 13 and 14). **Recurring:** GHS 59,551 a year, or about GHS 5,000 a month.
- **People cost the most.** Support and maintenance (lines 15–16) are half of the subtotal. The USSD code's monthly rental is the next biggest item. The messages themselves (lines 5–6) are only 3 %.
- **Sensitivity:** if each phone patient got 3 texts at the highest retail rate (GHS 0.09), SMS would be GHS 7,371 instead of 1,736. The total would still be under GHS 95,000.

### Not included

- **Registration with the Data Protection Commission.** The hospital is the data controller under Act 843, so it registers and pays (proposal §9).
- **The hospital's own staff time** spent using the board. F5 says it should replace paper work, not add to it.
- **The demo and development costs.** These are zero: Oracle Always Free, the Africa's Talking sandbox, and ngrok's free plan.
- **VAT and levies** on the telco fees, if the quotes exclude them. Confirm when the quote comes in.

## Scale-up: 10 clinics

Shared costs stay single: one USSD code with a clinic menu item, one larger VM (4 vCPU / 8 GB at USD 48 a month, plus backups), and one domain. Support grows to 0.5 of a person and maintenance to 0.2. The per-clinic items multiply by 10: SMS, USSD sessions, laptop, UPS, router, data, training and posters.

**About GHS 336,500 (USD 28,000) a year with 15 % contingency.** That is GHS 33,600 per clinic, or about GHS 0.86 per visit, against GHS 2.25 at one clinic. The difference is the fixed code rental and the people, now shared. Hardware (GHS 82,000) and training (GHS 40,000) are the biggest one-off items. **(D/A:** same rates and assumptions as above; the USD 48 VM is from the same [DigitalOcean page](https://www.digitalocean.com/pricing/droplets).)

## Assumptions Joseph must confirm

1. **Africa's Talking's actual Ghana rates.** Their own pricing pages would not load for us (403), so lines 5–8 come from third-party pages. Ask commercials@africastalking.com for a written quote: SMS per message, USSD per session, and the code's setup and monthly fees. Also ask whether the monthly fee really applies per telco.
2. **Volume:** 150 patients a day, and the 40 / 20 / 10 / 30 channel mix.
3. **Salaries** for the support officer and the developer (lines 15–16).
4. **Exchange rate** GHS 12.00 per USD.
5. **Hardware:** whether the hospital already has a laptop or a UPS. Each one it supplies saves GHS 5,800 or 1,950.
