# Discriminating AFL from AFIB and sinus rhythm with RR intervals / atrial-activity features (single-lead, low sampling rate), and class-imbalance handling for rare rhythm classes

Research date: 3 December 2026. Sources: Exa and web search, PubMed E-utilities (abstracts), Crossref (DOI/metadata check), arXiv API.
Verification level is marked per item: **[abs]** = abstract read, **[full]** = full text or long full-text excerpt read, **[meta]** = only
DOI/metadata confirmed, **[snip]** = search-result excerpt only. Items dated after mid-2026 were found through search only and are
marked [snip] unless stated. No direct quotations are used; all findings are paraphrased.

Note on the project's two features (checked in the project's own README before searching): `kuantisasi` is RR quantization relative to
the flutter cycle, but `p_konsisten` is the **consistency of the pre-QRS ECG segment** (an atrial-waveform feature), not a consistency
of RR ratios as the brief stated. The literature mapping below treats it as a waveform-template feature.

---

## 1. Which studies detect or discriminate AFL using RR intervals only, with what performance under patient-wise splits? Is RR quantization at multiples of the flutter cycle a published feature?

### Takeaway
The idea that RR intervals in AFL fall on integer multiples of the atrial cycle is published and has been quantified in
electrophysiology cohorts (Krummen 2006; Scholz 2014; Esperer 2008 as Lorenz "island" clusters), so "RR quantization" is **not new as a
concept**. What was not found is an automated, window-level quantization feature evaluated with patient-wise or external validation on
ambulatory single-lead data; the machine-learning RR papers that report high AFL sensitivity (Ivanović 2019, Faust 2021) do not
demonstrably use patient-wise splits, and the one study that compares splits shows AFL sensitivity collapsing from 71% to 5.4%.

### Cited Findings

Electrophysiology / rule-based work on RR structure in AFL
- Krummen, Feld, Narayan (2006), *Am J Cardiol* 98(2):209–214. 66 ablation patients (21 typical AFL, 21 atypical AFL, 24 AF) with
  intracardiac reference. Requiring periodicity in 60% of RR intervals gave only 66% sensitivity / 86% specificity for typical AFL and
  failed to separate atypical AFL from AF. The share of RR intervals that were integer atrial:ventricular ratios was 83% in typical vs
  50% in atypical AFL (p = 0.005). Conclusion: irregularly irregular RR is common in AFL and must not be used alone to separate AF from
  AFL. **[abs]** — [doi:10.1016/j.amjcard.2006.01.088](https://doi.org/10.1016/j.amjcard.2006.01.088); abstract at
  [ajconline.org](https://www.ajconline.org/article/S0002-9149(06)00680-1/abstract)
- Scholz, Kehrle, Vossel, Hess, Zitron, Katus et al. (2014), *Heart Rhythm* 11(5):877–884. RR-only algorithm built on a numerical model of
  a stable flutter frequency followed by two AV-block levels in series; 100 patients with intracardiac recordings (50 AF, 50 AFL). From
  16 ventricular beats: sensitivity 84%, specificity 74%; restricted to ventricular rate ≤ 125 bpm: 89% / 80%. The atrial cycle length
  could be predicted from RR alone. **[abs]** — [doi:10.1016/j.hrthm.2014.02.013](https://doi.org/10.1016/j.hrthm.2014.02.013);
  [abstract](https://www.heartrhythmjournal.com/article/S1547-5271(14)00165-9/abstract)
- Tanaka & Fujimura (2019), *HeartRhythm Case Reports* (case report). In AFL with group beating, RR sums are exact multiples of a
  "driving" cycle that is twice the flutter cycle (480 vs 240 ms; 490 vs 245 ms), explained by 2:1 block above a Wenckebach level.
  Authors state the approach cannot be applied to AF. **[full]** — [PMC6522435](https://pmc.ncbi.nlm.nih.gov/articles/PMC6522435/)
- Esperer, Esperer, Cohen (2008), *Ann Noninvasive Electrocardiol* 13(1):44–60. 24-h Holter of 2,700 tachyarrhythmia patients + 200
  sinus controls, Lorenz plots classified visually into 10 patterns. The "island" pattern occurred in 116 recordings: 102 AFL (88%) and
  14 atrial tachycardia (12%). Type A (alternating 2:1/4:1) gives a bimodal RR histogram and 4 clusters; type B (2:1, 4:1, 6:1) gives a
  trimodal histogram and 9 clusters (clusters = n² for n interval populations). Reported sensitivity/specificity 100%/100% for
  "AFL/AT with variable AV block". Holter sampling rate 128 Hz. **[full]** —
  [doi:10.1111/j.1542-474X.2007.00200.x](https://doi.org/10.1111/j.1542-474X.2007.00200.x);
  [PMC6931966](https://pmc.ncbi.nlm.nih.gov/articles/PMC6931966/)
- Textbook-level statement that in AFL with variable block the RR intervals are multiples of the atrial (P–P) interval (e.g. 400, 600,
  800 ms for a 200 ms cycle), and that the diagnosis can be inferred from RR intervals alone when flutter waves are indistinct —
  [LITFL ECG Library, Atrial Flutter](https://litfl.com/atrial-flutter-ecg-library/) (educational web source, not peer reviewed)
- Sarkar, Ritscher, Mehra (2008), *IEEE Trans Biomed Eng* 55(3):1219–1224 (Medtronic implantable monitor). The RR-based AF/AT detector
  covers AF and AT with irregular ventricular response; it **underestimates AT burden when AT has a more regular ventricular response**.
  A supplementary detector for regular AT reduces that underestimation but overestimates burden in patients without much AT.
  Specificity 94% in 174 records without AF/AT; all 124 AF records detected. **[abs]** —
  [doi:10.1109/TBME.2007.903707](https://doi.org/10.1109/TBME.2007.903707); [PubMed 18334416](https://pubmed.ncbi.nlm.nih.gov/18334416/)
- Velraeds, Strik, van der Zande, Fontagne, Haïssaguerre, Ploux, Wang, Bordachar (2023), *Sensors* 23(22):9283. Apple Watch ECGs of 723
  patients (579 development, 144 validation). After screening for RR irregularity, ECGs showing **regular patterns inside the
  irregularity (interval clusters)** are excluded from the AF call. Sensitivity 90% vs 83% and specificity 92% vs 79% against the
  existing watch algorithm (p < 0.01). This uses RR clustering to *reject* non-AF, not to label AFL. **[abs]** —
  [doi:10.3390/s23229283](https://doi.org/10.3390/s23229283); [PMC10674836](https://pmc.ncbi.nlm.nih.gov/articles/PMC10674836/)
- Kennedy, Finlay, Guldenring, Bond, Moran, McLaughlin (2016), *J Electrocardiol* 49(6):871–876. Random forest and k-NN on four RR
  irregularity measures (CoSEn, CV, RMSSD, MAD) for **AF** detection: RF specificity 98.3% vs 80.1% for CoSEn alone, PPV 92.1% vs 51.8%,
  sensitivity 92.8% vs 97.6%. The abstract does not address AFL; this is not an AFL-discrimination paper. **[abs]** —
  [doi:10.1016/j.jelectrocard.2016.07.033](https://doi.org/10.1016/j.jelectrocard.2016.07.033)

Machine-learning / deep-learning RR-only studies with an AFL class
- Ivanović, Atanasoski, Shvilkin, Hadžievski, Maluckov (2019), *Proc. IEEE EMBC*, pp. 1780–1783. CNN + RNN on RR sequences, 3 classes
  (AF, AFL, sinus). 10-fold CV: accuracy 88.28%, sensitivity SR 93.83% / AF 83.60% / AFL 83.83%. Blindfold test set: accuracy 89.67%,
  sensitivity 97.20% / 94.20% / 77.78%. The abstract does not say whether folds or the test set are separated by patient. **[abs]** —
  [doi:10.1109/EMBC.2019.8856806](https://doi.org/10.1109/EMBC.2019.8856806); [PubMed 31946242](https://pubmed.ncbi.nlm.nih.gov/31946242/)
- Faust, Kareem, Ali, Ciaccio, Acharya (2021), *Diagnostics* 11(8):1446. ResNet on RR-interval signals, AFIB / AFL / NSR, data from 4,051
  subjects. Abstract reports 10-fold CV accuracy 99.98%, sensitivity 100.00%, specificity 99.94%. A search summary of the same paper
  quoted 97.96% / 97.58% / 98.50% (probably the hold-out result); the two sets of numbers were not reconciled against the full text.
  **[abs]** — [doi:10.3390/diagnostics11081446](https://doi.org/10.3390/diagnostics11081446);
  [PMC8391893](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC8391893/)
- Domazetoski, Gligoric, Marinkovic, Shvilkin, Krsic, Kocarev, Ivanovic (2022), *Comput Methods Programs Biomed* 221:106901. 10-s
  segments, feature-based XGBoost, two private + three public databases, random vs patient split. On the MIT-BIH data (≈1,300 segments
  per patient) accuracy/sensitivity/specificity fell from 93.6/86.4/95.9% (random) to 88/61.4/89.8% (patient split), and **AFL
  sensitivity fell from 71% to 5.4%**; inter-dataset scores were also clearly lower. (Features are ECG-derived; not strictly RR-only.)
  **[abs]** — [doi:10.1016/j.cmpb.2022.106901](https://doi.org/10.1016/j.cmpb.2022.106901);
  [PubMed 35636359](https://pubmed.ncbi.nlm.nih.gov/35636359/)
- Biton, Aldhafeeri, Marcusohn, Tsutsui, Szwagier, Elias, Oster, Sellal, Suleiman, Behar (2023), *npj Digit Med* 6:44. ArNet2: 60-beat
  RR window, binary AF/AFL vs other, tested on 402 patients from four countries. Performance differences between subgroups are attributed
  to groups with a higher prevalence of AFL. **[abs]** — [doi:10.1038/s41746-023-00791-1](https://doi.org/10.1038/s41746-023-00791-1).
  (The project's earlier verified notes record that ArNet2 missed 69.68% of AFL windows; not re-checked today.)
- Ben-Moshe, Biton, Behar (2022), *Computing in Cardiology* / arXiv:2208.10153. UVAF data (2,247 patients, 53,753 h). Raw-ECG model F1
  0.96 vs RR model (ArNet2) 0.94; the authors name AFL recordings as the main reason: good on raw ECG, poor on RR. **[abs]** —
  [arXiv:2208.10153](https://arxiv.org/abs/2208.10153)
- Ben-Moshe, Tsutsui, Brimer, Zvuloni, Sörnmo, Behar (2024), *IEEE J Biomed Health Inform* 28(9):5180–5188 (RawECGNet). External F1
  0.91–0.94 (RBDB) and 0.93 (SHDB) vs 0.89–0.91 and 0.91 for ArNet2; AF and AFL are one positive class. **[abs]** —
  [doi:10.1109/JBHI.2024.3404877](https://doi.org/10.1109/JBHI.2024.3404877); [arXiv:2401.05411](https://arxiv.org/abs/2401.05411)

### Inferences
- "RR intervals cluster at integer multiples of the flutter cycle" is established physiology and has been measured (Krummen: 83% vs 50%
  integer ratios) and modelled (Scholz). A paper cannot claim the quantization idea itself. A defensible claim is narrower: an
  automated per-window quantization score, computed on detector-derived RR from 50 Hz single-lead ambulatory ECG, evaluated by AUROC
  with patient-level bootstrap on data not used for design.
- The published accuracies are consistent with the project's AUROC range. Scholz's 84%/74% from 16 beats with intracardiac-quality RR,
  and Krummen's failure for atypical AFL, suggest an upper bound well below the 100% reported from visually classified 24-h Lorenz
  plots (Esperer). The project's 0.86 on PTB-XL and 0.75 on "hard" AFL sit inside that range.
- Krummen's result (atypical AFL: only 50% integer ratios, more atrial-cycle and AH variability) predicts that a quantization feature
  will degrade for atypical flutter; any follow-up paper should stratify by AFL type if labels allow.
- The RR-only deep-learning papers with very high AFL sensitivity most likely benefit from segment-level splitting or from short
  12-lead-derived records; Domazetoski 2022 is the only located study that measures the effect, and it supports the project's low
  patient-wise AFL recall.

### Gaps
- Whether Ivanović 2019 and Faust 2021 split by patient could not be confirmed (EMBC full text paywalled; Faust full text not read past
  the introduction). State as "split protocol not reported in abstract" unless checked.
- Scholz 2014 and Krummen 2006 full texts were not accessed (Elsevier); numbers are from abstracts only.
- The Medtronic Lorenz-plot details for regular AT/AFL are in patents (US7537569, US7623911), which were not read; Sarkar 2008's abstract
  gives no AFL-specific sensitivity.
- No study was found that reports an RR-quantization feature with (a) automated computation per short window, (b) atrial cycle
  estimated from the same low-rate surface lead, and (c) patient-wise or external validation. Searches run: "atrial flutter detection
  RR intervals only variable block multiples flutter cycle Lorenz Poincare clusters"; "Esperer Lorenz plot atrial flutter clusters";
  "Ivanovic 2019 deep learning AF AFL sinus RR intervals"; "Sarkar detector chronic implantable atrial tachyarrhythmia monitor";
  "Biton 2023 ArNet2 atrial flutter"; Crossref title lookups for each item above.

---

## 2. Is it documented quantitatively that RR-based AFL detection depends on the conduction pattern (fixed vs variable block), with per-phenotype recall?

### Takeaway
Yes at device level and in electrophysiology cohorts, but not for RR-based machine-learning models on Holter data. The clearest numbers
are from a 2025 multicentre smartwatch/ring study: with a regular ventricular rate, half to three quarters of AFL/AT recordings were
labelled sinus rhythm; with irregular block, 38–54% were labelled AF. No located study reports recall of an RR-based 3-class model
split by 2:1 fixed, 4:1 fixed and variable conduction.

### Cited Findings
- Briosa e Gala, Sharp, Schramm, Pope, Leo, Varini et al. (2025), *Heart Rhythm O2* 6:808–817. 483 patients, 3 UK centres, simultaneous
  12-lead reference. Of 48 AFL/AT ECGs, 24 had irregular block and 24 regular. Apple Watch automated output — irregular: AF 9 (38%),
  sinus 10 (42%), unclassified 5 (21%); regular: AF 1 (4.2%), sinus 12 (50%), unclassified 11 (46%); p = 0.012. CART ring — irregular:
  AF 13 (54%), sinus 10 (42%); regular: AF 5 (21%), sinus 18 (75%); p = 0.036. AFL/AT accounted for 62.5% of the watch's false-positive
  AF detections. The authors explain this by the algorithm targeting irregularly irregular rhythm. **[full]** —
  [doi:10.1016/j.hroo.2025.03.019](https://doi.org/10.1016/j.hroo.2025.03.019);
  [full text](https://www.heartrhythmopen.com/article/S2666-5018(25)00120-5/fulltext)
- Same group, HRS 2023 abstract PO-04-179: in patients with atrial flutter the watch algorithm returned AF in 6 (15%), sinus rhythm in
  17 (44%) and unclassified in 16 (41%). **[snip]** —
  [Heart Rhythm 2023 abstract](https://www.heartrhythmjournal.com/article/S1547-5271(23)01595-3/pdf)
- Avidan, Aker, Khoury, Zahra, Ben Dov, Schliamser et al. (2025), *CJC Open* 7:1149–1156. 25 AFL patients (13 variable conduction, 15
  typical), 20 blinded physicians. With the standard lead-I watch tracing only 11.6% of AFL readings were correct (AF 55.6%,
  undetermined 21%, sinus 11.8%). By conduction: regular 16.2% vs variable 7.3% correct; by rate: < 100 bpm 6.2% vs > 100 bpm 21.1%.
  A lead-II placement raised correct readings to 76.6%. The paper states flutter waves are low amplitude in lead I because the lead is
  nearly perpendicular to the atrial activation vector. **[full]** —
  [doi:10.1016/j.cjco.2025.05.015](https://doi.org/10.1016/j.cjco.2025.05.015);
  [full text](https://www.cjcopen.ca/article/S2589-790X(25)00396-8/fulltext)
- Rajakariar, Koshy, Sajeev, Nair, Roberts, Teh (2018), *J Electrocardiol* 51(5):884–888. 50 patients (11 AFL). Motivated explicitly by
  the concern that AFL is read as sinus rhythm because RR is regular. Electrophysiologist sensitivity for AFL from lead I was 27.3%,
  rising to 72.7% / 54.6% with lead II; the device called AFL "unclassified" in 18.2% (lead I) vs 54.5% (lead II). **[abs]** —
  [doi:10.1016/j.jelectrocard.2018.07.008](https://doi.org/10.1016/j.jelectrocard.2018.07.008)
- Krummen 2006 (above): RR periodicity criterion works partly for typical AFL (66%/86%) and not at all for atypical AFL; integer-ratio
  RR share 83% vs 50%. — [doi:10.1016/j.amjcard.2006.01.088](https://doi.org/10.1016/j.amjcard.2006.01.088)
- Scholz 2014 (above): discrimination improves when ventricular rate is ≤ 125 bpm (89%/80% vs 84%/74%), i.e. performance depends on
  the conduction regime. — [doi:10.1016/j.hrthm.2014.02.013](https://doi.org/10.1016/j.hrthm.2014.02.013)
- Ben-Moshe 2022 (above) explains the RR model's AFL failures by the relatively regular beat-to-beat interval in AFL but gives no
  breakdown by conduction ratio. — [arXiv:2208.10153](https://arxiv.org/abs/2208.10153)
- Stump, Brügger, Badertscher (2026), review on Holter vs smart devices: cites a sensitivity of only 25% for automated smartwatch
  detection of typical AFL, attributed to small flutter waves in lead I. **[snip]** (secondary source) —
  [PMC13732672](https://pmc.ncbi.nlm.nih.gov/articles/PMC13732672/)

### Inferences
- The project's finding (recall 0.92 for fast regular 2:1 AFL, ≤ 0.21 otherwise) is a different cut of the same phenomenon. Published
  device data split AFL into regular vs irregular and show regular AFL disappearing into "sinus"; the project splits further by rate
  and shows that the only AFL an RR model recognises *as AFL* is the fast regular kind, which a rate-based boundary can catch. A
  per-phenotype recall table (2:1 fixed, slow fixed, variable) for trained RR models with patient-wise evaluation appears to be
  unpublished.
- The dependence on a single patient (58% of AFDB AFL windows) has an indirect precedent in Domazetoski 2022 (AFL sensitivity 71% →
  5.4% with patient split), but leave-one-dominant-patient-out sensitivity analysis for AFL was not found in any located paper.

### Gaps
- No Holter-based study with per-conduction-pattern recall for ML RR classifiers was found. Searches run: "smartwatch single-lead ECG
  misclassifies atrial flutter sinus rhythm regular ventricular response 4:1"; "ArNet-ECG atrial flutter RR"; "atrial flutter
  detection RR variable block".
- Eerikäinen et al. 2020 (*IEEE JBHI* 24(6):1610–1618, [doi:10.1109/JBHI.2019.2950574](https://doi.org/10.1109/JBHI.2019.2950574);
  metadata confirmed today) is already in the project notes as showing AFL as the main source of false AF detections for an
  inter-pulse-interval classifier; whether it stratifies AFL by regularity was not checked.

---

## 3. What is known about f-wave / atrial-activity extraction from single-lead and low-sampling-rate ECG, minimum sampling rate, and negative results for AFL-vs-AFIB?

### Takeaway
Published atrial-activity methods extract at 250 Hz–1 kHz (often upsampling to 1 kHz for template alignment) and only afterwards
decimate the atrial signal to 50 Hz; no located study performs QRST cancellation on ECG *acquired* at 50 Hz, and no formal minimum
sampling rate is stated. Spectral AFL-vs-AF discrimination (narrow dominant peak, harmonic structure) is reported as highly accurate,
but only on 12-lead or V1/orthogonal leads, at 500–1000 Hz, in small single-centre cohorts without patient-wise or external
validation. No negative result for dominant frequency / organization index on Holter-quality or wearable ECG was found.

### Cited Findings

Extraction methods and sampling rate
- Stridh & Sörnmo (2001), *IEEE Trans Biomed Eng* 48(1):105–111. Spatiotemporal QRST cancellation reduces QRST-related error to 58% of
  that of plain average beat subtraction; uses multi-lead information. **[abs]** —
  [doi:10.1109/10.900266](https://doi.org/10.1109/10.900266); [PubMed 11235581](https://pubmed.ncbi.nlm.nih.gov/11235581/)
- Castells, Mora, Rieta, Moratal-Pérez, Millet (2005), *Med Biol Eng Comput* 43:557–560 (CinC 2004 version read). Single-lead PCA
  across beats for Holter recordings. Tested on 10 simulated AF ECGs at 1 kHz and 10 paroxysmal-AF Holter records at 250 Hz
  **resampled to 1 kHz**; correlation with true atrial signal 0.774 ± 0.106; recommends 30–60 s of signal. Notes that template
  subtraction is very sensitive to QRST variation and that residue disturbs frequency tracking. **[full, CinC version]** —
  [doi:10.1007/bf02351028](https://doi.org/10.1007/bf02351028); [CinC 2004 PDF](https://cinc.org/archives/2004/pdf/413.pdf)
- Malik, Reed, Wang, Wu (2017), arXiv:1702.08638. Single-lead f-wave extraction (diffusion-distance template). If the sampling rate is
  below 1000 Hz the signal is upsampled to 1000 Hz to improve R-peak alignment. **[full excerpt]** —
  [arXiv:1702.08638](https://arxiv.org/pdf/1702.08638)
- Park, Lee, Leshem, Blau, Kim et al. (2019), *Sci Rep*. 500 Hz ECG upsampled to 1000 Hz by cubic spline before QRST cancellation "to
  avoid large residual errors"; dominant frequency searched in 3–9 Hz; leads II, aVL, V1. **[full excerpt]** —
  [doi:10.1038/s41598-019-38928-6](https://www.nature.com/articles/s41598-019-38928-6)
- Abdollahpur, Celotto, Sánchez, Plappert, Östenson et al. (2025), *Front Physiol*. QRST cancellation done at 1 kHz; the extracted
  V1 f-wave signal is then resampled to 50 Hz because f-wave content lies well below 25 Hz. **[full excerpt]** —
  [doi:10.3389/fphys.2025.1498426](https://www.frontiersin.org/journals/physiology/articles/10.3389/fphys.2025.1498426/full)
- Henriksson, Petrėnas, Marozas, Sandberg, Sörnmo (2018), *IEEE Trans Biomed Eng* 65(11):2600–2611. Model-based f-wave signal quality
  index S on the QRST-cancelled signal; 378 12-lead ECGs, 1,875 single-lead ECGs and simulations. S > 0.3 implies accurate AF frequency
  estimation; using S as f-wave presence raised AF detection sensitivity 97.0 → 98.1% and specificity 97.4 → 97.8%. **[abs]** —
  [doi:10.1109/TBME.2018.2810508](https://doi.org/10.1109/TBME.2018.2810508). CinC 2017 precursor: signals decimated to 50 Hz *after*
  cancellation, 5-s segments, 98% accuracy separating f-waves from muscle/electrode noise; the authors state the index still needed
  study on non-AF rhythms. **[full]** — [doi:10.22489/CinC.2017.051-153](https://doi.org/10.22489/cinc.2017.051-153)
- "Atrial fibrillation frequency tracking in ambulatory ECG signals: The significance of signal quality assessment" (*Comput Biol Med*,
  2018; author list not shown in the excerpt). Ambulatory recorder at 1000 Hz decimated to 250 Hz; f-waves characterised by frequencies
  up to 25–30 Hz; in some patients **as few as 10% of 5-s segments were analysable**; QRST residuals and electrode-movement artefacts
  were the causes of bad dominant-frequency estimates. **[snip/abs]** —
  [ScienceDirect S0010482518302543](https://www.sciencedirect.com/science/article/abs/pii/S0010482518302543)
- Husser, Stridh, Sörnmo, Olsson, Bollmann (2004), review. Atrial and ventricular activity overlap spectrally, so linear filtering is
  unsuitable and QRST subtraction is required; lead V1 (or a bipolar V1-like Holter lead) is recommended because it has the largest
  fibrillatory waves; segments of 10 s to 5 min are used. **[full]** — [PMC1501079](https://pmc.ncbi.nlm.nih.gov/articles/PMC1501079/)
- Ben-Moshe, Brimer, Tsutsui, Suleiman, Sörnmo, Behar (2025), *Biomed Signal Process Control* 99:106817 (arXiv:2307.08331). 300 two- or
  three-lead Holter recordings at 200 Hz from the USA, Israel and Japan; four single-lead extraction methods (ABS variants, PCA);
  f-wave features (peak-to-peak amplitude, dominant atrial frequency in 4–12 Hz and spectral measures) in a random forest for
  window-level **AF vs non-AF**. Best method (PCA) gave AUROC 0.77–0.83 (USA), 0.62–0.78 (Israel), 0.87–0.89 (Japan), vs 0.98 on
  simulated data. **[abs + full excerpt]** — [doi:10.1016/j.bspc.2024.106817](https://doi.org/10.1016/j.bspc.2024.106817);
  [arXiv:2307.08331](https://arxiv.org/abs/2307.08331)
- Li, Yang, Wang, Wang, Chen, Wu (2016), dominant-frequency preprocessing of *intracardiac/epicardial* electrograms (dog model).
  Down-sampling 2 kHz → 400 / 200 Hz kept DF accuracy above 90%; 100 Hz gave 87.5%; accuracy decreased with lower rates although single
  examples still gave the right DF at 20 Hz. Not surface ECG. **[full excerpt]** —
  [PMC4828784](https://pmc.ncbi.nlm.nih.gov/articles/PMC4828784/)
- Petrutiu, Ng, Nijm, Al-Angari, Swiryn, Sahakian (2006), *IEEE Eng Med Biol Mag* 25(6):24–30, "Atrial fibrillation and waveform
  characterization". **[meta]** only — [doi:10.1109/EMB-M.2006.250505](https://doi.org/10.1109/emb-m.2006.250505)

AFL vs AF from atrial-activity features
- Hoppe, Kahn, Feld, Hassankhani, Narayan (2005), *J Am Coll Cardiol* 46(11):2079–2087. 39 patients with ambiguous "AF/AFL" ECGs (21 AFL
  of which 18 atypical; 18 AF), diagnosis by electrophysiology study; 12-lead ECG at 1 kHz; atrial signal by F-wave template
  cross-correlation (not QRS subtraction) on leads V5, aVF, V1. Dominant-peak height 14.2 ± 6.4 dB (AFL) vs 6.6 ± 2.1 dB (AF); peak
  area ratio (2.5 Hz envelope) 0.61 ± 0.14 vs 0.35 ± 0.05; a ratio ≥ 0.44 identified all AFL and no AF; seven cardiologists reached
  82.1%. **[abs + methods excerpt]** — [doi:10.1016/j.jacc.2005.08.048](https://www.jacc.org/doi/10.1016/j.jacc.2005.08.048)
- Krummen, Patel, Nguyen, Ho, Kazi, Clopton, Holland, Greenberg, Feld, Faddis, Narayan (prospective multicentre study, 122 patients, 91
  sustained atrial tachyarrhythmias). Algorithm: broad dominant peak in 3–12 Hz (peak area ratio ≤ 0.44) → AF; spatial phase-plot
  magnitude < 0.75 → atypical AFL; atrial-wave duration < 45% of cycle → focal AT; otherwise typical AFL. 12-lead with three orthogonal
  planes. **[full excerpt; journal/year not confirmed]** — [PMC2970682](https://pmc.ncbi.nlm.nih.gov/articles/PMC2970682/)
- Fischer, Klein, Widiger, Hoy, Zywietz (2005), *Computers in Cardiology* 32:81–84. 187 resting 12-lead ECGs, 10 s, 500 Hz (16 typical
  AFL, 171 AF). QRST subtraction, 1-s spectra of leads II and V1 (fundamental and two harmonics), per-second flutter-wave detection
  (test set: sensitivity 72.3%, specificity 82.6%), then a "flutter index" over 10 s: accuracy 84.5%, AFL sensitivity 87.5%,
  specificity 84.2%, **PPV 34.2%**; no separate test set for the index because of only 16 AFL ECGs. **[full]** —
  [doi:10.1109/CIC.2005.1588039](https://doi.org/10.1109/cic.2005.1588039); [PDF](https://cinc.org/archives/2005/pdf/0081.pdf)
- "Atrial Fibrillation, Atrial Flutter and Normal Sinus Rhythm Discrimination by Means of Blind Source Separation and Spectral
  Parameters Extraction" (*Computers in Cardiology* 2002; authors not shown in excerpt). Multi-lead blind source separation, then
  logistic regression on spectral parameters; main peak frequency 6.32 ± 0.90 Hz (AF) vs 4.27 ± 0.29 Hz (AFL); 100% accuracy claimed
  with one or two parameters; small sample, no independent test. **[full excerpt]** — [PDF](https://cinc.org/archives/2002/pdf/025.pdf)
- Giraldo, Laguna, Jané, Caminal (1995), *Computers in Cardiology*. Coefficient of variation of F-wave duration 0.368 ± 0.071 (AF) vs
  0.204 ± 0.068 (AFL) on MIT-BIH records; 90% sensitivity for AF at the chosen threshold. **[abs]** —
  [doi:10.1109/CIC.1995.482662](https://doi.org/10.1109/cic.1995.482662)
- Avidan 2025 and Rajakariar 2018 (section 2): flutter waves are hard to see in lead I; physician recognition of AFL from lead-I
  wearable tracings is 12–27%. — [doi:10.1016/j.cjco.2025.05.015](https://doi.org/10.1016/j.cjco.2025.05.015);
  [doi:10.1016/j.jelectrocard.2018.07.008](https://doi.org/10.1016/j.jelectrocard.2018.07.008)

### Inferences
- The project's atrial branch differs from every located positive study on three axes at once: one lead that is not V1, acquisition at
  50 Hz, and ambulatory noise. The literature gives no reason to expect dominant frequency / organization index to survive that
  combination, and the project's revision 1 (sub-sample alignment at 250 Hz) mirrors the published practice of upsampling before
  subtraction. The pre-specified negative result therefore fills a real hole: **published AFL-vs-AF spectral separation has not been
  tested, positively or negatively, on low-rate single-lead ambulatory ECG with cross-dataset evaluation.**
- Ben-Moshe 2025 is the nearest evidence of difficulty: even at 200 Hz with the best extraction, f-wave features alone give AUROC
  0.62–0.89 for the easier AF-vs-non-AF task and vary by site. That supports framing the project's result as expected degradation
  rather than an implementation fault.
- The project's observation that AF at 50 Hz also reads about 5 Hz (so dominant frequency does not separate it from flutter at
  ≈4.6 Hz) is plausible against Hoppe's design, where the discriminating quantity was peak *narrowness*, not peak position, and where
  1 kHz multi-lead signals and an 8-s FFT were used.
- `p_konsisten` (consistency of the pre-QRS segment across beats) is conceptually close to Hoppe's F-wave template cross-correlation
  and to P-wave/atrial-template correlation features used in commercial 12-lead programs (Fischer 2005 lists P-wave correlation
  coefficients as inputs of the HES fibrillation/flutter detector). It should be presented as a low-rate, single-lead variant of
  known template-consistency ideas, not as a new principle.

### Gaps
- Sörnmo (ed.), *Atrial Fibrillation from an Engineering Perspective* (Springer, 2018) and the Alcaraz & Rieta reviews were not
  retrieved; any statement about a recommended minimum sampling rate in the book is unverified. Henriksson's Lund thesis (2019) was
  located and summarises ABS as the only approach applicable to single-lead recordings —
  [Lund University record](https://lup.lub.lu.se/record/ba4c8f79-53f4-4ee1-9cb8-2eb62a2f68d2).
- No explicit minimum sampling rate for QRST cancellation was found in any source; only the practice (≥ 250 Hz, upsample to 1 kHz).
- No published negative result for AFL-vs-AFIB using dominant atrial frequency or organization index on Holter or wearable ECG was
  found. Searches run: "f-wave extraction sampling rate low sampling rate single-lead dominant atrial frequency QRST cancellation
  Holter"; "atrial flutter versus atrial fibrillation automatic discrimination spectral features single lead"; "effect of ECG sampling
  frequency on QRST cancellation f-wave"; "Henriksson f-wave signal quality". Absence of evidence here may partly reflect publication
  bias.
- Petrutiu 2006 and Stridh & Sörnmo 2001 full texts were not read.

---

## 4. For deep ECG waveform models, how well is AFL separated from AFIB and sinus under patient-wise or external validation? Do papers merge AF and AFL, and why?

### Takeaway
Merging is common and has an explicit clinical justification (same anticoagulation framework; Challenge 2020/2021 partial credit for
AF↔AFL confusion). When AFL is kept separate, 12-lead in-distribution results look excellent (AUROC ≈ 0.99 on PTB-XL), but
patient-level and cross-dataset results are much weaker (AFL recall ≈ 0.59 in a 2026 inter-patient 12-lead study; near-chance AF-vs-AFL
transfer between Challenge 2021 sources; zero-shot AFL AUROC 0.36–0.74 for published foundation models on wearable data). Label
inconsistency for AFL between databases is now reported independently by at least two groups.

### Cited Findings

Merging and its justification
- Hannun, Rajpurkar, Haghpanahi, Tison, Bourn, Turakhia, Ng (2019), *Nat Med* 25:65–69. Single-lead ambulatory patch ECG; "atrial
  fibrillation and flutter" is one of the rhythm classes: sequence-level AUC 0.973, model F1 0.801 vs average cardiologist 0.677.
  **[snip of results table]**; the authors' stated reason for merging was not found. —
  [doi:10.1038/s41591-018-0268-3](https://doi.org/10.1038/s41591-018-0268-3)
- Perez Alday et al. (2020), *Physiol Meas* 41:124003 (Challenge 2020) and Reyna et al. (2022), *Physiol Meas* 43:084001 (Challenge
  2021). AF and AFL are separate scored classes, but the reward matrix gives partial credit to misdiagnoses with similar treatment or
  risk, as defined by the organisers' cardiologists. **[full excerpt of 2021 paper]** —
  [doi:10.1088/1361-6579/abc960](https://doi.org/10.1088/1361-6579/abc960);
  [doi:10.1088/1361-6579/ac79fd](https://doi.org/10.1088/1361-6579/ac79fd);
  [2021 paper PDF](https://moody-challenge.physionet.org/2021/papers/2021ChallengePaperPMEA.pdf)
- Reyna, Nsoesie, Clifford (2022), *JAMA* 328(4):329–330. Uses misclassifying atrial fibrillation as atrial flutter as the example of
  an error that leads to the same follow-up testing and treatment and therefore scores high. **[full excerpt]** —
  [doi:10.1001/jama.2022.10561](https://doi.org/10.1001/jama.2022.10561); [PMC11798426](https://pmc.ncbi.nlm.nih.gov/articles/PMC11798426/)
- 2023 ACC/AHA/ACCP/HRS atrial fibrillation guideline: for patients with AFL, anticoagulation is recommended according to the same risk
  profile used for AF (Class 1, Level B-NR). **[snip of guideline table]** —
  [PMC11095842, table T62](https://pmc.ncbi.nlm.nih.gov/articles/PMC11095842/table/T62)
- Examples of merged positive class in single-lead work: Kraft & Rumm (2025), *Sensors* 25(13):4109 (AFib + AFL vs rest; F1 0.986 on
  AFDB) — [PMC12251829](https://pmc.ncbi.nlm.nih.gov/articles/PMC12251829/); Chen, Javadi, Hamilton, Sibley, Laird et al. (2022),
  *Sci Rep* (Chapman AFL and AF both mapped to "AF") — [doi:10.1038/s41598-022-24574-y](https://www.nature.com/articles/s41598-022-24574-y);
  self-supervised Transformer AF/AFL segmentation from 11 PhysioNet databases, IOU 0.9254 —
  [PMC10746317](https://pmc.ncbi.nlm.nih.gov/articles/PMC10746317/); RawECGNet and ArNet2 (section 1).
- Counter-example of the opposite convention: Massiani, Haverbeck, Thesing, Solowjow, Verket, Zink et al. (2025), *Sci Rep* collapse
  labels to AF vs "noAF", where noAF includes every condition that is not AF. **[snip]** —
  [doi:10.1038/s41598-025-10090-2](https://doi.org/10.1038/s41598-025-10090-2)

AFL kept as a separate class
- Li et al. (2025), ECGFounder, *NEJM AI* 2(10). External test on 12-lead PTB-XL: atrial flutter (n = 73) AUROC 0.993, sensitivity
  0.973, specificity 0.969; atrial fibrillation (n = 1,514) AUROC 0.993. **[snip; the page located is the published correction to
  Table 3]** — [doi:10.1056/AIx2500913](https://ai.nejm.org/doi/full/10.1056/AIx2500913)
- Ao & He (2023), *Front Artif Intell*. Image-based 12-lead models on a PTB-XL hold-out: AFLT AUROC 0.989, sensitivity 1.000,
  specificity 0.964 (internal test only). **[snip]** —
  [doi:10.3389/frai.2022.1087370](https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2022.1087370/full)
- Sun, Zang, Liu, Zhou, Liu, Wang (2026), KDM-Net, *Physiol Meas*. 12-lead, 4 classes (Normal, AFIB, AFL, sinus tachycardia),
  Chapman–Shaoxing + PTB-XL, split by patient ID. Independent patient-level test: AFL F1 63.87%, precision 69.32%, recall 59.22%, while
  Normal / sinus tachycardia / AFIB F1 were 99.06 / 96.52 / 93.80%. Five-fold CV AFL F1 69.60 ± 3.19%. AFL errors were mainly
  bidirectional confusion with AFIB. External CinC 2020 subset: overall accuracy 91.14%, macro F1 80.41%, AFL again lowest.
  **[full excerpt of accepted manuscript]** — [doi:10.1088/1361-6579/aeb59f](https://doi.org/10.1088/1361-6579/aeb59f)
- E. Ribeiro, Soares, Dias, Krieger, Gutierrez (2025), "Can Deep Learning Models Differentiate Atrial Fibrillation from Atrial Flutter?",
  ENIAC 2025. 12-lead, patient-grouped 10-fold CV, Challenge 2021 data + a private hospital set. Best 1D model accuracy 77.91%, AUROC
  87.17%. Models trained only on Challenge 2021 data were close to chance; models trained on the private set separated the classes
  there (> 90%) but did not generalise. Most Ningbo records labelled flutter were predicted as fibrillation; the authors advise
  caution with Ningbo and suggest merging the two labels when using Challenge 2021 data. **[full excerpt]** —
  [doi:10.5753/eniac.2025.11814](https://doi.org/10.5753/eniac.2025.11814)
- Mishra, Mukadam, Makwana, Tiwari, Kandasamy, Hari (2026), *Bioengineering* 13(10):1174. On flutter-coded records of one database the
  AF model's output behaves as on confirmed AF (median probability 0.992), unlike flutter in other databases of the same release
  (median 0.199 on Chapman–Shaoxing). **[snip]** — [doi:10.3390/bioengineering13101174](https://doi.org/10.3390/bioengineering13101174)
- Coppola, Fiorini, Liò, Savardi, Signoroni (2026), arXiv:2608.03690. Models fine-tuned on 12-lead PTB-XL and applied zero-shot to
  wearable Icentia11k: per-label AUROC for atrial flutter was 61.0% (ECGFounder), 74.0% (ECG-JEPA), 68.8% (ST-MEM), 36.2% (MERL),
  60.2% (ECGFM-KED), 56.8% (HuBERT-ECG), 63.2% (ECG-CPC) and 88.0% for the authors' own model. **[abs + table excerpt]** —
  [arXiv:2608.03690](https://arxiv.org/abs/2608.03690)
- Taleshinosrati, Wang, Phoemsuk, Abolghasemi, Motlagh, Puthusserypady (2026), FOUND-AF, arXiv:2608.03597. Benchmark of nine frozen
  ECG foundation models on AFDB, CinC 2017, CPSC 2021, LTAFDB for **binary AF detection** with recording-level grouped CV; ECGFounder
  best (AUC 0.9968 on AFDB). AFL is not evaluated as its own class. **[abs]** — [arXiv:2608.03597](https://arxiv.org/abs/2608.03597)
- Petmezas-style CNN-LSTM with focal loss on AFDB, 4 beat-level classes (N, AFIB, AFL, J), ten-fold CV on beats: AFL recall 86.76%,
  precision 91.14% (5,241 AFL beats). Evaluation is not patient-wise. **[full excerpt; title/authors not shown in the PDF excerpt, in
  *Biomed Signal Process Control*]** — [PDF](https://rogersgroup.northwestern.edu/files/2020/BSPC_2020.pdf)

### Inferences
- The project's two waveform findings (overfit on 23 AFDB patients; a 34k-patient Chapman model failing on AFDB) match the published
  pattern: AFL is the class that collapses under inter-patient and cross-dataset evaluation even with 12 leads (KDM-Net, E. Ribeiro
  2025, Coppola 2026). This strengthens the framing but weakens novelty: "AFL does not transfer across datasets" is now documented.
- The project's earlier observation that Ningbo "AFL" behaves like AFIB is independently reported by E. Ribeiro 2025 and consistent
  with Mishra 2026. It should be cited as corroborated, not claimed as a first report.
- The hierarchy failure (a waveform foundation model calling 85% of AFDB AFL windows "sinus" from one 50 Hz lead) has a partial
  published counterpart in the zero-shot AFL AUROC of 61% for ECGFounder on Icentia11k (Coppola 2026), but no located paper reports
  that a sinus-vs-AF first stage absorbs AFL into "sinus" and thereby makes a second AFIB-vs-AFL stage ineffective.
- Because the literature uses three incompatible conventions (AFL merged with AF; AFL separate; AFL inside "non-AF"), a paper that
  reports all three views on the same models and patients (3-class, merged 2-class, and what happens to AFL when it is the negative)
  would be easier to compare with prior work than most existing studies.

### Gaps
- A. H. Ribeiro et al. 2020 (*Nat Commun*, six abnormalities without an AFL class) and the per-class AFLT results of Strodthoff et al.
  2021 (PTB-XL benchmark) were not re-verified in this session; do not cite specific numbers from them without checking.
- The 2024 ESC AF guideline has an atrial flutter section, but its wording on managing thromboembolic risk like AF was not retrieved.
- Hannun 2019's rationale for the merged class was not found in the accessible excerpts.
- Per-class AFL results of Challenge 2020/2021 winning entries were not retrieved. Searches run: "Hannun 2019 atrial fibrillation and
  flutter combined class; Challenge 2020 scoring AF AFL partial credit"; "PTB-XL benchmark atrial flutter AFLT performance; ECG
  foundation model atrial flutter external validation"; "2023 ACC/AHA atrial flutter anticoagulation same risk profile".

---

## 5. Class imbalance in RR/ECG arrhythmia classification: weighting vs under/over-sampling vs SMOTE inside patient-wise folds; leakage from resampling before the split; does weighting strength matter more than architecture?

### Takeaway
General and biomedical methodology literature already establishes that (a) resampling before the split inflates results, strongly for
oversampling/SMOTE and not for undersampling, and (b) resampling does not improve discrimination over an unbalanced model with a moved
threshold and harms calibration. ECG papers mostly use imbalance handling as a component of a proposed model rather than studying it;
no located ECG/RR study compares weighting strength, resampling and SMOTE across several architectures inside repeated patient-wise
folds with paired uncertainty, and none reports the side effect that stronger weights raise false minority-class margins.

### Cited Findings

Methodology (general / clinical prediction)
- van den Goorbergh, van Smeden, Timmerman, Van Calster (2022), *J Am Med Inform Assoc* 29(9):1525–1534. Logistic and ridge models
  with random undersampling, random oversampling and SMOTE, simulations plus an ovarian-cancer case: corrections gave miscalibrated
  models that overestimate minority-class probability, did not improve AUC, and the same sensitivity/specificity trade-off was
  reachable by shifting the threshold. **[abs]** — [doi:10.1093/jamia/ocac093](https://doi.org/10.1093/jamia/ocac093);
  [PMC9382395](https://pmc.ncbi.nlm.nih.gov/articles/PMC9382395)
- Carriero, Luijken, de Hond, Moons, van Calster, van Smeden (2024), arXiv:2404.19494. Same question for machine-learning models:
  in all simulation scenarios, models without imbalance correction had equal or better calibration; the miscalibration was
  over-estimation of risk and was not always fixable by recalibration. **[abs]** — [arXiv:2404.19494](https://arxiv.org/abs/2404.19494)
- Elor & Averbuch-Elor (2022), arXiv:2201.08528. 73 tabular datasets: balancing helps weak learners but does not improve strong
  classifiers; with threshold optimisation, balancing is unnecessary, and without it plain random oversampling matches SMOTE-like
  methods. **[abs]** — [arXiv:2201.08528](https://arxiv.org/abs/2201.08528)
- Blagus & Lusa (2015), *BMC Bioinformatics* 16:363. Resampling before cross-validation is biased for oversampling and SMOTE and not
  for undersampling. On null data with 100 samples the AUC inflation was 0.40 (oversampling), 0.29 / 0.18 / 0.11 (500- / 200- /
  100-SMOTE); on a real gene-expression set 500-SMOTE gave AUC 0.54 with correct CV vs 0.91 with incorrect CV. With correct CV, the
  sampling methods performed very similarly. **[full]** — [doi:10.1186/s12859-015-0784-9](https://doi.org/10.1186/s12859-015-0784-9);
  [PMC4634915](https://pmc.ncbi.nlm.nih.gov/articles/PMC4634915/)
- Vandewiele, Dehaene, Kovács, Sterckx, Janssens, Ongenae et al. (2021), *Artif Intell Med* 111:101987. Case study (preterm-birth
  prediction from electrohysterogram signals) showing that oversampling before data partitioning produced overly optimistic published
  results. **[abs]** — [doi:10.1016/j.artmed.2020.101987](https://doi.org/10.1016/j.artmed.2020.101987);
  [arXiv:2001.06296](https://arxiv.org/abs/2001.06296)
- Demircioğlu (2024), *Sci Rep* 14. 15 radiomics datasets, 5-fold CV × 30: oversampling applied to all data before CV gave positive
  bias up to 0.34 AUC, 0.33 sensitivity, 0.37 balanced accuracy; undersampling was not significantly affected. **[abs]** —
  [doi:10.1038/s41598-024-62585-z](https://doi.org/10.1038/s41598-024-62585-z)
- Idrees (2026), "SMOTE placement in cross-validation pipelines: quantifying performance inflation across tabular medical datasets"
  (accepted manuscript, *PLOS ONE*, per the Zenodo record). Nine clinical datasets, three classifiers, correct vs leaking pipelines
  scored on the same real patients. **[snip]** — [doi:10.5281/zenodo.24492684](https://doi.org/10.5281/zenodo.24492684)

Deep-learning long-tail literature relevant to "weight power" and bias adjustment
- Kang, Xie, Rohrbach, Yan, Gordo, Feng, Kalantidis (ICLR 2020), arXiv:1910.09217. Imbalance may not hurt representation learning;
  with features learned under natural (instance-balanced) sampling, adjusting only the classifier achieves strong long-tail
  performance and can beat tailored losses and sampling schemes. **[abs]** — [arXiv:1910.09217](https://arxiv.org/abs/1910.09217)
- Menon, Jayasumana, Rawat, Jain, Veit, Kumar (2020), arXiv:2007.07314. Logit adjustment by label frequency, applied post hoc or in
  the loss, unifies several re-weighting/margin proposals. **[abs]** — [arXiv:2007.07314](https://arxiv.org/abs/2007.07314)
- Cui, Jia, Lin, Song, Belongie (2019), arXiv:1901.05555. Class-balanced loss using the "effective number of samples"
  (1 − βⁿ)/(1 − β), a tunable weighting strength between no re-weighting and inverse frequency. **[abs]** —
  [arXiv:1901.05555](https://arxiv.org/abs/1901.05555)
- Buda, Maki, Mazurowski (2018), *Neural Networks* 106:249–259, systematic study of class imbalance in CNNs. **[meta]** only —
  [doi:10.1016/j.neunet.2018.07.011](https://doi.org/10.1016/j.neunet.2018.07.011)

ECG-specific
- Mousavi & Afghah (2019), inter- and intra-patient heartbeat classification (arXiv:1812.07421). Applies SMOTE only to the training
  portion (DS1) and states that a cited earlier work's results are questionable because synthetic data were generated before the
  split. **[full excerpt]** — [arXiv:1812.07421](https://arxiv.org/html/1812.07421v2);
  [PMC7570975](https://pmc.ncbi.nlm.nih.gov/articles/PMC7570975/)
- Choi & Joo (2023), *Computing in Cardiology*. Weighted loss or focal loss gave better scores (0.93 and 0.95; focal F1 0.97) than
  equalising the dataset by subsampling (0.85–0.86); conclusion: adjusting the loss is more effective than altering the amount of
  data. **[snip]** — [doi:10.22489/CinC.2023.051](https://doi.org/10.22489/cinc.2023.051)
- Zubair & Yoon (2022), *Sensors*. Batch-adaptive cost-sensitive loss vs plain cross-entropy on MIT-BIH beats: inter-patient
  sensitivity 52.06 → 70.60% and positive predictivity 36.61 → 48.10%; intra-patient 76.40 → 88.82% and 72.01 → 95.68%.
  **[full excerpt]** — [PMC9185309](https://pmc.ncbi.nlm.nih.gov/articles/PMC9185309/)
- Zhao, Lai, Xu, Wang, Dong (2025), MAK-Net, *Sensors* 25(13):3928. SMOTE (applied only to training folds) beat focal loss for minority
  beat classes (S: 92.08 → 95.71% with focal, 98.48% with SMOTE), **but on a random 60/20/20 beat-level split of MIT-BIH**, i.e. not
  inter-patient. **[full excerpt]** — [doi:10.3390/s25133928](https://doi.org/10.3390/s25133928)
- Xiao, Lee, Mokhtar, Ismail, Pauzi (2023), systematic review of deep-learning ECG arrhythmia classification, *Appl Sci* 13(8):4964.
  102 of the reviewed studies (28%) explicitly used data augmentation; 36% of those used synthetic methods such as SMOTE variants.
  **[snip]** — [doi:10.3390/app13084964](https://www.mdpi.com/2076-3417/13/8/4964)
- Domazetoski 2022 (section 1) quantifies the split effect on AFL (71% → 5.4%) but does not study imbalance handling. —
  [doi:10.1016/j.cmpb.2022.106901](https://doi.org/10.1016/j.cmpb.2022.106901)

### Inferences
- The project's headline imbalance result (in-fold under/over-sampling and SMOTE not better than class weights) agrees with van den
  Goorbergh 2022, Carriero 2024, Elor 2022 and Blagus & Lusa 2015. As a general statement it is confirmatory, not new. Its value is as
  an ECG/RR confirmation under a strict protocol (5 × 5 patient folds, paired patient bootstrap, six model families), which the located
  ECG literature lacks.
- The more specific result, that the **exponent of the class weight (0.5 vs 1.0) decides AFL recall across architectures**, connects to
  Kang 2020 / Menon 2021 / Cui 2019 (re-balancing strength and classifier bias are what matter, not the backbone) but was not found
  stated for ECG or RR models. Because the project also applies a cross-fitted class bias (a post-hoc logit adjustment in Menon's
  sense), the interesting and apparently unreported observation is that the post-hoc bias **cannot** recover a thin AFL margin produced
  by soft weights in some architectures (TCN), while full weights can.
- The reported side effect (for InceptionTime, full weights double the AFL margin on non-AFL windows and pin the cross-fit bias at the
  grid edge) is the multi-class, margin-level analogue of the "over-estimation of minority risk" documented by van den Goorbergh and
  Carriero. No located ECG paper reports false-positive margin inflation on non-minority windows as a consequence of class weighting.
- Papers that still report SMOTE gains on MIT-BIH with beat-level random splits (e.g. MAK-Net 2025) are useful contrast citations: the
  gains appear under intra-patient evaluation, where minority beats of test patients have near-duplicates in training.

### Gaps
- No ECG- or RR-specific study was found that compares class weighting (with varied strength), random under/over-sampling and SMOTE
  inside patient-wise folds across multiple architectures. Searches run: "ECG arrhythmia class imbalance comparison class weighting
  oversampling SMOTE focal loss inter-patient atrial fibrillation flutter"; "oversampling SMOTE before cross-validation data leakage
  ECG arrhythmia inter-patient"; "van den Goorbergh harm of class imbalance corrections"; "To SMOTE or not to SMOTE". A targeted search
  of *Physiological Measurement* and *Computing in Cardiology* proceedings by hand was not done.
- The specific earlier ECG paper criticised by Mousavi & Afghah for SMOTE-before-split was not identified (reference number only).
- Buda 2018's conclusions were not re-read; cite only for existence unless checked.
- Elor & Averbuch-Elor's final venue was not confirmed (arXiv version cited).

---

## 6. Is the "2-class decision derived from 3-class thresholds vs a re-tuned 2-class threshold" issue, or slow regular AFL (≈85–92 bpm, 4:1) causing false alarms on regular sinus rhythm, discussed anywhere?

### Takeaway
The clinical half is documented: AFL with a regular, normal-rate ventricular response is read as sinus rhythm by RR-driven device
algorithms and is hard for physicians on lead I. The modelling half was not found: no located paper discusses that including such AFL
in a merged AF/AFL positive class pushes a re-tuned binary boundary into regular normal rhythm, or compares "3-class biases then merge"
against "single re-selected AF/AFL bias". The nearest general result is that training/deciding on fine-grained labels helps a coarse
task only when fine and coarse decision boundaries align.

### Cited Findings
- Ratti, Malaguti, De Mitri, D'Aniello (2026), *Future Cardiol* 22:251–256 (case report). A smartwatch single-lead ECG was classified
  as sinus rhythm at 75 bpm while a same-day 12-lead ECG showed typical atrial flutter with regular AV conduction; the authors point
  out that AF-validated algorithms miss supraventricular arrhythmias with a regular ventricular response. **[abs]** —
  [doi:10.1080/14796678.2026.2621339](https://doi.org/10.1080/14796678.2026.2621339); [PubMed 41607371](https://pubmed.ncbi.nlm.nih.gov/41607371/)
- Briosa e Gala 2025 (section 2): regular-block AFL/AT labelled sinus rhythm in 50% (watch) and 75% (ring) of recordings, AF in 4.2%
  and 21%. — [doi:10.1016/j.hroo.2025.03.019](https://doi.org/10.1016/j.hroo.2025.03.019)
- Rajakariar 2018 (section 2): study premise that AFL may be misdiagnosed as sinus rhythm because of regular RR intervals. —
  [doi:10.1016/j.jelectrocard.2018.07.008](https://doi.org/10.1016/j.jelectrocard.2018.07.008)
- Avidan 2025 (section 2): in lead I, AFL at < 100 bpm was correctly identified by physicians in only 6.2% of readings. —
  [doi:10.1016/j.cjco.2025.05.015](https://doi.org/10.1016/j.cjco.2025.05.015)
- Sarkar 2008 (section 1): adding a detector for regular-response atrial tachyarrhythmia reduces missed burden but **overestimates
  burden in patients without it**, i.e. the cost of chasing regular atrial arrhythmia with RR information is false positives in other
  patients. — [doi:10.1109/TBME.2007.903707](https://doi.org/10.1109/TBME.2007.903707)
- "The advantage of fine-grained training" (arXiv:2509.05130; author list not verified). A model trained on fine labels and collapsed
  to coarse classes by summing probabilities is not universally better than a model trained on coarse labels; the benefit depends on
  how well fine and coarse decision boundaries align ("boundary redundancy") and on data size relative to model capacity.
  **[full excerpt]** — [arXiv:2509.05130](https://arxiv.org/html/2509.05130)
- Conventions for where AFL goes in binary detectors differ between papers (merged with AF: Hannun 2019, Biton 2023, Ben-Moshe 2024,
  Kraft & Rumm 2025, Chen 2022; inside non-AF: Massiani 2025), see section 4. —
  [PMC12251829](https://pmc.ncbi.nlm.nih.gov/articles/PMC12251829/); [doi:10.1038/s41598-025-10090-2](https://doi.org/10.1038/s41598-025-10090-2)

### Inferences
- The project's result can be stated in published terms: slow regular AFL is RR-indistinguishable from regular sinus rhythm (documented
  clinically), so when it is a labelled positive, a single binary threshold tuned for sensitivity must admit regular normal rhythm at
  the same rate band; keeping the 3-class biases preserves an explicit "AFL suppressor" and only then merging avoids that. The
  mechanism follows from known facts, but the quantified consequence (up to 22% alarms on regular normal rhythm at 80–95 bpm) and the
  recommendation (decide with 3-class thresholds, then merge) were not found in the literature.
- This is a concrete instance of the boundary-alignment argument of arXiv:2509.05130: the AFIB/AFL/Normal boundaries are not aligned
  with the (AFIB ∪ AFL)/Normal boundary because one sub-population of AFL overlaps Normal in feature space. Citing that work gives the
  finding a general framing; the ECG-specific demonstration appears to be new.
- Because merged-class papers rarely report what happens to regular sinus rhythm by heart-rate band, the project's rate-band false-alarm
  table is a reporting practice not seen in the located AF/AFL detector papers.

### Gaps
- No paper was found on threshold transfer between multi-class and merged binary decisions for arrhythmia detectors, nor on regular
  slow AFL in the training labels causing false alarms on regular sinus rhythm. Searches run: "multi-class classifier collapsed to
  binary decision versus re-thresholded binary classifier fine-grained labels merging atrial fibrillation and flutter"; "smartwatch
  misclassifies atrial flutter as sinus rhythm regular ventricular response 4:1 conduction". Hidden-stratification literature
  (subclass performance hidden inside a merged class) was not retrieved and may contain relevant general results.
- Prevalence of 4:1 (or other slow, regular) conduction among ambulatory AFL episodes was not found; without it the practical weight of
  the 85–92 bpm issue outside AFDB (where it comes almost entirely from one patient) cannot be judged from the literature.

---

## Cross-cutting summary for the report writer (inferences only)

Already published (cite, do not claim): RR intervals at integer multiples of the flutter cycle and the Lorenz "island" pattern;
irregular RR not specific for AF; RR-based detectors miss AFL, especially with regular response; AFL sensitivity collapses under
patient-wise splitting; spectral narrow-peak separation of AFL from AF on high-rate multi-lead ECG; AF/AFL merging justified by
similar management; AFL transfers poorly across datasets and Ningbo flutter labels behave like fibrillation; resampling before
splitting inflates results and resampling is not better than weighting/threshold moving.

Apparently not studied (state as "not found in the searches listed", not as "never done"):
1. Per-phenotype AFL recall (fast regular 2:1 vs slow regular vs variable) for trained RR models with patient-wise evaluation, plus
   sensitivity to removing a dominant patient.
2. An automated RR-quantization feature and a pre-QRS consistency feature on 50 Hz single-lead ECG, with pre-registered external test
   and an honest "insufficient data" outcome; and the negative result that adding them as a joint 3-class stage harms AFDB.
3. A pre-specified negative result for dominant atrial frequency / organization index after QRST cancellation on ECG acquired at 50 Hz,
   across two Holter datasets.
4. Class-weight exponent vs architecture vs in-fold resampling for a rare rhythm class under repeated patient-wise folds, including
   the false-margin side effect of full weights and its interaction with post-hoc bias selection.
5. Binary AF/AFL decision taken with 3-class biases then merged vs a single re-selected bias, with false alarms on regular normal
   rhythm by heart-rate band.
6. A sinus-vs-AF waveform first stage absorbing AFL into "sinus", which makes an AFIB-vs-AFL second stage ineffective.
