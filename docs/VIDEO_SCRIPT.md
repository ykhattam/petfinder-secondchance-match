# Demo video script — target <= 3:00

A completed 1:41 recording exists at `../media/demo_walkthrough.mp4`: real browser
interactions, flite-synthesised narration and burned-in captions. Upload it to YouTube
(or re-record with a human voice using the timings below). No flashy editing: the rubric says
"Flashy video editing earns no extra points". Show the real system, no speed-up, real data.

| Time | On screen | Say |
| :--- | :--- | :--- |
| 0:00–0:15 | Demo banner + hero stats | "This is SecondChance Match. Every pledge, sponsor match and payout is simulated — no real money moves. The catalogue has 3,972 rescue pets scored by the attached notebook." |
| 0:15–0:45 | Catalogue grid, filter to High urgency, open a card | "The model estimates rehoming urgency from historical profiles. High-urgency pets get featured first and a bigger simulated sponsor match. The score is a calibrated probability, not a donation prediction." |
| 0:45–1:20 | Click "Pledge RM 2"; show pledged → verified → paid and the sponsor pool | "A pledge moves through pledged, verified and paid states inside a declared RM100 daily pool, with two verified pledges per device per day, dedupe and a velocity limit. Real corporate matching is verified before disbursement; this mimics the shape without moving money." |
| 1:20–1:55 | Fresh-profile form + listing coach result | "Judges can test fresh inputs here. This runs the notebook's exact logistic coefficients in your browser — no API call. It also gives three concrete listing fixes. Photo quality is associated with faster adoption in published studies; we make no causal claim." |
| 1:55–2:15 | Unlock Profile Builder snippet | "A simulated $2 donation unlocks a share card with a verified badge, multi-photo layout and view counter — the features real pet platforms charge for. Nothing is charged here." |
| 2:15–2:40 | Impact dashboard + cost methodology table | "The dashboard shows simulated funds unlocked, profiles improved and a sponsor leaderboard. Hosting is static and inference is cached or browser-side: RM0–2 per 1,000 users, with source links on screen." |
| 2:40–2:55 | Notebook URL and OOF AUC on screen | "The public Kaggle notebook shows grouped 5-fold validation by shelter: 0.688 AUC versus 0.565 heuristic, ECE 0.017, with honest weak slices. Live demo and code are linked in the Writeup." |

Screenshots for the media gallery: 0:10 (hero), 0:35 (catalogue), 1:05 (ledger states),
1:45 (coach result), 2:25 (impact/cost). Upload the video to YouTube (unlisted or public)
and paste the URL into `writeup/WRITEUP.md`.
