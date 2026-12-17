---
title: Model the README on the class's two gold-standard repos
tags: [course, readme, docs]
source: "Two class repos the team picked as models on 17 Dec 2026"
---

# Model the README on the class's two gold-standard repos

Before writing or reworking the root `README.md`, open these two and copy their shape, not their content:

- <https://github.com/ASU-MICS-2028/mle-group-1-capstone>
- <https://github.com/ASU-MICS-2028/cc-group-3-prosit-3>

What they share:

1. A centred animated hero (`docs/media/*.gif`), then a centred `h1` phrased as the question the project answers, a one-line tagline and a short link bar.
2. An "At a glance" table near the top: product, users, architecture, question, method, headline result.
3. Mermaid diagrams styled with `classDef`, so they read as designed pictures, not default boxes.
4. A GIF or figure in most sections, taken from the talk, so the README and the talk tell one story.
5. A team table with GitHub avatars and one line on what each person owned.
6. Results with their numbers and sources, then how to reproduce them, where things are, limits, and the AI-use declaration.

Rules that keep it honest:

- Every number in a GIF, figure or alt text must match its source (`RESULTS.md`, the paper). Check the GIF's last frame, not your memory of it.
- Alt text says what the image shows, numbers included, so a screen reader gets the same facts.
- Keep GIFs under about 1 MB each (12 fps and a 128-colour palette are enough).
- When a result changes, update the README, the talk and the paper together.
