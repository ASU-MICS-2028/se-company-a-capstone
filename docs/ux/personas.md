# Twɛn personas

**Owner:** Liza Aikins (#6). **Used by:** the user stories (#5), the wireframes and Figma prototype (#6), the usability tests (#30), the diagrams (#7) and the talk.

A **persona** is a made-up but realistic user we design for, built from evidence, not stereotypes ([personas from evidence](../../knowledge/personas-from-evidence.md)). All three are fictional. Every goal, frustration and device below cites where it comes from:

- **F1–F15, A1–A14, B1–B9, C1–C3:** our [research findings](research/findings.md) and survey questions.
- **P01, S01:** our two [interviews](research/interviews/).
- **FR, USE, ACC, UST and US numbers:** the [requirements](../requirements/requirements-matrix.md) and [user stories](../requirements/user-stories.md).
- **[1]–[9]:** the references at the end, numbered as in the proposal.

| Persona | Who | Channel | Why they matter |
|---|---|---|---|
| [Adwoa Boateng](#adwoa-boateng-34-tomato-trader-nsawam) | Trader with a button phone | USSD and SMS | The primary persona: the patient Twɛn is built for |
| [Kwame Owusu and Maame Akosua](#kwame-owusu-29-bank-teller-accra-with-his-mother-maame-akosua-67) | Son with a smartphone; mother with low vision | Web, SMS, desk | Companions, and the accessibility need |
| [Nurse Comfort Asante](#nurse-comfort-asante-46-opd-nurse-in-charge-district-hospital) | OPD nurse-in-charge | Staff board | The staff who run the queue |

Images go in the team Figma file (02 Define), each with a note of where it came from ([ground personas in the local context](../../knowledge/ground-personas-in-the-local-context.md)).

---

## Adwoa Boateng, 34, tomato trader, Nsawam

**Primary persona.** Her name, job, town and reason for visiting come from the proposal (§2). Her language changed on 6 Dec ([decision](../../decisions/2026-12-06-adwoa-reads-short-english-menus.md)).

**Story.** Adwoa sells tomatoes at Nsawam market. Once a month she visits the district hospital OPD for a blood-pressure review. To get a place, she leaves home before 5 a.m., and her stall stays shut all morning. A neighbour sometimes minds it, but she still has to step away herself (P01, F3). The hospital isn't far, but some mornings she waits almost an hour at the roadside before a trotro comes (F2). Once she queued all morning and was then told the doctor wasn't around (F1).

**Goals**
- Be seen today without losing the market day (F3).
- Know whether the doctor is in before she sets off (F1).
- Leave home at the right time, allowing for the wait for transport (F2, F10).
- Keep her place if the trotro is late (F2).

**Frustrations**
- Arriving at dawn and still waiting hours. At Korle-Bu, 56.4% of outpatients waited 2 hours or more, and arriving early went with *longer* waits [1].
- Every hour at the clinic is lost sales (F3).
- Finding out at the desk that the prescriber is away (F1).
- Travel time she can't predict: from about 45 minutes to 3 hours across our respondents (F10).

**Devices and channels**
- A basic button phone with no mobile data. She uses MoMo (`*170#`) on her own.
- She joins and checks her ticket by **USSD**, and gets the "come now" and update texts by **SMS** (FR01, FR02, FR09, FR31).
- She picks the "30–60 min" travel band to cover the roadside wait (UST01).

**Language.** Adwoa speaks Twi. She reads short English menus she uses often, such as MoMo `*170#`, but long English messages are hard for her. So every Twɛn screen and text is short, plain English with the numbers first (USE04, CON08). Twi messages are a nice-to-have for later (UST05).

**User stories (course format)**
- As a tomato trader, aged 34, with a button phone, I want a USSD ticket, my expected time as a range, a text if it changes, and a text telling me when to leave, so that I can open my stall and still be seen today. (US01, US04, US15)
- As a patient who often waits for a trotro, I want to say how long getting to the clinic takes me, so that the "come now" text gives me enough time. (UST01)

**Backed by:** P01; F1, F2, F3, F10; A9; [1]; [4].
- [4]: in Ghana's 2021 census, 4.9 million people aged 15 and over did not own a working smartphone. The source gives no figure for button phones, so some of them may have no phone at all. They use a desk ticket (FR05).
- **Be upfront about this:** no survey respondent had a button phone. The survey was an online form, so it couldn't reach people like Adwoa. Her channel rests on [4] and the proposal, not on our survey.

---

## Kwame Owusu, 29, bank teller, Accra, with his mother, Maame Akosua, 67

**Web persona, with an accessibility need.** Kwame is the kind of person who answered our survey: a smartphone user under 40 who reads English. His mother has the accessibility need.

**Story.** Maame Akosua has low vision. She can't read the small text on her button phone, so Kwame takes her to the polyclinic OPD for her check-ups. He works at a bank and has to ask permission every time he leaves (F3). Last time they arrived at 8 a.m. and waited over four hours (A1, A7). He wants to join the queue for her from his own phone, go back to work, and only come back for her when it's nearly her turn.

**Goals**
- **Kwame:** join for his mother from his phone, with no app and no account (FR03).
- **Kwame:** get the texts on *his* number, because she can't read them (FR09, FR31).
- **Kwame:** know when to leave work, not just when she'll be seen (USE05).
- **Maame Akosua:** be treated fairly, with no one jumping the line because they have a better phone (FR07, A10).

**Frustrations**
- **Kwame:** losing half a working day for every visit (F3, A2). Typing his details again at every facility (A6).
- **Maame Akosua:** small, faint text. Reading and writing difficulties are among the biggest barriers to phone ownership for people with disabilities in Ghana [7, p. 4].

**Devices and channels**
- **Kwame:** a smartphone with data. He uses the **web join page** and the web ticket page, and gets the texts by SMS (FR03, FR04).
- **Maame Akosua:** a basic button phone she uses only for calls. Of Ghanaians with a visual impairment, 64% own a phone but **only 7% own a smartphone** [7, p. 3].
- When Kwame can't come, the records staff give her a **desk ticket** with Kwame's number, so the texts still reach him (FR05).

**Accessibility (WCAG 2.2 AA).** When Maame Akosua looks at Kwame's phone, the web ticket page must still work at 200% zoom with strong contrast (ACC08). Every status must be in words, not colour (ACC03), and the time must come first (USE04). Only 18% of mobile users with disabilities in Ghana know their phone has a text-size magnifier [7, p. 7], so the page can't rely on her knowing about one.

**Language.** English for Kwame (A14).

**User stories (course format)**
- As a bank teller, aged 29, caring for a mother with low vision, I want to join the queue for her on a web page and get the texts on my number, so that I can work until it's time to bring her. (US03, US04)
- As an older patient with low vision, aged 67, I want large, plain text with the time first, so that I can see my place in the line when my son shows me his phone. (ACC03, ACC08, USE04)

**Backed by:** the survey (A1, A2, A4, A6, A7, A10, A14: 3 smartphone patients under 40); F3; [7].
- **Be upfront about this:** none of our participants had a visual impairment or found reading hard (A12). Maame Akosua's need rests on the GSMA report [7], not on our research.

---

## Nurse Comfort Asante, 46, OPD nurse-in-charge, district hospital

**Staff persona.** Her name and role come from the proposal (§2). Her details are rebuilt from our research.

**Story.** Comfort runs the morning OPD queue. Between 50 and 150 patients arrive before noon (B1). She calls patients in the order they arrived, from paper folders (B4), and fetches folders, takes vitals and helps wherever she's short (F5). Consultations often run past 20 minutes, so the line at the doctor's door is the slowest part of the day (B2, F9). About once a week the power or the internet goes (B7). When a patient she calls has stepped out, she calls them again later (B6). When a pregnant woman or an emergency arrives, she moves them ahead (B5). Patients have no way to see why.

**Goals**
- Call the next patient who is actually here, in one tap (FR11, FR12, USE01).
- Keep the queue running through an outage (FR22, FR23).
- Move a patient ahead only by the clinic's rules, so nobody can call it unfair (FR16, F12).
- Give every walk-in a code on a paper chit (UST02, F13).
- Hold a patient's place when their text came late (FR10, UST07).

**Frustrations**
- Paper folders and no front desk. One nurse doing every job (F5).
- Calling patients who are still on the road.
- Weekly outages that stop anything that needs the internet (F11).
- Any system that breaks the clinic's queueing rules, or gives no chit (B9).

**Devices and channels**
- A shared desktop computer at the OPD desk. No tablet (B8, F14).
- She uses the **staff board** in a desktop browser. It keeps working offline (FR22, UST04).

**Language.** English on the board.

**User stories (course format)**
- As an OPD nurse-in-charge, aged 46, I want a board that keeps working when the internet goes, where I check patients in and call the next one who is here, so that the queue keeps moving without extra paperwork. (US07, US10)
- As a nurse-in-charge, I want to move a patient ahead only with a reason from the clinic's list, logged with my name, so that patients can trust the order is fair. (US09)

**Backed by:** S01; F5, F9, F11, F12, F13, F14; B1, B2, B4–B9; [2].
- **Be upfront about this:** S01 works at a small health centre, and the survey staff work at different kinds of facility. Comfort combines them; she doesn't describe one real site.
- Our respondents named the doctor as the bottleneck (F9). The Techiman study found records was the slowest stage [2]. Both are in her story.

---

## References

Numbered as in the [proposal](../proposal/drafts/twen-clinic-queue.md). The findings use a shorter list with different numbers.

1. Elemoah D, Abeasi DA, Agyei FB, Sasemame ES, Akumiah PO. "The waiting game: determinants and effects of OPD service delays in a Tertiary Health Facility." *BMC Health Services Research* 25:1545 (2025). https://doi.org/10.1186/s12913-025-13594-9
2. Appiah K. *Patient Satisfaction with Waiting Time at the Out Patient Department (OPD), Holy Family Hospital, Techiman.* MPH thesis, University of Ghana (2019). https://ugspace.ug.edu.gh/handle/123456789/30766
4. MyJoyOnline. "5 million persons 15 years and older were offline during census – Ghana Statistical Service." 18 May 2023. Reports the Ghana Statistical Service's 2021 census figures, including "4.9 million persons 15 years and older did not own a functional smartphone". https://www.myjoyonline.com/5-million-persons-15-years-and-older-were-offline-during-census-ghana-statistical-service/ (read 6 Dec 2026)
7. GSMA. *Closing the mobile disability gap in Ghana* (2022). Survey of 997 persons with disabilities and 207 non-disabled persons in four regions, December 2020 to March 2021. https://www.gsma.com/mobilefordevelopment/wp-content/uploads/2022/04/Closing-the-mobile-disability-gap-in-Ghana.pdf (read 6 Dec 2026)
