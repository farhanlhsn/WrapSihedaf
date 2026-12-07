Dear Editors of *Health Information Science and Systems*,

I submit the manuscript "Sinus tachycardia is a blind spot of AFDB-trained RR-interval atrial fibrillation and flutter
classifiers: a multi-dataset stress test and the cost of mitigation" for consideration as a research article in the collection
"Toward Trustworthy and Generalizable AI in Healthcare: Advances in Explainability, Causal Learning, and Cost-effectiveness".

The work addresses topic 3.6 of the collection (robust, generalizable and low-cost AI systems: model robustness, external
validation, benchmarking and reproducibility, low-cost systems for home monitoring). RR-interval classifiers are attractive for
low-power wearable ECG, but they are developed and evaluated on the MIT-BIH Atrial Fibrillation Database, which contains almost no
fast sinus rhythm. The study shows that AFDB-trained classifiers raise atrial fibrillation or flutter alarms on almost all sinus tachycardia,
in physician-labelled clinical ECGs, exercise ECG and fast non-AF windows from 13 labelled public datasets, and that aggregate AFDB metrics
hide this failure. It then measures the cost of each mitigation, including a pretrained waveform model used as a gate, on data that
were not used to choose its threshold, with analysis plans fixed before model outputs were computed. All data are public and all
numbers are generated from cached predictions by scripts that check them against earlier outputs.

Related work: a separate manuscript in preparation (not yet submitted) uses the same RR-interval models to analyse how evaluation
choices on the MIT-BIH AFDB change their reported performance. The present manuscript does not report that analysis; it reports
stress tests and mitigation analyses that are not part of the other manuscript. I can provide it to the editor on request.

This manuscript has not been published and is not under consideration elsewhere. The author declares no competing interests and received no funding for this work.

Sincerely,
Muhammad Farhan Al Hasan
School of Computing, Telkom University, Bandung, Indonesia
farhanlhsn@gmail.com
ORCID: https://orcid.org/0009-0000-3953-039X
