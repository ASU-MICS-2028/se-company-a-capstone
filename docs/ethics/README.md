# Ethics, social impact and AI use (#14)

**Status: draft for Kobina to check and reword.** Claude Code wrote this draft from the repository on 16 Dec 2026. Nobody has checked it yet. The paper is a separate thing: [the course rule](../../knowledge/the-paper-must-be-written-by-the-students.md) says each of us writes our own paper sections in our own words, so this file is source material for the paper's ethics section and AI Use Declaration, not text to paste into it.

It covers the three boxes in [plan 14](../../plans/14-ethics-social-impact-and-ai-use-declaration.md): the ethics analysis, the real-world impact for the African context, and the AI Use Declaration compiled from `changes/`. It also answers the regulator question sheet behind risk R10.

Each point says what we did, where the evidence is, and what is still weak. The rubric asks for "deep reflection on ethics and inclusion" and "clear societal and African relevance" ([rubric, row F](../../knowledge/capstone-rubric-criteria.md)), so the weak points are written down on purpose.

## 1. Ethics analysis

We used the [ACM Code of Ethics](https://www.acm.org/code-of-ethics) as the frame, as the [lecture note](../../knowledge/dual-use-technology-and-personal-ethics.md) suggests: contribute to well-being (1.1), avoid harm (1.2), be fair and do not discriminate (1.4), respect privacy (1.6), and give full evaluations that include risks (2.5).

### 1.1 Privacy (ACM 1.6)

A queue ticket looks harmless, but it shows that a person is seeking care at a named clinic on a named day. Ghana's Data Protection Act, 2012 (Act 843) treats health data as special personal data ([proposal §9](../proposal/drafts/twen-clinic-queue.md)), so we treat a ticket as sensitive.

What we did:

- **Collect only the phone number.** No name, no condition, no national ID. The phone number is there only to send the "come now" text. Desk patients without a phone get a paper code instead.
- **Remove numbers after 30 days.** A worker job blanks the phone on closed tickets 30 days after the service day (`clean_up` in `backend/app/worker.py`, `TWEN_PHONE_DAYS=30`). Ticket and event history stay, without numbers, for statistics. Why 30 and not 7: [decision](../../decisions/2026-12-03-keep-phone-numbers-30-days-then-remove-them.md).
- **Removing instead of hashing.** The proposal said "hash the numbers". A Ghana mobile number has only nine digits, so a hash can be reversed by trying them all. We remove numbers instead ([decision](../../decisions/2026-12-03-remove-phone-numbers-instead-of-hashing-them.md)).
- **Masked numbers on screen and on the laptop.** The API sends staff `phoneMasked`, never the full number (`backend/app/queue.py`). The offline board keeps the full number only until a queued desk ticket is sent, then keeps the masked one (`withoutPhone` in `frontend/src/offline/commands.ts`).
- **No numbers in logs or events.** The SMS worker logs the message id, never the phone. The contract says the phone number never goes into an event. Issue #140 (PR #141, open) fixes one place where a malformed shared-USSD request could still write a number to the log.
- **No real patient data in research.** The experiment used generated numbers in a database reset before every run. The wait-time model was trained on simulated days. The one real dataset (a bank call centre) holds customer ids and agents' first names, so it stays out of the repository ([model card](../intelligence/model-card.md)).

Still weak:

- **A web number is not verified.** Anyone can type someone else's number on the web join page. The 409 reply names no ticket, but it still tells the person typing that this phone is in today's queue at this clinic. The team accepted this small leak for the demo ([decision](../../decisions/2026-11-24-treat-web-phone-numbers-as-unverified.md)). An SMS code is the next step if it matters.
- **The laptop is shared.** The offline board's local copy sits in the browser on the front-desk laptop. Anyone with that laptop and a signed-in browser can read the day's masked queue. Staff login per role is in PR #139 (open).

### 1.2 Consent and notice

What we did:

- The **web join page** says, before the patient sends: "We keep your number only to text you about this visit, and delete it after 30 days." (`frontend/src/patient/JoinPage.tsx`).
- The **research** had consent: the interview guide starts with a consent script, notes use codes (P01, S01) and not names, and audio was kept only with consent and deleted after notes. The survey had a required consent box and collected no emails ([survey](../ux/research/survey.md), [interview guide](../ux/research/interview-guide.md)).

- The **"come now" text**, the only text a patient gets, now ends with "We keep your number only for this visit and delete it after 30 days." (`body()` in `backend/app/worker.py`, added in PR #142, merged on 16 Dec). Until 16 Dec it had no notice, so USSD and desk patients were never told why we keep their number, although SEC12 (a Must) requires it ([decision](../../decisions/2026-12-03-purpose-notice-on-the-web-page-and-in-the-first-text.md)). It fits one 160-character SMS for a clinic name up to 30 characters, and a test checks that.

Still weak:

- **USSD patients learn the purpose after joining, not before.** The notice arrives with the "come now" text. A patient who cancels, or is never texted, never sees it. The decision accepted this so as not to add a USSD screen.
- **Dialling as consent.** We treat dialling the USSD code and choosing "join" as agreeing to one text. Whether that is enough under Act 843 is question D3 below, which we could not answer from the Act alone.

### 1.3 Fairness and bias (ACM 1.4)

What we did:

- **One queue for every channel.** USSD, web and desk tickets join the same line in issue order. Our survey showed no agreement on putting phone users first (finding F12 in [findings](../ux/research/findings.md)), so nobody gets ahead because of the phone they own.
- **Priority is a staff decision with a reason from a fixed list.** Staff can move a patient up only with a reason: pregnant, older person, disability, emergency or correction (`backend/app/staff_api.py`). Each move is logged with who did it. Patients asked for fixed rules, and staff asked for their rules to be respected (F12). The list gives both.
- **The model does not see who the patient is.** It sees queue counts and the clock. Priority reasons never reach it ([model card](../intelligence/model-card.md)).

Still weak:

- **The model's errors are not the same for everyone.** In simulation, 8.5% of patients were called before their predicted range started. If the "come now" text is timed from the low end, those patients arrive late and risk missing their turn. The simulated early-morning effect also runs the wrong way: our early arrivals wait less, while Korle-Bu's wait longer. The model has never been checked at a Ghanaian clinic (model card, "Limits").
- **Our research reached smartphone users only.** The survey was an online form (n = 7). All three patient respondents had smartphones and chose English. That is why we kept USSD as a Must even though our own data did not show button-phone users ([decision](../../decisions/2026-12-03-button-phones-get-everything-smartphones-get.md)).

### 1.4 Inclusion

What we did:

- **Button phones get what smartphones get.** Join, ticket code, place in line, expected time, when to leave home, cancel and the "come now" text all work over USSD and SMS ([decision](../../decisions/2026-12-03-button-phones-get-everything-smartphones-get.md)).
- **No phone at all is fine.** Staff issue a desk ticket with a code on paper, even when the board is offline (codes B-901 to B-999). In Ghana's 2021 census, 4.9 million people aged 15 and over did not own a working smartphone ([personas, source 4](../ux/personas.md)). Persons with disabilities in Ghana are 34% less likely to own a mobile phone (GSMA 2022, [personas, source 7](../ux/personas.md)).
- **Words, not colour, on the board.** Statuses are written out (Booked, Arrived, At desk, Done, Missed), so colour-blind staff are not left out ([test plan](../quality/test-plan.md), accessibility section).

Still weak:

- **English only.** No participant asked for Twi, so Twi is a future feature ([decision](../../decisions/2026-12-03-english-only-twi-is-a-future-feature.md)). Patients who cannot read English, or cannot read at all, still depend on someone helping them with the text or on the desk.
- **No screen-reader check by a person yet.** An automated axe check and a keyboard-only check of the board and the patient page found no violations on 16 Dec ([results](../quality/accessibility/2026-12-16-axe-and-keyboard-check.md)), but nobody has listened to the pages with NVDA or VoiceOver.

### 1.5 Harm and misuse (ACM 1.2)

What we did:

- **No diagnosis and no triage.** Twɛn predicts time, not health. A wrong urgency ranking could hurt someone and would move responsibility from a nurse to a student team's software (proposal §9).
- **Emergencies are never blocked.** Walk-ins and emergencies can always be seen first by staff action (F4).
- **No "come now" from a stale queue.** If the front-desk board has been silent for two minutes, or still has unsent taps, the cloud holds every "come now" text, so it never calls a patient in from a queue it knows may be wrong.
- **Fake joins are limited.** The web join takes Ghana mobile numbers only and is rate-limited per client and per phone, with a daily cap per clinic, so nobody can run up our SMS bill with fake tickets ("SMS pumping").

Still weak:

- **A held text keeps patients at home.** If a tap keeps failing, texts stay held, with no time limit. Patients waiting at home are then not told to come. Staff must keep the front-desk laptop open and awake while the clinic runs (paper, "Discussion and limitations").
- **A wrong time costs a turn.** A late text can mean a missed turn. The hold time before a called patient is marked missed (`holdUntil`) and the Recall button limit the harm, but a patient who travels far can still lose most of a day.
- **Foreseeable misuse.** A clinic could use the event log to time individual staff. Our design keeps the log for the queue and the administrator's three numbers (F15). We have no rule against using it to judge staff; the hospital decides that.

## 2. Real-world impact in the African context

### The problem is real and measured

- At Korle-Bu Teaching Hospital, 56.4% of 274 sampled outpatients waited 120 minutes or more. 43.4% arrived early in the morning, and arriving early was linked to a *longer* wait (Elemoah et al. 2025, BMC Health Services Research).
- At Holy Family Hospital, Techiman, the average OPD wait was 2 hours 50 minutes (Appiah 2019, University of Ghana thesis).
- In our own research, a visit costs patients their work time even when someone covers for them (F3). Patients' lead times varied from about 45 minutes to 2–3 hours, mostly because of waiting for transport, not distance (F2, F10).

### Why the design fits Ghanaian clinics

- **It works on the phones people have.** USSD and SMS reach button phones, with no app and no data bundle.
- **It works when the internet does not.** Staff in our survey reported outages weekly (2 of 3) or monthly (F11). In the lab, the offline board applied every one of 15,505 staff taps exactly once through 140 outage runs, and showed staff all 76 conflicts with the cloud (paper, Results; `experiment/analysis/RESULTS.md`).
- **It does not add work for a nurse who already does every job.** The board is a few buttons: call next, check in, done, missed (F5).
- **It is cheap enough to try.** The [budget](../quality/budget.md) puts a year for one OPD at about GHS 87,700 (USD 7,300), or GHS 2.25 per patient visit, most of it support and maintenance time.

### What the impact claim rests on, and what it does not

- We have **not** run Twɛn in a clinic. The waiting-time figures above describe the problem, not our effect on it. We cannot yet say how many hours Twɛn saves a patient.
- The wait-time model beat a queue-length rule by 25% (mean absolute error) on a real bank call centre, not a clinic. On simulated clinic days the gain says more about our generator than the model.
- The next step that would show impact is a pilot at one OPD: time-and-motion before and after, missed turns, and whether staff understand the board's conflict list.

## 3. Regulator question sheet (risk R10)

Risk R10 in the [risk register](../quality/risk-register.md) says Act 843 compliance is unclear, with the trigger "DPC sheet not done by 4 Dec". These are the answers we can give from our own decisions and sources. They are not legal advice, and the Act was not re-read for this draft: one decision notes the statute page refused an automated fetch on 3 Dec.

| # | Question ([survey](../ux/research/survey.md)) | Our answer |
|---|---|---|
| D1 | Is a queue ticket special personal data? | We treat it as such, because it shows a person is seeking care, and Act 843 counts health data as special personal data. |
| D2 | Must the hospital register with the DPC before a pilot? | Yes, as the data controller (proposal §9, [budget](../quality/budget.md)). What a vendor like us needs was not found. |
| D3 | What must the notice say, and is dialling enough consent for the text? | Notice: what the number is for and when it is removed. It is on the web join page, and in the "come now" text since PR #142, so USSD and desk patients get it after joining, not before (see 1.2). Whether dialling is consent: **open**, a question for the DPC. |
| D4 | Is 30-day retention defensible? Can patients ask for earlier deletion? | 30 days: yes, by the retention rule's purpose test ([decision](../../decisions/2026-12-03-keep-phone-numbers-30-days-then-remove-them.md)). Earlier deletion on request: **not built**; staff can cancel a ticket, but that does not remove the number. |
| D5 | Are hashed numbers anonymous? | No longer relevant: we remove numbers instead of hashing them. |
| D6 | The SMS gateway may process numbers outside Ghana. What does the Act need? | **Open.** Not answered by our sources. A question for the DPC. |

R10 is closed in the [risk register](../quality/risk-register.md) as of 16 Dec: the mitigation is done (minimum data, 30-day removal, notice), and D3 and D6 become conditions for any real pilot.

## 4. AI Use Declaration: the facts it rests on

The brief makes an AI Use Declaration mandatory ([integrity rules](../../knowledge/capstone-submission-and-integrity-rules.md)). [`ai-use-log.md`](ai-use-log.md) is compiled from every file in `changes/` by `python3 scripts/ai_declaration.py`. Rerun it before submitting, because each merged PR adds a change file. `--check` says whether it is out of date.

On 16 Dec it found:

- **89 change files (this draft's included), all marked `ai_used: yes`**, with 222 rows of AI use.
- **Claude Code (Anthropic)** in 218 rows. Others, once each: OpenAI image generation, Gemini, a meeting transcription tool, and one row that names only "AI coding assistant" (its owner should name the tool).
- What AI did, in general: drafted and wrote code and tests, ran experiments and analysis, drafted decisions, requirements, plans and knowledge notes from lectures, and wrote the first full draft of the paper (allowed by the lecturer on 14 Dec, as the paper's declaration says).
- **What a person checked is not always recorded.** On 6 Dec the team [dropped the "what a person checked" column](../../decisions/2026-12-06-drop-the-person-checked-column.md), so the changes since then don't say what a person checked. Before that, 31 rows say a check is not yet done, reviewed or confirmed. 30 of them are in five of Eric's backend files, where Claude Code drafted the column in Eric's voice ("I ran `pytest -q` and saw 130 passed") for him to confirm, and he has not yet. Claude Code re-ran the checks it could on 16 Dec ([results](checks-claude-reran-2026-12-16.md)), but a re-run by the AI is not a check by a person.

The declaration must not say more than this. In particular, it should not say every AI output was checked by a person unless each author confirms it for their own work. The paper's draft declaration already leaves that as a `\todo` for each author.

## Sources

- Elemoah D. et al. "The waiting game: determinants and effects of OPD service delays in a Tertiary Health Facility." *BMC Health Services Research* 25:1545 (2025). https://doi.org/10.1186/s12913-025-13594-9
- Appiah K. *Patient Satisfaction with Waiting Time at the OPD, Holy Family Hospital, Techiman.* MPH thesis, University of Ghana (2019). https://ugspace.ug.edu.gh/handle/123456789/30766
- GSMA. *Closing the mobile disability gap in Ghana* (2022).
- Data Protection Act, 2012 (Act 843). https://ghalii.org/akn/gh/act/2012/843/eng@2012-05-18
- ACM Code of Ethics and Professional Conduct (2018). https://www.acm.org/code-of-ethics
- Team research and decisions linked inline. Figures were taken from those files, not re-fetched from the original sources for this draft.
