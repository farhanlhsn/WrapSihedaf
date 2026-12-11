Dear Editors of *Biomedical Signal Processing and Control*,

I submit the manuscript "Sinus tachycardia is a blind spot of AFDB-trained RR-interval atrial fibrillation and flutter
classifiers: a multi-dataset stress test and the cost of mitigation" for consideration as a full-length research article.

RR-interval classifiers are attractive for low-power wearable ECG, but they are developed and evaluated on the MIT-BIH Atrial
Fibrillation Database (AFDB), which contains almost no fast sinus rhythm. The manuscript shows that AFDB-trained classifiers raise
atrial fibrillation or flutter alarms on almost all sinus tachycardia: in physician-labelled clinical ECGs, in exercise ECG and in
fast non-AF windows from 13 labelled public datasets. Aggregate AFDB metrics hide this failure. A published entropy-based detector
that we did not train avoids these alarms only by missing fast, regular flutter, and every mitigation we tested (training examples,
a rate-and-regularity rule, conformal abstention, a rate limit and a pretrained ECG waveform gate) shifts this trade-off without removing it.

The work fits the journal's scope on robustness analysis, signal quality and wearable monitoring systems. Public databases cannot
replace clinical validation on the target device, and the manuscript does not claim a clinically validated detector. Its
contribution is to define, and quantify with every labelled public source of fast sinus rhythm and flutter we could obtain, the
failure that a public-data evaluation must test for before such validation, together with what each mitigation costs. Analysis
plans for the external tests were fixed and hashed before model outputs were computed, and every number in the manuscript is
generated from cached predictions by scripts that check it against earlier outputs.

Related work: a separate manuscript in preparation uses the same RR-interval models to analyse how evaluation choices on the
MIT-BIH AFDB change their reported performance. The present manuscript does not report that analysis. I can provide it to the
editor on request.

This manuscript has not been published and is not under consideration elsewhere. The author declares no competing interests and
received no specific funding for this work.

Sincerely,
Muhammad Farhan Al Hasan
School of Computing, Telkom University, Jl. Telekomunikasi No. 1, Bandung 40257, West Java, Indonesia
farhanlhsn@gmail.com
ORCID: https://orcid.org/0009-0000-3953-039X
