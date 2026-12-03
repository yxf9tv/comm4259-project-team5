# Final Presentation Plan: Team 5

This is the plan the team works from for the final presentation video. The goal is an **A**.

The official grading scale reads:
- **B+** for meeting expectations (the most common grade)
- **A−** for exceeding them
- **A** "somewhat rare and reserved for super efforts that are near-perfect"

The three example decks on Canvas got a **B+**. Prof. Li's main criticism was that they had too much text. Every choice below follows from that.

Sources:
- Canvas: *COMM4259_Project_Instructions_Fall2026.pdf*, *COMM4259_Project_Presentation_Guidelines_Fall2026.pdf*, the discussion "Final Presentation Videos"
- The examples *McAfee_BusinessAnalytics1.pdf*, *TGC_BusinessAnalytics1.pdf* and *KateSpade_AmySegment1.pdf*
- Prof. Li's advice in class
- This repo: `README.md`, `reports/`, `DECISIONS_AND_ASSUMPTIONS.md` and `dashboard/app.py`

---

## 1. Deadlines and deliverables

| When (Eastern time) | What | Who | Done |
|---|---|---|---|
| Before recording | Fix the threshold issue (section 9, item 1) and add what Prof. Li taught on 11/30 and 12/2 to the dashboard and the analysis | [name] | ☐ |
| Sat 12/5, 11:59 pm | Original video file in `video/` in this repo. Over 100 MB: upload to Google Drive or Dropbox ("anyone with the link can view and download") and push `video/video_link.md` with the link | [name] | ☐ |
| Sat 12/5, 11:59 pm | Video posted in the discussion "Final Presentation Videos", in the format in section 2 (one post per team) | [poster] | ☐ |
| Sat 12/5, 11:59 pm | Submit to "Project Presentation Submission": video link, **PowerPoint slides (.pptx)**, screenshot of the post | [poster] | ☐ |
| Sun 12/6, 11:59 pm | **Each of us** watches the other teams' videos in our section and posts one question on at least **two**, as a reply to their post, starting with `Question from <your name>, Section 00X:` | everyone | ☐ |
| Mon 12/7, in class | Q&A in our regular room: Section 001 in RRH 118, Section 002 in RRH 227. Each team gets 10 minutes: a short summary (in our own words, or a short part of the video), then questions from Prof. Li and the other teams. Prof. Li posts the team order on Canvas. | everyone | ☐ |
| Wed 12/9, 11:59 pm | **Each of us** submits the "Project Peer Evaluation" | everyone | ☐ |

Video link rules:
- YouTube must be **Unlisted**, not Private. Google Drive and Dropbox must be set to **Anyone with the link**.
- Open the link in a **private browser window** before posting and check that it plays.
- The GitHub website accepts only 25 MB, so push the video from VS Code or the terminal.
- 11:59 pm Eastern on Saturday is 5:59 am Sunday in the Netherlands.

## 2. Discussion post (copy, fill in, post)

```
Section 00X - Team 5 - Which Tanzanian Water Pumps Need a Repair Crew?

Section: 00X ([11:00 a.m. / 2:00 p.m.])
Team: Team 5
Team members (in speaking order): Angela Luo, Braden Cruz, Jesk Jongstra, Lawson Mitchell, Ibrahim Sumer
Project title: Which Tanzanian Water Pumps Need a Repair Crew?
Business question (one sentence): With a limited number of crew visits, which water pumps should Tanzania's Ministry of Water and RUWASA send repair crews to first?
Video link: <link>
Length: <mm:ss> (10:00 maximum)
Who speaks when:
  0:00-1:45   Angela  - our bottom line, the client, the problem and the business objectives
  1:45-3:25   Braden  - the data and the predictive model
  3:25-6:40   Jesk    - dashboard walkthrough (3:00 demo)
  6:40-8:20   Lawson  - why pumps break, and the cost-benefit analysis
  8:20-9:40   Ibrahim - recommendations and conclusion
```

Every member must speak, and **each speaker's name must be on screen when that person starts**. Use a caption or the name on the slide, and add it to the screen recording too.

## 3. What is graded, and how we go from B+ to A

**What Prof. Li grades.** The presentation is 60% of the project grade, scored with the Project Evaluation Rubric on Canvas. Prof. Li grades three things:
1. **CRISP-DM rigor and relevance.** How substantive the effort was, how meaningful the insights are, and how much value the client gets.
2. **Slides and recorded presentation**, and how well we answer in the Q&A.
3. **The dashboard demonstration.** How clearly the app shows the results and their value to the client.

The peer evaluation and the **commit history** can adjust individual scores. Wrong results, or results that don't follow how the course teaches the methods (for example, a model evaluated on its training data), get a grading penalty.

**Rules from the guidelines and from Prof. Li**

| Requirement | What we do |
|---|---|
| 10-minute video maximum; every member speaks; name on screen | Five speakers, 9:40 total, a name caption at every change |
| Dashboard walkthrough of 2–3 minutes, focused on **one or two results the client would act on** (e.g., moving the threshold and showing how the expected value changes), not a tour of every tab | **3:00** on two results: the threshold and the budget priority list (section 5) |
| About 7 minutes of talking with the slides (Prof. Li) | 6:40 on slides |
| 10–12 slides, plus 8–10 in an appendix for the Q&A (8 according to Prof. Li) | **12 main slides + 8 appendix** |
| Consulting style, KPI-driven, insights combined with business intuition, solid takeaways | Every slide title is a takeaway with a number in it |
| Story-like flow, "not a choppy amalgamation of milestones" | One storyline (section 4) and a progress bar on every slide |
| Problem and client in 1–2 slides, a strong **BLUF**, plus the **presentation outline** | Slides 2–3; the outline sits on the BLUF slide and the progress bar repeats it |
| Business understanding: for each business objective, the analytics used and the result | Slide 4: objectives → analytics → result |
| Predictive analytics: how effective, and the **key variables**. Show the destination, not the journey; other models go to the appendix | Slides 6–7 |
| Descriptive analytics, required ("one type of descriptive analytics") | Slide 8: what makes pumps break (Management insights tab) |
| Cost-benefit after the predictive and descriptive parts; the detailed cost matrix goes to the appendix | Slide 10 shows the value; the cost matrix is in A5 |
| Recommendations for both the predictive and the descriptive part, plus next steps; a short conclusion on the value | Slides 11–12 |
| AI is allowed for the slides; disclose all AI use in `AI_USE_LOG.md` with sessions in `ai_sessions/` | Log every session, including the ones for the slides |
| Dashboard: numbers come from the code, never typed in by hand; no generative AI inside the app | Check before recording |
| **Project Evaluation Rubric** (Canvas > Modules > Project) | **TODO: still not in the repo.** Paste it into section 10. |

**What the B+ examples did, and what we do better**

| Example | Good, so we keep it | Why it stayed at B+, so we avoid it |
|---|---|---|
| McAfee (phishing) | Takeaway titles ("Key Susceptibility Insights #1"); memorable cluster names (The Good / The Bad / The Ugly); a clear value statement (+6% B2B adoption, −11% B2C churn); the failed first attempt honestly placed in the appendix | Slides full of bullets; the results are a dense metrics table; the next steps are three words ("Educate, Comply, Personalize") with no numbers, owner or timeline |
| TGC (The Great Courses) | An agenda and a **navigation bar on every slide**; takeaway titles; personas with names; one value figure (USD 1.98 M a year) | Paragraphs of text on the opening slides; the guidelines themselves mark one slide "need better visualization"; accuracy as the headline metric; long persona text |
| Kate Spade ("Amy") | A **hook** to open (a quote); one persona the whole story is built around; a clear strategy that follows from the data | A full survey table on a slide; many bullet lists; benefits as two bullet columns |

Our A-level moves:
- **A human hook and one hero.** A village of about 150 people whose pump is broken. We come back to it at the end.
- **One visual per slide and one number per point**, with about 25 words of body text at most.
- **Business metrics, not accuracy**: pumps found, wasted trips, USD, person-days of water.
- **Recommendations with an owner, a frequency and a number**, linked to both the predictive and the descriptive part.
- **Honest limits**, said once in the video and covered in depth in the appendix. This is what keeps us safe in the Q&A.
- **The dashboard as proof.** Two results, in Kiswahili for the managers who use it.

## 4. Main deck: 12 slides, one story

The storyline:
1. **The problem.** Pumps break and nobody knows which ones.
2. **Our answer.** Rank pumps by risk.
3. **The proof.** The dashboard.
4. **Why it works.** What drives risk, and why pumps break.
5. **The money.** What it is worth.
6. **What the Ministry should do.**

The progress bar on every slide reads: *Problem · Predictive · Dashboard · Descriptive · Value · Advice*.

| # | Speaker | Slide title (states the point) | Main visual | Key number(s) |
|---|---|---|---|---|
| 1 | Angela | Cover: *Which water pumps need a repair crew?* | Full-bleed photo, team names | none |
| 2 | Angela | Almost half of Tanzania's water pumps need a crew, and nobody knows which ones | One big number with a short line | **45%** of the recorded pumps need a crew; the median pump serves **150 people**; inspections are ad hoc |
| 3 | Angela | BLUF: send crews by predicted risk, and find 95% of broken pumps for less money | Three big numbers, with the outline underneath | **94.75%** found · **53%** fewer wasted trips · **9.3%** lower cost |
| 4 | Angela | Each objective has an analysis and a result | 3-row table: objective → analytics → result | Find broken pumps → random forest → 94.75% recall · Fewer wasted trips → cost-based threshold → −53% · Know why pumps fail → risk factors → age and payment |
| 5 | Braden | 59,400 records, cleaned to 48,504 we can trust | Funnel 59,400 → 48,504 | 34.9% zero construction years; 1,812 fake coordinates; 18.3% of rows dropped |
| 6 | Braden | Our model meets all five success targets | 5 targets with check marks | Recall 94.75% (> 85%) · F1 0.82 (> 0.75) · −53% wasted trips (≥ 25%) · +7,681 found · USD 587,677 < 647,605 |
| 7 | Braden | [Top 3 features from the notebook] drive the risk score | Bar chart of the top features | [top 5 importances from the notebook] |
| 8 | Jesk | The dashboard, built for the managers who use it | Title card, then the **3:00 recording** (section 5) | Kiswahili: only **21.7%** of adults are literate in English |
| 9 | Lawson | Old pumps and communities that never pay break most | 2–3 bars (high vs low group) | Over 30 years: **66%** vs 0–5 years: **28%** · Never pay: **56%** vs pay annually: **25%*** |
| 10 | Lawson | Same budget, almost twice the repairs | Two bars at a 40% budget, model vs random; a small note "a missed pump costs 8× a wasted trip" | **16,367 vs 8,686** found · **+7,681** repairs · **34.6 M** person-days of water · cost **−9.3%** |
| 11 | Ibrahim | Three moves for the Ministry and RUWASA | 3 cards (who, what, how often) | (1) Predictive: dispatch by risk score above 0.25, ranked every [month] · (2) Descriptive: a replacement budget for pumps over 20 years, plus support for water-fee schemes · (3) A [__]-month pilot in [region], then retrain and scale |
| 12 | Ibrahim | Fewer wasted trips, more villages with water | Back to the opening photo, the 3 BLUF numbers, next steps | Same numbers as slide 3, so the story ends where it began |

\* Check against the Management insights tab before you put it on the slide (section 8).

Changes to the current deck scaffold:
- **Fairer split (12/3):** Angela also presents the business objectives; Lawson presents why pumps break right after Jesk's demo (which ends on the Management insights tab), plus the value slide.
- **The BLUF is now slide 2 and the problem slide 3**, because the rubric asks: *“Did the presentation begin with a strong BLUF?”* (Built in the deck on 12/2.)
- The separate **"approach"** slide goes. The journey (merging classes, the threshold) moves into slides 4 and 6 and the appendix, because the guidelines say to show the destination, not the journey.
- **Drivers** stays: the guidelines ask for the key variables.
- **Segments** becomes slide 8, the risk factors. The repo has no clustering, and descriptive statistics count as descriptive analytics.
- The **cost matrix** moves to A5.

## 5. Dashboard walkthrough: 3:00 (Jesk)

Tabs in the manager view: **Overview · Which pumps to visit · Management insights**. The analyst tabs (Model playground, Data, Data exploration, Data preparation) appear when `?view=expert` is in the address. The deck still says "Model and Value tab", so update it.

| Time | Show | Say (one line) |
|---|---|---|
| 0:00–0:15 | Sidebar: switch **English → Kiswahili** and back | "We built this for the district water managers. Many don't work in English, so it runs in Kiswahili too." |
| 0:15–1:30 | **Result 1:** Which pumps to visit, threshold 0.25, then 0.50 | "At 0.25 we catch 94.75% of broken pumps for USD 587,677. At 0.50 the cost jumps to USD 706,087, because a missed pump is expensive." |
| 1:30–2:30 | **Result 2:** budget view at 40% and the priority list | "With visits for only 40% of pumps, our ranking finds 75% of broken ones, against 40% for a random choice. This is the list a crew starts with on Monday." |
| 2:30–3:00 | Management insights map, then back to the Overview | "Where to look first, and why: old pumps and communities that never pay." |

Rehearse the exact clicks. Write the numbers that appear into the slides so the slides and the app agree.

## 6. Appendix: 10 slides (Q&A only)

Updated 12/3: A6 (how we built the costs) and A7 (all sources) were added, so the threshold sweep, verification and Kiswahili slides are now A8–A10. 10 is the maximum the guidelines allow (8–10). Drop A7 if the team wants to stay at Prof. Li's 8–9.


| # | Slide | Merges from the current scaffold | Answers the question |
|---|---|---|---|
| A1 | Data quality and preparation decisions | A1 + A2 | "Why did you drop 18.3% of the rows?" |
| A2 | Model comparison, and what we tried that didn't work | A3 + A10 | "Why random forest?" (RF 0.821 / GB 0.812 / DT 0.783 / LR 0.767 CV F1; 3 classes: F1 0.69; without visit-only features: F1 0.78) |
| A3 | Confusion matrix at the chosen threshold | A4 | "How many mistakes?" (TP 4,115 · FP 2,506 · FN 228 · TN 2,852) |
| A4 | Decision tree and feature importances | A5 | "Show the model" |
| A5 | Cost matrix, sources and sensitivity | A7 | "Where do USD 39 and 326 come from?" (savings range from 0.5% at USD 7 per trip to 36.2% at USD 268) |
| A6 | Threshold sweep 0.10–0.90 (chosen on cross-validation) | A8 | "Why 0.25?" |
| A7 | Verification of 3 dashboard numbers, and AI use | A9 | "Did you check the dashboard?" |
| A8 | Why the dashboard offers Kiswahili | A11 | "Why two languages?" (2022 census: 21.7% literate in English; 60.9% literate in Kiswahili only) |

The A6 "segment centroids" slide is dropped (no clustering in the repo).

## 7. Slide and delivery rules (our style, not text-heavy)

**Slides**
- The title is the takeaway in one sentence, with a number where possible. A reader who only reads the titles gets the whole story.
- One visual per slide: a big number, a chart, a photo or a screenshot. No bullet lists of more than 3 lines and no full tables in the main deck.
- At most about 25 words of body text. Everything else goes in the speaker notes or the appendix.
- The same numbers everywhere: slide 3 = slide 12 = the dashboard = `README.md`.
- Same fonts, colours and title position on every slide; the progress bar at the bottom; the Tanzania colours as accents.
- Show the speaker's name on screen when each person starts.

**Delivery**
- Open with people: "One pump in two in our data needs a repair crew. Each serves about 150 people, and nobody knows which ones are broken."
- Talk to the camera with energy; don't read the slides. Every speaker ends with a one-line hand-off to the next.
- Keep it under 10:00. Aim for 9:40 and time each part in rehearsal.
- Everyone can explain every dashboard tab and every appendix slide; Prof. Li asks individual students.

## 8. Numbers we use (single source of truth)

| Number | Value | Source |
|---|---|---|
| Records / modelled pumps | 59,400 / 48,504 | README, data |
| Share needing a crew | 45% (44.8% after preparation) | README, prepared data |
| Best model | Random forest, macro F1 0.821 (CV) / 0.820 (test), AUC 0.91 | `reports/model_comparison.csv` |
| Threshold | 0.25 (lowest cost in the 0.10–0.90 sweep) | `reports/EVALUATION_DECISIONS.md` |
| Recall on "needs crew" at 0.25 | 94.75% | README |
| Visits / wasted visits (test, 9,701 pumps) | 6,621 vs 9,701 / 2,506 vs 5,358 (−53%) | README |
| Expected cost | USD 587,677 vs 647,605 (−9.3%); USD 706,087 at 0.50 | README |
| Budget view, 40% of pumps | 16,367 vs 8,686 found; +7,681 repairs; 34.6 M person-days | README |
| Cost matrix (USD per pump) | TP 101 · FP 39 · FN 326 · TN 0 | README |
| Risk factors (share needing a crew)* | Over 30 years 66% vs 0–5 years 28% · Never pay 56% vs annually 25% · Mono pumps 61% vs Nira/Tanira 32% · Below 500 m 52% vs above 1,500 m 29% | Management insights tab |
| English literacy (aged 15+) | 21.7%; Kiswahili only 60.9% | NBS, 2022 Census, Education and Literacy Monograph, Table 2.8 |

\* Calculated on the 48,504 prepared pumps, for groups of at least 300 pumps. Copy the exact figures from the Management insights tab before you put them on a slide.

If the threshold is re-chosen on cross-validation (section 9, item 1), **update every number in this table that depends on it** before building the slides.

## 9. Q&A preparation: questions to expect

1. **The threshold 0.25 was chosen on the test set. Isn't the result optimistic?** This is exactly the kind of pitfall the instructions penalise. **Fix it before recording:** choose the threshold on cross-validation predictions, then report the test result once.
2. *Random choice as the baseline overstates the gain.* Yes. It stands in for the ad hoc process, so +7,681 is an upper bound.
3. *USD 0.05 per person-day is your own assumption.* Show the sensitivity (A5).
4. *Water quantity, quality and payment are only known after a visit.* Without them the model still meets every target (F1 0.78, recall 93.8%).
5. *What about the 18.3% of pumps you dropped?* They stay under the current process (A1).
6. *Why do the dashboard and the notebook differ slightly?* The two encode text columns differently (4,108 vs 4,115 TP). See A7.
7. *Prepare a 1-minute spoken summary for the start of the Q&A slot.*

## 10. Rubric check

Rated 1–3 per line (3 = exceeds, 2 = meets, 1 = below expectations).

| Rubric line | Where we cover it | Status |
|---|---|---|
| Overview and BLUF: did the presentation **begin** with a strong BLUF? | Slide 2 (BLUF and outline), slide 3 (problem) | ✅ |
| Business understanding: objectives identified, analytics aligned with them | Slide 4: objective → analytics → result | ✅ |
| Predictive and descriptive analytics: model effectiveness, an interesting descriptive part, key variables | Slides 6, 7, 8 | ✅ (fill in the dashboard screenshot) |
| Cost-benefit analysis and recommendations | Slides 10, 11, 12; A5 | ⚠️ the pilot region, length and ranking frequency are still open |
| Dashboard demonstration: one or two results the client would act on, clearly, with their value | Slide 9 and the 3:00 recording (threshold and budget list) | ⚠️ recording to do |
| Recorded video: clear, story-like, every member speaks, names on screen | Name pills on every slide; caption the recording | ⚠️ recording to do |
| Slides: graphics and text, layouts, details in the appendix | 12 main slides + 8 appendix | ✅ |
| Q&A: answer effectively; each member can explain any part of the dashboard | Section 9 and the appendix | ⚠️ rehearse |

## 11. Final checklist before posting

- [ ] **Remove the timestamps** from the name pills and the dashboard slide (keep the names). They all use one class: set `.time { display: none; }` in `deck.css`, or ask Claude
- [ ] Timing check: Angela 1:45 (slides 1–4) · Braden 1:40 (5–7) · Jesk 3:15 (slide 8 + the **3:00 dashboard demo, inside the 10:00**) · Lawson 1:40 (9–10) · Ibrahim 1:20 (11–12) = 9:40
- [ ] 12 main slides + 8 appendix; no slide over about 25 words of body text
- [ ] Every number matches section 8 (after the threshold fix)
- [ ] Names on screen at each speaker change; total length under 10:00 (write mm:ss in the post)
- [ ] Dashboard part: 2–3 minutes, two results, nothing typed in by hand
- [ ] Deck exported as **.pptx** for the submission
- [ ] Video Unlisted / Anyone with the link; tested in a private window
- [ ] Video file or `video/video_link.md` pushed
- [ ] Post made; screenshot taken; submission done
- [ ] Each member: questions on 2 other teams by Sun 12/6; peer evaluation by Wed 12/9
