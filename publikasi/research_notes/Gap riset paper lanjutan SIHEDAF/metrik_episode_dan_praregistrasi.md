# Episode-level evaluation of AF detectors, healthy/bradycardic populations, and pre-registration / negative results in ECG machine learning

Research date: 3 December 2026. Tools: Exa web search, arXiv search, page fetches (about 40 queries, 5 full-text reads).
Not a systematic review: Scopus/Web of Science and paywalled full texts (IEEE Xplore, ScienceDirect, the standards themselves) were
not accessible. Every "not found" below means "not found with the listed searches", and should be re-checked in PubMed/Scopus
before it is written as a claim in a manuscript.

Verification tags used after each source:
- **[FT]** full text (or the relevant section) was read in this session.
- **[ABS]** abstract or publisher landing page only.
- **[SNIP]** only a search-result excerpt was seen; details (authors, DOI, numbers) should be re-checked before citing.
- **[2nd]** wording comes from a secondary summary of the primary document.

## Key question 1 — How do standards and consensus documents define and evaluate AF episodes, and how do published AF-detector studies report episode-level performance?

### Takeaway
The four EC57 statistics (episode Se, episode +P, duration Se, duration +P; any-overlap matching) are the only standardised
episode metrics for AF, and they contain neither a false-alarm-per-time statistic nor a minimum-duration rule (only an optional
exclusion of short episodes). Guidelines now openly call the 30-s convention consensus-based with limited evidence, and the
closest benchmark papers (Butkuvienė 2021, Salinas-Martínez 2021, the ICM literature) report episode Se/PPV but not false alarms
per hour on AF-free recordings.

### Cited Findings

**Standards**
- ANSI/AAMI EC57:2012/(R)2020 is a recommended practice for testing and reporting, "not a performance standard"; its scope lists
  atrial fibrillation detection, and it warns that available databases "do not yet contain a representative sample of
  nonventricular arrhythmias" and that results are "uncertain indicators of performance in clinical settings". Only the scope
  page was read; the body of the standard is paywalled. — [ANSI preview of EC57](https://webstore.ansi.org/preview-pages/AAMI/preview_ANSI+AAMI+EC57-2012+(R2020).pdf) **[FT of preview only]**
- The reference implementation `epicmp` (WFDB) defines the comparison: AF episodes start at an `(AFIB` rhythm annotation and end at
  any other rhythm annotation; reference atrial flutter is excluded (neither penalised nor rewarded); "any amount of overlap is
  sufficient to qualify a test episode as a true positive"; duration statistics weight by duration; the comparison starts 5 min
  into the record by default; options `-i time` / `-I time` "exclude episodes shorter than time (default: 0 seconds)" from
  episode (and duration) statistics. So the default is no minimum duration, and excluding episodes below a chosen length (for
  example 30 s) is an option, not a requirement. There is no false-alarm-per-hour output. — [epicmp manual, PhysioNet](https://physionet.org/physiotools/wag/epicmp-1.htm); [epicmp.c source](https://physionet.org/content/wfdb/10.7.0/app/epicmp.c) **[FT]**
- Example of an IEC/EN 60601-2-47 style report (supplement of an npj Digital Medicine 2025 paper, s41746-025-01555-9): AF episode
  Se 55% gross / 66% average, episode +P 69% / 75%, duration Se 81% / 69%, duration +P 85% / 61% on the MIT-BIH Arrhythmia
  database, plus an "atrial fibrillation false positive report (according to Table AA.8 from EN 60601-2-47 2015)" that lists false
  AF segments per record for MIT-BIH, NST and European ST-T. This suggests 60601-2-47 asks for a list of false AF time, not a rate.
  — [Springer supplementary file](https://media.springernature.com/original/springer-static/esm/art%3A10.1038%2Fs41746-025-01555-9/MediaObjects/41746_2025_1555_MOESM6_ESM.pdf) **[SNIP; parent article not read; the standard itself not read]**
- A device-oriented paper applying EC57:2012 to AF on the MIT-BIH Arrhythmia database reported gross ESe 62%, E+P 100%, DSe 92%,
  D+P 92% ("very good classification, excluding the episode sensitivity"). — [Sensors 2017;17(11):2445, doi:10.3390/s17112445](https://www.mdpi.com/1424-8220/17/11/2445) **[ABS + table; author list not retrieved]**

**Guidelines and the 30-s convention**
- 2024 ESC AF guidelines (Van Gelder IC, Rienstra M, Bunting KV, et al., Eur Heart J 2024;45(36):3314 ff.): clinical AF requires
  ECG confirmation (Class I, A). Per a secondary summary of Table 6 and the diagnosis section: the minimum duration to diagnose
  clinical AF on ambulatory ECG "is not clear and depends on the clinical context"; 30 s or more on single/multi-lead devices
  "has generally been the consensus opinion, albeit with limited evidence"; AF burden = overall time in AF during a clearly
  specified monitoring period, as a percentage; atrial high-rate episodes generally > 5 min at ≥ 170 bpm and need visual
  inspection because some are artefacts or false positives. — [Eur Heart J landing page](https://academic.oup.com/eurheartj/article/45/36/3314/7738779); wording from [MedVellum summary](https://medvellum.com/s/cardiology/topics/arrhythmias/atrial-fibrillation) **[2nd — verify wording in the primary PDF before quoting]**
- 2023 ACC/AHA/ACCP/HRS guideline (Joglar JA, Chung MK, et al., Circulation, published 30 Nov 2023, doi:10.1161/CIR.0000000000001193),
  Table 4: the AF definition has no duration threshold; AF "will always require visual confirmation"; "AF burden has been defined
  differently across studies" and is taken as episode duration or percentage of monitoring time depending on the study; the
  committee states the clinical/subclinical distinction "has become increasingly blurred". Automated algorithms are judged
  "generally sufficient to infer frequency, duration, and burden of AF" in people already diagnosed. — [Circulation](https://www.ahajournals.org/doi/full/10.1161/CIR.0000000000001193) **[FT of Table 4 and section 4.2.2]**
- EHRA position paper (Kalarus Z, Mairesse GH, Sokal A, et al., Europace, online October 2022): clinical AF = 12-lead ECG or single-lead tracing
  ≥ 30 s; listed evidence gap = clinical significance of atrial runs < 30 s. — [PMC10112840](https://pmc.ncbi.nlm.nih.gov/articles/PMC10112840/) **[FT of the definition section]**
- ESC Council on Stroke / EHRA consensus on AF burden (Doehner W, Boriani G, Potpara T, et al., Europace 2025;27(3):euaf019):
  AF burden = proportion of time in AF as a percentage of a specified, reported monitoring duration; longest episode should also be
  reported; "technical limitations of devices (including CIEDs) render them inaccurate for the reliable detection of AF episodes
  as short as 30 s"; episodes < 2 min on a CIED "may be frequently misdiagnosed", > 6 min "more accurately represent true AF";
  devices "may erroneously divide longer episodes of AF into several shorter episodes if there are periods of ventricular
  regularity"; most PPG wearables do not alert for irregularity < 30–60 min "to reduce the rate of false positives"; intermittent
  monitoring can give > 80% relative error in burden. — [Europace](https://academic.oup.com/europace/article/27/3/euaf019/8071736) / [PMC11901050](https://pmc.ncbi.nlm.nih.gov/articles/PMC11901050/) **[FT of relevant sections]**
- Steinberg JS, O'Connell H, Li S, Ziegler PD. Circ Arrhythm Electrophysiol 2018 (doi:10.1161/CIRCEP.118.006274):
  615 pacemaker patients; freedom from AF at 12 months 25.5% / 30.1% / 34.6% / 52.6% / 56.5% / 73.1% for thresholds 30 s / 2 min /
  6 min / 3.8 h / 5.5 h / 24 h; 35.8% of patients with a first episode of 30 s–2 min had no episode > 2 min at 180 days; median
  burden 0.2% vs 9.5% for first episodes 30 s–3.8 h vs > 3.8 h. Conclusion: a 30-s episode "does not predict clinically meaningful
  AF patterns". — [Circ AE](https://www.ahajournals.org/doi/10.1161/CIRCEP.118.006274) **[ABS]**
- Origin and criticism of the rule: the 30-s cut-off "was a pure extrapolation from the definition of non-sustained and sustained
  ventricular tachycardia" with "no further pathophysiological reasoning" (Wechselberger S, Piorkowski C, Europace 2019,
  doi:10.1093/europace/euz019); it is "admittedly, an arbitrary time duration" introduced in the 2007 ablation consensus document
  (Marchlinski FE, Walsh K, Guandalini GS, JACC 2020, doi:10.1016/j.jacc.2020.04.066); a 2025 comparison of the ESC, ACC/AHA and
  CCS guidelines notes that future work "may question the historic duration of 30 seconds". — [Europace reply](https://doi.org/10.1093/europace/euz019); [JACC editorial](https://www.jacc.org/doi/10.1016/j.jacc.2020.04.066); [Wolfes et al., JACC EP 2025](https://www.jacc.org/doi/10.1016/j.jacep.2024.12.018) **[ABS / SNIP]**

**Benchmark and methodology papers closest to the project's findings**
- Butkuvienė M, Petrėnas A, Sološenko A, Martín-Yebra A, Marozas V, Sörnmo L. "Considerations on Performance Evaluation of Atrial
  Fibrillation Detectors." IEEE Trans Biomed Eng 2021;68(11) (November 2021 issue), doi:10.1109/TBME.2021.3067698. Three detector types on
  SPAFDB, AFDB and LTAFDB plus simulated ECG. Key statements: episode-to-episode comparison "indicates much poorer performance than
  do the other two types of comparison" and "is rarely used, likely because it results in lower performance figures"; neither
  beat-to-beat nor segment-to-segment comparison "indicates the number of detected AF episodes"; their episode match needs overlap
  above a threshold (50% used; Se falls and PPV rises as the threshold rises, crossing at 15% vs 48% overlap for two detector
  types); one SPAFDB example: 8 annotated episodes (median 113 beats) vs 518 detector episodes (median 15 beats). Five
  recommendations: (1) separate datasets and patients for training/testing; (2) justify and report the annotation-comparison type,
  segment length and episode overlap; (3) use MCC plus Se/Sp/PPV, drop AUC; (4) test physiological and technical factors (lead,
  APB rate, noise, AF-masquerading arrhythmias); (5) "pay special attention to detection performance when the aim is to
  characterize AF episode patterns". The paper does not report false alarms per hour, does not test on AF-free databases, and does
  not study minimum-duration or gap-merging rules; it calls for "further studies ... that investigate the influence of missed and
  falsely detected episodes on pattern characterizing parameters, e.g., minimal AF episode duration". — [IEEE TBME](https://doi.org/10.1109/tbme.2021.3067698); [author copy](https://epubl.ktu.edu/object/elaba:88293575/88293575.pdf) **[FT]**
- "Atrial Fibrillation Episode Patterns and Their Influence on Detection Performance", Computing in Cardiology 2021, paper 044
  (same Kaunas/Lund group; author list not shown in the retrieved copy): on simulated 1-h ECGs, a 30-s segment-based detector
  merged consecutive brief episodes (reference burden 56% vs detected 81%), while rhythm-based detectors split long episodes
  (reference 53% vs 45–46%); with brief episodes (median 30 beats) and 80% burden, specificity fell to 70.0% / 61.7% / 31.7% for
  the three detector types. — [CinC 2021 PDF](https://www.cinc.org/archives/2021/pdf/CinC2021-044.pdf) **[FT of abstract and results]**
- Salinas-Martínez R, de Bie J, Marzocchi N, Sandberg F. Front Physiol 2021 (doi:10.3389/fphys.2021.673819): reports
  EC57 gross statistics for a CNN: AFDB channel 1 Se_Epi 96.73%, PPV_Epi 80.15%, Se_Dur 75.95%, PPV_Dur 93.40%; MIT-BIH Arrhythmia
  channel 1 Se_Epi 98.13% but PPV_Epi 8.32% ("a large number of incorrectly detected AF episodes of short duration"). Episode Se by
  true episode length: > 66.67% for < 10 s, > 80.22% for < 15 s, > 89.66% for < 30 s, > 97.45% for all. AFDB has 58 of 275
  episodes < 30 s; MIT-BIH Arrhythmia 64 of 107. NSRDB was used for training, not testing. — [Frontiers](https://www.frontiersin.org/journals/physiology/articles/10.3389/fphys.2021.673819/full) **[FT]**
- CPSC 2021 (Wang X, Ma C, Zhang X, Gao H, Clifford GD, Liu C; PhysioNet 2021, doi:10.13026/ksya-qw89): score U = Ur + weighted Ue.
  Ur = record-level class (non-AF / persistent / paroxysmal) from a penalty matrix; Ue rewards each predicted onset/offset within
  ±1 beat (+1) or ±2 beats (+0.5), weighted by Ma/max(Mr, Ma) so over-segmentation lowers the score; AF and AFL are scored as one
  class; an AF episode has at least 5 beats; 730 + 706 training records; hidden test set never released. No episode Se/PPV and no
  false-alarm rate. — [PhysioNet CPSC 2021](https://physionet.org/content/cpsc2021/1.0.0/) **[FT]**
- Cross-domain precedent: SzCORE (Dan J, Pale U, Amirshahi A, et al., Epilepsia 66(Suppl 3):14–24, online 18 Sep 2024, doi:10.1111/epi.18113)
  standardises event-based scoring for seizure detection: any-overlap matching, 30 s pre / 60 s post tolerance, merging of events
  < 90 s apart, splitting events > 5 min, and mandatory reporting of sensitivity, precision, F1 and **false alarms per day**, per
  subject and overall; specificity/accuracy are explicitly avoided because non-event "events" are ill-defined. — [PMC12489712](https://pmc.ncbi.nlm.nih.gov/articles/PMC12489712/) **[FT]**

**How device and clinical studies report episodes**
- Wasserlauf J, You C, Patel R, Valys A, Albert D, et al. Circ Arrhythm Electrophysiol 2019
  (doi:10.1161/CIRCEP.118.006834): smartwatch CNN vs ICM, 24 patients, 31,348.9 h; for AF episodes ≥ 1 h: episode Se 97.5%,
  duration Se 97.7%, episode PPV 39.9%. — [Circ AE](https://www.ahajournals.org/doi/full/10.1161/CIRCEP.118.006834) **[ABS]**
- Wasserlauf J, Vogel K, Whisler C, et al. J Cardiovasc Electrophysiol 2023 (doi:10.1111/jce.15892): Apple Watch irregular rhythm
  notification vs ICM/CIED, episodes ≥ 1 h: episode Se 60.0%, PPV 95.5%. — [PMC11694482](https://pmc.ncbi.nlm.nih.gov/articles/PMC11694482/) **[ABS]**
- Pürerfellner H, Pokushalov E, Sarkar S, Koehler J, Zhou R, et al. Heart Rhythm 2014 (pii S1547-5271(14)00633-X): ICM algorithm vs
  Holter, 206 patients, 8,442 h, 482 true AF episodes ≥ 2 min. Original RR algorithm: episode Se 86.7% gross, episode PPV 38.9%
  gross (72.5% patient average); with P-wave evidence: 85.3% and 54.5% (78.2%); duration Se 97.8%, duration Sp 99.3%. 314
  inappropriate episodes made up only 52 h (median 4 min). The 2-min evidence window "was a deliberate choice based on performance
  for 30-second vs 2-minute detection periods"; the device "cannot reliably detect AF episodes that are shorter than 2 minutes",
  and episode Se is reported for episodes ≥ 2 min only. — [Heart Rhythm](https://www.heartrhythmjournal.com/article/S1547-5271(14)00633-X/fulltext) **[FT of abstract, Table 1, discussion excerpt]**
- Mittal S, Oliveros S, Li J, Barroyer T, Henry C, et al. JACC Clin Electrophysiol 2021 (doi:10.1016/j.jacep.2020.12.006):
  1,500 ICM AF episodes from 425 patients; PPV 53.9% → 74.5% after a DNN filter; gain largest for episodes ≤ 30 min; PACs the most
  common cause. — [JACC EP](https://www.jacc.org/doi/10.1016/j.jacep.2020.12.006) **[ABS]**
- Briosa e Gala A, Pope MTB, Leo M, et al. J Arrhythm 2024;40(5):1093–1101: Confirm Rx ICM, 16,230 episodes, 232 patients;
  gross PPV 75.0% (≥ 6 min), 82.4% (≥ 30 min), 88.0% (≥ 1 h), 97.3% (≥ 6 h), 100% (≥ 24 h); 84.5% of episodes were < 1 h; AF
  burden precision 93.3%; PPV was lower in tachycardic episodes. — [PMC11474619](https://pmc.ncbi.nlm.nih.gov/articles/PMC11474619/) **[FT of results]**
- Afzal MR, Nadkarni A, Niemet L, et al. JACC Clin Electrophysiol 2021 (doi:10.1016/j.jacep.2020.10.014): 9,222 ICM episodes; 50%
  false positive; true-positive AF episodes median 14 min (IQR 6–44) vs false-positive 4 min (2–10); custom programming cut false
  positives from 55% to 16%. — [JACC EP](https://www.jacc.org/doi/10.1016/j.jacep.2020.10.014) **[FT of results]**
- Johnson LS, Zadrozniak P, Jasina G, et al. Nat Med 2025 (doi:10.1038/s41591-025-03516-x): DeepRhythmAI on 14,606 ambulatory
  recordings (mean 14 ± 10 days, 211,010 days). Critical arrhythmias include AF ≥ 30 s. False negatives 3.2 vs 44.3 per 1,000
  patients (AI vs technicians); false-positive events 12 (IQR 6–74) vs 5 (IQR 2–153) **per 1,000 patient-days**; AF ≥ 30 s: Se
  99.1%, PPV 82.3% (AI). Evaluation is on sampled 34-s strips, not continuous episode matching. — [Nature Medicine](https://www.nature.com/articles/s41591-025-03516-x) **[FT]**
- A 2026 JMIR mHealth diagnostic-accuracy study of a DNN on a single-lead chest strap (116 cardioversion patients) used exactly
  the rule family in question: 10-s segments, detections "shorter than 30 seconds (fewer than 3 consecutive AF/AFL-positive
  10-second segments) were excluded", and "closely spaced AF/AFL segments separated by short gaps were merged". Episode PPV
  113/115 (98.3%); episode Se 100/100 for AF and 13/16 (81%) for AFL; burden ICC 0.96, bias −0.25 h. No analysis of the rule
  itself. — [JMIR mHealth 2026;e82475](https://mhealth.jmir.org/2026/1/e82475/PDF) **[SNIP of methods/results; author list not retrieved]**
- A 2026 conference abstract modelled the mismatch between rules: with true burden 0.1%, an ICM ≥ 2-min rule reported 0.0% burden
  in 6.3% of simulated patients and under-estimated by ≥ 50% in 32.4%, relative to a ≥ 30-s wearable rule. — [Karimizadeh A, et al., Heart Rhythm O2 2026](https://www.heartrhythmopen.com/article/S2666-5018(26)00457-5/fulltext) **[ABS; simulation only]**

### Inferences
- The project's "EC57-style" metric (any-overlap episode Se restricted to true episodes ≥ 30 s, episode +P, duration) maps directly
  onto `epicmp -i 30`; the non-standard, added element is the **false alarms per hour on AF-free time**, for which neither EC57
  nor IEC 60601-2-47 (as far as could be seen) nor CPSC 2021 has a statistic. Seizure detection already standardised this
  (SzCORE: false alarms per day). A paper that proposes and applies an SzCORE-like reporting set for AF (episode Se by duration
  class, +P, false alarms/h on healthy, exercise and bradycardic recordings) would extend Butkuvienė recommendation 5 rather than
  repeat it.
- Published episode numbers are not comparable with each other: any-overlap (EC57), ≥ 50% overlap (Butkuvienė), boundary within
  ±1–2 beats (CPSC 2021), adjudicated stored strips (ICM studies), sampled strips (Johnson 2025). A manuscript must state its
  matching rule next to every number.
- The ICM literature already shows the shape of the project's results (false episodes are short; PPV rises with duration;
  manufacturers chose 2 min after comparing with 30 s) but on proprietary data. The public-data, external-ECG equivalent appears
  to be missing.
- The guideline trend (ESC 2024: 30 s is consensus "with limited evidence"; Doehner 2025: devices are unreliable at 30 s) supports
  framing a duration rule as an engineering operating point that needs its own validation, not as a clinical definition.

### Gaps
- The body text of ANSI/AAMI EC57 and IEC 60601-2-47 was not read (paywalled). Whether either standard specifies a false-positive
  rate per unit time for AF on AF-free records is therefore unverified; the only evidence here is `epicmp` and one supplement.
- ESC 2024 wording comes from a secondary summary; ESC 2020 (Hindricks et al.) and the 2017/2024 HRS/EHRA ablation consensus were
  not opened.
- No large Zio/iRhythm or Icentia11k publication with episode-level AF Se/PPV and false alarms per hour was found; Hannun et al.
  2019 (Nature Medicine) and the Icentia11k data paper were not re-read in this session.
- Full author lists were not retrieved for the Sensors 2017, CinC 2021-044 and JMIR mHealth 2026 papers.

## Key question 2 — Is the effect of minimum-duration and gap-bridging rules on AF episode sensitivity and false alarms systematically studied on public data, with out-of-sample validation? Is the selection pitfall reported?

### Takeaway
Minimum-duration and merging rules are widely used as an unexamined post-processing step, and a few papers vary one parameter
(window length, minimum beats, vote threshold) on the same data they report on. No study was found that sweeps duration × gap on
public data, selects a rule on one set of datasets and validates it on others, and no report was found of the specific pitfall
(a selection criterion that rewards sensitivity for episodes shorter than the rule being selected).

### Cited Findings
- Rules applied without analysis: JMIR mHealth 2026 chest-strap study (30-s minimum plus gap merging; see KQ1) — [JMIR](https://mhealth.jmir.org/2026/1/e82475/PDF) **[SNIP]**; a CPSC 2021 entry filtered out "episodes (both normal and AF) shorter than 5 beats" using QRS locations — [ICBEB 2021 abstract book](https://www.worldsiva.org/Allegati/WorldCongress/ICBEB2021_Abstract_Proceeding.pdf) **[SNIP]**; Andersen et al. 2019 applied a median filter to CNN-LSTM outputs "to reduce the number of false onsets and offsets", and Salinas-Martínez et al. note that the buffer sizes used in such studies preclude detection of brief episodes — [Front Physiol 2021](https://www.frontiersin.org/journals/physiology/articles/10.3389/fphys.2021.673819/full) **[FT of the citing paper]**
- One-parameter sweeps, same-data: Colloca R, Johnson AEW, Mainardi L, Clifford GD (Computing in Cardiology 2013) varied the
  minimum number of AF beats per segment (10 / 30 / 50); NSRDB specificity for the SVM was 98.91% / 99.71% / 99.72%, i.e. a longer
  minimum cut false positives on healthy recordings by roughly a factor of four. Training on AFDB, testing on NSRDB and MIT-BIH
  Arrhythmia (so out-of-sample for the detector, but the minimum length was not "selected then validated"). — [CinC 2013 PDF](https://www.cinc.org/archives/2013/pdf/1047.pdf) **[FT]**
- Petrėnas A, Marozas V, Sörnmo L. Comput Biol Med 2015 (doi:10.1016/j.compbiomed.2015.01.019): one design parameter α trades
  "avoiding false alarms due to non-AF arrhythmias" against "detecting brief AF episodes"; shortest detectable episode 60 beats at
  α = 0.02 vs 15 beats at α = 0.05 (300 beats at 0.005); AFDB Se/Sp 97.1/98.3% → 96.7/97.9%; NSRDB Sp 98.6%; "improved detection
  of brief episodes comes at the expense of lower specificity". Developed on LTAFDB, tested on AFDB and NSRDB; brief episodes
  studied only on simulated RR series. — [PubMed 25666902](https://pubmed.ncbi.nlm.nih.gov/25666902/); [text copy](https://d.docksci.com/low-complexity-detection-of-atrial-fibrillation-in-continuous-long-term-monitori_5a654cead64ab203ad9b07f7.html) **[FT via third-party copy]**
- Ribeiro E, Soares QB, Almeida DA, et al. "Long-term continuous monitoring of wearable ECG signals for atrial fibrillation
  detection." Sci Rep 2026 (s41598-026-54532-x): CNN on 10-s windows; 173 subjects (87 AF, 86 healthy), 7-day recordings with
  210 annotated minutes per subject (≈ 402.8 h). Raw window detections: 9.0 false positives/h overall, **3.46 FP/h in the healthy
  cohort**, 14.3 FP/h in the arrhythmia cohort. A single majority-vote rule over six 10-s windows (1 min) reduced this to 27.0
  FP/day overall, **7.5 FP/day healthy** (≈ 0.31/h), 45.8 FP/day arrhythmia. Only one rule was tried, on the test data; no episode
  sensitivity after voting is given; daily rates are extrapolated from sampled segments. (The text says the reduction is "from 343
  to 27.0 in the full dataset" although 343 FP/day is the arrhythmia-cohort figure and 216 the overall one — an inconsistency in
  the source.) — [Scientific Reports](https://www.nature.com/articles/s41598-026-54532-x) **[FT of results; methods not fully read]**
- Wang P, Song J, Wu P, et al. "AF-DETR", Bioengineering 2025;12(10):1104 (doi:10.3390/bioengineering12101104): varied the
  AF-beat-ratio vote threshold 0.3–0.7 and compared it with a "time-consecutive (≥ 30 s continuous AF)" rule, CPSC 2021 → AFDB.
  Segment accuracy stayed 98.11–98.27% and AF F1 97.59–97.67%; the authors conclude the majority vote is "a practical and
  clinically consistent approximation". Evaluation is at segment level only; no episode metrics. — [PMC12562214](https://pmc.ncbi.nlm.nih.gov/articles/PMC12562214/) **[FT of the relevant section]**
- Context instead of rules: Wang T, et al. "S4ECG" (arXiv:2510.17406v2): jointly analysing up to 20 min of consecutive 30-s
  windows raised AF specificity from 0.718–0.979 to 0.967–0.998 at fixed sensitivity ("3–10 fold reduction in false positive
  rates") with cross-dataset tests; single-window models produced "fragmented predictions with spurious interruptions". —
  [arXiv:2510.17406](https://arxiv.org/html/2510.17406v2) **[ABS + excerpt]**
- Device practice: ICM minimum AF duration is programmable; with a "more sensitive" setting and a 4-min minimum duration, an
  enhanced algorithm cut false AF episodes by 74% in 135 adjudicated episodes (Richards M, Kupfer M, Herrmann K, et al., 2025) —
  [PMC12671473](https://pmc.ncbi.nlm.nih.gov/articles/PMC12671473/) **[FT excerpt; journal name not confirmed]**. Pürerfellner
  2014 chose a 2-min window over 30 s on performance grounds and reported Se only for episodes ≥ 2 min (KQ1).
- Splitting and merging are recognised error modes: segment-based detectors merge neighbouring brief episodes; RR-based detectors
  split long ones (CinC 2021-044); clinical consensus notes that devices "may erroneously divide longer episodes" (Doehner 2025)
  — sources in KQ1.
- In an AI ECG reader applied to 1,839 sleep-study ECGs, 73% of the 407 false AF calls were segments of artefact or sinus rhythm
  shorter than 30 s (specificity 76.0%, PPV 26.1%) — Gahungu N, Shariar A, Playford D, Judkins C, Gabbay E — [institutional repository copy](https://researchonline.nd.edu.au/cgi/viewcontent.cgi?article=2272&context=med_article) **[FT excerpt; journal and year not confirmed]**
- Window-level metrics hiding episode-level damage: Butkuvienė 2021 states that beat/segment comparison does not reveal the number
  of detected episodes and shows 8 annotated vs 518 detected episodes with good-looking beat-level ROC (KQ1). No paper was found
  that shows the converse case reported by the project (smoothing "equivalent" on window macro-F1 while half of the atrial-flutter
  episodes disappear).
- In seizure detection the merge gap (90 s) and tolerances were fixed by community consensus rather than tuned per study (SzCORE,
  KQ1); a follow-up benchmark paper uses them to quantify a generalisation gap — Dan J, Shahbazinia A, Kechris C, Atienza D,
  PMLR v306 (2026) — [PMLR](https://proceedings.mlr.press/v306/dan26a.html) **[SNIP]**

### Inferences
- The project's duration × gap grid with selection on one dataset group and validation on SHDB-AF, AFPDB and INCART, followed by
  a confirmatory test on 600 Icentia11k patients, appears to have no direct public-data precedent among the sources found. The
  closest items are single-rule or single-parameter demonstrations (Ribeiro 2026; Colloca 2013; AF-DETR 2025).
- The failed 45-s rule is, as far as these searches show, an unreported failure mode with a simple general statement: when a
  minimum-duration rule is tuned, the sensitivity term in the selection criterion must only count reference episodes at least as
  long as the candidate rule (the ICM literature does this implicitly by scoring Se for episodes ≥ 2 min). This is a concrete,
  citable methodological contribution, provided it is worded as "we found no prior report".
- "Gap bridging raises false alarms" is consistent with the published observation that false episodes are short and numerous
  (Salinas-Martínez PPV_Epi 8%; Afzal: false episodes median 4 min; Gahungu: 73% < 30 s): merging lets several sub-threshold
  false fragments add up to one supra-threshold alarm. The literature found gives the ingredients but not this result.
- Ribeiro 2026 is the nearest competitor for the "false alarms per hour on healthy subjects + voting rule" result and must be
  cited; the differences to stress are public data, a grid rather than one rule, out-of-sample selection, episode sensitivity
  reported next to the false-alarm rate, and continuous (not sampled) annotation.

### Gaps
- Searches that returned no systematic study or pitfall report: Exa "post-processing minimum episode duration and merging gaps for
  atrial fibrillation detection effect on sensitivity and false positives"; Exa "temporal smoothing post-processing ... removes
  short atrial fibrillation episodes; window metrics unchanged but brief episodes missed"; arXiv "atrial fibrillation episode
  detection false alarms per hour minimum duration post-processing" (12 results, none relevant); arXiv fielded query on
  abs:"atrial fibrillation" AND post-processing AND (minimum duration OR false alarm) (0 results, query may be too strict).
  IEEE Xplore, Scopus and Google Scholar were not searched; CPSC 2021 entrant papers were not read one by one.
- Sološenko/Petrėnas work on brief-episode detection (Physiol Meas) and Henriksson/Šimaitytė episode-pattern papers cited by
  Butkuvienė were not opened; they may contain duration-threshold analyses.

## Key question 3 — What false-alarm rates on healthy subjects and during exercise are reported? Is evaluation on normal-only databases common or rare?

### Takeaway
Testing on NSRDB is common for classical RR-interval detectors but is almost always reported as window or beat specificity
(84–100%); false alarms per hour or per day on healthy people are rare, and only one recent study (Ribeiro 2026, private wearable
data) was found that reports them for an ECG deep-learning model. No published false-alarm-per-hour figure on NSRDB itself was
found.

### Cited Findings
- NSRDB specificity reported by RR-based detectors (all window/beat level): 100% (Lee J, McManus D, Chon K, EMBC 2011) — [PDF](https://biosignal.uconn.edu/wp-content/uploads/sites/2503/2018/09/04_Lee_2011_EMBC.pdf); 97.9% (Huang C, Ye S, Chen H, et al., IEEE TBME 2011, doi:10.1109/TBME.2010.2096506) — [IEEE](https://doi.org/10.1109/tbme.2010.2096506); 84.1% / 87.4% / 90.0% for 32 / 64 / 128-beat windows on NSRDB and 95.1–97.2% on the NSR RR-interval database ("A Simple Method to Detect Atrial Fibrillation Using RR Intervals", Am J Cardiol 2011;107:1494–1497; author list not shown in retrieved copy) — [AJC PDF](https://www.ajconline.org/article/S0002-9149(11)00340-7/pdf); 99.68% (Zhou X, Ding H, Wu W, Zhang Y, 2015; journal name not confirmed in retrieved copy) — [PMC4573734](https://pmc.ncbi.nlm.nih.gov/articles/PMC4573734/); 98.6% (Petrėnas 2015, KQ2); 99.72% (Colloca 2013, KQ2); 96.9% / 92.8% / 93.4% pooled with AFDB (Kikillus N, et al., Computers in Cardiology 2007, doi:10.1109/CIC.2007.4745607) — [IEEE](https://doi.org/10.1109/cic.2007.4745607). **[ABS / FT of tables]**
- Lee et al. state the rationale: NSRDB "does not contain any AF episodes; hence, it is useful for evaluation of the specificity
  value of AF detection" (same source).
- Linker DT. Cardiovasc Eng Technol 2016;7(2):182–189: translates segment specificity into reviewer burden — "if an algorithm had
  a 97% per-segment specificity ... in a 7 day recording on a normal subject we would expect 5 hours of recording to be marked as
  possible atrial fibrillation"; per-record false-positive rate on NSRDB at equal sensitivity: 0% (CI 0–0.9%) for the proposed
  algorithm vs 5.3% (3.4–7.9%) for the next best at 101 RR intervals and 56.7% at 7 RR intervals. Limitation stated: other rhythms
  and artefact not included. — [PMC4860074](https://pmc.ncbi.nlm.nih.gov/articles/PMC4860074/) **[FT]**
- Deep learning on NSRDB: AF-DETR reports 99.99% segment accuracy (KQ2 source); Salinas-Martínez 2021 used NSRDB for training.
  Butkuvienė 2021 did not test on AF-free databases (KQ1).
- Ribeiro et al., Sci Rep 2026: healthy cohort (86 subjects) 3.46 FP/h on raw 10-s windows, 7.5 FP/day after 1-min voting (KQ2).
- Bonomi AG, Schipper F, Eerikäinen LM, et al. J Am Heart Assoc 2018 (doi:10.1161/JAHA.118.009351): wrist PPG with a
  Markov model; 120 apparently healthy volunteers; "< 0.2% false positive rate" = 6.7 h labelled AF in a 367-day monitoring
  period, spread over 25 of 120 subjects (21%); other published algorithms gave 2–50 times more false-positive epochs on the same
  healthy data. — [JAHA](https://www.ahajournals.org/doi/10.1161/jaha.118.009351) **[FT of results excerpt]**
- Poh M-Z, Battisti AJ, Cheng L-F, et al. 2023 (journal name not confirmed in retrieved copy): PPG CNN vs 14-day patch in 111 paroxysmal-AF patients, 15-min
  intervals: Sp 98.1%, but subject-level specificity 60.8%, and **two subjects produced 41% (651/1,599) of false-positive
  intervals** (ectopy). — [PMC10727259](https://pmc.ncbi.nlm.nih.gov/articles/PMC10727259/) **[FT]**
- Avram R, et al. Heart Rhythm 2021: smartwatch PPG, 204 participants, 81,944 h, 5-min windows: Se 87.8%, Sp 97.4%; 32.2% of PPG
  time indeterminate. — [Heart Rhythm PDF](https://www.heartrhythmjournal.com/article/S1547-5271(21)00318-0/pdf) **[ABS]**
- Johnson et al., Nat Med 2025: 12 false-positive critical-arrhythmia events per 1,000 patient-days for the AI (KQ1) — a
  patient-referred, not healthy, population, counted per recording rather than per alarm.
- Lumikari TJ, Putaala J, Kerola A, et al. 2019: in 4-week patch monitoring after embolic stroke, the commercial software "often
  produced dozens to hundreds of false alarms per true AF episode". — [PMC6850068](https://pmc.ncbi.nlm.nih.gov/articles/PMC6850068/) **[SNIP]**
- Consequences of false alerts: in the Pulsewatch trial, 10 of 15 participants who received smartwatch AF alerts had no AF on the
  simultaneous patch (35 false alerts; one participant received 13), and false alerts were associated with lower perceived
  physical health and self-management confidence. — Tran K-V, Filippaios A, Noorishirazi K, et al. 2023 — [PMC10358285](https://pmc.ncbi.nlm.nih.gov/articles/PMC10358285/) **[FT]**
- A 2025 paper in a small regional journal reports "episode-level (≥ 30 s) AF sensitivity 94.6% with false alarms per hour 0.28"
  for a multimodal self-supervised model on private data. The venue is low-profile and the data are not public; treat as
  unverified, but it shows that the "episode Se at FP/h" format is appearing. — [Elimensi J Electr Eng 2025;3(2)](https://journal.cdfpublisher.org/index.php/elimensi/article/download/404/326) **[SNIP; reliability doubtful]**
- False-alarm rate per day as a metric exists in ICU monitoring: one causal re-test on noise-free normal sinus rhythm estimated
  ≈ 374 false alarms per patient per day (Au-Yeung W-TM, Sevakula RK, Sahani AK, et al. 2021; not AF-specific). — [PMC8482048](https://pmc.ncbi.nlm.nih.gov/articles/PMC8482048/) **[FT excerpt]**

### Inferences
- A window specificity of 98.6–99.7% on NSRDB, which the literature treats as excellent, still corresponds to roughly 5–20 min of
  flagged time per 24 h; whether that is 1 alarm or 100 depends entirely on the episode rule. The project's NSRDB figure
  (1.23 alarms/h with a ≥ 30-s rule, against a pre-specified 1.0 target) therefore reports something the NSRDB literature found
  here does not: an alarm count per hour under a stated rule.
- For context, Ribeiro 2026's healthy-cohort figure after voting (≈ 0.31 FP/h, sampled segments, private data) and the project's
  0.50–1.23/h (continuous public data, different rule) are the same order of magnitude; the papers are not directly comparable
  because the counting units differ (1-min positive segments vs episodes).
- Concentration of false alarms in a few subjects is documented (Poh 2023: 2 subjects = 41%); the project's bradycardia result
  (3 subjects = 90%) fits this pattern and argues for per-subject reporting, as SzCORE requires.

### Gaps
- No paper was found that reports false alarms per hour or per day on NSRDB, nsr2db or Fantasia for an AF detector. Search: Exa
  "atrial fibrillation detection algorithm false alarm rate evaluated on MIT-BIH Normal Sinus Rhythm Database ... false alarms per
  hour". Scopus/IEEE Xplore not checked.
- Exercise: no new source was found beyond those already in the project's notes for the sinus-tachycardia paper (Halvaei 2021,
  Eerikäinen 2019/2020, Genzoni 2020, device labelling). No published false-alarm-per-hour figure during exercise ECG was found.
- The prevalence of healthy-only test sets in deep-learning AF papers was not quantified (no systematic count was located).

## Key question 4 — Are false AF detections during sinus bradycardia, sleep, or low heart rates documented, and is a heart-rate-dependent (U-shaped) error profile reported?

### Takeaway
Low heart rate is handled by consumer devices through abstention (no AF classification below 50 bpm), and sinus node dysfunction,
sinus arrhythmia and AV block are documented false-positive sources for RR-based algorithms; one PPG deep-learning study notes
that false positives "cluster in the 50–60 bpm band". No study was found that quantifies false AF alarms per hour of annotated
sinus bradycardia for a waveform (ECG) deep-learning or foundation model, or that shows a U-shaped false-alarm-versus-heart-rate
curve across datasets.

### Cited Findings
- Consumer ECG devices abstain at low rates. Apple: "Heart Rate Under 50"; Fitbit: "Inconclusive (low heart rate, under 50
  beats/min)"; Samsung: inconclusive below 50 bpm; Withings: "Low Heart Rate (below 50 beats/min)"; AliveCor: "Bradycardia". In
  256 patients / 1,280 single-lead ECGs, 242 (19%) were inconclusive on at least one device, of which 41 (17%) were attributed to
  low heart rate and 17 (7%) to high heart rate. — Isenegger C, Mannhart D, Weidlich S, et al. JACC Clin Electrophysiol 2025
  (doi:10.1016/j.jacep.2025.04.027) — [JACC EP](https://www.jacc.org/doi/10.1016/j.jacep.2025.04.027) **[FT of methods/results excerpt]**
- "All manufacturer-based algorithms automatically interpret a heart rhythm below 50 or above 100–150 beats/min (depending on the
  manufacturer) as inconclusive"; manufacturer algorithms gave 14–17% inconclusive tracings vs 1.2% for a third-party AI. —
  Weidlich S, Mannhart D, Kennedy A, et al. 2023 — [PMC10879015](https://pmc.ncbi.nlm.nih.gov/articles/PMC10879015/) **[FT excerpt; journal name not confirmed]**
- Withings: "To obtain a full analysis, the heart rate must be above 50 bpm during the recording." — [Withings support page](https://support.withings.com/hc/en-us/articles/360023654733-Move-ECG-Understanding-my-ECG-recordings) **[FT]**
- Racine H-P, Strik M, van der Zande J, et al. Can J Cardiol 2022 (pii S0828-282X(22)00756-5): Apple Watch ECG in 734 inpatients.
  Of 539 in sinus rhythm: 7 called AF, 95 unclassified, of which 39 because heart rate < 50 bpm. Of 187 in AF: 7 unclassified
  because heart rate < 50 bpm (≈ 4% of AF patients). With unclassified counted as errors, the risk of a false-positive result was
  higher with sinus node dysfunction (RR 3.71, 95% CI 2.59–5.30) and AV block (RR 7.8, 6.1–10); bradycardia-related inconclusive
  tracings occurred in 42% of patients with sinus node disease and 90% with AV block; 34% of non-diagnostic ECGs were due to
  bradycardia. — [CJC](https://onlinecjc.ca/article/S0828-282X(22)00756-5/fulltext) **[FT]**
- ICMs: "Frequent premature atrial contractions and sick sinus syndrome are primary causes of inappropriate atrial fibrillation
  (AF) detection in insertable cardiac monitors." — Pürerfellner et al., Heart Rhythm 2014 (KQ1 source) **[ABS]**; false ICM
  episodes have lower heart rates than true ones (median 94 ± 38 vs 109 ± 47 bpm; Afzal 2021, KQ1).
- Antiperovitch P, Mortara D, Barrios J, Avram R, Yee K, et al. JACC Clin Electrophysiol 2024 (doi:10.1016/j.jacep.2024.01.008):
  PPG deep network; "the majority of false negatives arose from heart rates outside of 45 to 120 beats/min; however, the false
  positives did not follow a clear heart rate pattern and seem to cluster in the 50- to 60-beats/min band"; the model "had very
  few training examples outside of 45 to 120 beats/min"; the only false-positive subject in external validation had sinus
  arrhythmia and frequent PACs. — [JACC EP](https://www.jacc.org/doi/10.1016/j.jacep.2024.01.008) **[FT excerpt]**
- Sinus arrhythmia as a false-positive source: 35.4% of false positives of an oscillometric AF screening device in 5,969 primary
  care patients (BMJ Open 2017;7:e013685) — [BMJ Open](https://bmjopen.bmj.com/content/7/6/e013685.full) **[ABS; author list not retrieved]**; 23.72% of 59 cardiologist-reviewed false-positive patients for the RR-based ArNet2 model, after atrial
  tachycardia 40.67% and PVCs 25.42% (Biton S, Aldhafeeri M, Marcusohn E, et al., npj Digit Med 2023, doi:10.1038/s41746-023-00791-1)
  — [npj Digit Med](https://www.nature.com/articles/s41746-023-00791-1) **[FT excerpt]**. The same paper notes that "some AF events happen during periods of normal or low HR", e.g. under beta-blockers.
- Raw-ECG deep model error analysis lists only a high-rate category: 8% of false-positive windows had heart rate > 100 bpm, 26%
  low signal quality, 15% ectopy, and "AF detectors learn that a higher heart rate is associated with a higher likelihood of AF";
  no low-rate category. — Ben-Moshe N, Tsutsui K, Biton S, Sörnmo L, Behar JA. RawECGNet, [arXiv:2401.05411](https://arxiv.org/html/2401.05411v1) **[FT excerpt]**
- RR-based detectors can be robust to bradycardia: Petrėnas 2015 shows "excellent performance" during sinus bradycardia and
  2nd-degree AV block in example recordings (KQ2 source).
- A related but different task (predicting future AF from a sinus ECG) shows "reduced discrimination ... in the presence of ...
  sinus bradycardia, and sinus tachycardia" in 106,862 tele-ECGs. — Holderied B, Gross S, Seum F, et al. Eur Heart J 2026 (abstract,
  doi:10.1093/eurheartj/ehag785.512) — [EHJ](https://doi.org/10.1093/eurheartj/ehag785.512) **[ABS]**

### Inferences
- The published picture is "devices refuse to classify below 50 bpm; RR-based algorithms err on sinus node dysfunction and sinus
  arrhythmia". The project's observation is different in kind: a waveform foundation-model gate raises alarms on **regular,
  ectopy-free** slow sinus rhythm, so the mechanism is not RR irregularity. No source found documents that for an ECG deep model.
- The project's figure that 11–16% of true AF windows are below 60 bpm gives a quantitative reason why a low-rate lock-out costs
  sensitivity; Racine 2022 offers the only comparable published number found (7 of 187 AF patients unclassified for rate < 50 bpm),
  and it is per patient at a 50-bpm cut-off, not per window at 60 bpm.
- A U-shaped false-alarm curve (high at both < 50 bpm and > 120 bpm) is implied by the device abstention bands at both ends and
  by Antiperovitch's observation for PPG, but was not found as a measured, cross-dataset result. This looks like an open,
  reportable finding, with the caveat that the project's LTAFDB estimate rests on three subjects.

### Gaps
- Searches without a matching result: Exa "atrial fibrillation detection false positives sinus bradycardia sinus arrhythmia deep
  learning ECG heart rate stratified performance"; Exa "ECG deep learning atrial fibrillation detection performance stratified by
  heart rate bins bradycardia ... foundation model robustness"; Exa "sinus node dysfunction and sinus arrhythmia cause
  inappropriate atrial fibrillation detection; ... nocturnal bradycardia false AF". PubMed MeSH search not done.
- Nothing specific was found on athletes or on sleep-stage-related false AF alarms for ECG models (one sleep-laboratory ECG study,
  Gahungu et al., attributes false positives to artefact and short segments, not to rate).
- FDA 510(k) summaries / instructions for use were not opened in this session; device behaviour is cited from clinical papers and
  one manufacturer support page. The Apple figures (< 50 bpm; > 150 bpm, or > 120 bpm in older app versions) differ between
  sources and should be taken from the current IFU.
- ECGFounder (Li et al. 2025) and other foundation-model papers were not checked for heart-rate-stratified results.

## Key question 5 — Is pre-registration / a locked analysis plan used or advocated in ML for health or biosignal ML? Is benchmark overuse of AFDB/MIT-BIH/CinC 2017 quantified?

### Takeaway
Pre-registration for predictive modelling is advocated (Hofman 2023; TRIPOD+AI items 18c–18d; TRIPOD-P; PIECES) and is widely
described as not having caught on in ML; registered protocols are rare even in diagnostic accuracy research (15% in one audit).
No pre-registered or hash-locked ECG arrhythmia-detection study was found, and no study was found that quantifies adaptive
overfitting from repeated use of AFDB, MIT-BIH or CinC 2017; the available evidence in ECG is about drops on hidden or
new-source test sets.

### Cited Findings

**Advocacy and templates**
- Hofman JM, Chatzimparmpas A, Sharma A, Watts DJ, Hullman J. "Pre-registration for Predictive Modeling." arXiv:2311.18807 (2023).
  Two-phase protocol: (A) before any training — question, variables, train/test construction, transformations, metrics including
  thresholds, baselines; (B) after model selection, before touching test data — final method, seeds, hyperparameters, a
  declaration of whether test data were accessed, planned secondary analyses, and "plan adjustments" (deviations are allowed if
  stated). Qualitative study with ML graduate students. Authors' position: pre-declaring a pipeline "is not common practice in
  predictive modeling, but should be whenever the validity of performance estimates on held-out data is of interest", and it is
  "most useful in cases where it is difficult or impossible to obtain truly new, out-of-sample data". Limitations stated: not a
  panacea; does not address distribution shift, weak proxies or publication bias. Template: git-timestamped Markdown forms. —
  [arXiv:2311.18807](https://arxiv.org/html/2311.18807); [template repository](https://github.com/ml-preregister/preregistration-template) **[FT]**
- TRIPOD+AI (Collins GS, Moons KGM, Dhiman P, et al. BMJ 2024;385:e078378, doi:10.1136/bmj-2023-078378), open-science items:
  18c "Indicate where the study protocol can be accessed or state that a protocol was not prepared"; 18d "Provide registration
  information for the study, including register name and registration number, or state that the study was not registered";
  the expanded checklist adds "If there are any notable deviations from what was specified in the study protocol, provide a
  summary and reasons". 27 items, 52 sub-items. — [EQUATOR checklist PDF](https://equator-network.org/reporting-guidelines/tripod/TRIPOD+AI_checklist.pdf); [BMJ expanded checklist](https://www.bmj.com/content/bmj/suppl/2024/04/18/bmj-2023-078378.DC6/colg078378.wt1.pdf) **[FT of checklist]**
- TRIPOD-P (Dhiman P, Whittle R, Van Calster B, et al. Nat Mach Intell 2023;5:816–817, doi:10.1038/s42256-023-00705-6): announces
  a protocol-reporting guideline for prediction-model studies; notes "conflicting opinions on the utility of protocols and study
  registration" for observational designs and that a public protocol "outlines intent" even when not everything can be
  pre-specified. EQUATOR lists TRIPOD-P as under development. — [Nat Mach Intell](https://doi.org/10.1038/s42256-023-00705-6); [EQUATOR](https://equator-network.org/reporting-guidelines/under-development/tripod-p/) **[ABS]**
- PIECES (Kleppe A, Skrede O-J, Liestøl K, Kerr DJ, Danielsen HE. Nat Mach Intell, January 2024 issue (correspondence), doi:10.1038/s42256-023-00774-7;
  original list in Kleppe et al., Nat Rev Cancer 2021;21:199–211): "it is crucial to agree on a primary analysis prior to
  validating the deep learning system"; a protocol should include "a declaration of the status at the point of finalizing the
  protocol" that discloses any earlier look at the external cohorts; pre-definition "should prevent the evaluation of multiple
  systems and presentation of only the best result". — [Nat Mach Intell](https://www.nature.com/articles/s42256-023-00774-7) **[FT (correspondence)]**
- REFORMS (Kapoor S, Cantrell EM, Peng K, et al. Sci Adv 2024, doi:10.1126/sciadv.adk3452): 32 items in 8 modules
  (study goals, computational reproducibility, data quality, preprocessing, modelling, leakage, metrics and uncertainty,
  generalisability). The item table as retrieved has no item on pre-registration, protocols or test-set reuse counts. —
  [Science Advances](https://www.science.org/doi/10.1126/sciadv.adk3452) **[FT of Table 1]**
- Varoquaux G, Cheplygina V. npj Digit Med 2022 (doi:10.1038/s41746-022-00592-y): names "overfitting by observer" (adjusting
  methods to cross-validation results), and says reuse of the same datasets across studies "raises the risk of finding an
  algorithm that performs well by chance, in an implicit multiple comparison problem"; in 8 Kaggle medical-imaging challenges,
  evaluation noise exceeded the winner gap in 5; recommends separating test data from the start, documented hyperparameter
  selection, and holding out several datasets. — [PMC9005663](https://pmc.ncbi.nlm.nih.gov/articles/PMC9005663/) **[FT]**
- Karl F, Kemeter M, Dax G, Sierak P. "Position: Embracing Negative Results in Machine Learning." ICML 2024, PMLR 235:23256–23265
  (arXiv:2406.03980): "Despite recent efforts like the NeurIPS Workshop on Pre-registration in Machine Learning,
  pre-registration has not caught on for machine learning research"; proposes results-blind two-phase review. —
  [PMLR](https://proceedings.mlr.press/v235/karl24a.html); [arXiv](https://arxiv.org/html/2406.03980) **[FT]**

**How often protocols are registered**
- Among 351 test-accuracy studies in journals with impact factor ≥ 5 (2012), 52 (15%) were registered, 27% of those before
  initiation, and only 16 (5% of all) had registered the published primary outcome before completion. — BMJ Open 2014;4:e004596
  — [BMJ Open](https://bmjopen.bmj.com/content/4/1/e004596.full) **[ABS; author list not shown in retrieved copy]**
- In a 2025 systematic review of AI models predicting AF from sinus-rhythm ECG (14 studies), most "high risk of bias" judgements
  in the index-test domain arose because "the probability thresholds for AF diagnosis were either not reported or not
  prespecified". — Open Heart 2025;12(2):e003657 — [Open Heart](https://openheart.bmj.com/content/12/2/e003657) **[ABS + excerpt]**
- Systematic reviews in this area are routinely registered (PROSPERO, INPLASY, OSF), including a 2026 OSF pre-registration of a
  review of reporting quality in ECG foundation-model papers (Liu L, doi:10.17605/osf.io/7a5dv), but these register the review,
  not model evaluations. — [OSF](https://doi.org/10.17605/osf.io/7a5dv) **[ABS]**

**Test-set reuse and adaptive overfitting**
- Dwork C, Feldman V, Hardt M, Pitassi T, Reingold O, Roth A. "The reusable holdout." Science 2015;349(6248):636–638,
  doi:10.1126/science.aaa9375 (cited from reference lists and a textbook chapter; primary not opened). — [Hardt M, "Test set reuse" chapter](https://www.mlbenchmarks.org/pdf/05-test-set-reuse.pdf) **[2nd]**
- Recht B, Roelofs R, Schmidt L, Shankar V. "Do ImageNet Classifiers Generalize to ImageNet?" ICML 2019, PMLR 97:5389–5400,
  arXiv:1902.10811: accuracy drops of 3–15% (CIFAR-10) and 11–14% (ImageNet) on re-collected test sets; the authors attribute the
  drop to slightly harder images, not to adaptivity; model rankings were preserved. — reference details from [Feldman, Frostig, Hardt, COLT 2019 open problem](https://proceedings.mlr.press/v99/feldman19b/feldman19b.pdf) and a [secondary description](https://dataeval.readthedocs.io/en/latest/concepts/Leakage.html) **[2nd — open the primary before citing numbers]**
- Roelofs R, Shankar V, Recht B, Fridovich-Keil S, Hardt M, Miller J, Schmidt L. "A Meta-Analysis of Overfitting in Machine
  Learning." NeurIPS 2019: over 100 Kaggle competitions; "little evidence of substantial overfitting" from holdout reuse;
  non-i.i.d. splits produced the large public/private gaps, "suggesting that distribution shifts may be a more pressing problem
  than test set re-use". — [NeurIPS PDF](https://proceedings.neurips.cc/paper_files/paper/2019/file/ee39e503b6bedf0c98c388b7e8589aca-Paper.pdf) **[FT of abstract/conclusion]**
- Fregonara M. "On Hyperparameter Tuning on the Test Set." arXiv:2610.05902 (2026): on MNIST-1D, CIFAR-10 and GLUE the inflation
  from test-set tuning is "real and significant" but "frequently small relative to other sources of noise", and rankings are
  preserved. — [arXiv:2610.05902](https://arxiv.org/abs/2610.05902) **[ABS]**

**ECG-specific evidence**
- PhysioNet/CinC Challenge 2020 (Perez Alday EA, Gu A, Shah AJ, et al., Physiol Meas; volume/article number not confirmed, see PMC8015789): "As with previous
  Challenges, high-performing algorithms exhibited significant drops (≲ 10%) in performance on the hidden test data"; scores fell
  on average 47% from the hidden CPSC set to the hidden G12EC set and a further 57% to a completely undisclosed source; 50% from
  validation to test. The undisclosed set "has never been posted publicly, allowing us to assess common machine learning problems
  such as overfitting". — [PMC8015789](https://pmc.ncbi.nlm.nih.gov/articles/PMC8015789/) **[FT]**
- Challenge 2021 overview paper ("Will Two Do?", Computing in Cardiology 2021, paper 134; author list not shown in retrieved copy): significant drop from validation to the two unseen-source test databases (median
  change 0.21 and 0.080 in the challenge metric). — [CinC 2021-134](https://www.physionet.org/files/challenge-2021/1.0.3/papers/CinC2021-134.pdf) **[FT excerpt]**
- Challenge 2017 design: entrants saw scores on only a subset of the hidden test data, "to prevent you over training on the hidden
  data"; final ranking used the full hidden set. — [PhysioNet Challenge 2017](https://physionet.org/content/challenge-2017/1.0.0/) **[FT]**
- Clifford GD, "From PhysioNet to foundation models—a history and potential futures" (2026): PhysioNet does not publish Challenge
  validation or test data after the event. — [PMC13488288](https://pmc.ncbi.nlm.nih.gov/articles/PMC13488288/) **[SNIP]**
- Butkuvienė 2021, Tables I–II: of 14 deep-learning AF detectors evaluated on AFDB, 7 used all records, 4 separated patients, and
  only 1 was tested on a database other than the training one (its specificity fell from 0.970 to 0.860) (KQ1 source) **[FT]**
- A 2025 review found 22 of 30 selected deep-learning arrhythmia papers used the MIT-BIH Arrhythmia database. — Reshad AI, Nino V,
  Valero M — [PMC12406999](https://pmc.ncbi.nlm.nih.gov/articles/PMC12406999/) **[SNIP]**
- Benchmark authors acknowledge the risk without measuring it: BenchECG "risks becoming a target for overfitting as future methods
  are tuned specifically to its constituent datasets" (Lunelli R, et al., arXiv:2509.10151). — [arXiv](https://arxiv.org/abs/2509.10151) **[FT excerpt]**
- Leave-source-out cross-validation gives nearly unbiased estimates for new-source ECG performance, while K-fold is
  over-optimistic (Leinonen T, Wong D, Vasankari A, et al., arXiv:2403.15012). — [arXiv](https://arxiv.org/abs/2403.15012) **[ABS]**

### Inferences
- The project's practice goes beyond what the templates ask: Hofman's protocol relies on git timestamps and covers one study;
  the project adds content hashes, explicit pass/fail criteria, logged amendments, and a "one use per public dataset for threshold
  selection" budget across about 30 linked experiments. The last item is a hand-made version of holdout budgeting (Dwork 2015)
  applied to public ECG databases; no description of such a ledger for ECG data was found.
- General ML evidence (Roelofs 2019; Recht 2019; Fregonara 2026) says adaptive reuse of large test sets usually has a small effect
  and that distribution shift dominates. Those test sets have 10⁴–10⁵ independent items; AFDB has 23 patients and NSRDB 18, so
  the same conclusion cannot be assumed for ECG, and nothing found measures it. A manuscript should present the dataset-use budget
  as a precaution justified by small patient counts, not as a remedy for a demonstrated ECG-specific problem.
- The project's own negative results supply rare empirical cases of "selected on A, failed on B" in ECG (the 45-s rule; the
  threshold pushed to the grid edge on AFDB; the fusion trained on CinC 2017). Together with the CinC Challenge drops, these are
  evidence about selection on public ECG data that the literature found here lacks.
- TRIPOD+AI items 18c/18d give a ready-made reporting hook: a manuscript can state where each locked design document and its
  hash are archived and list deviations, which most ECG ML papers cannot do.

### Gaps
- No pre-registered, registered-report or hash-locked study of an ECG rhythm classifier was found. Searches: Exa "prevalence of
  preregistration or prespecified analysis protocol among machine learning diagnostic accuracy studies ...; registered report deep
  learning ECG"; arXiv "pre-registration machine learning healthcare biosignal locked analysis plan negative results"; arXiv
  fielded query abs:"atrial fibrillation" AND (pre-registered OR preregistered OR pre-specified OR locked OR "negative result")
  (0 results). OSF Registries, ClinicalTrials.gov and PCI Registered Reports were not searched directly; prospective clinical
  validations of commercial ECG AI are often trial-registered and were not surveyed.
- No study quantifying benchmark overuse or adaptive overfitting specifically for AFDB, MIT-BIH Arrhythmia or CinC 2017 was found
  (Exa "benchmark overuse adaptive overfitting test set reuse ECG arrhythmia databases MIT-BIH AFDB").
- The proceedings of the NeurIPS 2020 Pre-registration in ML workshop (PMLR v148) and the Kapoor & Narayanan 2023 leakage paper
  (Patterns) were not opened in this session; CLAIM 2024 was not checked.
- Recht 2019 and Dwork 2015 were confirmed only through reference lists and secondary descriptions.

## Key question 6 — Are there venues or precedents for negative-result / lessons-learned papers in biomedical signal ML, and for papers documenting AI-coding-assistant research workflows with reproducibility safeguards?

### Takeaway
Negative-result venues exist mainly as workshops and non-archival tracks (ML4H Findings; the "I Can't Believe It's Not Better"
series, which ran a biology edition at NeurIPS 2026), and 2026 saw a cluster of preprints and position papers on governed
LLM-assisted analysis that describe locked plans with SHA-256 hashes and deviation logs. Those papers present frameworks with
demonstration cases; no retrospective account was found of a long, multi-experiment biosignal research programme carried out
with an AI coding assistant under pre-specified rules, and no journal in biomedical signal processing with an explicit
negative-results section was identified.

### Cited Findings

**Negative results and lessons learned**
- ML4H (Machine Learning for Health symposium) Findings track, 2023–2026 calls: non-archival, up to 4 pages, and "we also
  especially solicit ... insightful negative results, exciting preliminary results ..., reproducibility studies, and opinion
  pieces or critiques"; accepted Findings may be published elsewhere later. ML4H 2026: Sydney, 6–7 December 2026; submissions
  closed 10 September 2026. — [ML4H 2026 call](https://ml4h.ahli.cc/submit/call-for-papers/); [ML4H 2025 call](https://ahli.cc/ml4h/2025/call-for-papers/) **[FT]**
- "I Can't Believe It's Not Better" (ICBINB) workshops: NeurIPS 2020–2023; ICLR 2025 "Challenges in Applied Deep Learning"
  (explicitly inviting healthcare, to "discuss surprising and negative results"); **ICBINB-BIO "Failure Modes of AI in Biology" at
  NeurIPS 2026 (Sydney)** asking for problem, approach, observed negative outcome and reason for failure, up to 8 pages;
  submission deadline was 2 September 2026. — [ICBINB series](https://i-cant-believe-its-not-better.github.io/); [ICLR 2025 workshop](https://iclr.cc/virtual/2025/workshop/23987); [ICBINB-BIO 2026](https://icbinb-bio.github.io/submit/) **[FT]**
- Karl et al. (ICML 2024) list the venues that have accepted negative results (ICBINB; Workshop on Insights from Negative Results
  in NLP; the online journal "Interesting Negative Results in NLP and ML", inactive; a 2011 SIGKDD Explorations special issue) and
  distinguish "novel-method" from "existing-method" negative results, noting the latter (failure modes of accepted methods,
  replications) "arguably have a better standing in the community". — [arXiv:2406.03980](https://arxiv.org/html/2406.03980) **[FT]**
- Journal precedents for critical evaluation papers in this field (not labelled as negative results): Butkuvienė 2021 in IEEE
  TBME (KQ1); Varoquaux & Cheplygina 2022 in npj Digital Medicine (KQ5); the Challenge overview papers in Physiological
  Measurement that report failed generalisation (KQ5); a community benchmark that reports a "generalization gap" as its main
  result (Dan et al., PMLR v306, 2026; KQ2).

**AI-assisted research workflows with safeguards (all 2025–2026; mostly preprints)**
- Zhang H, Khan S, Tan CY. "Compliance by Design: Governing AI-Augmented Quantitative Analysis in Clinical and Translational
  Research" (position paper, 2026): two principles — "analytical intent must be formally encoded and locked before execution" and
  the analysis must run outside the LLM as reviewed code; the finalised plan "is hashed with the SHA-256 algorithm ... so that any
  mismatch halts execution and resuming requires a documented amendment and a fresh lock rather than a silent edit"; "every
  pre-specified objective is reported regardless of statistical significance, and a mandatory deviations log records any
  departure"; names three failure modes (context drift, displacement effect, implementation drift). —
  [PMC13718455](https://pmc.ncbi.nlm.nih.gov/articles/PMC13718455/) **[FT excerpt; journal name not confirmed]**
- "Bringing analytic rigor to agentic AI for science: The Brain Researcher platform for neuroimaging data analysis"
  (arXiv:2608.19902, 2026): a "commitment card, written before any analysis runs, fixes the question, the allowed alternatives, and
  the success and failure criteria, and is sealed with a content hash"; each claim is then classified as accepted, qualified,
  revised, blocked, rejected or deferred. — [arXiv:2608.19902](https://arxiv.org/html/2608.19902) **[FT excerpt]**
- Riffle ME, Zelter A, MacCoss MJ. "The Findings Workflow: An agentic, collaborative, provenance-tracked framework for scientific
  data analysis with Claude Code" (bioRxiv 2026, doi:10.64898/2026.10.28.762630): staged, gated progression with subagents and
  automatic provenance; demonstrated by reproducing a published proteomics result. — [bioRxiv](https://doi.org/10.64898/2026.10.28.762630) **[ABS]**
- Xu Y, Yang LY. arXiv:2602.16733 (2026): an agentic workflow built on Claude Code Skills re-ran 92 instrumental-variable studies
  (87% end-to-end success; 100% reproducibility conditional on accessible data and code) with "pre-specified, version-controlled
  code"; the LLM "is excluded from numerical estimation and inference". — [arXiv:2602.16733](https://arxiv.org/pdf/2602.16733) **[FT excerpt]**
- Liu T, Zhang H, Jia Y, Ning K. "PaleoRigor" (bioRxiv 2026, doi:10.64898/2026.09.30.755547): a bounded research agent evaluated in
  "a preregistered, frozen held-out evaluation" (23/24 runs passed; ablation 19/24). — [bioRxiv](https://doi.org/10.64898/2026.09.30.755547) **[ABS]**
- Related frameworks: ARIA spec-driven analysis (Chen C, et al., arXiv:2510.11143); OpenAI4S, which reports that "environment
  specification and full rerunnability remain weak for every evaluated system" (arXiv:2609.15096); Agentic T-STROBE (Bo C, Li R,
  Zhao J, et al. 2026, doi:10.48130/stati-0026-0014), where unconstrained human–AI collaboration scored lower on protocol
  completeness (63.1%) than agent-generated protocols (98.3%) or published studies (68.3%). — [arXiv:2510.11143](http://arxiv.org/abs/2510.11143); [arXiv:2609.15096](https://arxiv.org/html/2609.15096); [T-STROBE](https://www.maxapress.com/article/doi/10.48130/stati-0026-0014) **[ABS]**

### Inferences
- The safeguards the project used (locked design documents with SHA-256 hashes, pass/fail criteria fixed in advance, amendment
  logs, reporting every outcome) were independently proposed in 2026 as the recommended architecture for LLM-assisted analysis
  (Zhang et al.; Brain Researcher). That is helpful for credibility but removes any claim to having invented the mechanism; what
  remains distinctive is an applied, year-long record with outcomes: how many locked hypotheses passed or failed, how many
  amendments were needed, and which errors the rules caught or missed.
- Framework papers found here report demonstration tasks or benchmark pass rates; none reports the hit rate of locked hypotheses
  in a real research programme. A short "experience report" with those counts would be new relative to these sources, and fits
  the ICBINB / ML4H Findings format better than a signal-processing journal.
- For the ECG content, "existing-method negative results" (a foundation-model gate that fails on slow sinus rhythm; a tuned
  duration rule that fails out of sample; smoothing that deletes flutter episodes) are the better-received category according to
  Karl et al., and have journal precedents in TBME, Physiological Measurement and npj Digital Medicine when framed as evaluation
  methodology.
- Timing: both 2026 negative-result venues (ML4H Findings, ICBINB-BIO) have closed; the next editions would be in 2027, and
  their dates and themes are not yet known.

### Gaps
- Policies of PLOS ONE, Scientific Reports, Journal of Electrocardiology, Physiological Measurement, Biomedical Signal Processing
  and Control, and TMLR on negative or null results were not retrieved in this session; no statement about them is made here.
- No venue dedicated to negative results in biomedical signal processing was identified (not specifically searched beyond the
  queries "ML4H Findings track ... negative results; PLOS ONE ...; journals accepting negative results biomedical engineering").
- Publisher and society rules on disclosing AI assistance (ICMJE, IEEE, IOP, Elsevier) were not retrieved; they need to be
  checked for the target journal before submission.
- Most AI-workflow sources are 2026 preprints or position papers seen only as abstracts or excerpts; peer-review status and final
  venues are unconfirmed.
- No paper was found that documents an AI-coding-assistant-supported research programme in ECG or biosignal ML specifically
  (Exa query: "research paper using AI coding assistant agent to conduct scientific data analysis with reproducibility
  safeguards, pre-specified rules, audit trail, 2025 2026").
