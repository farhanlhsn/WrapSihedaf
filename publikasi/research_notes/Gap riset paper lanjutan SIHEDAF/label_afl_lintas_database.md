# Label heterogeneity, label noise and cross-dataset generalization for AFL vs AF in public ECG databases

Research date: 3 December 2026. Sources searched: PubMed (E-utilities, `[tiab]` queries), arXiv API, Crossref (DOI checks),
Exa and web search, PhysioNet pages and files, the `physionetchallenges/evaluation-2021` GitHub repository, GitHub issue search.
Not searched: Scopus, Web of Science, IEEE Xplore full text, Google Scholar "cited by" lists, the PhysioNet Challenge Google Group.
This is **not** a systematic review.

Verification tags used below: **[FT]** full text read, **[ABS]** abstract only, **[SNIP]** search snippet/highlight only,
**[FILE]** primary data file downloaded and read, **[NP]** not peer reviewed (preprint, web page, repository), **[PN]** taken from the
project's earlier literature notes and not re-opened in this session.

Project findings referred to as "the project's finding" are the unpublished results listed in the assignment; they are not sources.

## 1. Has anyone characterized or compared the physiological phenotype of AFL labels (heart rate, RR regularity, conduction ratio) across public databases?

### Takeaway
No published work was found that compares what "AFL" physiologically is (ventricular rate, RR regularity, conduction ratio) across
public ECG databases. What exists is (a) clinical literature on how variable the ventricular response in AFL is, (b) per-database
counts and isolated remarks, and (c) one 2025 paper that subtypes AFL by conduction ratio inside a single database (Chapman).

### Cited Findings
- Clinical baseline, hospital ECGs: in 200 ECGs that cardiologists had labelled AF (100) or AFL (100), the ventricular response was
  regular in 16%, partially regular in 28% and variably irregular in 56%; among electrophysiology-confirmed AFL only 3% had a variably
  irregular response, and "regular or partially regular" covered 97% of confirmed AFL. Electrophysiologists reclassified 30 of 99
  cardiologist-labelled AFL as AF. Weinberg KM, Denes P, Kadish AH, Goldberger JJ. Ann Noninvasive Electrocardiol 2008;13(2):145–154.
  **[FT]** — [doi:10.1111/j.1542-474X.2008.00214.x](https://doi.org/10.1111/j.1542-474X.2008.00214.x), [PMC6932105](https://pmc.ncbi.nlm.nih.gov/articles/PMC6932105/)
- RR periodicity separates typical AFL from AF only partly and fails for atypical AFL: periodicity in 60% of RR intervals gave 66%
  sensitivity / 86% specificity for typical AFL "and failed to separate atypical AFl from AF"; integer A:V ratios in 83% of RR
  intervals in typical vs 50% in atypical AFL (66 ablation patients). Krummen DE, Feld GK, Narayan SM. Am J Cardiol 2006;98(2):209–214.
  **[ABS]** — [doi:10.1016/j.amjcard.2006.01.088](https://doi.org/10.1016/j.amjcard.2006.01.088), [PubMed 16828594](https://pubmed.ncbi.nlm.nih.gov/16828594/)
- AFDB, the only quantitative remark found on its flutter content: flutter totals 1.27 h vs 91.59 h of AF; "Of the eight patients
  annotated as having flutter, only patients 04936 and 08378 have periods of flutter long enough" to analyse; the textbook
  expectation "flutter > 150 bpm" "fails during large periods for patient 06453 and is completely reversed for patient 08215".
  Staniczenko PPA, Lee CF, Jones NS. Phys Rev E 2009;79:011915 (arXiv:0810.1404). **[FT, arXiv version]** —
  [arXiv:0810.1404](https://arxiv.org/abs/0810.1404), [doi:10.1103/PhysRevE.79.011915](https://doi.org/10.1103/PhysRevE.79.011915)
- AFDB documentation gives only label types (`(AFIB`, `(AFL`, `(J`, `(N`) and says rhythm annotations "were prepared manually"; the
  older CD-ROM description says the database holds "about 300 episodes of atrial fibrillation and 40 episodes of atrial flutter".
  No rate or conduction information. **[FT]** — [PhysioNet AFDB](https://www.physionet.org/content/afdb/1.0.0/),
  [PhysioBank CD-ROM notes](https://archive.physionet.org/physiobank/database/html/about.htm)
- Icentia11k: rhythm labels (NSR, AFib, AFlutter) were made by "20 technologists" with a senior technologist approving; the only
  definition given is "Flutter appears as a saw-tooth pattern of R waves" (sic). Evaluation subset frames: NSR 261,377, AFib 13,056,
  AFlutter 3,330. No rate, regularity or conduction statistics. Tan S, Androz G, Ortiz-Gagné S, et al. Computing in Cardiology 2021;
  arXiv:1910.09570; PhysioNet doi:10.13026/kk0v-r952. **[FT]** — [arXiv:1910.09570](https://arxiv.org/abs/1910.09570),
  [CinC 2021 preprint](https://www.cinc.org/2021/Program/accepted/229_Preprint.pdf)
- Share of AFL windows per database as tabulated in one multi-database study: Icentia11k 1.4%, AFDB 4.5%, MITDB 2.5%, LTAFDB none.
  The paper contains no comparison of AFL definitions, heart rate or RR regularity across those databases. Wang T, Haverkamp W,
  Strodthoff N. Physiol Meas 2026;47(1):015010 (arXiv:2510.17406). **[FT, arXiv HTML; last ~7% of page not read]** —
  [arXiv:2510.17406](https://arxiv.org/html/2510.17406v3), [doi:10.1088/1361-6579/ae3937](https://doi.org/10.1088/1361-6579/ae3937)
- AFL record counts per 12-lead database in the Challenge 2021 table: CPSC 0, CPSC-Extra 54, INCART 0, PTB 1, PTB-XL 73, Georgia 186,
  Chapman-Shaoxing 445, Ningbo 7,615 (AF: 1,221 / 153 / 2 / 15 / 1,514 / 570 / 1,780 / 0). **[FILE]** —
  [dx_mapping_scored.csv](https://github.com/physionetchallenges/evaluation-2021/blob/main/dx_mapping_scored.csv)
- AFL prevalence differs strongly between Holter cohorts: AFL events in 2.94% of UVAF (USA), 7.22% of SHDB (Japan), 14.13% of RBDB
  (Israel) and 0.43% of CPSC recordings. Biton S, Aldhafeeri M, Marcusohn E, et al. npj Digit Med 2023;6:44. **[FT]** —
  [doi:10.1038/s41746-023-00791-1](https://doi.org/10.1038/s41746-023-00791-1)
- The one paper found that uses conduction ratio as a variable: AFL in Chapman-Shaoxing is relabelled into 1:1, 2:1, 3:1 and ≥4:1
  subtypes with `round(AtrialRate / VentricularRate)` from the machine measurements shipped with the database, then classified from a
  single lead. Single database only; no cross-database comparison. Menaceur NE, Kouah S, Cheikhrouhou O, et al. IEEE Access
  2025;13:208973–208998. **[SNIP, IEEE Xplore extract]** — [doi:10.1109/ACCESS.2025.3642157](https://doi.org/10.1109/ACCESS.2025.3642157)
- Chapman-Shaoxing descriptor provides `VentricularRate` and `AtrialRate` per record and lists rhythm counts (AFIB 1,780; "AF" =
  atrial flutter 445), but reports no rate distribution for the flutter class. Zheng J, Zhang J, Danioko S, et al. Sci Data 2020;7:48.
  **[FT]** — [doi:10.1038/s41597-020-0386-x](https://doi.org/10.1038/s41597-020-0386-x)
- Several widely used databases have no separate AFL class at all, so "AFL" is silently part of AF or of "other": Hannun et al. "The
  atrial fibrillation class combined atrial fibrillation and atrial flutter" (iRhythm Zio data) **[FT]** —
  [doi:10.1038/s41591-018-0268-3](https://doi.org/10.1038/s41591-018-0268-3); CinC 2017 has four classes (normal, AF, other, noisy)
  **[SNIP]** — [doi:10.22489/CinC.2017.065-469](https://doi.org/10.22489/CinC.2017.065-469); LTAFDB rhythm annotations listed as N,
  SVTA, VT, AF, B, T, IVR, AB, SBR (no AFL), as described in Seo et al. **[FT]** — [doi:10.1038/s41598-021-97308-1](https://doi.org/10.1038/s41598-021-97308-1);
  CPSC 2021 scores `AFIB` and `AFL` flags "as the same type" **[FT]** — [PhysioNet CPSC2021](https://physionet.org/content/cpsc2021/1.0.0/)
- SPH database (AHA statement coding) lists AF 675 (210 "with a rapid ventricular response", 6 slow) and AFL 99, plus separate
  statement codes for "AV conduction ratio N:D" (3), "2:1 AV block" (35) and "AV block, varying conduction" (47); the paper does not
  cross-tabulate these with AFL. Liu H, Chen D, Chen D, et al. Sci Data 2022;9:272. **[FT]** — [doi:10.1038/s41597-022-01403-5](https://doi.org/10.1038/s41597-022-01403-5)

### Inferences
- The clinical literature (Weinberg 2008, Krummen 2006) already says AFL covers both a regular 2:1 phenotype and a variable-block,
  irregular phenotype, and that the second is the one confused with AF. What is missing is the dataset-level statement: that
  individual public databases sit at different points of this spectrum (AFDB ≈ regular 2:1; Icentia11k ≈ variable block), so the label
  "AFL" is not the same learning target across databases.
- Staniczenko 2009 is the closest precedent for the project's AFDB observation (flutter concentrated in 04936 and 08378; rate
  expectation violated in some records), but it does not report rate/CV statistics and predates all the large databases.
- Menaceur 2025 shows the conduction-ratio idea is in the literature for one 12-lead database with machine-measured atrial rate; it
  does not touch Holter/wearable databases where atrial rate is not provided.

### Gaps
- Not found: any table or figure of ventricular rate, RR coefficient of variation or conduction ratio of AFL-labelled segments per
  database (AFDB, LTAFDB, MITDB, Icentia11k, Chapman/Ningbo, PTB-XL, Georgia, CPSC 2018/2021, SHDB-AF). Searches: PubMed
  `"atrial flutter"[tiab] AND ("conduction ratio" OR "2:1" OR "variable block" OR "variable conduction") AND (algorithm* OR "deep
  learning" OR "machine learning" OR detector*) AND (RR OR "R-R" OR "single-lead" OR wearable* OR smartwatch*)` → 0 hits; PubMed
  `"atrial flutter"[tiab] AND (database* OR dataset*) AND (mislabel* OR "label noise" OR "noisy label*" OR "label quality" OR
  "annotation error*" OR "label heterogeneity")` → 0 hits; arXiv `abs:"atrial flutter" AND (label noise | cross-dataset | domain
  shift | label shift | generalization)` → 7 hits, none on phenotype; Exa semantic search on "comparing atrial flutter label
  characteristics across public ECG databases" → no such paper.
- SHDB-AF (Tsutsui K, et al. Sci Data 2025;12:454, [doi:10.1038/s41597-025-04777-4](https://doi.org/10.1038/s41597-025-04777-4)) and
  the PTB-XL / Georgia flutter subsets were not checked in full text for rate descriptions; only snippets were seen.
- The Icentia11k CinC 2021 paper's DOI could not be confirmed through Crossref (cite arXiv:1910.09570 and the PhysioNet DOI).

## 2. Is the Ningbo AFL/AFIB label problem documented anywhere? How do the Challenge 2020/2021 organizers treat AF vs AFL?

### Takeaway
The anomaly (Ningbo: 0 AF, 7,615 AFL) is visible in the organizers' own table and has been flagged by at least five groups since 2021,
but always in one or two sentences, and no erratum, organizer statement or physiological audit was found. The organizers score AF and
AFL as different classes with 0.5 partial credit; they are not one of the four "equivalent" pairs.

### Cited Findings
- Organizer table: Ningbo AF = 0, AFL = 7,615; Chapman-Shaoxing AF = 1,780, AFL = 445. Unscored code "atrial fibrillation and
  flutter" (195080001) exists separately (41 records, none in Ningbo). **[FILE]** — [dx_mapping_scored.csv](https://github.com/physionetchallenges/evaluation-2021/blob/main/dx_mapping_scored.csv),
  [dx_mapping_unscored.csv](https://github.com/physionetchallenges/evaluation-2021/blob/main/dx_mapping_unscored.csv)
- Reward matrix 2021: AF↔AFL = 0.5 (diagonal 1.0). For comparison AF↔NSR 0.25, AF↔STach 0.375, AF↔BBB 0.475, AF↔TAb 0.5. Only
  CLBBB|LBBB, CRBBB|RBBB, PAC|SVPB and PVC|VPB are scored as identical classes. **[FILE]** —
  [weights.csv](https://github.com/physionetchallenges/evaluation-2021/blob/main/weights.csv)
- Organizers' own description: "four pairs of similar classes (i.e., CLBBB and LBBB, CRBBB and RBBB, PAC and SVPB, and PVC and VPB)
  were scored as if they were the same class"; "The quality of the labels depended on the clinical or research practices, and the
  datasets included labels that were machine-generated, over-read by a single cardiologist, and adjudicated by multiple
  cardiologists. Human experts may have used different criteria for ECG interpretation for some abnormalities"; "We did not correct
  for differences in labeling practices except to encode the diagnoses using approximate ... SNOMED-CT codes". The paper's label table
  prints AF 0 / AFL 7615 for Ningbo without comment. Reyna MA, Sadr N, Perez Alday EA, et al. Physiol Meas 2022;43(8):084001.
  **[FT]** — [doi:10.1088/1361-6579/ac79fd](https://doi.org/10.1088/1361-6579/ac79fd), [PMC9469795](https://pmc.ncbi.nlm.nih.gov/articles/PMC9469795/)
- Challenge web page: "some of the data and labels are likely to have errors, and an important part of the Challenge is to work out
  these issues". **[FT]** — [moody-challenge.physionet.org/2021](https://moody-challenge.physionet.org/2021/)
- Challenge 2020 (before Ningbo/Chapman were added) already scored AF and AFL as separate classes (AF 3,475; AFL 314 in training).
  Perez Alday EA, Gu A, Shah AJ, et al. Physiol Meas 2020;41:124003. **[FILE + ABS]** —
  [doi:10.1088/1361-6579/abc960](https://doi.org/10.1088/1361-6579/abc960), [dx_mapping_scored.csv 2020](https://github.com/physionetchallenges/evaluation-2020/blob/master/dx_mapping_scored.csv)
- First explicit flag (Challenge team USST_Med, ranked 3rd–7th): "In Ningbo database, 7,615 recordings are labelled as AFL whereas
  none is labelled as AF. Local cardiologists believe that most of them are wrong." They relabelled Ningbo AFL records with a binary
  AF/AFL model trained on all other databases. Cai W, Liu F, Wang X, Xu B, Wang Y. Computing in Cardiology 2021 (paper 105). **[FT]** —
  [CinC2021-105.pdf](https://physionet.org/files/challenge-2021/1.0.3/papers/CinC2021-105.pdf), IEEE DOI
  [10.23919/CinC53138.2021.9662704](https://doi.org/10.23919/CinC53138.2021.9662704). Journal version: Cai W, et al. Physiol Meas
  2022;43:074003 ("The label inconsistency among the databases was corrected by adding or removing specific labels") **[ABS]** —
  [doi:10.1088/1361-6579/ac7939](https://doi.org/10.1088/1361-6579/ac7939)
- Second flag (team DSAIL_SNU): "CPSC has 1,221 positive samples for atrial fibrillation (AF) but Ningbo has 0. There are at least
  three possible explanations" (AF excluded at collection; excluded at database generation; "AF individuals were present but AF was
  simply not labeled"); they masked the loss for classes with zero positives per database. Suh J, Kim J, Lee E, et al. Computing in
  Cardiology 2021 (paper 019). **[FT]** — [CinC2021-019.pdf](https://www.cinc.org/archives/2021/pdf/CinC2021-019.pdf), IEEE DOI
  [10.23919/CinC53138.2021.9662753](https://doi.org/10.23919/CinC53138.2021.9662753)
- Most detailed published treatment: models trained on a private Brazilian set (InCor-DB, 8,219 AF / 1,309 AFL) and tested per
  Challenge database "predominantly predicted AFib for exams labeled as AFlut" in Ningbo; "It seems unreasonable to think that there
  are 7,615 samples of AFlut and none of AFib in this dataset"; "caution must be taken when using the Ningbo dataset"; they speculate
  about "criteria used by cardiologists from different nations" and "in the worst case ... mislabeled or ... misdiagnosed". Models
  trained on the pooled Challenge data separated AF from AFL near chance and were suspected of "discriminating the exams by Ningbo
  dataset vs all". Ribeiro E, Soares QB, Dias FM, Krieger JE, Gutierrez MA. medRxiv 2023 **[FT, NP]** —
  [doi:10.1101/2023.08.08.23293815](https://doi.org/10.1101/2023.08.08.23293815); peer-reviewed conference version: Anais do XXII
  ENIAC 2025, pp. 117–128 **[FT]** — [doi:10.5753/eniac.2025.11814](https://doi.org/10.5753/eniac.2025.11814)
- Others simply merge: "AFIB and AFL ... were not separately annotated in some of the databases. Therefore, we consider both
  arrhythmias in a mixed class". Jekova I, Christov I, Krasteva V. Sensors 2022;22(16):6071. **[FT]** —
  [doi:10.3390/s22166071](https://doi.org/10.3390/s22166071)
- Most recent flag: Ningbo "assigns atrial flutter to 7615 records and atrial fibrillation to none—implausible in a clinical corpus
  of that size"; flutter-coded Ningbo records were excluded from evaluation. Mishra H, Adam F, Makwana N, et al. Bioengineering
  2026;13(10):1174. **[SNIP — sentence seen in a search highlight; the exclusion count (6,073) comes from a search summary]** —
  [doi:10.3390/bioengineering13101174](https://doi.org/10.3390/bioengineering13101174)
- A non-peer-reviewed web report (dated November 2026) on duplicated ECGs in 25 public datasets notes "Ningbo, the largest Challenge
  dataset with 34,905 ECGs, has no atrial fibrillation label at all" and treats AF as "not assessed" there; it never mentions flutter.
  Abbou R. "Repeated ECGs in public ECG datasets". **[FT, NP, no DOI]** — [rubenabbou.com](https://rubenabbou.com/work/repeated-ecgs-public-datasets)
- Concurrent unpublished work: a public repository README (created August 2026, "Manuscript in preparation", code not yet released)
  for "Cross-Dataset Augmentation for Improved External Atrial Flutter Detection in Multi-Label ECG with Heterogeneous Label Spaces"
  lists Ningbo as "label audit only (Supplementary S2)" and includes a script `afl_vs_afib_spectral.py` calibrated on Chapman-Shaoxing
  and applied to Ningbo. **[FT of README, NP]** — [github.com/AnderJoeSun/ProtoECGNet2026](https://github.com/AnderJoeSun/ProtoECGNet2026)
- Source-side facts that bear on the cause:
  - PhysioNet `ecg-arrhythmia` code table: acronym `AFIB` = Atrial Fibrillation → 164889003; acronym `AF` = Atrial Flutter →
    164890007. **[FILE]** — [ConditionNames_SNOMED-CT.csv](https://physionet.org/files/ecg-arrhythmia/1.0.0/ConditionNames_SNOMED-CT.csv)
    (database: Zheng J, et al. PhysioNet 2022, [doi:10.13026/wgex-er52](https://doi.org/10.13026/wgex-er52)). The landing page shows
    no erratum or note about AF/AFL.
  - The Ningbo source paper (reference [21] of Reyna 2022) used 40,258 ECGs from Shaoxing and Ningbo with AFIB 7,028 (17.5%) and AFL
    1,725 (4.3%), then merged them: "any ECG with a rhythm of AFIB or AFL was classified into AFIB group" (merged group 8,753).
    Zheng J, Chu H, Struppa D, et al. Sci Rep 2020;10:2898. **[FT]** — [doi:10.1038/s41598-020-59821-7](https://doi.org/10.1038/s41598-020-59821-7)
- GitHub issue search (unauthenticated API, `Ningbo org:physionetchallenges`): one issue, about the Ningbo column in the unscored
  mapping file, nothing on AF/AFL. **[FT]** — [evaluation-2021 issue #6](https://github.com/physionetchallenges/evaluation-2021/issues/6)

### Inferences
- The numbers fit a "merged AF+AFL group written under the flutter code" explanation. Zheng 2020 (Sci Rep) reports a merged group of
  8,753 in 40,258 ECGs; Chapman-Shaoxing alone has 1,780 + 445 = 2,225 in 10,646. If Chapman-Shaoxing is a subset of the 40,258
  (assumption), the remainder has 6,528 / 29,612 = 22.0% in the merged group. Challenge Ningbo has 7,615 / 34,905 = 21.8% "AFL". The
  near-identical proportion suggests Ningbo "AFL" ≈ AFIB + AFL. The acronym clash (`AF` = flutter in the Zheng tables, `AF` =
  fibrillation almost everywhere else) is a plausible mechanism. Neither is stated by the authors or the organizers; this remains an
  inference.
- Novelty of the bare observation "Ningbo AFL looks like AF" is low: Cai 2021 and Ribeiro 2023/2025 already say it, and Ribeiro shows
  it with model predictions. What none of them provide is (a) physiological evidence (rate and RR irregularity of the labelled
  records), (b) the source-paper arithmetic above, (c) the downstream damage when such labels are used to train a 3-class model that
  is then tested on another database.
- The ProtoECGNet2026 manuscript is a direct novelty risk for a Ningbo audit: it applies a spectral AFL-vs-AFIB score to Ningbo. It is
  12-lead, 10 s resting ECG and supplementary material only; whether it reaches a quantitative conclusion is unknown.
- A reader could object that the Challenge metric gives 0.5 credit for AF/AFL confusion, i.e. the organizers treated the confusion as
  half-harmless. That is a scoring choice, not a statement that the labels are interchangeable.

### Gaps
- No organizer erratum, FAQ entry or PhysioNet changelog note about Ningbo AF/AFL was found. The Challenge Google Group
  (physionet-challenges) was not searched and may contain a discussion.
- Zheng 2020 (Sci Rep) Supplementary section A (rhythm definitions) was not read; it might define how AFIB vs AFL was assigned.
- Whether Chapman-Shaoxing's 10,646 patients are a strict subset of the 40,258 is assumed, not verified.
- Mishra 2026: only one sentence verified; the handling of Ningbo in their methods was not read in full.
- Cai 2022 (Physiol Meas) full text not read: it may give the fraction of Ningbo AFL records relabelled as AF.

## 3. What does the literature report on label noise and inter-annotator disagreement specifically for AF vs AFL?

### Takeaway
AF-versus-AFL is a well-documented weak point of human and computer ECG reading: published disagreement or error rates run from about
8% to over 60% depending on reader and case mix, with coarse AF over-called as flutter and variable-conduction flutter under-called as
AF. Dataset papers rarely quantify this for their own labels.

### Cited Findings
- Questionnaire to physicians (three 12-lead ECGs): AF with prominent atrial activity in leads III and V1 was correctly called AF by
  only 31%; true AFL was recognised by 90%. "Atrial fibrillation is frequently misdiagnosed as atrial flutter". Knight BP, Michaud GF,
  Strickberger SA, Morady F. J Electrocardiol 1999;32(4):315–319. **[ABS]** — [doi:10.1016/S0022-0736(99)90002-X](https://doi.org/10.1016/s0022-0736(99)90002-x)
- Cardiologist vs electrophysiologist consensus on 200 database ECGs labelled AF/AFL: concordance "only 84%"; 30 of 99 AFL labels
  were reclassified as AF, 1 of 100 AF as AFL. "There are no universally accepted ECG diagnostic criteria for atrial flutter (AFL),
  making its differentiation from 'coarse' atrial fibrillation (AF) difficult." Weinberg 2008. **[FT]** —
  [doi:10.1111/j.1542-474X.2008.00214.x](https://doi.org/10.1111/j.1542-474X.2008.00214.x)
- Internists, 268 patients discharged as AF/AFL, re-read by two senior cardiologists: 16% misinterpreted; baseline diagnosis correct
  in 86% for AF but 55% for AFL; "25 of 37 (68%)" true AFL misdiagnosed vs 3% of AF; atypical AFL 80% vs typical 53%. Shiyovich A,
  Wolak A, Yacobovich L, Grosbard A, Katz A. Am J Med Sci 2010;340(4):271–275. **[ABS]** — [doi:10.1097/MAJ.0b013e3181e73fcf](https://doi.org/10.1097/maj.0b013e3181e73fcf)
- Emergency department, 2,003 ECGs (1,794 AF, 209 AFL) re-read by two cardiologists: correct 88.9%, "partially correct (AF misread as
  AFL or vice versa)" 8.3%, over-interpreted 2.8%. Avidan Y, Weizman B, Zahra S, et al. BMC Emerg Med 2026;26:152. **[ABS]** —
  [doi:10.1186/s12873-026-01574-z](https://doi.org/10.1186/s12873-026-01574-z). Companion paper on the same cohort: "Nearly half of
  true AFL cases are misclassified as AF at discharge"; "AFL with variable AV conduction is disproportionately prone to
  misinterpretation"; irregular ventricular response is an independent predictor of the error. Avidan Y, et al. Am J
  Emerg Med 2025;96:224–229. **[SNIP]** — [doi:10.1016/j.ajem.2025.07.013](https://doi.org/10.1016/j.ajem.2025.07.013)
- Computer interpretation (Philips algorithm), 10,279 ECGs: among 1,057 AF-related ECGs, 9.3% over-interpreted and 11.3%
  misinterpreted; the study itself treated flutter and AF as one class; of 30 missed flutters the computer most often said sinus or
  ectopic atrial rhythm or sinus tachycardia; "A ventricular rate ≥150 bpm and F wave buried in the QRS complex caused the incorrect
  interpretation as sinus tachycardia." Bae MH, Lee JH, Yang DH, et al. Clin Cardiol 2012;35(6):348–353. **[FT]** —
  [doi:10.1002/clc.22000](https://doi.org/10.1002/clc.22000)
- Computer-labelled AF/AFL in primary care: 89 of 988 wrong (9.0%); AFL label wrong in 27/80 (34%) vs AF 62/908 (7%). Lindow T, Kron
  J, Thulesius H, et al. Scand J Prim Health Care 2019;37(4):426–433. **[PN; DOI confirmed via Crossref]** —
  [doi:10.1080/02813432.2019.1684429](https://doi.org/10.1080/02813432.2019.1684429)
- Deep-learning benchmark with cardiologist committee labels: the "atrial fibrillation and flutter" class is merged; mean
  inter-annotator agreement over all 12 rhythm classes 72.8%; average individual cardiologist F1 for AF/flutter 0.677 (sequence) and
  sensitivity 0.710 at specificity 0.941 against the committee. Hannun AY, Rajpurkar P, Haghpanahi M, et al. Nat Med 2019;25:65–69.
  **[FT]** — [doi:10.1038/s41591-018-0268-3](https://doi.org/10.1038/s41591-018-0268-3)
- Label audit of a public database: of 700 MIMIC-IV-ECG records labelled AF, 65.4% showed AF on expert review, 25.1% sinus rhythm,
  5.3% AFL, 4.1% other; initial inter-rater agreement 84% (κ = 0.63). Valasakis I, Connelly D, Macfarlane P. Eur Heart J
  2026;47(Suppl): ehag785.598 (congress abstract). **[ABS]** — [doi:10.1093/eurheartj/ehag785.598](https://doi.org/10.1093/eurheartj/ehag785.598)
- Reference-label errors found during error analysis of a Holter AF/AFL detector (UVAF, RBDB, SHDB test sets): "From the expert
  inspection of 200 FN it is estimated that 8% have an incorrect reference label. From the expert inspection of 200 FP it is
  estimated that 28% have an incorrect reference label". Ben-Moshe N, Tsutsui K, Brimer SB, et al. IEEE J Biomed Health Inform
  2024;28(9):5180–5188 (arXiv:2401.05411). **[FT, arXiv v1]** — [doi:10.1109/JBHI.2024.3404877](https://doi.org/10.1109/jbhi.2024.3404877),
  [arXiv:2401.05411](https://arxiv.org/abs/2401.05411)
- Holter annotation limit noted by the same group: distinguishing atrial tachycardia from "AFL with 2:1 AV conduction is extremely
  challenging" on Holter without manoeuvres. Biton 2023. **[FT]** — [doi:10.1038/s41746-023-00791-1](https://doi.org/10.1038/s41746-023-00791-1)
- Physicians reading single-lead wearable ECG: flutter/atrial tachycardia with irregular block was called AF in 75% (Apple Watch
  strips) and 88% (CART ring); with regular block 25% and 21%. Briosa e Gala A, Sharp AJ, Schramm D, et al. Heart Rhythm O2
  2025;6:808–817. **[FT]** — [doi:10.1016/j.hroo.2025.03.019](https://doi.org/10.1016/j.hroo.2025.03.019),
  [PMC12287963](https://pmc.ncbi.nlm.nih.gov/articles/PMC12287963/)
- AFDB annotation doubts: "Atrial flutter may have been misannotated in patients 04936 and 08219; in particular, two considerable
  periods of flutter may have been annotated incorrectly in patient 04936"; periods of "fib-flutter" in 04936. Staniczenko 2009.
  **[FT, arXiv]** — [arXiv:0810.1404](https://arxiv.org/abs/0810.1404). Records 04936 and 05091 are routinely excluded as containing
  "many incorrect reference annotations" (Zhou X, et al. Biomed Eng Online 2014;13:18 **[FT]** —
  [doi:10.1186/1475-925X-13-18](https://doi.org/10.1186/1475-925X-13-18); Zhou X, et al. PLoS One 2015;10:e0136544 **[FT]** —
  [doi:10.1371/journal.pone.0136544](https://doi.org/10.1371/journal.pone.0136544); Keidar N, Elul Y, Schuster A, Yaniv Y. Front
  Physiol 2021;12:637680 **[FT]** — [doi:10.3389/fphys.2021.637680](https://doi.org/10.3389/fphys.2021.637680)), a practice these
  papers trace to Dash S, Chon KH, Lu S, Raeder EA. Ann Biomed Eng 2009;37:1701–1709 ([doi:10.1007/s10439-009-9740-z](https://doi.org/10.1007/s10439-009-9740-z))
  and Lee J, et al. IEEE Trans Biomed Eng 2013;60:203–206 ([doi:10.1109/TBME.2012.2208112](https://doi.org/10.1109/tbme.2012.2208112))
  **[cited-through; originals not opened]**.
- PTB-XL: 26.3% of records have `validated_by_human = False`; the second validation "was not performed independently"; "one can only
  reasonably claim a single human validation". Wagner P, Strodthoff N, Bousseljot RD, et al. Sci Data 2020;7:154. **[FT]** —
  [doi:10.1038/s41597-020-0495-6](https://doi.org/10.1038/s41597-020-0495-6)
- Chapman-Shaoxing: labelled by a licensed physician, validated by a second, disagreements resolved by a senior physician; no
  agreement statistic reported. Zheng 2020 Sci Data. **[FT]** — [doi:10.1038/s41597-020-0386-x](https://doi.org/10.1038/s41597-020-0386-x)

### Inferences
- The direction of human error matches both of the project's dataset-level findings: coarse AF gets called flutter (Knight 1999,
  Weinberg 2008: 30% of cardiologist "AFL" was AF), and flutter with variable block gets called AF (Avidan 2025, Briosa e Gala 2025).
  So a database's "AFL" class can be contaminated in either direction depending on who labelled it and from what (12-lead with visible
  F waves vs single-lead patch read by technologists).
- 04936 carries a large share of AFDB flutter in the project's data and is also the record most often named as mis-annotated. Any
  paper built on AFDB flutter must address this (the project's sensitivity analysis without 04936 does).
- No source gives an inter-annotator κ specifically for AF vs AFL on a public database; published figures are for clinical samples or
  merged classes.

### Gaps
- Knight 1999, Shiyovich 2010, Krummen 2006: abstracts only. Lindow 2019 not re-opened.
- No AF-vs-AFL agreement statistic was found for Icentia11k, AFDB, LTAFDB, SHDB-AF, CPSC 2021, Georgia or Ningbo. SHDB-AF's descriptor
  (beat-level annotation by cardiologists in PhysioZoo) was seen only as a snippet.
- An image-caption snippet says Kraft & Rumm 2025 show SHDB signals "with incorrect AFib annotations" (their Fig. 6); the underlying
  text was not located in the full text that was read.

## 4. What cross-dataset / external-validation / domain-shift studies exist, and do any report that adding external data hurt, or blame label-definition mismatch?

### Takeaway
Cross-database degradation is well established for AF and for 12-lead multi-label classification, and several papers name label
practice as a cause in general terms. Only two sources isolate AFL: Wang et al. 2026 show an Icentia11k-trained model dropping to
AUROC 0.69 for AFL on AFDB, and Ribeiro et al. show AF-vs-AFL models failing on Ningbo. No paper was found that shows adding an
external database lowering AFL performance on the original database, or that traces a cross-database AFL failure to a measured
difference in what "AFL" denotes.

### Cited Findings
- Challenge 2021 conclusion: "The performance differences across the different lead combinations were smaller than the performance
  differences across the different test databases"; "noticeably lower performance for the completely hidden test databases"; a table
  of relative score changes lists about −36% to −41% for the undisclosed US database and −12% to −14% for UMich against −3% for G12EC
  (reference point of the percentages not re-checked). Winning entries "show that inclusion of all of the available data may lead to
  better generalization". Reyna 2022. **[FT]** — [doi:10.1088/1361-6579/ac79fd](https://doi.org/10.1088/1361-6579/ac79fd)
- Challenge teams that modelled label practice explicitly: per-database loss masking for classes with zero positives (Suh 2021,
  above); "A novel loss calculation method was proposed to balance the different labeling tendency of different source data sets"
  (Cai 2021, above); a third team set labels to "NA" when unknown and noted "the NSR (normal sinus rhythm) label has different
  semantics for the ECGs originated from the CPSC2018, G12EC, and PTB-XL datasets" (CinC 2021 paper 078, "A Two-Phase Multilabel ECG
  Classification Using One-Dimensional Convolutional Neural Network and Modified Labels"; authors not verified). **[SNIP]** —
  [CinC2021-078.pdf](https://www.cinc.org/archives/2021/pdf/CinC2021-078.pdf)
- "the mere addition of supplementary data does not automatically guarantee performance enhancement, given the unresolved challenges
  associated with multisource data"; defines dataset-related, supertype and subtype label missingness on Challenge 2020/2021 data and
  reports >25% macro-average-precision gain from handling them. Li Q, Liu Y, Zhang Z, et al. Pattern Recognit 2024;150:110321.
  **[ABS]** — [doi:10.1016/j.patcog.2024.110321](https://doi.org/10.1016/j.patcog.2024.110321)
- Leave-source-out vs K-fold on Challenge 2021 + SPH: K-fold "systemically overestimates prediction performance when the end goal is
  to generalize to new sources"; discussion: "differences in labeling practices between the sources are expected", models may "learn
  the noise specific to each source". Leinonen T, Wong D, Vasankari A, et al. Comput Biol Med 2024;183:109271 (arXiv:2403.15012).
  **[FT, arXiv]** — [doi:10.1016/j.compbiomed.2024.109271](https://doi.org/10.1016/j.compbiomed.2024.109271),
  [arXiv:2403.15012](https://arxiv.org/abs/2403.15012)
- AF only, three PhysioNet Holter databases: ResNets reach 98–99% in-database and 53–92% across LTAFDB/AFDB/MITDB; AFDB→LTAFDB false
  negative rate 33.12%; MITDB→AFDB AUC 0.5296. Causes discussed are imbalance, noise, preprocessing and hardware; label definition is
  not discussed (they note AFDB "non-AF" is "all other rhythm"). Seo HC, Oh S, Kim H, Joo S. Sci Rep 2021;11:18256. **[FT]** —
  [doi:10.1038/s41598-021-97308-1](https://doi.org/10.1038/s41598-021-97308-1)
- AFL-specific cross-database result (closest prior work to the project's Icentia11k experiment): models trained on Icentia11k and
  tested out of distribution. AFL AUROC in distribution 0.9665 (single 30 s window) / 0.9811 (30 windows); on AFDB 0.6899 (single
  window), 0.8190 (30 windows), 0.8765 (60 windows); on MITDB 0.9035 (single), 0.9893 (30 windows), 0.7025 (60 windows). "The
  improvement is particularly striking for atrial flutter detection (AFLT: 0.6899 to 0.8190, +18.7%)." The paper attributes the gain
  to longer temporal context and makes no statement about AFL meaning different things in Icentia11k and AFDB. Wang, Haverkamp,
  Strodthoff 2026. **[FT, arXiv HTML]** — [arXiv:2510.17406](https://arxiv.org/html/2510.17406v3),
  [doi:10.1088/1361-6579/ae3937](https://doi.org/10.1088/1361-6579/ae3937)
- AF-vs-AFL across databases: models trained on InCor-DB reach accuracy/AUROC > 90% internally but on external Challenge databases
  "struggled to generalize"; per database they "performed well, except for the CPSC and Ningbo datasets"; models trained on pooled
  Challenge data are near chance. The authors recommend merging AF and AFL when using Challenge 2021 data. Ribeiro 2023/2025.
  **[FT]** — [doi:10.5753/eniac.2025.11814](https://doi.org/10.5753/eniac.2025.11814)
- Inter-dataset evaluation including AFL (two private sets, two MIT-BIH sets, Chapman; 10 s segments; XGBoost): "The inter-dataset
  scores were also significantly lower than their intra-dataset counterparts across all datasets"; AFL sensitivity falls from 71% to
  5.4% on MIT-BIH data when the split is by patient; "the need for a higher representation of Afl in public datasets". Domazetoski V,
  Gligoric G, Marinkovic M, et al. Comput Methods Programs Biomed 2022;221:106901. **[ABS]** —
  [doi:10.1016/j.cmpb.2022.106901](https://doi.org/10.1016/j.cmpb.2022.106901)
- Holter RR model across geography: variation in ArNet2 performance across centres, sexes and ages is explained by AFL prevalence
  ("an impairment in performance in groups with a higher prevalence of atrial flutter"); AF and AFL share one label. Biton 2023.
  **[FT]** — [doi:10.1038/s41746-023-00791-1](https://doi.org/10.1038/s41746-023-00791-1)
- Multi-source training that merges AF and AFL and reports only the merged class: Kraft D, Rumm P. Sensors 2025;25(13):4109 (training
  on LTAF, Icentia11k, CODE-15%, PTB-XL, Georgia, Chapman-Shaoxing and Ningbo, MIMIC-IV-ECG and others; test F1 0.986 on AFDB for
  AFib+AFL duration) **[FT]** — [doi:10.3390/s25134109](https://doi.org/10.3390/s25134109); Yun D, Yang HL, Kwon S, et al. J Am Med
  Inform Assoc 2023;31(1):79–88 (11 PhysioNet databases, cross-database validation, AF/AFL segmentation) **[ABS]** —
  [doi:10.1093/jamia/ocad219](https://doi.org/10.1093/jamia/ocad219)
- Studies that avoid the problem by dropping AFL: evaluation windows "annotated as atrial flutter" are excluded on CPSC 2021 and
  MIT-BIH; a sensitivity drop on CODE-15 is attributed to "domain shift or label heterogeneity" without analysis (Mishra 2026 **[FT
  of methods/results extract]** — [doi:10.3390/bioengineering13101174](https://doi.org/10.3390/bioengineering13101174)); only
  single-rhythm normal vs AF records are kept (Kim M, Shin M. Sensors 2026;26:1830 **[SNIP]** —
  [doi:10.3390/s26061830](https://doi.org/10.3390/s26061830)).
- Unpublished and in the opposite direction: the ProtoECGNet2026 README describes borrowing Chapman-Shaoxing AFL records into PTB-XL
  or SPH training with a masked loss and evaluating on Georgia and CPSC-2018-Extra; the working title claims improved external AFL
  detection. No numbers are public. **[NP]** — [github.com/AnderJoeSun/ProtoECGNet2026](https://github.com/AnderJoeSun/ProtoECGNet2026)
- Benchmarks of ECG foundation models for AF across AFDB, CinC 2017, CPSC 2021 and LTAFDB (FOUND-AF, arXiv:2608.03597) and ICU AF
  detection with Challenge 2021 data (Nassar S, et al. arXiv:2512.18031) address AF only. **[ABS, NP]** —
  [arXiv:2608.03597](https://arxiv.org/abs/2608.03597), [arXiv:2512.18031](https://arxiv.org/abs/2512.18031)

### Inferences
- The general statement "pooling ECG databases can fail because labels mean different things" is established (Reyna 2022, Li 2024,
  Leinonen 2024, Challenge team papers). A paper that only repeats it for AFL would be incremental.
- The specific chain the project has is not in the literature found: (1) measured phenotype difference of AFL between databases →
  (2) controlled experiment where adding a database with a different AFL phenotype lowers AFL discrimination on the original
  database (AUROC 0.937 → 0.830; one patient's recall 0.98 → 0.00) → (3) error analysis showing the new errors are coarse AF called
  AFL. Wang 2026 has step (2) in one direction only (Icentia11k → AFDB, AUROC 0.69) and no steps (1) or (3); Ribeiro has an
  AF-vs-AFL failure on Ningbo with a speculative explanation.
- Wang 2026 offers an alternative explanation the project should address: the Icentia11k → AFDB AFL gap shrinks with multi-minute
  context. A reviewer may ask whether the project's result is a short-window effect rather than a label-definition effect.
- Published multi-source successes (Kraft 2025, Yun 2023, Challenge winners) merge AF and AFL or score them with partial credit, so
  they are not evidence against the project's 3-class finding; they are evidence that the field sidesteps it.

### Gaps
- Not found: any study reporting that adding an external database reduced AFL (or AF) performance on the original test database.
  Searches: PubMed `"atrial flutter"[tiab] AND ("cross-dataset" OR "cross-database" OR "external validation" OR "domain shift" OR
  "inter-dataset") AND (deep/machine learning)` → 5 hits (Yun 2023, Wang 2026, a PPG validation, an RR-histogram Holter study, one
  unrelated), none reporting this; web search with "negative transfer" / "performance dropped" + atrial flutter → none; arXiv
  `abs:ECG AND (label noise | noisy labels | label inconsistency | annotation inconsistency) AND (cross-dataset | multi-source |
  heterogeneous | harmonization)` → 0 hits; PubMed `ECG AND dataset AND ("label inconsisten*" OR "label shift" OR "label
  heterogeneity" OR "heterogeneous labels" OR "label harmoni*")` → 2 hits (Reyna 2022, Cai 2022).
- A snippet of arXiv:2110.04071 ("Generative Pre-Trained Transformer for Cardiac Abnormality Detection") suggests their best model
  used a subset of Challenge databases rather than all of them; the sentence was truncated and the paper was not read.
- Domain-generalization method papers for ECG (e.g. MixStyle-type approaches used in Challenge 2021) were not reviewed; they treat the
  shift as a signal/domain problem by construction.
- Ben-Moshe 2024 per-dataset AFL numbers are only in a figure (Fig. 2c) and were not extracted.

## 5. Are there dataset-audit / datasheet / critical-review papers on public ECG arrhythmia databases that must be cited or already cover the gap?

### Takeaway
There are organizer-level caveats, a documentation-quality audit, and (in 2026) several non-peer-reviewed audits of duplicates and
annotation parsing, but no peer-reviewed audit of rhythm-label semantics across databases was found, and nothing on CPSC 2021's
episode-boundary convention as a pitfall.

### Cited Findings
- Organizer caveats and the label table per database: Reyna 2022 (title: "Issues in the automated classification of multilead ECGs
  using heterogeneous labels and populations"). **[FT]** — [doi:10.1088/1361-6579/ac79fd](https://doi.org/10.1088/1361-6579/ac79fd)
- Documentation audit of 37 public MRI, fundus and ECG datasets (17 ECG) with the BEAMRAD tool: "information regarding data annotation
  practices, annotation error quantification, or data limitations are not consistently reported"; only 1 of 17 ECG datasets reported
  potential sources of annotation error; ECG datasets "were the least likely to disclose details about the selection of annotators".
  Galanty M, Luitse D, Noteboom SH, et al. Sci Rep 2024;14:31846. **[FT]** — [doi:10.1038/s41598-024-83218-5](https://doi.org/10.1038/s41598-024-83218-5)
- Duplicates and unassessed labels in 25 public datasets (1,415,836 ECGs): repeated ECGs inside CPSC 2018 (505 of 6,877), CPSC-Extra
  (137 of 3,453) and Georgia (186 of 10,344); copies of one ECG carrying different diagnoses in 33 of 70 pairs (CPSC-Extra) and 17 of
  38 (PTB-XL); Ningbo "has no atrial fibrillation label at all"; the author states a literature search on 17 November 2026 "found no
  report" of these duplicates. Abbou R, web report, November 2026. **[FT, NP, no DOI]** —
  [rubenabbou.com](https://rubenabbou.com/work/repeated-ecgs-public-datasets)
- Annotation-parsing audits deposited on Zenodo in 2026 (single author; companion manuscript described as submitted): "Reference
  Annotation Semantic Integrity in 41 Public ECG and Interbeat-Interval Databases" (8 of 13 applicable databases show at least one
  hazard) and "Full-census annotation-parsing risk audit across 16 PhysioNet ECG and interbeat-interval databases" (null-byte padding
  of rhythm annotation strings affects 95.7% of MIT-BIH Arrhythmia rhythm annotations). Er T. **[ABS, NP]** —
  [doi:10.5281/zenodo.23354134](https://doi.org/10.5281/zenodo.23354134), [doi:10.5281/zenodo.21523819](https://doi.org/10.5281/zenodo.21523819)
- Community catalogue documenting that Challenge 2021 is a "meta-dataset" whose cohorts overlap with separately distributed databases
  ("Training here and evaluating on PTB-XL, PTBDB, INCART, CPSC-2018, Chapman-Shaoxing, Ningbo or PhysioNet ecg-arrhythmia is testing
  on training data"). ECGBench. **[FT, NP]** — [ECGBench Challenge 2021 page](https://vajira.info/ECGBench/datasets/physionet-cinc-challenge-2021.html)
- CPSC 2021 documentation: annotations contain "rhythm change flag and rhythm type"; "an AF episode is limited to contain no less than
  5 heart beats"; record classes non-AF (N), persistent AF (AFf), paroxysmal AF (AFp); `AFIB` and `AFL` flags are the same type in
  scoring; 1,436 records (training sets I and II: 730 + 706) from 49 AF and 56 non-AF patients. The page does not spell out that
  rhythm labels mark only episode onset and end. Wang X, Ma C, Zhang X, Gao H, Clifford GD, Liu C. PhysioNet 2021. **[FT]** —
  [doi:10.13026/ksya-qw89](https://doi.org/10.13026/ksya-qw89)
- AFDB annotation critiques: Staniczenko 2009 ("Rhythm assessments have been questioned before"; explicit time stamps of suspected
  errors in 04936, 08219, 08434) **[FT]** — [arXiv:0810.1404](https://arxiv.org/abs/0810.1404); evaluation-practice critique using
  AFDB-family databases: Butkuvienė M, Petrėnas A, Sološenko A, et al. IEEE Trans Biomed Eng 2021;68(11):3250–3260 **[PN; DOI
  confirmed]** — [doi:10.1109/TBME.2021.3067698](https://doi.org/10.1109/tbme.2021.3067698)
- Label accuracy audit of one database (MIMIC-IV-ECG AF labels, 34.6% wrong): Valasakis 2026, congress abstract. **[ABS]** —
  [doi:10.1093/eurheartj/ehag785.598](https://doi.org/10.1093/eurheartj/ehag785.598)
- PTB-XL's own quality section (see question 3). **[FT]** — [doi:10.1038/s41597-020-0495-6](https://doi.org/10.1038/s41597-020-0495-6)

### Inferences
- A cross-database audit of the AFL label (phenotype + provenance + parsing conventions) would sit next to, not inside, the existing
  audits: Galanty 2024 audits documentation, Abbou 2026 audits duplicates and unassessed labels, Er 2026 audits annotation parsing,
  Valasakis 2026 audits AF label accuracy in one database. None audits what a rhythm class physiologically contains across databases.
- The 2026 cluster of audits (Abbou, Er, Valasakis, ECGBench, ProtoECGNet2026 supplementary) shows the topic is active right now.
  Priority matters; most of these are not yet peer reviewed.
- The CPSC 2021 episode-boundary pitfall appears to be undocumented in the literature found. It is a small, concrete item that fits a
  "lessons for dataset users" table but is unlikely to carry a paper by itself.

### Gaps
- Whether the Er 2026 audits include CPSC 2021 or describe the "label marks onset/end only" convention is unknown (Zenodo metadata
  could not be read; only the abstract was seen).
- Systematic reviews of open ECG databases (for example a general "review of public ECG databases" in a signal-processing journal)
  were not specifically searched by title; the Exa query on "critical review or audit of public ECG arrhythmia databases" returned
  none beyond those listed.
- Not searched: Scopus/WoS; IEEE DataPort; the PhysioNet Challenge forum.

## 6. How well do RR-only or single-lead models detect AFL in prior work, and is poor AFL detection ever linked to phenotype (regular 2:1 vs variable block)?

### Takeaway
Poor AFL detection by RR-based and wearable algorithms is well documented and is usually explained by "flutter is regular". One
clinical wearable study (Briosa e Gala 2025) stratifies by regular vs irregular block and shows the expected split; no machine-learning
paper on public databases was found that stratifies AFL performance by conduction pattern or links it to which database the AFL came
from.

### Cited Findings
- RR-interval deep model (ArNet2, 60-beat windows, trained on 2,147 US Holter patients): "69.68% of the AFL windows were misclassified
  as non-AFl", which was 47.72% of all false negatives; "models working from beat-to-beat intervals can hardly detect AFL windows";
  "This is an intrinsic limitation of a data-driven algorithm working on beat-to-beat interval variation versus raw ECG data".
  Biton 2023. **[FT]** — [doi:10.1038/s41746-023-00791-1](https://doi.org/10.1038/s41746-023-00791-1)
- Raw single-lead follow-up: ArNet2 missed most AFL episodes "because AFl is a regular rhythm that is easily confused with normal
  sinus rhythm"; RawECGNet detects AFL "significantly" better on the source and both external sets, but "a large percentage of FN
  windows contained AFl" (23% of non-low-quality false negatives), explained by AFL being 0.43% of training windows vs 6.71% AF; lead
  CC5 (far from the right atrium) is worst. Ben-Moshe 2024. **[FT, arXiv v1]** — [doi:10.1109/JBHI.2024.3404877](https://doi.org/10.1109/jbhi.2024.3404877)
- Feature-based 3-class models (10 s segments): AFL sensitivity 71% with a random split, 5.4% with a patient split on MIT-BIH data;
  "insight into the difficulty of detection of Afl on several datasets". Domazetoski 2022. **[ABS]** —
  [doi:10.1016/j.cmpb.2022.106901](https://doi.org/10.1016/j.cmpb.2022.106901)
- RR-irregularity method, stated limitation: "Because our approach is based on beat intervals, it cannot distinguish between AF and
  atrial flutter with variable heart block ... atrial flutter, in general, is described as regular and is usually distinguishable from
  AF ... only in the presence of variable AV conduction does this problem arise." Keidar 2021. **[FT]** —
  [doi:10.3389/fphys.2021.637680](https://doi.org/10.3389/fphys.2021.637680)
- Spectral-entropy RR method on AFDB: flutter thresholds could be tuned per patient (86.3% agreement in 08378, 66.9% in 04936) but
  "the limited number of periods of atrial flutter in the database, prevents us from drawing meaningful quantitative conclusions".
  Staniczenko 2009. **[FT, arXiv]** — [arXiv:0810.1404](https://arxiv.org/abs/0810.1404)
- Phenotype-stratified evidence from consumer devices (483 patients, 48 with flutter/atrial tachycardia, half with irregular block):
  Apple Watch algorithm flagged AF in 38% of irregular-block cases vs 4.2% of regular-block cases (regular block: 50% "sinus rhythm",
  46% unclassified); CART ring 54% vs 21% (regular block: 75% "sinus rhythm"); P = .012 and .036. Briosa e Gala 2025. **[FT]** —
  [doi:10.1016/j.hroo.2025.03.019](https://doi.org/10.1016/j.hroo.2025.03.019)
- PPG reading guidance: typical flutter rates "120–160/min (2:1 conduction), 100/min (3:1 conduction), or 75/min (4:1 conduction)";
  regular flutter is easily confused with sinus rhythm on PPG; the FibriCheck algorithm labels only 0.2% of recordings as flutter.
  van der Velden RMJ, Verhaert DVM, Hermans ANL, et al. Eur Heart J Digit Health 2021;2(3):363–373. **[FT extract; DOI not
  confirmed]** — [academic.oup.com/ehjdh/article/2/3/363/6292115](https://academic.oup.com/ehjdh/article/2/3/363/6292115)
- AI on lead I only for typical flutter (EP study as reference, 600 patients): accuracy 90% vs 97% with 12 leads; "current algorithms
  struggle to identify typical atrial flutter (AFL) due to its regular ventricular response and characteristic 2:1 atrioventricular
  conduction". Jordan F, Oguz A, Shvilkin A, et al. Europace 2026;28(Suppl): euag105.014 (congress abstract). **[ABS]** —
  [doi:10.1093/europace/euag105.014](https://doi.org/10.1093/europace/euag105.014)
- Longer context helps AFL from single-lead ECG (in distribution 0.9665 → 0.9811; AFDB out of distribution 0.6899 → 0.8190 AUROC).
  Wang 2026. **[FT, arXiv HTML]** — [arXiv:2510.17406](https://arxiv.org/html/2510.17406v3)
- Recent RR-histogram Holter model validated on AFDB "with flutter intervals excluded" (Nakano 2026, JMIR Med Inform,
  [doi:10.2196/91960](https://doi.org/10.2196/91960)) and an RR-based 3-class AF/AFL/SR model (Ivanovic 2019, EMBC,
  [doi:10.1109/EMBC.2019.8856806](https://doi.org/10.1109/EMBC.2019.8856806)). **[PN]**
- Clinical ground for the phenotype split: Krummen 2006 (RR periodicity: 66% sensitivity for typical AFL, none for atypical) and
  Weinberg 2008 (97% of confirmed AFL regular or partially regular). See question 1.

### Inferences
- "RR models miss AFL because AFL is regular" (Biton 2023, Ben-Moshe 2024) and "RR models confuse AFL with AF when block is variable"
  (Keidar 2021, Krummen 2006) are both in print, but as limitations sentences. No ML paper found reports AFL recall separately for
  regular/2:1 and variable-block AFL. The project's "recall 0.92 for fast regular AFL vs ≤ 0.21 for other patterns" would be the first
  such stratified number on public data, as far as these searches show.
- Briosa e Gala 2025 is the strongest external support for the phenotype argument (same direction, clinical devices, statistically
  tested), and should be cited as precedent for stratifying by block regularity.
- Biton 2023 explains cross-centre performance differences by AFL prevalence. The project adds a second axis: AFL phenotype mix per
  database. The two explanations are compatible; a reviewer will expect the project to separate them.
- The opposite failure in the project (model trained with variable-block AFL calls coarse AF "AFL") mirrors the human error in Knight
  1999 and Weinberg 2008. No ML source was found describing this direction.

### Gaps
- Domazetoski 2022 full text not read: its inter-dataset table may contain per-dataset AFL sensitivities and a comment on
  Chapman vs MIT-BIH flutter.
- Ben-Moshe 2024 AFL-only F1 values are in a figure and were not extracted.
- Vendor documentation and FDA summaries for AFL handling in commercial RR/PPG algorithms were not searched in this session.
- Not found: any study stratifying a public-database ML model's AFL performance by conduction ratio or RR regularity (PubMed query in
  question 1 → 0 hits; Exa query "RR interval based detector atrial flutter low sensitivity regular ventricular response 2:1
  conduction versus variable block" → clinical device studies only).
