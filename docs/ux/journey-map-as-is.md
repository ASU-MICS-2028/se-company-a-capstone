# As-is journey map: an OPD visit today, without Twɛn

**Owner:** Liza Aikins (#6). **Used by:** the user flows and wireframes (#6), the paper's problem statement (#13) and the talk.

This map follows [Adwoa Boateng](personas.md#adwoa-boateng-34-tomato-trader-nsawam), our primary persona, through one visit to a district hospital OPD as it works today. Each stage shows what she does, what staff do, what goes wrong, the evidence, and where Twɛn could help. Five stages are marked **Twɛn won't change this**. Twɛn manages the queue: it can't make a trotro come sooner or the clinical work go faster, and lab and pharmacy stages are out of scope (CON11).

Sources: our [findings](research/findings.md) (F1–F15 and the survey questions), the two [interviews](research/interviews/) (P01, S01), and references [1] and [2] as listed in the [personas](personas.md#references).

## The journey at a glance

```mermaid
flowchart LR
    A["1. Decide to go"] --> B["2. Leave home before dawn"]
    B --> C["3. Travel, including<br/>waiting for a car"]
    C --> D["4. Arrive and<br/>join the line"]
    D --> E["5. Records:<br/>find the folder"]
    E --> F["6. Vitals"]
    F --> G["7. Wait for the doctor"]
    G --> H["8. Consultation"]
    H --> I["9. Pharmacy"]
    I --> J["10. Go home"]

    classDef helps fill:#e8f4ea,stroke:#2e7d32,color:#1b1b1b
    classDef nochange fill:#f2f2f2,stroke:#757575,color:#1b1b1b,stroke-dasharray: 5 5
    class A,B,D,G,J helps
    class C,E,F,H,I nochange
```

Solid green boxes: stages where Twɛn helps. Dashed grey boxes: stages Twɛn won't change. The table says the same in words.

## Stage by stage

| # | Stage | What Adwoa does | What staff do | Pain point | Evidence | Twɛn opportunity |
|---|---|---|---|---|---|---|
| 1 | Decide to go | Decides to go for her monthly review, with no idea whether the doctor is in or how busy it will be | Know when the prescriber is on leave, but have no way to tell patients | She can make the whole trip and only then learn the doctor is away | F1 (P01 and S01, independently); F6 (Mondays and Tuesdays busiest) | Service status in the USSD menu before she travels (FR26, Should). Join the queue from home by USSD (FR01) |
| 2 | Leave home before dawn | Leaves before 5 a.m. to get a good place, and her stall stays shut | Nothing yet | Arriving early doesn't help: at Korle-Bu, early arrival went with *longer* waits. The morning's sales are lost | [1] (43.4% arrived early); F3; A2; A7 (2 of 3 arrived 8–10 a.m.) | Leave home only when the "come now" text says so, timed by her travel band (FR09, UST01). The leave-home time is on her USSD screens (USE05) |
| 3 | Travel, including waiting for a car | Stands at the roadside, sometimes for about an hour, before a trotro comes | Nothing yet | Travel time depends on transport, not distance, so nobody can plan it | F2 (P01: "you stand by the roadside for about 1 hour"); F10 (lead times of about 45 min to 3 h) | **Twɛn won't change this.** It can't make a car come sooner. It plans around the wait instead: the travel band counts the wait for transport, so the "come now" text goes early enough (UST01), and her place is held if the car is late (FR10) |
| 4 | Arrive and join the line | Joins the crowd and waits for her turn at records | Order patients by arrival, by folder or by numbered ticket. Emergencies and priority patients go ahead | No visible order. Patients can't see why someone was moved ahead | B4; B5; F4; F12 (patients want fixed rules) | Staff check her in with one tap and keep her place (FR11). One shared queue across channels (FR07). Moves ahead only with a reason from a fixed list, logged (FR16) |
| 5 | Records: find the folder | Hands over her hospital card and waits | Search for the paper folder by her card. Without the card, only recent visits can be found | Records was the slowest stage at Techiman, at a mean of 74.5 minutes | [2]; F5; S01 | **Twɛn won't change this.** Folders stay on paper (digitising them is out of scope, F5). She spends less of this wait at the clinic because she arrives later |
| 6 | Vitals | Has her blood pressure taken | The nurse takes vitals, often while also fetching folders and dispensing | One nurse does every job | F5; S01 ("you are going for the folder, you are checking vitals…") | **Twɛn won't change this.** The staff board must add no data entry and take 2 taps or fewer per action (USE01) |
| 7 | Wait for the doctor | Sits on the bench for hours, not knowing how long is left | Call the next patient. If that patient has stepped out, call them again later | The longest wait of the day. Consultations run over 20 minutes. More than half of Korle-Bu outpatients waited 2 hours or more | F9 (B3: 3 of 3 staff); B2; B6; [1] (56.4% waited 2 h or more) | Most of this wait moves to home or the market, with the expected time shown as a range (FR08). Staff call the next patient who is actually here (FR12) and recall someone who stepped out (FR15) |
| 8 | Consultation | Sees the prescriber, if one is in | Consult and prescribe | If the prescriber is away, she learns it only now, after going through every stage before it | F1 (P01: "you pass through all the procedures, then when you get there…") | **Twɛn won't change the consultation.** Stage 1's service status warns her before she travels (FR26) |
| 9 | Pharmacy | Collects her medicine | Dispense medicine. At small sites the nurse does this too | Another line, after the first | F5; S01 | **Twɛn won't change this.** Lab and pharmacy stages are out of scope (CON11) |
| 10 | Go home | Goes home, and to the market if there is any day left | Close the folder | The visit cost her the morning, or the whole day | F3; A1 (1 of 3 waited over 4 h); A2 | The aim is a visit that costs hours, not the day. The paper measures the minutes saved (NFR15) |

## What the map shows

- **Twɛn moves the waits; it doesn't shorten them.** It can't make the doctor faster (F9) or a car come sooner (F2). It can let Adwoa spend the early start (stage 2) and the wait for the doctor (stage 7) at home or at her stall, and time the "come now" text to allow for the wait for a car (stage 3).
- **The most frustrating moment is avoidable.** Learning at stage 8 that the doctor is away (F1) can be prevented at stage 1.
- **The staff side must stay simple.** Comfort already does every job (F5) and loses the internet weekly (F11), so Twɛn must work offline and add no paperwork.
- **The clinical stages don't change.** Records, vitals, consultation and pharmacy stay as they are. Twɛn is a layer around them, not a replacement.

## Limits

- The two interviews were at a small health centre with no queue (F7). The waits in this map come from the hospital studies [1] [2] and the survey, not from those interviews.
- The order of the stages is a typical one, not taken from a study. Sites differ: at S01's health centre, the same nurse fetches the folder and takes vitals. The pain points don't depend on the order.
- The survey had 3 patients, all smartphone users under 40. None had Adwoa's button phone.
