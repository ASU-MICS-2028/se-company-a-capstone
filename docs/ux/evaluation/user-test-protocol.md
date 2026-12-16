# User-test protocol: five tasks and SUS

Part of the usability evaluation for [#30](https://github.com/ASU-MICS-2028/se-company-a-capstone/issues/30).

**Status: not run.** No user test and no SUS questionnaire has been done for Twɛn yet. This page is a ready-to-use plan so the team can run them. Until results are added here, nothing in the paper or the slides should report SUS scores or user-test results.

## Who and how many

- **3 to 5 people.** At least one patient-side participant uses a button phone, or the USSD simulator, for tasks 1 and 2 (the issue's "done when"). At least one is a nurse or someone who has worked an OPD desk, for task 5.
- Patient-side tasks (1 to 4) and the staff task (5) can be done by different people. Each person does only their side and fills in one SUS form for it.
- A facilitator reads the tasks and keeps time. A second teammate takes notes, if possible.

## Before the session

- **Phones and numbers.** Participants never use their own phone number. For USSD, use a team phone and SIM. For the web page, use only the test numbers `+233244000111` or `+233244000222`.
- **USSD.** The class's shared-code simulator never saves a join or a cancel (it answers "This is the simulator, so nothing was saved"), so tasks 1 and 2 can't finish there. Use the team phone on the live code once #120 works, or the Africa's Talking sandbox simulator against the demo stack (`scripts/demo.sh`).
- **Web and board.** The demo stack, or the frontend on the mock API (`cd frontend && npm run dev`). On the mock, the board needs no sign-in and the web join works with the test numbers.
- **Print** one notes sheet and one SUS form per participant (below). No laptop recording, no audio, no photos of faces.

## Consent (read aloud, then record only "yes" or "no")

> We are testing Twɛn, not you. It takes about 20 minutes. Please say out loud what you are thinking as you go. We write down what you do and say, but not your name, your phone number or anything about your health. You can stop at any time, and that is fine. Is that OK with you?

If the answer is no, thank them and stop. Write "Consent: no" and nothing else.

## The five tasks

Read each task exactly as written. Don't point at buttons or explain the screens. If someone is stuck for 2 minutes, or asks for help twice, help them and mark the task "with help".

| # | Channel | Read this to the participant | Counts as done when | Watch for (from the expert review) |
|---|---|---|---|---|
| 1 | USSD | "You want to see the nurse at the clinic today. Getting there takes you about 40 minutes, with the wait for a trotro. Use this phone to join the queue." Then, after the screen closes: "What is your ticket number, and when should you leave home?" | A ticket is issued with travel band 3 (30-60 min), and they can say the code and the leave time | Do they choose the ride time instead of ride plus wait (F09)? Can they recall the code once the screen is gone (F02)? |
| 2 | USSD | "Your plans have changed and you can't come today. Use the phone to give up your place." | The ticket is cancelled | Any press of 1 they didn't mean (F01). Do they know it worked? |
| 3 | Web | "You are joining the queue for your mother from your phone. Use the number on this card [`+233244000111`]. It takes 30 to 60 minutes to get here." Then: "When should you leave work?" | A ticket page opens, and their answer matches the page (a clock time, "leave soon" or "leave now") | What they do with "Leave soon" next to "we'll text you" (F06). Do they tick the consent box first time? |
| 4 | Web | "You closed the page by mistake. Find your mother's ticket again." | They reach the ticket page or the USSD "Check my ticket" screen within 3 minutes | Do they think of the browser history or a bookmark? Does the not-found page help them (F03)? |
| 5 | Staff board | "You are the nurse at the OPD desk. Patient B-011 is standing in front of you. Check them in, then call the next patient." Then the facilitator turns the laptop's Wi-Fi off: "The internet has gone. A man with no phone has just walked in. Give him a number." Then Wi-Fi back on: "The internet is back. Is there anything you need to do?" | B-011 checked in, next patient called, walk-in issued with a number they can read out, and after reconnecting they say whether anything needs action | Time to find B-011 (F05). Do they read the walk-in number out correctly (F17)? Does the old "saved on this laptop" line confuse them (F12)? (For task 5 to run offline, tick "This is the front desk" before the session.) |

## What to write down (per participant)

Use a code (P1, P2 ...), never a name.

| Field | Example |
|---|---|
| Participant | P3 |
| Side | Patient / Staff |
| Phone used | Button phone (team SIM) / Smartphone / OPD laptop |
| Consent | Yes |
| For each task | Done / Done with help / Not done; time in minutes; wrong key presses or taps; what they said, in a few words (no names, no health details) |
| SUS score | from the form below |

Afterwards, put each problem into a GitHub issue (no personal details), linked to the finding it matches (F01 to F28) or as a new one.

## SUS form

The System Usability Scale (Brooke, 1996). Give it straight after the tasks, before any discussion. Read the statements aloud if the participant prefers. Each answer is 1 (strongly disagree) to 5 (strongly agree). Say "this system" means the part they used (the USSD menu and texts, the web page, or the staff board).

| # | Statement | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|---|
| 1 | I think that I would like to use this system frequently. | | | | | |
| 2 | I found the system unnecessarily complex. | | | | | |
| 3 | I thought the system was easy to use. | | | | | |
| 4 | I think that I would need the support of a technical person to be able to use this system. | | | | | |
| 5 | I found the various functions in this system were well integrated. | | | | | |
| 6 | I thought there was too much inconsistency in this system. | | | | | |
| 7 | I would imagine that most people would learn to use this system very quickly. | | | | | |
| 8 | I found the system very cumbersome to use. | | | | | |
| 9 | I felt very confident using the system. | | | | | |
| 10 | I needed to learn a lot of things before I could get going with this system. | | | | | |

**Scoring.** For items 1, 3, 5, 7 and 9, take the answer minus 1. For items 2, 4, 6, 8 and 10, take 5 minus the answer. Add the ten numbers and multiply by 2.5. The score runs from 0 to 100. About 68 is the commonly quoted average (Sauro, 2011), so above 68 is better than average.

With 3 to 5 people, report each score and the range, and the mean only as a rough guide. Don't compare channels on SUS alone with numbers this small.

Some SUS words ("cumbersome", "integrated") are hard for people who read short English. If a participant asks, explain in plain words or in Twi, and note that you did. Don't change the statements on the form.

## Reporting

Add a `results.md` next to this file with the date, the number of participants by side and phone, each task's outcome, each SUS score, and the problems found. Then update the [README](README.md) to say the tests were run. Keep the "not run" line until then.

## References

- Brooke, J. (1996). SUS: a "quick and dirty" usability scale. In *Usability Evaluation in Industry*, 189-194. Taylor and Francis.
- Sauro, J. (2011). *A Practical Guide to the System Usability Scale.* Measuring Usability LLC.
