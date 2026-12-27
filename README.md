# End-of-Life Material Recoverability of Superconducting Quantum Computers

Reproducibility package for a manuscript by S. N. Rajavel, B. Esmaeilian and S. Behdad,
submitted in December 2026.

`paper/` holds a draft of September 2026, and the table, figure and section numbers below
refer to that draft. This repository lets a reader regenerate every result in it without
reconstructing the model.

## Contents

| Folder | What it holds |
|---|---|
| `model/` | The complete openLCA model as a JSON-LD export (`eol-model.zip`): four product systems (landfill, incineration, shred-and-recycle, disassemble-and-recover), all processes, flows, global parameters, and calculation setup. |
| `scripts/` | `recoverability_sweep.py` — the QEC-overhead scaling model (Table III, Figs. 2–4). `montecarlo.py` — the joint uncertainty analysis (Section 5.6, Table VI, Fig. 5). |
| `data/` | `cordier-qc-bom-eol.xlsx` — the reconciled 231-line bill of materials (9,620.406 kg). `eol-sensitivity-analysis.xlsx` — one-at-a-time sensitivity workbook incl. the gold credit calculation. `eol-results-log.md` — full run log with all 18 ReCiPe indicators per scenario. |
| `paper/` | LaTeX source, bibliography, and figures of the September 2026 draft. |

## Reproducing the results

**openLCA results (Table II, Sections 5.3–5.4).**
Requires openLCA 2.6.1 and the USLCI database v1.2026-06.0 (Federal LCA Commons).
1. Import the USLCI database, then *File → Import → JSON-LD* and select `model/eol-model.zip`.
2. Open each product system under *Product systems* and *Calculate* with
   ReCiPe 2016 Midpoint (H). Global warming should read −8,897.6 (shred) and
   −11,547.1 (disassembly) kg CO2-eq.
Recovery rates are global parameters (`rr_aluminium`, `rr_steel`, `rr_copper`;
`rr_al_d`, `rr_steel_d`, `rr_cu_d`, `rr_brass_d`) so every avoided-product amount
is an explicit formula. Providers are resolved by openLCA's default linking.

**Analytical results (Table III, Figs. 2–5, Section 5.6).**
```
pip install -r requirements.txt
cd scripts
python recoverability_sweep.py
python montecarlo.py
```
Figures are written to `scripts/figures/`. The gold credit is computed outside
openLCA (no primary-gold process exists in USLCI): credit = (primary − secondary
factor) × 1.235 kg × recovery rate; see the draft's Section 3.3 and
`data/eol-sensitivity-analysis.xlsx`.

## Result provenance
Every number in the draft traces to one of three sources, labelled in the text:
(i) direct openLCA output, (ii) the analytical scaling model in `scripts/`, or
(iii) external calculation (gold credit; the calibrated climate surrogate used
only inside the Monte Carlo).

## License
Code: MIT. Data and text: CC BY 4.0.
