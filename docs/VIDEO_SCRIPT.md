# Demo video script — target <= 3:00

Record at 1280x720 or better, voice-over or on-camera. No flashy editing needed:
the rubric says "Flashy video editing earns no extra points". Show the real system.

| Time | On screen | Say |
| :--- | :--- | :--- |
| 0:00–0:15 | Demo banner + hero stats | "This is SecondChance Match. Every pledge, sponsor match and payout you'll see is simulated — no real money moves. The catalogue has 3,972 rescue pets scored by the attached notebook." |
| 0:15–0:45 | Catalogue grid, filter to High urgency, open a card | "The model estimates rehoming urgency from the pet's historical profile. High-urgency pets get featured first and a bigger simulated sponsor match. The score is a calibrated probability, not a donation prediction." |
| 0:45–1:20 | Click "Pledge RM 2"; show ledger and sponsor match increment | "One tap records a simulated RM2 pledge and an RM1 sponsor match. The demo dedupes per pet per device and rate-limits pledges — those safeguards are simulated too. The illustrative split is 60% PetFinder.my, 30% shelter, 10% rescuer." |
| 1:20–1:55 | Fresh-profile form: type a new profile, submit | "Judges can test fresh inputs here. This runs the notebook's lightweight logistic model entirely in your browser — no API call. It scored 0.614 out-of-fold AUC. The catalogue uses cached scores from the stronger 0.688 model." |
| 1:55–2:15 | Unlock Profile Builder snippet | "A simulated $2 donation unlocks a shareable adoption-page snippet — the premium layer. Nothing is charged." |
| 2:15–2:40 | Notebook URL and metrics table on screen | "The public Kaggle notebook shows the grouped 5-fold validation: 0.688 AUC versus 0.565 heuristic, ECE 0.017, with honest weak slices. Hosting is static and inference is cached or browser-side, so cost per 1,000 users is about RM0–1.50." |
| 2:40–2:55 | Demo URL and repo URL on screen | "Live demo and open-source code are linked in the Writeup. All funds shown are simulated." |

Capture screenshots for the media gallery at 0:10 (hero), 0:35 (catalogue),
1:35 (fresh-input result), and 1:05 (ledger). Upload the video to YouTube,
unlisted or public, and paste the URL into `writeup/WRITEUP.md`.
