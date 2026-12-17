# Source provenance

Operator-supplied capture of https://www.kaggle.com/competitions/petfinder-ai-fur-good
(Overview, Rules, Submission Requirements, Scoring Rubric sections), received
2026-12-16. This is an operator capture, not an independently rendered fetch:
`webfetch` of the Overview returned only the page title (JS-rendered), see
`evidence/webfetch_2026-12-16.txt`. Deadline/reward/teamCount are independently
confirmed by Kaggle CLI in `evidence/cli_2026-12-16.txt`.

Relevant verbatim excerpts used by the checks below:

## Hard-rule / leaderboard status
"There will be no leaderboards for Hackathon Competitions."

## Timeline
"December 15, 2026 - Start Date."
"February 28, 2027 - Final Submission Deadline. All Writeups, attached Notebooks, and live demo links must be submitted and stay online through judging."
"April 30, 2027 - Anticipated Winners Announcement*"
"*Judging period subject to change based on the number of submissions received"

## Submission requirements
"Your submission must be a Kaggle Writeup submitted before the Final Submission Deadline. Each team may submit one Writeup (up to 1,500 words), which can be unsubmitted, edited, and resubmitted until the deadline. Unsubmitted drafts are not judged."
"Note: Any private Kaggle Notebook or dataset attached to your Writeup becomes public automatically after the deadline."

Required Attachments:
"Media Gallery - Include a cover image, product screenshots, and a YouTube walkthrough video of 3 minutes or less."
"Public Kaggle Notebook - Attach your reproducible data analysis or ML notebook under Project Files."
"Public Project Link - Link to your live working digital fundraising system ... plus your public GitHub repository if system code lives outside the Kaggle Notebook."
"Project Writeup - Explain who pays and how money reaches PetFinder.my, shelters, or individual rescuers, which payment or sponsor hooks are simulated, how you validated the model in your Notebook, and your estimated monthly hosting plus inference cost per 1,000 active users relative to expected funds raised."
"Do not include API keys, passwords, or private credentials in your Writeup or attached Notebook."
"If your demo requires judge-only credentials: Put the login details in a separate private Kaggle Notebook and share it with Mongrel Jedi and Martyna Plomecka as a collaborator. Do not attach this private notebook to your Writeup ... Instead, include a link to the private notebook in your Writeup so judges can find it."

## Eligibility
"Link to a working digital fundraising system ... that judges can test on fresh inputs."
"Attach a public Kaggle Notebook that runs end to end and contains the data analysis or model behind your system. Websites or apps with no data science or machine learning behind them are not eligible."
"Stick to purely digital fundraising (no physical merchandise, warehousing, or delivery logistics) and never scrape or query the live PetFinder.my website or app."

## Rubric
"Submissions are scored by PetFinder.my and Kaggle reviewers on a 100-point rubric. Each category below is graded from 0 to 4, then scaled to its weight (grade ÷ 4 × weight)."
Data Science & Modeling 30%; Impact & Viability 30%; Functionality & User Experience 20%; Operating Cost & Margin 10%; Writeup & Demo Video 10%.
Scale: 4 Excellent / 3 Good / 2 Average / 1 Poor / 0 Fail (anchors quoted in `b4_scoring.json`).

## Judging process
"Reviewers first screen all eligible entries on their demo videos, judging how clearly each one shows a working system, to shortlist the Top 100 for technical checks."

## Prizes / awards
Main Track $35,000: 1st $20,000, 2nd $10,000, 3rd $5,000.
General Awards $15,000: Budget Deployment Award $5,000 (near-zero inference/hosting cost), Community Engagement Award $5,000 (verified engagement, bot/abuse filtering), Premium Feature Award $5,000 (pet owners pay a few dollars for a tool).

## Rules excerpts
"TEAM LIMITS a. The maximum Team size is five (5)."
"Each team may submit one (1) submission only."
"WINNER LICENSE TYPE: Open Source License (OSI-approved license such as Apache 2.0 or MIT for code, and CC BY 4.0 for written documentation)"
"Competition Data ... non-commercial purposes only ... for academic research and education."
"Participants are strictly prohibited from scraping, crawling, or sending automated requests to the live PetFinder.my website or its production endpoints (historical PetFinder.my datasets hosted on Kaggle are permitted)."
"Unless explicitly permitted ... submissions may not use or incorporate information from hand labeling or human prediction of the validation dataset or test data records."
"Potential winners must return all required Prize acceptance documents within two (2) weeks ... ALL TAXES IMPOSED ON PRIZES ARE THE SOLE RESPONSIBILITY OF THE WINNERS."
