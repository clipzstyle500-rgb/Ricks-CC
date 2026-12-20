# YouTube Shorts Ranking & Distribution: Evidence Base (as of Dec 2026)

Scope note: These notes separate (a) official YouTube statements, (b) third-party datasets, and (c) creator folklore. Many "Shorts algorithm" blogs carry inflated dates (e.g., "2027" titles in Dec 2026) and unsourced thresholds (e.g., "70% completion rule"). I treated those as unverified. I did not read primary video transcripts (Creator Insider). Statements attributed to Todd Sherman come from press coverage of his 2023 interview.

## 1. What YouTube has officially said about Shorts ranking signals

### Takeaway
YouTube's official line, from 2023 to 2026, is that Shorts are ranked to satisfy viewers ("the audience is the algorithm"). The main Shorts-specific metric YouTube points creators to is "viewed vs. swiped away." Satisfaction surveys, likes and dislikes, "Not interested" selections and watch history are general recommendation signals. YouTube has never published weights or retention thresholds. I found no official statement on how much replays, comments, shares or subscriber count weigh in Shorts ranking specifically.

### Cited Findings
- Todd Sherman (Shorts product lead), Aug 2023 Creator Insider interview: "The audience is the algorithm." He also said "At the core, we're trying to get videos to people they value, both in long form and short form" and "We want [viewers] to feel satisfied with [the videos]." (2023, older) — [Search Engine Journal, Aug 28 2023](https://www.searchenginejournal.com/youtube-explains-how-shorts-algorithm-works/494953/)
- Sherman on views: "What we try and do with a view is have it encode for your intent of watching that thing." YouTube does not publish exact thresholds, reportedly to prevent gaming. (2023) — [SEJ](https://www.searchenginejournal.com/youtube-explains-how-shorts-algorithm-works/494953/)
- Most Shorts traffic comes from the Shorts feed, not the shelf. Shorts are measured differently from long-form because viewers swipe through a feed instead of choosing by clicking. YouTube added a "viewed vs. swiped away" analytics metric for this. (2023) — [SEJ](https://www.searchenginejournal.com/youtube-explains-how-shorts-algorithm-works/494953/)
- Sherman, per secondhand quote: with long-form, "people actively choose what they want to watch by clicking on specific videos. That's why we measure them in different ways." So CTR matters far less for Shorts. — [SEJ](https://www.searchenginejournal.com/youtube-explains-how-shorts-algorithm-works/494953/); summarized in [vidIQ](https://vidiq.com/blog/post/youtube-shorts-algorithm/)
- Official YouTube Help (current): "The Shorts Feed is personalized to reflect what we think you want to see next." General signals listed are viewing history, search history, subscriptions, likes, dislikes, "Not interested," "Don't recommend channel," and satisfaction surveys. "User surveys that ask you to rate videos that you watched helps the system understand satisfaction, not just watch time." The page lists no Shorts-specific signal and does not mention shares. — [YouTube Help: How YouTube recommendations work](https://support.google.com/youtube/answer/16089387?hl=en)
- Rene Ritchie (YouTube Liaison), Aug 2024 Shorts FAQ series: "The algorithm follows the audience, so please the audience." He advises: "Check your Audience tab in Analytics, see which videos are growing your audience." — [Tubefilter, Aug 26 2024](https://www.tubefilter.com/2024/08/26/rene-ritchie-shorts-creator-faqs/)
- vidIQ's 2026 explainer (updated Oct 2026) also cites no YouTube-published numeric retention or swipe threshold. It points creators to the swipe-away metric in Analytics > Content > Shorts. — [vidIQ](https://vidiq.com/blog/post/youtube-shorts-algorithm/)
- Academic: an audit study says Shorts recommendations "rely almost exclusively on lightweight engagement signals such as swiping and watch duration" (simulation over ~404k videos). — [Dagtas, Cakmak, Agarwal, arXiv 2507.04534 (Jul 2025)](https://arxiv.org/abs/2507.04534)
- Academic: a related audit found that highly viewed and highly liked Shorts are disproportionately promoted along recommendation chains, which reinforces popularity bias. — [Cakmak, Agarwal, Poudel, arXiv 2507.04605 (Jul 2025)](https://arxiv.org/abs/2507.04605)
- Background: the main YouTube recommender is described as optimizing predicted watch time. Related research covers "duration bias" in watch-time prediction: longer videos naturally accrue more watch time, so models deconfound by duration (Zhan et al., KDD 2022; Zheng et al., 2022 "DVR"). I saw these only as references and did not read them. — [arXiv 2509.02543](https://arxiv.org/html/2509.02543v1)

### Inferences
- The best-supported controllable signals are (1) the share of feed impressions that are viewed rather than swiped away (the hook and first seconds) and (2) watch duration and retention. Everything else (likes, comments, shares, replays, subscribe-after-view) is plausible as a satisfaction proxy, but YouTube has not confirmed it as a Shorts ranking weight.
- The "popularity reinforcement" finding fits the observed winner-take-all distribution: one 60 s hit at 10M+ against median non-hits around 1M.

### Gaps
- No official statement found on the specific weight of replays/loops, comments, shares or subscriber count in Shorts ranking.
- I did not retrieve the original Creator Insider transcript, so exact Sherman wording comes from press coverage.
- No official 2025–2026 update to Sherman's 2023 explanation was found.

## 2. How Shorts views are counted (2025 and 2026 changes) and the implications for loops

### Takeaway
Since March 31, 2025, every start or replay of a Short counts as a public "view," so loops inflate the public count. The older threshold-based metric is now "engaged views," which drives monetization and is visible only in Analytics Advanced Mode. In Aug 2026 YouTube extended first-frame counting to long-form and live, and the Help page now mentions a Nov 2026 addition of TV co-viewing estimates. Public Shorts view counts from before and after March 31, 2025 are not comparable.

### Cited Findings
- YouTube announced the change on Mar 26, 2025, effective Mar 31, 2025. A Shorts view is now counted each time a Short "starts to play or replay." Before, a view needed a set number of seconds watched. Replays count as new views. The old metric was renamed "engaged views," shown in Analytics Advanced Mode. YPP eligibility and earnings stay based on engaged views. — [TechCrunch, Mar 26 2025](https://techcrunch.com/2025/03/26/youtube-is-changing-how-youtube-shorts-views-are-counted); [Tubefilter](https://www.tubefilter.com/2025/03/26/youtube-shorts-views-counting-stats/)
- Stated reason: creators wanted a clearer picture of how often their Shorts are seen, and the change aligns Shorts with TikTok and Reels. — [TechCrunch](https://techcrunch.com/2025/03/26/youtube-is-changing-how-youtube-shorts-views-are-counted)
- In one Creator Insider example, a Short had ~23–24k views against ~15k engaged views, roughly 63–65% engaged. (Secondhand account.) — [kw.media](https://kw.media/youtube-tips-en/youtube-updates-subscriber-list-shorts-view-definitions-and-take-a-break/)
- Current official Help: views are counted "the moment a video starts to play across all formats, including Shorts, long-form videos (VODs), and live streams." Low-quality playbacks (e.g., the same video streamed across multiple tabs) may be discarded. From November 2026, public watch-page counts include estimated co-views from TV screens. YPP earnings remain on "engaged views" and "engaged watch hours," and eligibility on "qualified views." — [YouTube Help: How engagement metrics are counted](https://support.google.com/youtubecreatorstudio/answer/2991785?hl=en)
- First-frame counting reached long-form and live on Aug 24, 2026. — [9to5Google, Aug 17 2026](https://9to5google.com/2026/08/17/youtube-view-counts-change/); [Tubefilter, Aug 18 2026](https://www.tubefilter.com/2026/08/18/youtubes-now-counting-public-views-from-the-first-frame-hoping-inflated-numbers-will-help-creators-negotiate-brand-deals/)
- One secondary report mentions 2027 YPP thresholds of 8,000 watch hours or 20M Shorts views. I could not verify this, so treat it as unconfirmed. — [search summary of secondary coverage, e.g. Uppbeat](https://uppbeat.io/blog/creator-news/the-way-youtube-counts-views-is-changing-but-your-earnings-will-stay-exactly-the-same)

### Inferences
- For the 14 Ricks Clips videos, public counts after Mar 31, 2025 include replays and very short starts. A 10.3M public count could correspond to materially fewer engaged views. Use Analytics engaged views when comparing videos across the cutover date or against older benchmarks (e.g., the 2023 Galloway data).
- A loop structure would inflate public counts directly through replays. Whether replays also raise ranking is not officially stated. Not finding a deliberate loop trick is consistent with the evidence: no official source says loops are needed to rank.
- A 60–67 s Short that holds viewers raises watch duration per impression. Under duration-aware ranking, that can favor it over a shorter Short with similar percentage retention. This is inference from the duration-bias literature, not an official statement.

### Gaps
- I did not find the official definition of the engaged-view threshold in seconds. YouTube says only that it counts viewers who "choose to keep watching."
- It is not public whether ranking uses replays, engaged views or raw starts.

## 3. Shorts length: the 3-minute change and length vs. performance evidence

### Takeaway
Since Oct 15, 2024, square or vertical uploads up to 3 minutes are Shorts. YouTube said it would "work to improve recommendations for longer Shorts" but has published no distribution data by length. Third-party data conflicts:
- Large, median-based samples (quso.ai, 2026) show median views falling as length grows past 20 s, with 61–90 s about equal to 46–60 s and 90 s+ much lower.
- Studies of top performers (Galloway/Gileta, 2023; Nate Black via vidIQ) show the biggest hits cluster at higher average view duration, around 60 s.

So median Shorts favor short lengths, while viral outliers skew toward ~50–60 s with high retention. That pattern is consistent with this channel's 60–67 s hits.

### Cited Findings
- Official: "starting on October 15, you can upload Shorts up to 3 minutes long." This applies to square or taller videos, not retroactively. YouTube said it would improve recommendations for longer Shorts in coming months. — [YouTube Official Blog: Tall updates coming to Shorts (Oct 2024)](https://blog.youtube/news-and-events/tall-updates-coming-to-shorts/); [TechCrunch, Oct 3 2024](https://techcrunch.com/2024/10/03/youtube-takes-on-tiktok-with-longer-shorts-templates-trends-and-more)
- Official: "Any Short that is over one minute in duration with an active copyright claim of any type" is blocked globally and "will not be playable or recommended." There is no channel penalty, and Shorts under 1 minute are unchanged. Official Artist Channels moved to the 3-minute rule on Dec 8, 2025. — [YouTube Help: Understand three-minute YouTube Shorts](https://support.google.com/youtube/answer/15424877?hl=en)
- Creator Insider (Jan 2025, "Phase 4"): the Shorts camera can now create up to 3-minute Shorts. — [YouTube Creator Insider on X](https://x.com/YouTubeInsider/status/1877165459461513717)
- Sherman (2023): there is no ideal duration, and storytelling matters more than hitting a target length. — [SEJ](https://www.searchenginejournal.com/youtube-explains-how-shorts-algorithm-works/494953/)
- quso.ai (published Jun 29 2026): 108,138 Shorts, each live at least 14 days, median views by length:
  - 0–10 s: 514
  - 11–20 s: 901 (peak)
  - 21–30 s: 542
  - 31–45 s: 347
  - 46–60 s: 188
  - 61–90 s: 186
  - 90 s+: 51

  No retention data. The sample is mostly small creators (median views in the hundreds). — [quso.ai](https://quso.ai/research/youtube-shorts-length)
- Paddy Galloway and Chris Gileta (Apr 2023, 60 s cap era): 5,400 Shorts, 33 channels, 3.3B views.
  - Shorts with average view duration over 50 s averaged 4.1M views; 40–50 s averaged 1.8M.
  - Shorts where under 60% of viewers "stayed to watch" (vs. swiped) rarely performed. Top performers typically had 70–90% viewed vs. swiped.
  - Older data, top-channel sample, means not medians. — [TubeBuddy](https://www.tubebuddy.com/blog/youtube-shorts-length/)
- Nate Black dataset (35B Shorts views), cited by vidIQ: Shorts around 13 s and 60 s performed best, and channels with 200+ Shorts saw steadier growth. Methodology is not shown. — [vidIQ (updated Oct 2026)](https://vidiq.com/blog/post/youtube-shorts-algorithm/)
- OpusClip claim (unverified, no data published): 15–30 s Shorts often retain more than 80%, and retention drops sharply past 45 s unless the content is engaging. — [TubeBuddy](https://www.tubebuddy.com/blog/youtube-shorts-length/)
- A meta-review notes there is no public study of measured Shorts retention by length with a stated sample. Cited averages (e.g., vidIQ 73.6%, quso 45% median) lack disclosed sample sizes. — [Hypenest](https://hypenest.ai/blogs/how-long-should-a-youtube-short-be)
- Another 2026 sample (2,210 Shorts, createthat.ai) reports 21.6% of Shorts run longer than 60 s. Its dating is inconsistent, so treat it with caution. — [createthat.ai](https://www.createthat.ai/statistics/youtube-shorts-statistics)

### Inferences
- The channel's pattern (60–67 s hits, median 10.3M, vs. <45 s at 1.7M and >67 s at 0.9M) does not match the "shorter is better" median data. It does match the Galloway finding that top-performing Shorts are long and well retained, close to a full minute of average view duration. A plausible mechanism: a complete narrated story arc of about 1 minute maximizes watch time per impression while keeping viewed-vs-swiped high. Past ~67 s, retention likely decays faster than watch time grows.
- The >67 s underperformance may also reflect YouTube's still-maturing recommendations for longer Shorts (per the Oct 2024 blog). If any audio is claimed, the copyright block on >1 min Shorts would also hurt. Worth checking for claims on the >67 s videos.
- Caution: with 14 videos, length is confounded with story quality and publish date.

### Gaps
- I found no official or large-sample public data on 60–180 s Shorts retention or distribution.
- No dataset reports median views specifically for top-1% Shorts by length.

## 4. Posting frequency, consistency and channel momentum

### Takeaway
Official statements (2023) say upload frequency itself is not rewarded: there is no hidden post-count threshold, and quality matters over quantity. I found no official statement that reduced frequency penalizes new Shorts. The "frequency matters" claims are folklore or come from unverified secondhand quotes. A drop in views after posting less is better explained indirectly: fewer lottery tickets in a hit-driven distribution, less fresh audience-interest data, and possibly lower-quality or off-format recent uploads.

### Cited Findings
- Sherman (2023): no post count guarantees success, and quality matters more than volume. — [SEJ](https://www.searchenginejournal.com/youtube-explains-how-shorts-algorithm-works/494953/)
- Sherman rejected the idea that posting multiple Shorts daily boosts visibility. He said YouTube's systems do not favor creators based on upload frequency. (2023) — [Benzinga, Aug 2023](https://www.benzinga.com/news/23/08/34020532/youtube-shorts-chief-debunks-popular-myths-no-posting-10-videos-a-day-doesnt-affect-your-performance)
- Rene Ritchie experimented with three Shorts a day in 2024, then settled on one per weekday. This was his personal practice, not an algorithm rule. — [YouTube Blog: Rene's Top Five (Jul 2024)](https://blog.youtube/creator-and-artist-stories/renes-top-five-july-25-2024/)
- Unverified folklore: a blog claims Ritchie said channels posting 3–5 Shorts a week are tested across more audience segments than those posting weekly. I found no primary source. — [Flintzy](https://www.flintzy.com/blog/youtube-shorts-not-getting-views-heres-why-your-subscribers-arent-watching-and-what-to-do-about-it/)
- Correlational third-party: channels with 200+ Shorts saw steadier view growth (Nate Black via vidIQ). Causation is not established. — [vidIQ](https://vidiq.com/blog/post/youtube-shorts-algorithm/)
- Folklore: some creators report that Shorts older than ~28–30 days stop circulating. YouTube has never confirmed this. — [Creator Tribune](https://creatortribune.com/youtube-shorts-views-stopped/)

### Inferences
- In a feed where each Short is tested on its own merits, fewer uploads means fewer chances to produce an outlier. With a hit rate of perhaps 1 in N, halving uploads halves expected hits. That alone can look like "the algorithm punished us."
- Recent underperformance may also reflect audience fatigue with a repeated format, or changes in length or quality. Compare recent uploads to the 60–67 s template before blaming frequency.

### Gaps
- No official 2025–2026 statement on whether recent channel performance or upload gaps change initial test-audience size for new Shorts.
- No public causal study of Shorts posting cadence.

## 5. Explore/exploit testing, seed audiences and delayed take-off

### Takeaway
YouTube has said early Shorts views are "exploratory": the system tests who the audience is. Press and creator coverage describe this as explore-then-exploit, where a seed audience is tested and the Short is expanded if it is received well. YouTube has never published seed sizes, phases or timing. It is consistent with official framing that a Short can stall at a few hundred or thousand views, or take off later when it finds a matching audience.

### Cited Findings
- Per SEJ's coverage of Sherman (2023), a Short may get a few hundred or thousand views and then drop off, because early views are exploratory while YouTube tests who the audience is. SEJ does not use the words "explore/exploit" or "seed audience." — [SEJ](https://www.searchenginejournal.com/youtube-explains-how-shorts-algorithm-works/494953/)
- Third-party summaries attribute an explore/exploit framing to Sherman: YouTube identifies a seed audience (explore) and, depending on reception, introduces the Short to a larger crowd (exploit). These are secondhand paraphrases. — [vidIQ](https://vidiq.com/blog/post/youtube-shorts-algorithm/); [Buffer](https://buffer.com/resources/youtube-shorts-algorithm/)
- The Shorts Feed is personalized per viewer, and you "must have enough recent watch history" for relevant recommendations. — [YouTube Help](https://support.google.com/youtube/answer/16089387?hl=en)
- Academic: watch-duration and engagement signals steer Shorts recommendation chains, and popular, liked videos get amplified, a rich-get-richer dynamic. — [arXiv 2507.04605](https://arxiv.org/abs/2507.04605)

### Inferences
- Delayed take-off is consistent with per-viewer matching: a Short can sit at a low level until it is tested on an audience cluster where viewed-vs-swiped and retention are strong, then expand quickly. Pull daily view curves for the 14 hits to see whether they broke out on day 1–2 or later.
- "Seed audience" is not necessarily subscribers. Official framing is per-viewer interest, so a channel's past viewers' interests likely shape early tests. That last point is inference.

### Gaps
- No official numbers on test-batch size, number of phases, or how long a Short stays eligible for expansion.
- No verified source for the "Shorts stop circulating after ~30 days" claim.

## 6. Third-party datasets on retention thresholds and viral Shorts

### Takeaway
The only widely cited quantitative retention-to-performance evidence is the 2023 Galloway/Gileta study. It found top Shorts at 70–90% viewed-vs-swiped, rarely below 60%, with average view duration over 50 s tied to 4.1M average views. Newer datasets report views by length but not retention, and widely quoted retention averages lack disclosed samples. I found no credible vidIQ, Tubular, Social Blade or Think with Google retention-threshold dataset for viral Shorts in 2024–2026.

### Cited Findings
- Galloway/Gileta (Apr 2023):
  - 5,400 Shorts, 3.3B views.
  - Viewed-vs-swiped under 60% rarely performed well; best performers had 70–90%.
  - Average view duration over 50 s meant 4.1M average views; 40–50 s meant 1.8M. — [TubeBuddy](https://www.tubebuddy.com/blog/youtube-shorts-length/)
- quso.ai (Jun 2026): 108k Shorts. Length vs. median views only, and the authors acknowledge no retention data. — [quso.ai](https://quso.ai/research/youtube-shorts-length)
- Nate Black (35B views), via vidIQ: 13 s and 60 s were the best lengths. vidIQ gives no retention thresholds and directs creators to Analytics. — [vidIQ](https://vidiq.com/blog/post/youtube-shorts-algorithm/)
- Hypenest review: there is no public, stated-sample study of Shorts retention by length. Circulated averages (vidIQ 73.6%, quso 45%) lack samples. — [Hypenest](https://hypenest.ai/blogs/how-long-should-a-youtube-short-be)
- Unverified folklore: "70% completion rate" thresholds appear in many blogs but cannot be traced to YouTube documentation. — [search summary; e.g. vibevo, virvid blogs](https://virvid.ai/blog/shorts-retention-blueprint-ai-data-signals)

### Inferences
- For checking the channel's measurements, the most defensible external benchmarks are:
  - Viewed-vs-swiped at or above ~70%.
  - Average view duration approaching the full length (about 50+ s on a 60 s Short).
  - Average percentage viewed near or above 80–100% (replays push it over 100%). This last benchmark is inference: the Galloway data does not report APV directly.

  Compare each of the 14 hits' Analytics values against these.

### Gaps
- No 2024–2026 dataset with disclosed methods links viewed-vs-swiped or APV to 10M+ outcomes.
- I found no Tubular Labs, Social Blade or Think with Google Shorts retention studies.
- No data specific to the animated or narrated-story niche.
