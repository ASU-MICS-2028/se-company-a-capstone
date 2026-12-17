# Ethics, social impact and AI use (#14)

Sections 1, 2 and 4 are Kobina Opei Jr.'s own words (16 Dec 2026), written from a first draft by Claude Code. Claude Code checked each section's facts against the repository. The section 3 table is Claude Code's draft, which Kobina read and agreed with.

This covers the three boxes in [plan 14](../../plans/14-ethics-social-impact-and-ai-use-declaration.md): the ethics analysis, the real-world impact for the African context, and the AI Use Declaration compiled from `changes/`. The frame is the [ACM Code of Ethics](https://www.acm.org/code-of-ethics): avoid harm, be fair, respect privacy, and be honest about risks.

## 1. Ethics analysis

### Privacy

We only store a patient's phone number, never their name, illness, or ID, while keeping numbers out of logs, showing staff a masked version, and giving paper codes at the desk to anyone without a phone. We collect the number solely to text the patient when to leave home, calculated from their travel time so they arrive just before their turn. Only the phone number is deleted 30 days after the visit rather than scrambled, since Ghanaian phone numbers are short enough that scrambling could be undone by trying every combination, while the ticket and its timestamps stay behind without the number for statistics. The remaining weak spot is that anyone using the web page can enter someone else's number and see if it is already in the queue, which reveals that the person joined today, a compromise the team accepted for the demo.

Sources: [keep numbers 30 days](../../decisions/2026-12-03-keep-phone-numbers-30-days-then-remove-them.md), [remove instead of hashing](../../decisions/2026-12-03-remove-phone-numbers-instead-of-hashing-them.md), [web numbers are unverified](../../decisions/2026-11-24-treat-web-phone-numbers-as-unverified.md).

### Consent

On the web page, patients see a notice before joining explaining that their number is kept only to text them about the visit and deleted after 30 days, and they must tick a box to agree. On USSD for button phones, there is no upfront notice, so patients only see that same statement at the end of the text message telling them when to leave, meaning anyone who cancels or is never texted never sees it. By contrast, our research interviews and survey asked for consent first, used codes instead of names, and collected no emails. Consent is still weak on USSD because we do not yet know whether dialling the code and choosing to join counts as agreeing to receive a text, an open question listed as D3 for Ghana's Data Protection Commission.

Sources: [purpose notice decision](../../decisions/2026-12-03-purpose-notice-on-the-web-page-and-in-the-first-text.md), [survey](../ux/research/survey.md), [interview guide](../ux/research/interview-guide.md).

### Fairness

Everyone joins the same queue in order whether they use USSD, the web, or a paper ticket at the desk, so owning a smartphone gives no advantage, and staff can only move someone ahead for a logged reason from a fixed list covering pregnancy, older age, disability, emergency, or fixing a mistake. The prediction model itself cannot see who a patient is, relying only on queue length and time of day. However, it could still treat some patients unfairly because in testing 8.5% were called before their predicted window began, meaning a text timed to that window could make them arrive late and miss their turn. In addition, the model was tested only on simulated clinic days and a bank call centre rather than a real Ghanaian clinic, and because early arrivals waited less in our simulation while waiting longer at Korle-Bu, its predictions could be wrong for real patients.

Sources: [research findings, F12](../ux/research/findings.md), [model card](../intelligence/model-card.md).

### Inclusion

People without smartphones, people without any phone, and people with disabilities risk being left out, given that Ghana's 2021 census counted 4.9 million people aged 15 and older without a working smartphone and GSMA (2022) found people with disabilities are 34% less likely to own a mobile phone. To include them, button phones get every queue feature over USSD and SMS without an app or data bundle, patients with no phone receive a paper code at the desk even when the internet is down, staff statuses use words rather than colours alone, and automated screen reader checks found zero issues, with a fix that reads masked numbers as "number ending 11". Even though our survey only reached seven smartphone users who all chose English, we kept USSD as a strict requirement on purpose. However, people who cannot read English or cannot read at all are still left out and must rely on desk staff or a helper until Twi is added. Deaf patients using button phones are also left out because they are not alerted when their turn is called out loud at the desk.

Sources: [personas](../ux/personas.md), [button phones get everything](../../decisions/2026-12-03-button-phones-get-everything-smartphones-get.md), [English only](../../decisions/2026-12-03-english-only-twi-is-a-future-feature.md), [accessibility check](../quality/accessibility/2026-12-16-axe-and-keyboard-check.md).

### Harm

The worst harm Twɛn could cause is delaying urgent care, misjudging how sick someone is, or making patients lose their turn and most of a day due to a stale queue or late text. To prevent this, Twɛn predicts only time rather than health and never triages, avoiding shifting clinical responsibility from a nurse to student software, while staff can always prioritise emergencies and desk arrivals, "come now" texts pause if the front desk laptop is silent for two minutes or has unsent taps, a grace period and Recall button help recover late patients, and Ghanaian number checks, join limits, and daily clinic caps stop fake joins from inflating SMS bills. Three risks remain, starting with the fact that if the laptop keeps failing to sync, "come now" texts stay held indefinitely and patients wait at home uncalled unless staff keep the laptop open and awake. A late text can also still cost someone travelling from far away most of their day despite the grace period and Recall button. Finally, we have no rule stopping a clinic from misusing the staff action log to time and judge individual workers, leaving that choice to the hospital.

## 2. Real-world impact in the African context

Long outpatient waits are a well measured problem in Ghana, with 56.4% of 274 outpatients at Korle-Bu waiting two hours or more and early morning arrivals linked to longer waits (Elemoah et al. 2025), while Holy Family Hospital in Techiman averaged 2 hours 50 minutes (Appiah 2019). Our own research also showed that clinic visits cost patients work time, with journeys taking from around 45 minutes to 2 or 3 hours, mostly spent waiting for transport rather than covering distance. Twɛn fits Ghana because it works on button phones via USSD and SMS, requires nurses to press only a few buttons, and costs roughly GHS 87,700 a year for one OPD, or about GHS 2.25 per visit. It is also built for unreliable connectivity, with lab tests showing the offline board applied all 32,550 staff taps exactly once, through four kinds of network fault, and showed staff all 128 conflicts with the cloud. However, because we have never run Twɛn in a real clinic and our model's 25% improvement over a simple rule was measured on a bank call centre, we cannot yet claim how many hours it saves until we run a pilot at one OPD and measure wait times before and after.

Sources: [budget](../quality/budget.md), `experiment/analysis/RESULTS.md`, [model card](../intelligence/model-card.md), and the papers below.

## 3. Regulator question sheet (risk R10)

Risk R10 in the [risk register](../quality/risk-register.md) says Act 843 compliance is unclear, with the trigger "DPC sheet not done by 4 Dec". These are the answers we can give from our own decisions and sources. They are not legal advice, and the Act was not re-read for this section: one decision notes the statute page refused an automated fetch on 3 Dec.

| # | Question ([survey](../ux/research/survey.md)) | Our answer |
|---|---|---|
| D1 | Is a queue ticket special personal data? | We treat it as such, because it shows a person is seeking care, and Act 843 counts health data as special personal data. |
| D2 | Must the hospital register with the DPC before a pilot? | Yes, as the data controller (proposal §9, [budget](../quality/budget.md)). What a vendor like us needs was not found. |
| D3 | What must the notice say, and is dialling enough consent for the text? | Notice: what the number is for and when it is removed. It is on the web join page, and in the "come now" text since PR #142, so USSD and desk patients get it after joining, not before (see Consent above). Whether dialling is consent: **open**, a question for the DPC. |
| D4 | Is 30-day retention defensible? Can patients ask for earlier deletion? | 30 days: yes, by the retention rule's purpose test ([decision](../../decisions/2026-12-03-keep-phone-numbers-30-days-then-remove-them.md)). Earlier deletion on request: **not built**; staff can cancel a ticket, but that does not remove the number. |
| D5 | Are hashed numbers anonymous? | No longer relevant: we remove numbers instead of hashing them. |
| D6 | The SMS gateway may process numbers outside Ghana. What does the Act need? | **Open.** Not answered by our sources. A question for the DPC. |

R10 is closed in the [risk register](../quality/risk-register.md) as of 16 Dec: the mitigation is done (minimum data, 30-day removal, notice), and D3 and D6 become conditions for any real pilot.

## 4. AI Use Declaration

Our team chose the problem and research question, visited a clinic, ran the interviews and survey with consent, designed every screen and workflow detail, made all project decisions, controlled what entered the codebase through pull requests we opened and merged, and rewrote the paper and this ethics section in our own words. Under our direction, AI tools, mainly Claude Code (Anthropic) alongside one use each of OpenAI image generation, Gemini, and a meeting transcription tool, wrote most of the code and tests, ran experiments, and drafted plans, decisions, and the first draft of the paper permitted by the lecturer on 14 Dec, with all 112 change files recording AI use. However, since 6 Dec the change files no longer record what a person checked, some earlier entries still say "not yet checked", and 77 of 114 merged pull requests have no formal approval on GitHub. Because of those gaps, we cannot claim that a person checked every AI output.

The full list is in [`ai-use-log.md`](ai-use-log.md), compiled from every file in `changes/` by `python3 scripts/ai_declaration.py`. The counts above are from 17 Dec; rerun the script after the last merge before submitting (`--check` says whether the log is out of date).

## Sources

- Elemoah D. et al. "The waiting game: determinants and effects of OPD service delays in a Tertiary Health Facility." *BMC Health Services Research* 25:1545 (2025). https://doi.org/10.1186/s12913-025-13594-9
- Appiah K. *Patient Satisfaction with Waiting Time at the OPD, Holy Family Hospital, Techiman.* MPH thesis, University of Ghana (2019). https://ugspace.ug.edu.gh/handle/123456789/30766
- GSMA. *Closing the mobile disability gap in Ghana* (2022).
- Data Protection Act, 2012 (Act 843). https://ghalii.org/akn/gh/act/2012/843/eng@2012-05-18
- ACM Code of Ethics and Professional Conduct (2018). https://www.acm.org/code-of-ethics
- Team research and decisions linked inline. Figures were taken from those files, not re-fetched from the original sources.
