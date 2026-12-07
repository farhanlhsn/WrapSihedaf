# ECG foundation models for AF detection in single-lead, low-sampling-rate, wearable and out-of-distribution settings (literature to 3 Dec 2026)

Scope note. Searches were run on 3 Dec 2026 with arXiv API search, Exa semantic web search (covers arXiv, PubMed/PMC, publisher
pages, medRxiv/bioRxiv, conference PDFs) and direct page reads. This is **not a systematic review**: Scopus, Web of Science and
paywalled full texts (IEEE Xplore, ScienceDirect, Heart Rhythm) were not accessible; several items are abstract-only and are marked.
Every "not found" below means "not found with the queries listed in the Gaps subsection", not "does not exist".
Verification tags used: **[full text read]**, **[abstract only]**, **[auto-summary]** = numbers extracted from the full HTML by an
automated summariser and should be re-checked against the table before being cited in a manuscript.

## 1. Which ECG foundation models exist as of 2026, what do they and independent benchmarks report for AF on single-lead / wearable data, and what is "FOUND-AF 2026"?

### Takeaway
FOUND-AF is an arXiv preprint (Aug 2026) that ranks nine frozen FMs by embedding + XGBoost with **within-dataset** cross-validation
on AFDB, CinC 2017, CPSC 2021 and LTAFDB; ECGFounder is best everywhere, but the study has no zero-shot use, no cross-dataset test,
no flutter/noise/sampling-rate analysis and no episode metrics, and it says so. The published single-lead evidence for ECGFounder
itself is essentially one external dataset (CinC 2017, AUROC only), so a multi-dataset, locked-threshold, zero-shot characterisation
is not duplicated by either paper.

### Cited Findings

**FOUND-AF**
- Citation: Taleshinosrati A, Wang Y, Phoemsuk A, Abolghasemi V, Hossein Motlagh N, Puthusserypady S, Teichmann D, Peimankar A.
  "FOUND-AF: Benchmarking ECG Foundation Models for Atrial Fibrillation Detection." arXiv:2608.03597 (cs.AI, cs.LG), submitted
  4 Aug 2026. Preprint; no journal version located. [full text read] — [arXiv abs](https://arxiv.org/abs/2608.03597),
  [arXiv HTML](https://arxiv.org/html/2608.03597)
- Design: nine public FMs from five families (HuBERT-ECG Small/Base/Large, CLEF Small/Medium/Large, ST-MEM, ECG-JEPA, ECGFounder),
  all **frozen feature extractors**; each 10-s window resampled to the model's native rate; one fixed XGBoost (300 trees, depth 6)
  trained **separately per model–dataset pair**; 5-fold CV grouped by **recording identity**; fixed threshold 0.5; paired
  recording-level bootstrap (10,000×) with Holm correction. — [arXiv HTML](https://arxiv.org/html/2608.03597)
- Datasets: AFDB (23 records, lead II, 250 Hz, 168,645 windows, 40.6% AF), CinC 2017 (5,777 N+AF records, 300 Hz, 30,825 windows,
  12.8% AF; "Other" and "Noisy" classes dropped), LTAFDB (84 records, 128 Hz, 1,411,548 windows, 52.6% AF), CPSC 2021 (1,424 records,
  200 Hz, 343,576 windows, 34.3% AF); total 1,954,594 ten-second windows. — [arXiv HTML](https://arxiv.org/html/2608.03597)
- Results (ECGFounder, F1 / Se / Sp, %): AFDB 97.87 / 97.04 / 99.11; CinC 2017 92.77 / 92.86 / 98.92; CPSC 2021 99.50 / 99.65 / 99.67;
  LTAFDB 95.68 / 96.81 / 94.27. AUROC 0.9968, 0.9946, 0.9999, 0.9804. Second tier ECG-JEPA and ST-MEM (e.g. AFDB F1 91.46 and 89.59);
  HuBERT-ECG lowest (AFDB F1 62–76). On CinC 2017 "several models exceeded 96% specificity but achieved sensitivity below 70%".
  ECGFounder cost: 30.7 M parameters, 11.53 ms per 10-s window, 228 MB peak RSS (GPU Colab). — [arXiv HTML](https://arxiv.org/html/2608.03597)
- What FOUND-AF does **not** do (checked against the full text by automated read of the first 100k of 115k characters) [auto-summary]:
  no train-on-one/test-on-another experiment; ECGFounder's own AF output head is not used (embeddings + XGBoost only) and the
  checkpoint (12-lead vs 1-lead) is not named; no sampling-rate experiment and nothing below the native rates (LTAFDB 128 Hz is
  upsampled); atrial flutter is **merged into the AF class** and other rhythms are excluded, with no per-rhythm error analysis;
  no noise test; no episode metrics, false alarms/hour or AF burden; no RR-interval baseline run (only a literature table described
  as "a contextual comparison rather than a strictly controlled head-to-head benchmark"). The paper itself states that "very high
  window-level performance should not be interpreted as direct evidence of event-level clinical performance" and lists as limitations
  binary AF-vs-Normal only, frozen encoders only, public datasets only; future work = multi-rhythm, fine-tuning comparison, and
  "prospective clinical, wearable, and edge-deployment settings". — [arXiv HTML](https://arxiv.org/html/2608.03597)
- Grouping is by recording, not confirmed by patient (CPSC 2021 has several recordings per patient). — [arXiv HTML](https://arxiv.org/html/2608.03597)

**ECGFounder (the model used in the project)**
- Citation: Li J, Aguirre AD, Moura Junior V, Jin J, Liu C, Zhong L, Sun C, Clifford G, Westover MB, Hong S. "An Electrocardiogram
  Foundation Model Built on over 10 Million Recordings." NEJM AI 2025;2(7). DOI 10.1056/AIoa2401033; PMC12327759; preprint
  arXiv:2410.04133. Erratum (Table 3) NEJM AI 2025;2(10), DOI 10.1056/AIx2500913. [full text read via PMC] —
  [PubMed](https://pubmed.ncbi.nlm.nih.gov/40771651/), [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12327759/),
  [erratum](https://ai.nejm.org/doi/full/10.1056/AIx2500913)
- Supervised pretraining on 10,771,552 ECGs / 1,818,247 subjects / 150 labels (Harvard–Emory ECG Database; labels from Marquette 12SL
  statements reviewed by cardiologists). The single-lead model is trained on lead I extracted from 12-lead data with a "lead
  augmentation" scheme (one of six limb-lead projections substituted with 50% probability) and a reduced parameter count. —
  [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12327759/)
- Single-lead external validation is **only the PhysioNet/CinC Challenge 2017 set** (AliveCor handheld, 9–60 s): AUROC 0.975
  (95% CI 0.972–0.977) for normal sinus rhythm and 0.957 (0.955–0.959) for AF (Supplementary Table S17). No sensitivity/specificity at
  a fixed threshold, no Holter, no patch, no exercise data are described for the single-lead model in the main text. Internal
  single-lead test: AUROC > 0.95 for NSR, sinus bradycardia, sinus tachycardia, sinus arrhythmia and AF. —
  [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12327759/)
- 12-lead external AF: CODE-test AUROC 0.999 (only 13 AF cases), PTB-XL AUROC 0.993, Se 0.969, Sp 0.982 (1,514 AF). —
  [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12327759/)

**Other foundation models located (with what they report that is relevant)**
- ECG-FM — McKeen K, Masood S, Toma A, Rubin B, Wang B. "ECG-FM: an open electrocardiogram foundation model." arXiv:2408.05178;
  journal version in PMC (PMC12530324, published 16 Oct 2025; journal name not verified here). Transformer, 1.5 M 12-lead ECGs,
  masked + contrastive SSL; fine-tuned AF AUROC 0.996 on MIMIC-IV-ECG benchmark. 12-lead clinical ECG only. [abstract only] —
  [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12530324/), [arXiv](https://arxiv.org/abs/2408.05178)
- HuBERT-ECG — Coppola E, et al. medRxiv 10.1101/2024.11.14.24317328 (v4). Native rate 100 Hz; ~9.1 M 12-lead ECGs. Single-lead
  transfer tested on one dataset ("MITHSDB"): macro AUROC 0.878–0.917 vs ECGFM-KED 0.896 and **ECGFounder 0.965**. [snippet only] —
  [medRxiv PDF](https://www.medrxiv.org/content/10.1101/2024.11.14.24317328v4.full.pdf); native rate from
  [FOUND-AF Table 2](https://arxiv.org/html/2608.03597)
- ECG-JEPA — Kim S. "Learning General Representation of 12-Lead ECG with a Joint-Embedding Predictive Architecture."
  arXiv:2410.08559. ~180,000 ECGs; evaluated on PTB-XL, CPSC 2018, Georgia (12-lead). — [arXiv](https://arxiv.org/abs/2410.08559)
- ST-MEM (Na et al., 2024; ViT masked autoencoder, 250 Hz, pretrained on Chapman, Ningbo, CODE-15) — located only through secondary
  tables. — [FOUND-AF Table 2](https://arxiv.org/html/2608.03597)
- MERL — Liu C, et al. "Zero-Shot ECG Classification with Multimodal Learning and Test-time Clinical Knowledge Enhancement",
  ICML 2024. "Zero-shot" here means text-prompted classification on 12-lead PTB-XL / CPSC 2018 / Chapman-Shaoxing-Ningbo, not
  wearable transfer. (arXiv ID not re-verified in this session.) — [official repo](https://github.com/cheliu-computation/MERL)
- K-MERL — Liu C, Ouyang C, Wan Z, Wang H, Bai W, Arcucci R. arXiv:2502.17900. Arbitrary-lead input; "average 16% AUC improvement
  ... in partial-lead zero-shot classification" on six 12-lead datasets. — [arXiv](https://arxiv.org/abs/2502.17900)
- HeartLang — Jin J, Wang H, Li H, Li J, Pan J, Hong S. "Reading Your Heart: Learning ECG Words and Sentences via Pre-training ECG
  Language Model." ICLR 2025. QRS-tokeniser; authors note weaker results on datasets with baseline drift, attributing it to the
  QRS tokeniser. 12-lead only. — [ICLR proceedings PDF](https://proceedings.iclr.cc/paper_files/paper/2025/file/17aa70697d6cd35835f201c6fb0a2fd5-Paper-Conference.pdf)
- CLEF — Shu Y, Charlton PH, Kawsar F, Hernesniemi J, Malekzadeh M. arXiv:2512.02180 (Nokia Bell Labs). **Single-lead** FMs at
  three scales pretrained on MIMIC-IV (161K patients); 18 tasks on 7 held-out datasets with lead-I input; lead-I-only CLEF
  "performs comparably to the state-of-the-art ECGFounder". — [arXiv](https://arxiv.org/abs/2512.02180)
- OpenECG — Wan Z, Yu Q, Mao J, Duan W, Ding C. arXiv:2503.00711. Benchmark of SimCLR/BYOL/MAE on 1.2 M public **12-lead**
  records from nine centres. — [arXiv search record](https://arxiv.org/abs/2503.00711)
- xECG / BenchECG — Lunelli R, Nicolson A, Pröll SM, Reinstadler SJ, Bauer A, Dlaska C. arXiv:2509.10151. See question 4. —
  [arXiv](https://arxiv.org/abs/2509.10151)
- ECG-CPC and the "reality check" benchmark — Al-Masud MA, Lopez Alcaraz JM, Strodthoff N. arXiv:2509.25095 (v2 4 Mar 2026). Eight
  FMs, 26 tasks, 12 public datasets, 1,650 targets; FMs beat supervised baselines only in adult 12-lead interpretation. —
  [arXiv](https://arxiv.org/abs/2509.25095)
- TolerantECG — Nguyen HD, Pham T-T, Le N, Nguyen V. arXiv:2507.09887. FM trained for noise and missing leads; AUC-vs-SNR curves on
  PTB-XL; also best on MIT-BIH Arrhythmia. — [arXiv](https://arxiv.org/abs/2507.09887)
- AnyECG — arXiv:2411.17711 (authors not captured). Resamples everything to 300 Hz. — [arXiv HTML](https://arxiv.org/html/2411.17711v1)
- MS-ECG-FM — Lewis R, Chiu I-M, Verrier K, et al. (Apple). arXiv:2610.07662 (Oct 2026). Contrastive alignment to several clinical
  note types; evaluated "including in reduced-lead configurations"; 12-lead clinical data. — [arXiv](https://arxiv.org/abs/2610.07662)
- RELAY (v1 titled "LAEF") — Coppola E, Fiorini S, Liò P, Savardi M, Signoroni A. "An ECG foundation model for zero-shot transfer
  from hospital to point-of-care devices." arXiv:2608.03690 (latest version dated 16 Nov 2026). See question 2; this is the closest
  published work to the project's question. — [arXiv](https://arxiv.org/abs/2608.03690), [v1 HTML](https://arxiv.org/html/2608.03690v1)
- Systematic review of ECG FMs (Yale; arXiv:2410.19877 v3, Oct 2025) warns of "significant degradation in model performance when
  deployed in real-world settings". [snippet only] — [arXiv HTML](https://arxiv.org/html/2410.19877v3)

**Independent benchmarks mentioning AF**
- Filice F, De Rose E, Bartucci S, Calimeri F, Perri S. "Looking Beyond Accuracy: A Holistic Benchmark of ECG Foundation Models."
  arXiv:2601.21830. ECG-FM and ECGFounder "consistently achieve the highest classification performance"; HuBERT-ECG and ECG-JEPA
  "consistently perform worse on classification over both AF and CD". Embedding-based, 12-lead datasets. [abstract + snippet] —
  [arXiv](https://arxiv.org/abs/2601.21830)

### Inferences
- Published AF evidence for FMs is dominated by (i) 12-lead 10-s clinical ECG and (ii) supervised probes or fine-tuning evaluated
  inside each dataset. ECGFounder being "consistently best" (FOUND-AF, Filice et al., HuBERT-ECG's own single-lead table) is
  compatible with the project's choice of model, and gives a citable reason for studying that model's behaviour in depth.
- FOUND-AF and the project overlap in four datasets (AFDB, CinC 2017, CPSC 2021, LTAFDB) but answer different questions:
  FOUND-AF = "which embedding is most separable when a classifier is trained on that same dataset"; project = "what does the
  shipped model do, untouched, at a threshold fixed in advance, on data it and the analyst have not seen". FOUND-AF's AFDB F1 97.9%
  with AFL merged into AF is not in conflict with the project's finding that zero-shot ECGFounder calls 85% of AFDB flutter windows
  sinus: a supervised XGBoost on embeddings can learn the dataset's own flutter, the native output head cannot. The project's own
  result that an AFDB-trained probe lost the external advantage is the missing cross-dataset arm of FOUND-AF.
- CinC 2017 is not an unpublished test for ECGFounder (it is the model's published single-lead external set), but only AUROC is
  published; fixed-threshold sensitivity/specificity on it are new information.

### Gaps
- Whether Al-Masud et al. include any Holter/wearable AF task was not verified (only the abstract and model list were read).
- ST-MEM, MERL and HuBERT-ECG primary papers were not opened in full; details above come from snippets or secondary tables.
- ECGFounder's Supplementary Appendix (Table S17, any threshold or per-rhythm single-lead analysis) was not read; it should be
  checked before claiming that no fixed-threshold single-lead result exists.
- Whether FOUND-AF has since been published in a journal was not established (no DOI found on 3 Dec 2026).
- Searches run: arXiv "ECG foundation model atrial fibrillation benchmark" (2024-06 onward, 25 results); Exa "FOUND-AF benchmark
  ECG foundation models atrial fibrillation detection 2026"; Exa "ECGFounder NEJM AI ... single-lead external validation";
  Exa "MERL ... HeartLang ... ECG-JEPA ... MS-ECG-FM"; direct reads of arXiv 2608.03597, 2509.25095, 2509.10151, 2601.21830.

## 2. Has anyone evaluated ECG foundation models zero-shot for AF on Holter/wearable data, at reduced sampling rates (≤ 100 Hz, especially 50 Hz), or after resampling from low-rate devices? Any sampling-rate sensitivity study?

### Takeaway
Zero-shot FM evaluation on real single-lead devices now exists (RELAY, Nov 2026: seven FMs on CinC 2017 and Icentia11k) and on ICU
monitors (Nassar et al.; Galanty et al.), but none of these covers long-term Holter episodes, exercise ECG, or a sampling rate below
the model's native rate; sampling-rate studies exist only for small task-specific CNNs and stop at 62 Hz (classification) or 50 Hz
(QRS detection only). No study of an ECG FM fed with ≤ 50 Hz device data was found.

### Cited Findings

**Zero-shot / off-the-shelf FM evaluations**
- RELAY paper (arXiv:2608.03690): "Whether existing 12-lead FMs transfer to these devices without retraining is unknown. We show
  that seven published FMs reach a zero-shot AUROC of 41–81% on two real point-of-care datasets". Setup: models **fine-tuned on
  12-lead PTB-XL (71 labels)**, outputs mapped to device labels without retraining; single lead placed in the lead-I slot (CinC 2017)
  or in each of 12 slots (Icentia11k). Macro AUROC of baselines: CinC 2017 41.3% (ECGFM-KED) to 80.8% (ECG-JEPA); Icentia11k 48.1%
  (MERL) to 70.4% (ECG-JEPA). ECGFounder's AUROC on Icentia11k varies with the slot from 51.6% (aVR) to 73.9% (V1). RELAY itself:
  87.6% and 81.5%. Per label, best AFIB AUROC on CinC 2017 is ECG-JEPA 87.6%; SR AUROC RELAY 89.0% vs ECGFounder 83.4%. Icentia11k
  labels used: SR, AFIB, AFLT, PVC, PAC; "no model detects more than 17% of [PAC] windows" at 90% specificity. [full abstract and
  results section read] — [arXiv](https://arxiv.org/abs/2608.03690)
- Conflict to note: RELAY reports ECGFounder SR AUROC 83.4% on CinC 2017, whereas the ECGFounder paper reports 0.975 with its
  dedicated single-lead model. The setups differ (RELAY uses 12-lead FMs fine-tuned on PTB-XL with the device lead in a slot;
  the NEJM AI figure uses the purpose-trained lead-I model). — [arXiv](https://arxiv.org/abs/2608.03690);
  [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12327759/)
- Nassar S, Maghsoodi N, Mannina S, Addas S, Sibley S, Fichtinger G, Pichora D, Maslove D, Abolmaesumi P, Mousavi P. "A Dataset and
  Benchmarks for Atrial Fibrillation Detection from Electrocardiograms of Intensive Care Unit Patients." arXiv:2512.18031; IEEE TBME
  2026, DOI 10.1109/TBME.2026.3715145. Compares feature-based, DL and FM approaches "ranging from zero-shot inference to transfer
  learning" on a Canadian ICU set (10-s, 240 Hz, 4 leads; 298 test ECGs with 50 AF) and CinC 2021 data. Zero-shot on the ICU test
  set [auto-summary of Table S1]: ECG-FM v1 F1 0.86 (recall 0.78, precision 0.97, Sp 1.00); ECG-FM v2 F1 0.58 (precision 0.42);
  12-lead ECGFounder F1 0.84 (recall 0.78, Sp 0.99); **1-lead ECGFounder F1 0.85 (recall 0.84, precision 0.87, Sp 0.98)**; best
  feature-based (HR/HRV/quality/P-wave features, SVM) F1 0.84; fine-tuned ECGFounder F1 0.88. AF and flutter are grouped; only AF vs
  sinus rhythm is evaluated (authors flag this as a limitation). — [arXiv](https://arxiv.org/abs/2512.18031),
  [arXiv HTML v2](https://arxiv.org/html/2512.18031v2), [IEEE DOI](https://doi.org/10.1109/tbme.2026.3715145)
- Source conflict: the arXiv abstract says the top model was "ECG-FM through a transfer learning strategy (F1=0.89)"; the journal
  abstract snippet says "InceptionV3 with recurrence plots and a fine-tuned ECGFounder (F1 = 0.88)". Versions differ. —
  [arXiv](https://arxiv.org/abs/2512.18031); [IEEE DOI](https://doi.org/10.1109/tbme.2026.3715145)
- Galanty M, Hulleman M, Reuland MC, van der Ster B, Vlaar APJ, Sánchez CI, AF Expert Panel. "Leveraging ECG foundation models in
  critical care for sinus rhythm and atrial fibrillation classification." Intensive Care Medicine Experimental 2026,
  DOI 10.1186/s40635-026-00949-7 (PMC13518658). "Off-the-shelf model showed limited transferability (F1 = 0.68 for sinus rhythm,
  0.52 for atrial fibrillation)"; after fine-tuning ECG-FM on curated public data F1 0.914 SR / 0.814 AF on 592 expert-labelled ICU
  segments; conclusion: "off-the-shelf pre-trained ECG-FMs do not generalise well to continuous monitoring in ICU populations".
  [full text read] — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC13518658/), [DOI](https://doi.org/10.1186/s40635-026-00949-7)
- Non-FM zero-shot transfers, for context: (a) Mishra H, et al. "A Fast and Generalizable Deep Neural Network for the Detection of
  Atrial Fibrillation." Bioengineering 2026;13(10):1174, DOI 10.3390/bioengineering13101174 — one unchanged 12-lead CNN checkpoint on
  six cohorts incl. two-lead Holter: AUROC 0.963 (CPSC 2021) and 0.995 (MIT-BIH); MIMIC-IV Se 75.3% / Sp 97.7%; CODE-15 Se 58.3%.
  (b) Edder A, et al. "Cardiac-Net." BioMedInformatics 2026;6(5):90, DOI 10.3390/biomedinformatics6050090 — LTAFDB-trained model,
  "zero-shot evaluation on ... MIT-BIH Atrial Fibrillation Database, with no fine-tuning, yields an ensemble AUC of 0.834".
  (c) Liu Y, et al., Heart Rhythm O2 2025 abstract, DOI 10.1016/j.hroo.2025.07.036 — DECAAF-II model applied unchanged to 1,000
  adjudicated Samsung-watch strips (500 → 200 Hz): Se 83.3%, Sp 95.8%. — [Bioengineering](https://doi.org/10.3390/bioengineering13101174),
  [Cardiac-Net](https://doi.org/10.3390/biomedinformatics6050090), [HRO2 abstract](https://doi.org/10.1016/j.hroo.2025.07.036)
- FM fine-tuned (not zero-shot) on wearable data: ACC.26 abstract, Hsieh PN, et al., JACC 2026, DOI 10.1016/j.jacc.2026.02.2997 —
  transformer FM fine-tuned on Icentia11k for AF **prediction** from the first 10/60 s (AUROC 0.790 / 0.822). —
  [JACC abstract](https://www.jacc.org/doi/10.1016/j.jacc.2026.02.2997)

**Sampling-rate evidence**
- Mahmuod A, Hammerstad AR, Yousef M, Heill YS, Isaksen JL, Kanters JK, Halvorsen P, Thambawita V. "Sampling Matters: The Effect of
  ECG Frequency on Deep Learning-Based Atrial Fibrillation Detection." arXiv:2604.16437; IEEE CBMS 2026, DOI
  10.1109/CBMS69103.2026.00076. PTB-XL 12-lead AF vs NORM, resampled to **62, 100, 250, 500 Hz**; small 1-D CNN and CNN-LSTM trained
  per rate. Test AUROC 0.9975–0.9984 at 62–250 Hz; the CNN degrades at 500 Hz (Se 0.896 vs 0.945 at 62 Hz) with "calibration drift"
  at the fixed 0.5 threshold. Conclusion: "future foundation models must explicitly control for temporal resolution". No FM tested;
  lowest rate 62 Hz; train and test rate matched. [full text read] — [arXiv HTML](https://arxiv.org/html/2604.16437),
  [IEEE DOI](https://doi.org/10.1109/cbms69103.2026.00076)
- Dakshit S, Dakshit S, Prabhakaran B. "Effect of Sampling Rate on ECG Deep Learning Classifiers." IEEE ICHI 2025,
  DOI 10.1109/ICHI64645.2025.00043: "accuracy can drop by as much as 20% when the training and testing sampling rates are different";
  claims to be first on the topic. [abstract only] — [DOI](https://doi.org/10.1109/ichi64645.2025.00043)
- Habib A, Karmakar C, Yearwood J. "Choosing a sampling frequency for ECG QRS detection using convolutional networks."
  arXiv:2007.02052. Six rates **50–2000 Hz**, intra- and cross-database (MIT-BIH, INCART, QT): accuracy is lowest at 50 Hz, the
  50 → 100 Hz step is the steepest, and 100–250 Hz is sufficient. QRS detection only, not rhythm classification. —
  [arXiv](https://arxiv.org/abs/2007.02052)
- Cardiac-Net (above): the wearable's BLE link delivers "128 Hz nominal/85 Hz effective"; re-evaluating at 85 Hz "confirms
  comparable discrimination (AUC = 0.946 ± 0.010) alongside a real increase in false-alarm burden" (vs 0.953 at nominal rate). —
  [DOI](https://doi.org/10.3390/biomedinformatics6050090)
- FMs and benchmarks standardise at ≥ 100 Hz: HuBERT-ECG 100 Hz, ST-MEM 250 Hz, CLEF/ECG-JEPA/ECGFounder 500 Hz
  ([FOUND-AF Table 2](https://arxiv.org/html/2608.03597)); xECG pretraining resamples to 100 Hz, "Lower sampling rate reduces
  computational complexity without compromising downstream task performance" ([BenchECG](https://arxiv.org/pdf/2509.10151));
  ECG-CPC runs at 240 Hz ([Al-Masud et al.](https://arxiv.org/abs/2509.25095)); AnyECG at 300 Hz
  ([AnyECG](https://arxiv.org/html/2411.17711v1)).
- ProlateNet (bioRxiv 10.64898/2026.11.17.767313, Nov 2026) studies sampling-rate transfer of CNNs with a certificate; for ECG it
  uses PTB-XL trained at 100 and 500 Hz and "the lowest rate across all evaluation settings is 100 Hz". —
  [bioRxiv PDF](https://www.biorxiv.org/content/biorxiv/early/2026/11/19/2026.11.17.767313.full.pdf)

### Inferences
- The combination "FM used at its native 500 Hz input but fed with signal that only ever contained ≤ 25 Hz of bandwidth (50 Hz
  device), with a 250 Hz control on the same recordings" is not covered by any located study. The nearest results (62 Hz for a small
  CNN trained at that rate; 85 Hz effective rate for a small CNN-Transformer; 50 Hz for QRS detection) all involve models trained
  at the low rate, which is a different question from train/serve bandwidth mismatch in a frozen FM.
- RELAY establishes in the literature that zero-shot FM transfer to single-lead devices is a recognised open problem, and it uses
  two of the project's datasets (CinC 2017, Icentia11k). The project differs in: the purpose-trained 1-lead ECGFounder checkpoint
  with its native output (no PTB-XL fine-tuning), Holter and exercise data, 50 Hz bandwidth, locked threshold with Se/Sp, and
  episode metrics. RELAY's result that ECGFounder's Icentia11k AUROC depends strongly on lead slot is indirect support for the
  project's lower sensitivity on Icentia11k.
- Nassar et al. is the only located independent zero-shot number for the **1-lead ECGFounder** checkpoint (ICU, 240 Hz, 50 AF
  cases): recall 0.84, Sp 0.98 — the same "high specificity, moderate sensitivity on short strips" profile the project sees.

### Gaps
- No paper found that feeds any ECG FM with ≤ 50 Hz (or ≤ 100 Hz for 500 Hz-native models) device data and measures the cost.
  Queries: Exa "ECG foundation model downsampled low sampling rate 50 Hz 100 Hz performance degradation resampling robustness
  evaluation"; Exa "robustness of ECG foundation models to sampling rate, noise, lead reduction: failure modes study"; arXiv
  title/abstract search for electrocardiogram + ("zero-shot" or "foundation model") + (wearable / single-lead / Holter), 2024 onward
  (3 hits: CLEF, ECGFounder, ECG-LabWAS).
- No zero-shot FM evaluation on long-term Holter databases (AFDB, LTAFDB, SHDB-AF, NSRDB, CPSC 2021) with the native classifier
  output was found; FOUND-AF uses those data but trains a classifier on each.
- RELAY's Supplementary Tables S14/S15 (per-label sensitivity, threshold transfer) were not read directly; numbers above are from
  the main-text description.
- Older work on low-rate ECG for RR/HRV (Kwon 2018, Ellis 2015) is already in the project's notes and was not re-searched.

## 3. Are specific failure modes documented: atrial flutter missed or called sinus, sinus bradycardia false positives, noise/motion false positives, short-vs-long recording gaps, demographic or device shift?

### Takeaway
Flutter being missed or labelled sinus is well documented for RR-based deep models and consumer single-lead algorithms, and noise or
motion-driven false AF is documented for task-specific deep models on free-living ECG; for foundation models these failure modes
appear only as anecdotes in error analyses (ICU studies), and no publication was found that quantifies flutter-as-sinus, a
low-heart-rate (bradycardia) false-alarm pattern, or NSTDB-type noise alarm rates for an ECG FM.

### Cited Findings

**Atrial flutter**
- Biton S, Aldhafeeri M, Marcusohn E, Tsutsui K, Szwagier T, et al. "Generalizable and robust deep learning algorithm for atrial
  fibrillation diagnosis across geography, ages and sexes." npj Digital Medicine 2023, DOI 10.1038/s41746-023-00791-1 (ArNet2, RR
  input): "69.68% of the AFL windows were misclassified as non-AFl by ArNet2. This represented 47.72% of all False Negatives";
  subgroup differences are explained by "a higher prevalence of atrial flutter". — [npj Digit Med](https://www.nature.com/articles/s41746-023-00791-1)
- Ben-Moshe N, Tsutsui K, Brimer Biton S, Zvuloni E, Sörnmo L, Behar JA. "RawECGNet: Deep Learning Generalization for Atrial
  Fibrillation Detection From the Raw ECG." IEEE JBHI 2024, DOI 10.1109/JBHI.2024.3404877 (arXiv:2401.05411). Raw single-lead
  30-s windows at 200 Hz, trained on 2,137 UVAF Holters. Even this waveform model: "a large percentage of FN windows contained
  AFl" (23% of non-low-quality FNs); AFl was only 0.43% of training windows; "many more AFl windows were missed in lead CC5",
  "for single-lead detection ... lead placement has to be chosen close to the right atrium"; training on one lead "severely limits"
  generalisation to other lead placements. Future work named by the authors: "ECG foundation models may also be useful" and
  assessment "on wearable ECG data sets". — [arXiv HTML](https://arxiv.org/html/2401.05411), [DOI](https://doi.org/10.1109/jbhi.2024.3404877)
- Briosa e Gala A, Sharp AJ, Schramm D, Pope MTB, Leo M, et al. "Diagnostic performance of single-lead electrocardiograms from a
  smartwatch and a smartring for cardiac arrhythmia detection." Heart Rhythm O2 2025. 483 patients. Of 24 flutter/AT ECGs with
  **regular** ventricular rate, Apple Watch labelled 12 (50%) sinus rhythm, 11 (46%) unclassified and 1 (4.2%) AF; CART Ring
  labelled 18 (75%) sinus. Authors note most validation studies "include only sinus rhythm or AF, likely overestimating diagnostic
  performance". — [Heart Rhythm O2](https://www.heartrhythmopen.com/article/S2666-5018(25)00120-5/fulltext)
- Fiorina L, et al. "Artificial intelligence–based electrocardiogram analysis improves atrial arrhythmia detection from a smartwatch
  electrocardiogram." Eur Heart J Digit Health 2024;5(5):535. Of 25 false negatives of the watch's ECG app, 14 were flutter (flutter
  was 8% of recordings): "AFL was reportedly more challenging to detect than AF". —
  [EHJ-DH](https://academic.oup.com/ehjdh/article/5/5/535/7708688)
- Avidan Y, et al. "From Wrist to Precision: Enhanced Atrial Flutter Detection with Modified Smartwatch Single-Lead
  Electrocardiogram Placement." CJC Open 2025. Twenty physicians identified flutter in only 11.6% of lead-I smartwatch tracings vs
  76.6% with a lead-II placement; explanation: flutter waves are low-amplitude in lead I. —
  [CJC Open](https://www.cjcopen.ca/article/S2589-790X(25)00396-8/fulltext)
- Jordan F, et al. "Diagnostic accuracy of an AI-based ECG algorithm for atrial flutter: a prospective comparison with
  electrophysiological study" (PMC13300655, 2026; journal not verified, appears to be a congress abstract): "current algorithms
  struggle to identify typical atrial flutter (AFL) due to its regular ventricular response and characteristic 2:1 atrioventricular
  conduction"; a dedicated AI reaches 97% accuracy on 12 leads but 90% (95% CI 86–93) on lead I only. [abstract only] —
  [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC13300655/)
- Bahrami Rad A, Galloway C, Treiman D, Xue J, Li Q, et al. "Atrial fibrillation detection in outpatient electrocardiogram
  monitoring: An algorithmic crowdsourcing approach." PLOS ONE 2021, DOI 10.1371/journal.pone.0259916 (lead-I deep model): among
  105 false positives "nearly half of them are atrial flutter"; false negatives were mostly "noisy or slow" AF (ventricular rate
  < 60 bpm). — [PLOS ONE](https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0259916)
- In FM studies flutter appears only in passing: Galanty et al. — "Atrial flutter was occasionally misclassified as AF, and some
  pacemaker rhythms were interpreted as SR" ([PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC13518658/)); FOUND-AF and Nassar et al.
  merge flutter into the AF class ([FOUND-AF](https://arxiv.org/html/2608.03597); [Nassar](https://arxiv.org/html/2512.18031v2));
  Nakano et al. (JMIR Med Inform 2026, DOI 10.2196/91960, RR-histogram CNN on garment Holter) **exclude** flutter/AT patients and
  AFDB flutter intervals ([JMIR](https://medinform.jmir.org/2026/1/e91960)).

**Bradycardia / low heart rate**
- No study was found that reports false-positive AF by a waveform deep model or FM in sinus bradycardia, or a U-shaped false-alarm
  rate versus heart rate. What exists: consumer algorithms abstain outside 50–120 bpm (Apple Watch: 24% of unclassified strips were
  due to heart rate < 50 or > 120 bpm; of 16 strips unclassified for HR < 50, 9 were sinus rhythm)
  ([Heart Rhythm O2](https://www.heartrhythmopen.com/article/S2666-5018(25)00120-5/fulltext)); manufacturer algorithms return
  "inconclusive" for bradycardia in 0–21% of inconclusive tracings depending on device (Weidlich S, et al., 2023, PMC10879015)
  ([PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10879015/)); slow AF (< 60 bpm) as a cause of **false negatives**
  ([PLOS ONE](https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0259916)). ECGFounder's paper reports AUROC > 0.95
  for sinus bradycardia as its own label on internal single-lead data, with no analysis of AF output versus heart rate
  ([PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC12327759/)).

**Noise and motion**
- Kumar D, Puthusserypady S, Dominguez H, Sharma K, Bardram JE (author list from the project's earlier notes; not re-verified).
  "An investigation of the contextual distribution of false positives in a deep learning based atrial fibrillation detection
  algorithm." Expert Systems with Applications (PII S095741742201613X). A PhysioNet-trained DL model applied to 215 days of
  free-living single-channel ECG: "Nearly 62% of the segments marked as AF by the model were ≤ 50 seconds in length, and 99.9% of
  them were FPs"; ~78% of those were associated with change in activity, change in body position or sudden acceleration; long false
  positives came from PVC bigeminy/trigeminy and **atrial flutter**. —
  [DTU Orbit PDF](https://backend.orbit.dtu.dk/ws/portalfiles/portal/293796493/1_s2.0_S095741742201613X_main.pdf)
- RawECGNet error analysis: 27% of FNs and 26% of FPs were low quality (bSQI < 0.8) versus 10% of correct windows; 8% of remaining
  FPs had heart rate > 100 bpm; expert review estimated 28% of FPs had wrong reference labels and 15% had ectopic beats. —
  [arXiv HTML v1](https://arxiv.org/html/2401.05411v1)
- Ribeiro E, Soares QB, Almeida DA, Pereira JJ, Verardino RGS, et al. "Long-term continuous monitoring of wearable ECG signals for
  atrial fibrillation detection." Scientific Reports 2026, DOI 10.1038/s41598-026-54532-x. Lightweight CNN on 7-day wearable ECG
  (173 subjects): 9.0 false-positive 10-s windows per hour overall (3.46/h in healthy subjects, 14.3/h in the arrhythmia cohort);
  1-min majority voting reduced this to 27 false positives/day (7.5 healthy, 45.8 arrhythmia). —
  [Sci Rep](https://www.nature.com/articles/s41598-026-54532-x)
- Cardiac-Net: 86 ± 38 alerts per patient-day; prevalence-adjusted PPV 0.28–0.44 at 5–10% AF prevalence; 7.2% of patients below
  chance-level detection. — [DOI](https://doi.org/10.3390/biomedinformatics6050090)
- FM-specific noise evidence is on 12-lead classification with synthetic noise, not AF alarms: TolerantECG reports AUC vs SNR on
  PTB-XL ("methods like METS, CPC and MERL suffer more noticeably under severe noise") ([arXiv](https://arxiv.org/abs/2507.09887));
  Shivakumar A, et al. (2026, PMC13722834, single-lead student models, not FMs) add baseline-wander, muscle and electrode-motion
  noise at 30–0 dB to PTB-XL: at 0 dB muscle noise a standard distilled model drops to macro-F1 0.259 vs 0.605 with noise
  augmentation ([PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC13722834/)). Galanty et al.: "lower performance on
  noisy-but-interpretable segments" (small n) ([PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC13518658/)).
- ECG-JEPA's authors argue latent prediction "avoids producing unnecessary details, such as noise", i.e. noise robustness is asserted
  as a design benefit rather than measured on alarms. — [arXiv](https://arxiv.org/abs/2410.08559)

**Short versus long recordings; device and demographic shift**
- FOUND-AF: CinC 2017 "represents the most challenging acquisition condition owing to its short recording length and low AF
  prevalence"; "Sensitivity was the limiting metric on CinC2017" (ECGFounder Se 92.86% vs 96.8–99.7% on the Holter sets, with a
  classifier trained on each dataset). — [arXiv HTML](https://arxiv.org/html/2608.03597)
- Mishra et al.: same checkpoint gives Se 58.3% on CODE-15 and 75.3% on MIMIC-IV (10-s clinical) but 99.2% on MIT-BIH Holter. —
  [Bioengineering](https://doi.org/10.3390/bioengineering13101174)
- RELAY: zero-shot FMs lose 12–35 AUROC points on average when reduced to one or two leads; on Icentia11k a baseline's specificity
  at a fixed threshold ranges "from 7.0% to 94.9% for HuBERT-ECG for AFIB" depending on lead slot. —
  [arXiv](https://arxiv.org/abs/2608.03690)
- BenchECG: ECGFounder linear-probe AUROC 0.580 on single-lead overnight Apnea-ECG (near chance) and fine-tuned R-peak F1 0.011 on
  MIT-BIH; authors say CNN/transformer FMs were limited to fixed 10-s inputs and do not adapt well to long-context tasks.
  [auto-summary] — [arXiv HTML](https://arxiv.org/html/2509.10151)
- Demographics: Biton et al. report ArNet2 performance "higher for female than male, higher for young adults (less than 61 years
  old)" ([npj Digit Med](https://www.nature.com/articles/s41746-023-00791-1)); Kumar et al. report more false positives in female
  participants ([DTU Orbit PDF](https://backend.orbit.dtu.dk/ws/portalfiles/portal/293796493/1_s2.0_S095741742201613X_main.pdf));
  Abbasi et al. report lower conformal coverage in Chinese men than women (0.707 vs 0.822) after transfer
  ([Heart Rhythm](https://doi.org/10.1016/j.hrthm.2026.10.064)).

### Inferences
- The literature explains why a lead-I-trained waveform model would miss flutter (low flutter-wave amplitude in lead I; flutter
  rare in training data; regular ventricular response), and consumer-device studies show the same "regular flutter → sinus" error
  at 50–75%. The project's 85% of AFDB flutter windows called sinus by a zero-shot FM is consistent in direction but is, as far as
  located, the first quantification for an ECG foundation model. It should be framed as confirming a known class of error in a new
  model family, not as a new phenomenon.
- The bradycardia finding looks like the most novel failure mode: every located source treats low heart rate as a reason for
  abstention or for missed slow AF, not as a source of false AF from a waveform model with regular RR and no ectopy. Because it rests
  mostly on three LTAFDB subjects plus a weaker cross-dataset trend, it needs a careful, hypothesis-level presentation.
- Noise-triggered alarms at SNR ≤ 6 dB and a failed QRS-template quality gate are consistent with Kumar et al. (motion-context false
  positives in short runs) and with the published use of minimum-duration or majority-vote rules; the new element would be measuring
  it for an FM on NSTDB-type noise with per-noise-type alarm rates.
- The short-vs-long sensitivity gap is visible in other models' published tables (FOUND-AF, Mishra et al.) but is not analysed as a
  finding anywhere located; nobody separates recording length from device/lead/population.

### Gaps
- Could not find any FM paper with a heart-rate-stratified false-positive analysis. Queries: Exa "deep learning atrial fibrillation
  detector false positives sinus bradycardia sinus arrhythmia slow heart rate single-lead ECG error analysis"; Exa "atrial flutter
  misclassified as sinus rhythm by single-lead ECG AI algorithm smartwatch regular rhythm false negative"; Exa "robustness of ECG
  foundation models to sampling rate, noise, lead reduction: failure modes study".
- No FM evaluation on the MIT-BIH Noise Stress Test Database with alarm-rate output was found; not searched in IEEE Xplore/EMBC/CinC
  proceedings full text.
- Regulatory documents (FDA 510(k) summaries of patch/Holter AI), which often contain rhythm-specific and heart-rate-specific
  performance, were not searched.
- Kumar et al. bibliographic details (year, volume, DOI) were not re-verified here; the project's earlier notes cite it as 2023.
- Jordan et al. 2026 journal/venue unverified.

## 4. Are there FM benchmark papers (2024–2026) with out-of-distribution or cross-dataset AF evaluation and episode-level metrics (false alarms/hour, episode sensitivity, AF burden)?

### Takeaway
No. The FM benchmarks located report window- or record-level AUROC/F1, mostly on 12-lead data and mostly within-dataset; episode
sensitivity, false alarms per hour and AF burden appear only in papers about task-specific models, and the one FM-specific AF
benchmark explicitly says its window-level numbers are not evidence of event-level performance.

### Cited Findings
- FOUND-AF: metrics are accuracy, Se, Sp, precision, F1, AUROC at window level; within-dataset CV only; "very high window-level
  performance should not be interpreted as direct evidence of event-level clinical performance". —
  [arXiv HTML](https://arxiv.org/html/2608.03597)
- BenchECG (arXiv:2509.10151): eight datasets, ten tasks — Apnea-ECG, CPSC 2018, DeepBeat (PPG AF, "OOD"), Exercise-ECG (R-peak),
  MIMIC-IV-ECG, MIT-BIH Arrhythmia (beat classes, R-peaks), PTB-XL, CODE-15% (training). **No ECG AF task on Holter or wearable
  data**; no AFDB, LTAFDB, CinC 2017 or Icentia11k; linear probing and fine-tuning only, no zero-shot. Models compared: ST-MEM,
  ECG-JEPA, ECGFounder, xECG. DeepBeat PPG AF AUROC: xECG 0.887 fine-tuned, ECGFounder 0.846 fine-tuned, ECG-JEPA linear probe 0.477.
  [auto-summary] — [arXiv HTML](https://arxiv.org/html/2509.10151)
- Al-Masud et al. (arXiv:2509.25095): 26 tasks, 12 public datasets, fine-tuned and frozen; headline is task-domain heterogeneity
  (FMs win only in adult ECG interpretation). No episode metrics mentioned in the abstract. — [arXiv](https://arxiv.org/abs/2509.25095)
- Filice et al. (arXiv:2601.21830): performance plus SHAP/UMAP representation analysis on cross-continental 12-lead datasets with
  data-scarcity settings. — [arXiv](https://arxiv.org/abs/2601.21830)
- OpenECG (arXiv:2503.00711): nine-centre 12-lead benchmark of SSL methods. — [arXiv](https://arxiv.org/abs/2503.00711)
- RELAY (arXiv:2608.03690): 29 benchmarks / 1,673 targets plus two real device datasets; AUROC, sensitivity at 90% specificity,
  balanced accuracy at transferred thresholds; no episode-level or per-hour metrics described. — [arXiv](https://arxiv.org/abs/2608.03690)
- ECG-Scroll — Li H, Li C, Ding Z, Li Z, Mao Y, Huang Z. arXiv:2609.33117 (Sep 2026). A whole-recording **streaming benchmark and
  agent environment** (390 instances, 247 recordings, 2,536 h): AF episode detection (temporal F1 at IoU ≥ τ) and AF burden
  (relative error) on all 23 AFDB and 84 LTAFDB records, noting "episodes are few and brief with a median duration near 16 s" and
  U-shaped per-record burden. It targets LLM/agent readers rather than ECG FMs and uses only AFDB/LTAFDB. [snippet only] —
  [arXiv](https://arxiv.org/abs/2609.33117)
- Episode- or burden-level reporting in non-FM papers: RawECGNet/ArNet2 report absolute AF-burden error per recording (e.g. median
  0.14–0.31% on external sets; for severe-AF group Q3 error 1.5 vs 11.0) ([arXiv HTML](https://arxiv.org/html/2401.05411));
  Cardiac-Net reports episode-level sensitivity 0.839 ± 0.222 and 86 ± 38 alerts per patient-day
  ([DOI](https://doi.org/10.3390/biomedinformatics6050090)); Ribeiro et al. report false positives per hour/day and AF-burden
  correlation r = 0.944 ([Sci Rep](https://www.nature.com/articles/s41598-026-54532-x)); Hennings E, et al. 2023 (PMC10123500)
  validate a commercial AI's AF burden on 7-day Holters (Pearson 0.998) ([PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC10123500/));
  Rahman MM, Rivolta MW, Badilini F, Sassi R. "Uncertainty estimation of deep learning models for atrial fibrillation detection
  from Holter recordings: A benchmark study." Biomed Signal Process Control 2025, DOI 10.1016/j.bspc.2025.109032 — 11 UQ methods
  across IRIDIA-AF, LTAFDB and AFDB [abstract only] ([DOI](https://doi.org/10.1016/j.bspc.2025.109032)).
- Lu A, Cho S, Meng Z, Yan R, Kataria S, Castle L, et al. "ECG Foundation Model Features Improve Atrial Fibrillation Alarm Precision
  In Intensive Care Monitoring." IEEE MLSP 2026, DOI 10.1109/MLSP68619.2026.11772589. The one located FM paper framed around
  **alarms**: 711 bedside AF alarms (159 false); ECG-FM embeddings AUROC 0.903; at ~90% sensitivity PPV rises 0.776 → 0.945,
  suppressing 130 of 159 false alarms. Supervised, cross-validated within one ICU dataset; alarm-level, not per-hour.
  [abstract only] — [DOI](https://doi.org/10.1109/mlsp68619.2026.11772589)
- A low-credibility item to treat with caution: Silaen M. "Self-Supervised Multimodal Biosignal Processing for Early Detection of
  Cardiac Arrhythmias Using Wearable" (Elimensi 2025, DOI 10.54209/elimensi.v3i02.404) claims AF episode sensitivity 94.6% at 0.28
  false alarms/hour for a multimodal SSL model; single author, obscure venue, unspecified dataset provenance — not suitable as a
  comparator. — [DOI](https://doi.org/10.54209/elimensi.v3i02.404)

### Inferences
- The project's episode-level results (≥ 30-s rule; episode Se ≈ 0.94; 0.5–0.9 false alarms/h on unseen Holter and Icentia11k data)
  have no FM comparator in the literature located. The closest published numbers are for small task-specific models and are much
  worse on false alarms (3.5–14 FP windows/h before voting; 86 alerts/patient-day), though metric definitions differ and must not
  be compared directly.
- A paper positioned as "episode-level, cross-dataset, zero-shot evaluation of an ECG FM" would directly answer the future-work
  sentence of FOUND-AF and the "judge FMs across all acquisition settings" conclusion of RELAY.
- The absence of Holter AF tasks from the general FM benchmarks (BenchECG, Al-Masud, OpenECG, Filice) means reviewers from the FM
  community may be unfamiliar with EC57-style episode metrics; definitions must be explicit.

### Gaps
- NeurIPS/ICLR/ICML 2025–2026 datasets-and-benchmarks tracks were not searched separately on OpenReview; Computing in Cardiology
  2025–2026 proceedings were only reached through general search (one CinC 2024 paper found).
- Commercial ambulatory AI validations (e.g. large patch-monitor studies) were not searched; they may contain episode-level
  metrics for proprietary models that are FMs in all but name.
- Al-Masud et al. task list not read in full.
- Queries: Exa "foundation model long-term Holter ECG atrial fibrillation episode-level sensitivity false alarms per hour AF burden
  evaluation"; arXiv benchmark search (question 1); direct reads of BenchECG and FOUND-AF.

## 5. Does any study pre-register or lock decision thresholds before external testing for ECG AI, and how common is threshold transport failure (calibration drift, prevalence shift)?

### Takeaway
A priori thresholds applied unchanged to external data exist but are uncommon and informal (default 0.5, no registered protocol);
formal pre-registration was found for one ECG deep-learning comparison on a different question and is recommended by a 2026 European
Heart Journal blueprint. Threshold and calibration transport failure is documented repeatedly, most starkly for foundation models
in the RELAY paper, but no pre-registered or hash-locked external test of an ECG foundation model for AF was found.

### Cited Findings
- RELAY (arXiv:2608.03690): when the 90%-specificity threshold is chosen on the 12-lead PTB-XL validation set "and applied
  unchanged, most models lose their operating point ... four baselines flag almost every recording as AFIB (specificity 0.0–6.2%),
  and three detect at most 11.0% of AFIB recordings on CinC 2017"; balanced accuracy 48.6–51.0% for all baselines except ST-MEM on
  Icentia11k (65.4%); RELAY itself keeps Se 98.7%/94.1% but Sp only 41.4%/72.9%. — [arXiv](https://arxiv.org/abs/2608.03690)
- Mishra et al. (Bioengineering 2026): "The classification threshold was fixed a priori at τ = 0.5 ... and was not tuned on any
  dataset"; "No external dataset was used at any stage for ... threshold calibration. Each external cohort was evaluated once".
  Yet "the F1-maximizing threshold ranges from 0.345 on CODE-15 to 0.975 on MIT-BIH"; MIT-BIH is miscalibrated (ECE 0.108; mean
  predicted probability 0.197 vs observed 0.089), attributed to 1970s analog Holter tape; they decline to select an optimal threshold
  because that "would compromise the independence of the external validation". No registry or protocol hash is mentioned. —
  [Bioengineering](https://doi.org/10.3390/bioengineering13101174)
- Abbasi T, Abbas A, Mehmood UH. "Local Conformal Auditing Exposes and Restores Reliability of AI-ECG Atrial Fibrillation Detection
  Under External Deployment Shift." Heart Rhythm 2026, DOI 10.1016/j.hrthm.2026.10.064 (PMID 42982386). PTB-XL-trained 12-lead
  classifier evaluated unchanged on Chapman-Shaoxing (n = 2,289) and Georgia (n = 1,990): AF AUC 0.998 and 0.936; ECE 0.051 → 0.197
  and 0.237; 90%-target conformal coverage 0.901 → 0.758 and 0.722; "Label-free corrections failed"; 50 local labelled ECGs restore
  mean coverage to 0.90 (interval 0.82–0.97). "AI-ECG uncertainty can fail silently despite high AUC." [abstract only] —
  [DOI](https://doi.org/10.1016/j.hrthm.2026.10.064), [abstract mirror](https://journalfilter.com/cardiology/article/42982386)
- Thambiraj G, Armoundas AA. "AI algorithms and external validation: promises, pitfalls, and a practical blueprint." European
  Heart Journal 2026, DOI 10.1093/eurheartj/ehag816. Defines external validation as testing "a frozen AI model on independent
  data"; lists "unreported threshold tuning", prevalence mismatch, "reliance only on the area under the curve" and quasi-external
  splits as pitfalls; "A practical blueprint emphasizes pre-registration"; recommends reporting performance "at the intended
  threshold" and "recalibration before revision". — [EHJ](https://academic.oup.com/eurheartj/advance-article/doi/10.1093/eurheartj/ehag816/9005502)
- Bou Ali MN, Mahmoud M. "Teaching an ECG model where to look does not make it more robust to missing leads: a pre-registered
  comparison ..." medRxiv, DOI 10.64898/2026.10.17.26365795 (Oct 2026). A **pre-registered** ECG deep-learning study with a "single
  sealed evaluation" on PTB-XL fold 10 and CODE-15% and a pre-specified ±0.02 margin; AF is one of four primary diagnoses. It tests
  a training method (attention guidance vs lead masking), not thresholds or FMs. [abstract only] —
  [medRxiv DOI](https://doi.org/10.64898/2026.10.17.26365795)
- Biton et al. 2023: "the decision threshold of ArNet2 was optimized on the validation set to maximize the F1 measure. Yet, since
  the F1 measure is prevalence-based this may be a limitation"; patient-level AF-burden threshold "settle[d]" at 4% by the authors. —
  [npj Digit Med](https://www.nature.com/articles/s41746-023-00791-1)
- Mahmuod et al.: at a fixed 0.5 threshold, AUROC stays high while sensitivity falls when sampling rate changes — "This sensitivity
  drop indicates calibration drift". — [arXiv HTML](https://arxiv.org/html/2604.16437)
- Nassar et al.: zero-shot use of multi-label FMs required an ad hoc rule (maximum of AF and flutter probabilities); ECG-FM v2
  zero-shot had precision 0.42 vs 0.97 for v1 on the same data. [auto-summary] — [arXiv HTML v2](https://arxiv.org/html/2512.18031v2)
- Earlier methodological anchors already in the project's notes (not re-searched): Leeflang 2008 on data-driven cut-offs; TRIPOD+AI
  2024.

### Inferences
- The project's design (threshold fixed in a hashed design document before unseen data are read; each dataset then scored once; a
  record of which datasets are "used up") goes beyond what was found in ECG-AI AF papers: Mishra et al. fix 0.5 by convention,
  RELAY transfers a threshold as an experiment, and neither documents a time-stamped protocol. This is a methodological contribution
  that the 2026 EHJ blueprint gives language for ("frozen model", "pre-registration", "unreported threshold tuning").
- RELAY's finding that most FMs lose their operating point on devices, set against the project's finding that ECGFounder's native
  threshold keeps specificity ≥ 0.95 across ~10 datasets while sensitivity varies, is a substantive and somewhat contrasting result:
  "threshold transport is stable for specificity, unstable for sensitivity, for this model".
- The project's negative results on tuning (AFDB-tuned threshold pushed to the grid boundary; CinC-2017-trained fusion not
  transferring; AFDB-trained probe losing external advantage) match the literature's recurring message (local recalibration needed;
  label-free correction fails) and add the specific mechanism "tuning data lacking the relevant negative class (sinus tachycardia)".
- Wording caution: "pre-registered" normally implies a public registry (OSF, ClinicalTrials.gov). Hash-locked internal design
  documents are better described as "pre-specified, hash-locked analysis plans" unless the hashes were deposited publicly.

### Gaps
- No search of OSF/ClinicalTrials.gov registries for registered ECG-AI validation protocols was done; prospective device trials
  (which do lock algorithms) were not reviewed.
- No quantitative estimate of "how common" threshold transport failure is (e.g. a meta-research paper counting studies that re-tune
  thresholds on external data) was found. Queries: Exa "pre-specified locked decision threshold external validation ECG deep
  learning atrial fibrillation threshold not transferable across datasets calibration prevalence shift"; Exa title search for the
  Heart Rhythm conformal-audit paper.
- Abbasi et al. and Thambiraj & Armoundas were read as abstracts/partial text only.

## 6. How do foundation models compare with RR-interval or classical AF detectors in head-to-head external validations? Is a "waveform gate + RR classifier" hierarchy or late fusion studied?

### Takeaway
Head-to-head comparisons exist between task-specific waveform models and RR models (RawECGNet vs ArNet2; CinC 2024 SAFER study) and,
in ICU data, between FMs and feature-based classifiers, but no external head-to-head of an ECG foundation model against an
RR-interval or classical detector (COSEn, Petrėnas-type) on Holter or wearable data was found, and no study of a hierarchy in which
a frozen FM gates sinus-vs-AF and an RR model handles the rest. Fusion of rhythm and morphology features is common but always
trained end-to-end, without the negative-transfer analysis the project has.

### Cited Findings
- RawECGNet vs ArNet2 (same training data, external Holter sets from Israel and Japan): F1 0.91–0.94 (RBDB) and 0.93 (SHDB) for
  the raw-ECG model vs 0.89–0.91 and 0.91 for the RR model; AF-only F1 is nearly equal on RBDB (0.92–0.95 vs 0.92–0.94) and the
  advantage is "considerably better" for flutter; specificity is the same or +1–3 points (e.g. RBDB CM5R 0.97 vs 0.94; SHDB 0.98 vs
  0.98). ArNet2 had earlier been shown superior to ArNet, an AFEv-based algorithm and an HRV-feature XGBoost. —
  [arXiv HTML](https://arxiv.org/html/2401.05411); [npj Digit Med](https://www.nature.com/articles/s41746-023-00791-1)
- SHDB-AF data descriptor — Tsutsui K, Biton Brimer S, Ben-Moshe N, Sellal JM, Oster J, Mori H, Ikeda Y, Arai T, Nakano S, Kato R,
  Behar JA. "SHDB-AF: a Japanese Holter ECG database of atrial fibrillation." Scientific Data 2025, DOI 10.1038/s41597-025-04777-4
  (arXiv:2406.16974): technical validation with ArNet2 (F1 0.92) and RawECGNet (F1 0.93) only; no FM. —
  [Sci Data](https://www.nature.com/articles/s41597-025-04777-4)
- Ding Z, Mant J, Brimicombe J, Bucci T, Buckley BJR, Calvert P, et al. (SAFER Investigators). "Comparing RR-Interval-Based and
  Whole-Signal-Based Machine Learning Models for Atrial Fibrillation Detection from Single-lead Electrocardiograms." Computing in
  Cardiology 2024, DOI 10.22489/CinC.2024.059. Handheld 30-s ECG (CinC 2017; SAFER screening, age ≥ 70). AUROC 0.93–0.99 for all;
  SAFER AUPRC: whole-signal ResNet 0.794, RR models 0.748 and 0.713, whole-signal feature model 0.664. Conclusion: "RR-interval
  based AF detection models could achieve comparable performance to those utilizing the whole ECG signal". Models retrained on each
  dataset; no cross-dataset test; no FM. [full text read] — [CinC PDF](https://cinc.org/archives/2024/pdf/CinC2024-059.pdf)
- Nassar et al. (ICU, 10-s): on average FMs > DL > feature-based, but "the difference between DL and feature-based classifiers is
  minimal"; zero-shot 1-lead ECGFounder F1 0.85 vs best feature-based SVM F1 0.84 [auto-summary]. —
  [IEEE DOI](https://doi.org/10.1109/tbme.2026.3715145); [arXiv HTML v2](https://arxiv.org/html/2512.18031v2)
- Lu et al. (MLSP 2026): ECG-FM embeddings beat engineered ECG features for separating true from false bedside AF alarms (AUROC
  0.903). — [DOI](https://doi.org/10.1109/mlsp68619.2026.11772589)
- De Guio F, Rienstra M, Lillo-Castellano JM, Toribio-Fernández R, Lizcano C, Corrochano-Diego D, et al. "Enhanced detection of
  atrial fibrillation in single-lead electrocardiograms using a Cloud-based artificial intelligence platform." Heart Rhythm 2025,
  DOI 10.1016/j.hrthm.2024.12.048. A commercial deep model "not trained on these ECGs" vs a rules-based algorithm on 8,528 handheld
  records: Se 83.3–84.2%, Sp 97.3–97.6%, PPV 75–78%; AI "largely exceeded" the rules-based algorithm. [abstract only] —
  [DOI](https://doi.org/10.1016/j.hrthm.2024.12.048)
- Nakano T, et al. (JMIR Med Inform 2026, DOI 10.2196/91960): RR-histogram CNN on garment Holter, external AFDB accuracy 97.3%
  with flutter intervals excluded and "no formal statistical comparison"; no waveform or FM comparator. —
  [JMIR](https://medinform.jmir.org/2026/1/e91960)
- FOUND-AF: no RR baseline was run; comparison with earlier detectors is a literature table only. —
  [arXiv HTML](https://arxiv.org/html/2608.03597)
- Fusion / multi-branch designs (all trained end-to-end, none FM-gated): Miao Z, et al. "Multi-Source Feature Fusion with
  Self-Supervised Contrastive Learning for AF Detection under Label Scarcity" (2026; rhythm statistics + morphology encoder + SSL
  embeddings with attention fusion) ([publisher page](https://www.sciltp.com/journals/aieng/articles/2606004387)); Thakur N, Bajaj R.
  IEEE GCAT 2025, DOI 10.1109/GCAT66372.2025.11368559 (CNN + Transformer + HRV features)
  ([DOI](https://doi.org/10.1109/gcat66372.2025.11368559)); Li H, et al. "Robust and generalizable atrial fibrillation detection
  from ECG using time-frequency fusion and supervised contrastive learning", Scientific Reports 2026, DOI
  10.1038/s41598-026-64715-1 (bidirectional cross-dataset tests among AFDB, CPSC 2021, LTAFDB and SHDB-AF; time–frequency fusion,
  not RR) ([Sci Rep](https://www.nature.com/articles/s41598-026-64715-1)).
- Cascades found are RR-only and for other tasks (e.g. Lee Y, et al. 2026, two-stage RR-embedding model for AF onset prediction,
  PMC13007920). — [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC13007920/)

### Inferences
- The published waveform-vs-RR evidence says: comparable for AF proper, waveform better for flutter, similar specificity — all on
  Holter or handheld data with almost no fast sinus rhythm. None of these comparisons evaluates sinus tachycardia or exercise, where
  the project sees its largest effect (98% → 0.1% alarms). That part is already in the submitted paper; the additional gap is the
  **systematic, multi-dataset, paired FM-vs-RR comparison** showing where each wins (FM: specificity everywhere, exercise; RR:
  sensitivity on short non-Holter ECG, 2:1 flutter, low heart rate), which no located paper provides.
- Published results on flutter point the opposite way to the project's: RawECGNet (waveform, trained on Holter leads near the
  atria) detects flutter better than RR, while the project's lead-I-trained FM detects it worse than RR. This contrast (training
  lead and label mix decide whether "waveform" helps flutter) is a publishable, literature-anchored observation.
- A hierarchy "frozen FM gate → RR/atrial-feature classifier", including the negative results (stage 2 has no effect because the
  gate removes flutter; "needs review" output also captures most sinus tachycardia; trained late fusion fails to transfer), has no
  located precedent. Negative results on fusion are rare in this literature, which mostly reports end-to-end gains inside one
  dataset.

### Gaps
- No direct comparison of any ECG FM with COSEn (Lake & Moorman 2011), Petrėnas 2015 or similar classical detectors was found;
  targeted name-based searches for those detectors combined with "foundation model" were covered only by the semantic queries
  below, not by citation tracking in Scopus/Google Scholar.
- Whether RawECGNet's authors have since published an FM-based successor (they name it as future work) was not established.
- Queries: Exa "ECG foundation model embeddings combined with RR interval heart rate variability features fusion atrial fibrillation
  detection cascade two-stage"; Exa "RawECGNet deep learning generalization atrial fibrillation atrial flutter raw ECG versus ArNet2
  RR interval external validation"; Exa title search for the CinC 2024 RR-vs-whole-signal paper.
- Full text of Miao et al., Thakur & Bajaj, De Guio et al. not read.
