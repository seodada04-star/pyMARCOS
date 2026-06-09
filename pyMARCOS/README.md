# pyMARCOS

A Python/Tkinter implementation of the **MARCOS** multi-criteria decision-making method —
*Measurement Alternatives and Ranking according to COmpromise Solution*.

> Based on: Stević, Ž., Pamučar, D., Puška, A., & Chatterjee, P. (2019).
> Sustainable supplier selection in healthcare industries using a new MCDM method: MARCOS.
> *Computers & Industrial Engineering*, 106231.
> https://doi.org/10.1016/j.cie.2019.106231

---

## Description

**pyMARCOS** provides a graphical user interface (GUI) built with **Tkinter** that allows
users to apply the MARCOS method step by step without writing any code.
The interface follows the same design and structure as **pyDEMATEL**.

The MARCOS method ranks a set of alternatives against a set of weighted criteria
by measuring the utility degree of each alternative relative to an **ideal (AI)**
and an **anti-ideal (AAI)** reference solution.

---

## Features

- Enter number of **alternatives** and **criteria**
- Name each alternative and each criterion
- Fill the **decision matrix** directly in the interface
- Set the **type** of each criterion (Benefit / Cost)
- Set the **weight** of each criterion
- Compute all MARCOS steps automatically:
  - Extended matrix (AAI + alternatives + AI)
  - Normalized matrix
  - Weighted matrix
  - Utility degrees Ki⁻ and Ki⁺
  - Utility functions f(Ki)
  - Final ranking
- **Ranking bar chart** embedded in the interface
- **Export results** to Excel (`.xlsx`) with 5 sheets

---

## Installation

```bash
git clone https://github.com/your-repo/pyMARCOS.git
cd pyMARCOS
pip install -r requirements.txt
```

Or install directly:

```bash
pip install numpy matplotlib openpyxl
```

---

## Usage

### Run the GUI

```bash
python run.py
```

### Use the solver programmatically

```python
from pyMARCOS.MARCOSSolver import MARCOSSolver

solver = MARCOSSolver()
solver.setAlternatives(["A1", "A2", "A3"])
solver.setCriteria(["C1", "C2", "C3"])
solver.setNumberOfAlternatives(3)
solver.setNumberOfCriteria(3)
solver.setMatrix([
    [5, 7, 3],
    [7, 5, 7],
    [3, 9, 5],
])
solver.setWeights([0.4, 0.35, 0.25])
solver.setTypes(['B', 'B', 'C'])

solver.step1()
solver.step2()
solver.step3()
solver.step4()
solver.step5()
solver.step6()
solver.step7()

print(solver.ranks)
```

### Run the built-in test (reproduces Table 8 from the paper)

```python
from pyMARCOS.MARCOSSolver import MARCOSSolver
s = MARCOSSolver()
s.testFunction()
```

---

## GUI Workflow

```
1. Enter number of alternatives and criteria  →  [Add]
2. Enter names of alternatives and criteria
3. Click [MARCOS Solver]
4. Fill the decision matrix
5. Set Type (Benefit / Cost) and Weight for each criterion
6. Click [Resolve]
7. View results in tabs:
      • Ranking Chart
      • Results Summary
      • Extended Matrix
      • Normalized Matrix
      • Weighted Matrix
8. Click [Export Results]  →  MARCOSAnalysis.xlsx
```

---

## MARCOS Method Steps

| Step | Description                          | Equations |
|------|--------------------------------------|-----------|
| 1    | Initial decision-making matrix       | –         |
| 2    | Extended matrix (add AAI and AI)     | (2) (3)   |
| 3    | Normalize the extended matrix        | (4) (5)   |
| 4    | Weighted normalized matrix           | (7)       |
| 5    | Utility degrees Ki⁻ and Ki⁺          | (8) (9)   |
| 6    | Utility functions f(Ki)              | (11)(12)(13)|
| 7    | Rank alternatives                    | –         |

---

## Excel Export Sheets

| Sheet              | Content                                         |
|--------------------|-------------------------------------------------|
| Results Summary    | Si, Ki⁻, Ki⁺, f(K⁻), f(K⁺), f(Ki), Rank       |
| Initial Matrix     | Raw decision matrix (alternatives × criteria)   |
| Extended Matrix    | AAI + alternatives + AI                         |
| Normalized Matrix  | After applying equations (4) and (5)            |
| Weighted Matrix    | After multiplying by criteria weights           |

---

## Project Structure

```
pyMARCOS/
├── pyMARCOS/
│   ├── __init__.py
│   ├── MARCOSSolver.py    ← MARCOS math logic (numpy)
│   └── MARCOSWindow.py    ← Tkinter GUI
├── run.py                 ← Entry point
├── setup.py
└── README.md
```

---

## Dependencies

| Package      | Purpose                        |
|--------------|--------------------------------|
| `numpy`      | Matrix computations            |
| `matplotlib` | Ranking bar chart              |
| `openpyxl`   | Excel export                   |
| `tkinter`    | GUI (included in Python >= 3.7)|

---

## Validation

The built-in `testFunction()` reproduces **Table 8** from the original paper
(Stević et al., 2019) with the 8-supplier, 21-criteria case study.

| Alt | Si    | Ki⁻   | Ki⁺   | f(Ki) | Rank |
|-----|-------|-------|-------|-------|------|
| A1  | 0.562 | 1.818 | 0.563 | 0.524 | 6    |
| A2  | 0.906 | 2.931 | 0.908 | 0.846 | **1**|
| A3  | 0.754 | 2.439 | 0.755 | 0.704 | 5    |
| A4  | 0.853 | 2.760 | 0.855 | 0.796 | 3    |
| A5  | 0.903 | 2.922 | 0.905 | 0.843 | 2    |
| A6  | 0.534 | 1.729 | 0.535 | 0.499 | 7    |
| A7  | 0.773 | 2.502 | 0.775 | 0.722 | 4    |
| A8  | 0.311 | 1.007 | 0.312 | 0.290 | 8    |

---

## License

MIT License — see `LICENSE.md` for details.
