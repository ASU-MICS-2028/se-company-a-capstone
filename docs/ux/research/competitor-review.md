# Competitor review: queue and booking systems

**Owner:** Liza Aikins (#29). **Used by:** the requirements (#5, the "similar systems" source), the hi-fi design (#6) and the paper's related work (#13).

The course asks us to take requirements from three sources, in order: the literature, similar systems, then stakeholders ([three sources of requirements](../../../knowledge/three-sources-of-requirements.md)). This is the "similar systems" source. It covers two systems already used in Ghana, one Ghanaian booking app, three hosted virtual-queue products, and one Ghanaian USSD health service.

**How it was done.** Every cell comes from the source linked in its row, read on 6 Dec 2026. "Not stated" means the source doesn't say. Nothing is filled from memory. Most sources are the vendors' own marketing pages, so they show what each product claims, not what we tested.

## The table

| System and source | How a patient joins | Needs a smartphone? | Needs constant internet? | Predicts the wait? | Tells you when to come? | Who it is for | What Twɛn does differently |
|---|---|---|---|---|---|---|---|
| **GHS online slot booking** (electronic medical records rollout), via [GNA, 10 May 2026](https://gna.org.gh/2026/05/the-long-wait-at-ghanas-hospitals-a-daily-struggle-and-the-road-to-relief/) | Book a slot online. How (app, web, phone) is not stated. | Not stated | Not stated | Not stated. The article reports a pilot at Ridge Hospital cutting average waits "from four hours to ninety minutes". | Not stated | Public hospitals: "fifty hospitals" | Twɛn is not tied to an electronic records rollout: it is a thin layer that works with paper folders (F5). It works from any phone by USSD, and tells patients when to leave. |
| **BawaHealth**, via [GNA, 10 May 2026](https://gna.org.gh/2026/05/the-long-wait-at-ghanas-hospitals-a-daily-struggle-and-the-road-to-relief/) | Book OPD and specialist appointments in "patient apps on iOS and Android" | **Yes:** an iOS or Android app | Not stated (an app implies data) | Not stated | Not stated | Partner hospitals in Ghana | No app and no smartphone: USSD, a web page or the desk. A same-day queue, not appointments. *The article's section on BawaHealth reads as promotional; its claims are the company's.* |
| **Wavetec at Nyaho Medical Centre**, via [vendor case study](https://www.casestudies.com/company/wavetec/case-study/wavetec-transforms-customer-journey-at-nyaho-medical-centre-ghana) | "Self-service ticketing kiosks" at the hospital; "virtual queues" (how to join one is not stated) | No: the kiosk is at the hospital | Not stated | Not stated | Not stated. Patients are called by "audio calling" and "LED displays". | One hospital with "400–500" patients a day | Patients join *before* they leave home, so the wait moves out of the hospital. No kiosk or display hardware to buy. |
| **Waitwhile**, via [queue management page](https://waitwhile.com/solutions/queue-management-system/), [healthcare page](https://waitwhile.com/industries/healthcare/), [pricing](https://waitwhile.com/pricing/) | "QR, Web, Kiosk, NFC tag or SMS" | No: kiosk, QR or paper ticket also work | Not stated. Described as "cloud-based". | **Yes:** "wait time estimates, powered by industry-leading ML engine" | **Yes:** "get a text when it's their turn" | Many industries, including healthcare. Priced per visit, from free (50 visits a month) up. | Tells patients when to *leave home*, using their travel band (F10), not just when it's their turn. USSD for button phones. The staff board keeps working offline (F11). |
| **Qminder**, via [home](https://www.qminder.com/), [healthcare](https://www.qminder.com/industries/healthcare/), [remote sign-in](https://www.qminder.com/features/remote-sign-in/), [dashboard](https://www.qminder.com/features/service-dashboard/), [messaging](https://www.qminder.com/features/customer-messaging/) | QR code or link; iPad kiosk; staff can add a visitor | No app: "Just a phone and a link". Remote sign-in needs a smartphone; the kiosk needs an iPad. | Not stated. "Works entirely from your web browser." | Partly: messages can carry an "estimated wait time"; how it is worked out is not stated | **Yes:** a text "when a clerk calls a visitor" | Healthcare and government among others. From $869 a month. | Same idea of "call next" and a live dashboard, but Twɛn's board works offline and the patient can join from a button phone. Texts are timed by travel time, not sent only at the call. |
| **QLess**, via [home](https://www.qless.com/), [healthcare](https://www.qless.com/healthcare), [products](https://www.qless.com/products/) | "via their phone, our website, or onsite kiosks" | Not stated | Not stated. "A cloud native appointment and queueing system". | Partly: "Arrival time guidance" and "estimated travel times so a customer can join the queue before leaving home" | Not stated as a "your turn" text. "Real-time notifications" (channel not stated). | Government, healthcare (labs, hospitals, urgent care), universities | The closest idea to ours: join before you leave, with travel time. Twɛn adds USSD for button phones, an offline staff board, and staff-only priority rules (F12). |
| **NHIS mobile renewal (`*929#`)**, via [NHIS membership page](https://nhis.gov.gh/membership), [Graphic, 16 Dec 2019](https://www.graphic.com.gh/news/health/ghana-news-five-million-renew-nhis-on-mobile-phone.html) | Not a queue. Dial `*929#` to "check policy validity… and renew their membership… from their mobile money wallet" | Not stated by these sources | Not stated | No | No | NHIS members in Ghana. "Five million" had renewed this way by Dec 2019. | Not a competitor: the evidence that Ghanaians already use a USSD code for health services. Twɛn uses the same channel for the queue. |

## What we take from them

| Lesson | Seen in | What it means for Twɛn |
|---|---|---|
| Every hosted product lets people join from a link or QR code with no app | Waitwhile, Qminder, QLess | Keep the web join page app-free and account-free (FR03). |
| A text "when it's your turn" is standard | Waitwhile, Qminder | Twɛn's text comes earlier: when to *leave home*, which matters when getting a car can take an hour (F2, F10). |
| Only QLess talks about travel time before joining | QLess | Confirms the travel-band idea (UST01) is valued, and that it's rare. |
| Staff dashboards centre on one "call next" action and live status | Qminder | Matches our board (FR12, USE01). Worth borrowing for the hi-fi design. |
| Wait estimates are sold as a premium, AI-powered feature | Waitwhile | Supports our predictor work; we show a range, never one number (FR08). |
| No product we read says it works offline | All six | Our offline staff board (FR22, F11) is a real difference, not a copy. |
| No product we read offers USSD for joining a queue | All six | USSD joining (FR01) is our main difference. `*929#` shows Ghanaians already use USSD for health. |
| Ghanaian hospital systems we found are kiosks at the hospital, or apps (GHS's booking channel is not stated) | Wavetec, BawaHealth | Both still need the patient at the hospital early, or a smartphone. Twɛn needs neither. |

## Limits

- **Vendor claims.** Waitwhile, Qminder, QLess and Wavetec describe themselves. We didn't test any product, and the Wavetec case study reports no measured results, only that waits went down.
- **"Not stated" isn't "no".** A product may work offline, or support basic phones, without saying so on the pages we read.
- **GHS details are thin.** One news article mentions the online booking rollout, without saying how patients book. Parts of the same article promote BawaHealth.
- **NHIS figures are old.** The "five million" renewals is from December 2019.
- **Not covered:** queue systems from other African countries, and SMS-only queue services. None was found with a source we could read in the time available.
