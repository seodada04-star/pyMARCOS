import numpy as np
import matplotlib.pyplot as plt


# Linguistic scale → Triangular Fuzzy Numbers (TFN)
# Source: Stanković et al. (2020) Mathematics 8(3), 457
LINGUISTIC_SCALE = {
    "Absolutely Bad"  : (1, 1, 2),
    "Very Bad"        : (1, 2, 3),
    "Bad"             : (2, 3, 4),
    "Medium Bad"      : (3, 4, 5),
    "Medium"          : (4, 5, 6),
    "Medium Good"     : (5, 6, 7),
    "Good"            : (6, 7, 8),
    "Very Good"       : (7, 8, 9),
    "Absolutely Good" : (8, 9, 9),
}
LINGUISTIC_LABELS = list(LINGUISTIC_SCALE.keys())


def tfn_add(a, b):
    """(l1,m1,u1) + (l2,m2,u2) = (l1+l2, m1+m2, u1+u2)"""
    return (a[0]+b[0], a[1]+b[1], a[2]+b[2])

def tfn_div(a, b):
    """(l1,m1,u1) / (l2,m2,u2) = (l1/u2, m1/m2, u1/l2)"""
    return (a[0]/b[2], a[1]/b[1], a[2]/b[0])

def tfn_mul(a, b):
    """(l1,m1,u1) × (l2,m2,u2) = (l1×l2, m1×m2, u1×u2)"""
    return (a[0]*b[0], a[1]*b[1], a[2]*b[2])

def defuzzify(tfn):
    """Graded Mean Integration (l + 4m + u) / 6"""
    return (tfn[0] + 4*tfn[1] + tfn[2]) / 6


class FuzzyMARCOSSolver:
    def __init__(self):
        self.alternatives       = []
        self.criteria           = []
        self.numberOfAlternatives = 0
        self.numberOfCriteria   = 0
        self.weights            = None   # shape (n, 3)  — TFN per criterion
        self.types              = []     # list of 'B' or 'C'
        self.matrix             = None   # shape (m, n, 3) — TFN per cell

    # ── Setters / Getters  (mirrors FuzzyDEMATELSolver exactly) ──────────────

    def setNumberOfAlternatives(self, nb):
        self.numberOfAlternatives = nb

    def getNumberOfAlternatives(self):
        return self.numberOfAlternatives

    def setNumberOfCriteria(self, nb):
        self.numberOfCriteria = nb

    def getNumberOfCriteria(self):
        return self.numberOfCriteria

    def setAlternatives(self, alternatives):
        self.alternatives = alternatives

    def getAlternatives(self):
        return self.alternatives

    def addAlternative(self, alternative):
        self.alternatives.append(alternative)

    def setCriteria(self, criteria):
        self.criteria = criteria

    def getCriteria(self):
        return self.criteria

    def addCriterion(self, criterion):
        self.criteria.append(criterion)

    def setWeights(self, weights):
        """weights: list of TFN tuples [(l,m,u), ...]"""
        self.weights = np.array(weights, dtype=float)   # shape (n, 3)

    def setTypes(self, types):
        self.types = types

    def setMatrix(self, matrix):
        """matrix: list of lists of TFN tuples  shape → (m, n, 3)"""
        self.matrix = np.array(matrix, dtype=float)

    def getInitialMatrix(self):
        return self.initial_matrix

    def getExtendedMatrix(self):
        return self.extended_matrix

    def getNormalizedMatrix(self):
        return self.normalized_matrix

    def getWeightedMatrix(self):
        return self.weighted_matrix

    # ── TFN helpers on numpy slices ───────────────────────────────────────────

    def _tfn_div_np(self, a, b):
        """Element-wise TFN division: a / b  with  a,b shape (3,)"""
        return np.array([a[0]/b[2], a[1]/b[1], a[2]/b[0]])

    def _tfn_mul_np(self, a, b):
        """Element-wise TFN multiplication: a ⊗ b  shape (3,)"""
        return np.array([a[0]*b[0], a[1]*b[1], a[2]*b[2]])

    # ── Steps ─────────────────────────────────────────────────────────────────

    def step1(self):
        """Step 1 – Initial fuzzy decision-making matrix (already set by user)."""
        self.initial_matrix = self.matrix.copy()   # shape (m, n, 3)

    def step2(self):
        """Step 2 – Extended fuzzy matrix: add AAI and AI rows."""
        m, n, _ = self.initial_matrix.shape
        aai = np.zeros((n, 3))
        ai  = np.zeros((n, 3))

        for j in range(n):
            col_l = self.initial_matrix[:, j, 0]
            col_m = self.initial_matrix[:, j, 1]
            col_u = self.initial_matrix[:, j, 2]

            if self.types[j] == 'B':          # Benefit → AAI=min, AI=max
                aai[j] = [col_l.min(), col_m.min(), col_u.min()]
                ai[j]  = [col_l.max(), col_m.max(), col_u.max()]
            else:                              # Cost   → AAI=max, AI=min
                aai[j] = [col_l.max(), col_m.max(), col_u.max()]
                ai[j]  = [col_l.min(), col_m.min(), col_u.min()]

        self.AAI = aai   # shape (n, 3)
        self.AI  = ai    # shape (n, 3)

        # Extended matrix: [AAI ; A1..Am ; AI]  shape (m+2, n, 3)
        self.extended_matrix = np.concatenate(
            [aai[np.newaxis, :, :],
             self.initial_matrix,
             ai[np.newaxis, :, :]],
            axis=0
        )

    def step3(self):
        """Step 3 – Fuzzy normalisation of the extended matrix."""
        rows, n, _ = self.extended_matrix.shape
        self.normalized_matrix = np.zeros((rows, n, 3))

        for j in range(n):
            x_ai = self.AI[j]          # TFN of the ideal value for criterion j
            for i in range(rows):
                x_ij = self.extended_matrix[i, j]
                if self.types[j] == 'C':
                    # n = x_ai / x_ij  → (l_ai/u_ij, m_ai/m_ij, u_ai/l_ij)
                    self.normalized_matrix[i, j] = self._tfn_div_np(x_ai, x_ij)
                else:
                    # n = x_ij / x_ai  → (l_ij/u_ai, m_ij/m_ai, u_ij/l_ai)
                    self.normalized_matrix[i, j] = self._tfn_div_np(x_ij, x_ai)

    def step4(self):
        """Step 4 – Fuzzy weighted matrix: ṽij = ñij ⊗ w̃j."""
        rows, n, _ = self.normalized_matrix.shape
        self.weighted_matrix = np.zeros((rows, n, 3))

        for j in range(n):
            wj = self.weights[j]           # TFN weight of criterion j
            for i in range(rows):
                nij = self.normalized_matrix[i, j]
                self.weighted_matrix[i, j] = self._tfn_mul_np(nij, wj)

    def step5(self):
        """Step 5 – Fuzzy utility degrees K̃i⁻ and K̃i⁺."""
        rows = self.weighted_matrix.shape[0]

        # S̃i = sum over criteria  shape (rows, 3)
        self.S_fuzzy = np.sum(self.weighted_matrix, axis=1)

        S_aai = self.S_fuzzy[0]    # TFN of AAI row
        S_ai  = self.S_fuzzy[-1]   # TFN of AI  row
        Si    = self.S_fuzzy[1:-1] # TFN of each alternative  shape (m, 3)

        m = self.numberOfAlternatives
        self.Si_fuzzy       = Si                          # shape (m, 3)
        self.Ki_minus_fuzzy = np.zeros((m, 3))
        self.Ki_plus_fuzzy  = np.zeros((m, 3))

        for i in range(m):
            # K̃i⁻ = S̃i / S̃_AAI
            self.Ki_minus_fuzzy[i] = self._tfn_div_np(Si[i], S_aai)
            # K̃i⁺ = S̃i / S̃_AI
            self.Ki_plus_fuzzy[i]  = self._tfn_div_np(Si[i], S_ai)

    def step6(self):
        """Step 6 – Fuzzy utility functions f(K̃i⁻), f(K̃i⁺), f(K̃i)."""
        m = self.numberOfAlternatives
        self.f_Ki_minus_fuzzy = np.zeros((m, 3))
        self.f_Ki_plus_fuzzy  = np.zeros((m, 3))
        self.f_Ki_fuzzy       = np.zeros((m, 3))

        for i in range(m):
            km  = self.Ki_minus_fuzzy[i]    # K̃i⁻
            kp  = self.Ki_plus_fuzzy[i]     # K̃i⁺
            ksum = km + kp                   # element-wise sum (l,m,u)

            # f(K̃i⁻) = K̃i⁺ / (K̃i⁺ + K̃i⁻)
            self.f_Ki_minus_fuzzy[i] = self._tfn_div_np(kp, ksum)
            # f(K̃i⁺) = K̃i⁻ / (K̃i⁺ + K̃i⁻)
            self.f_Ki_plus_fuzzy[i]  = self._tfn_div_np(km, ksum)

            fkm = self.f_Ki_minus_fuzzy[i]
            fkp = self.f_Ki_plus_fuzzy[i]

            # f(K̃i) = (K̃i⁺ + K̃i⁻) /
            #          (1 + (1-f(K̃i⁺))/f(K̃i⁺) + (1-f(K̃i⁻))/f(K̃i⁻))
            numerator = ksum   # (l,m,u)

            one = np.array([1.0, 1.0, 1.0])
            term_plus  = self._tfn_div_np(one - fkp, fkp)
            term_minus = self._tfn_div_np(one - fkm, fkm)

            denominator = one + term_plus + term_minus   # (l,m,u)
            self.f_Ki_fuzzy[i] = self._tfn_div_np(numerator, denominator)

    def step7(self):
        """Step 7 – Defuzzification: D = (l + 4m + u) / 6."""
        self.D = np.array([
            (row[0] + 4*row[1] + row[2]) / 6
            for row in self.f_Ki_fuzzy
        ])

    def step8(self):
        """Step 8 – Keep fuzzy Si for reference; compute crisp Ki."""
        self.Si_crisp       = np.array([defuzzify(s) for s in self.Si_fuzzy])
        self.Ki_minus_crisp = np.array([defuzzify(k) for k in self.Ki_minus_fuzzy])
        self.Ki_plus_crisp  = np.array([defuzzify(k) for k in self.Ki_plus_fuzzy])

    def step9(self):
        """Step 9 – Rank alternatives by descending D value."""
        self.ranking_indices = np.argsort(self.D)[::-1]
        self.ranks = np.zeros(self.numberOfAlternatives, dtype=int)
        for rank, idx in enumerate(self.ranking_indices, 1):
            self.ranks[idx] = rank

    # ── Visualisation (mirrors FuzzyDEMATELSolver.drawCurve) ─────────────────

    def drawRankingChart(self):
        """Horizontal bar chart of defuzzified scores D."""
        fig, ax = plt.subplots(figsize=(4, 3))
        names  = [self.alternatives[i] for i in self.ranking_indices]
        values = [self.D[i]             for i in self.ranking_indices]

        ax.barh(names[::-1], values[::-1], color='#CDD3C4', edgecolor='black')
        ax.set_xlabel('D  [defuzzified f(Ki)]')
        ax.set_title('Fuzzy MARCOS Ranking')

        for y, val in enumerate(values[::-1]):
            ax.text(val + 0.002, y, f'{val:.4f}', va='center', fontsize=8)

        plt.tight_layout()
        return fig

    # ── Export (mirrors FuzzyDEMATELSolver.savexl) ───────────────────────────

    def _tfn_str(self, arr):
        """Format TFN array as '(l, m, u)' string — same style as pyDEMATEL."""
        return f"({arr[0]:.4f}, {arr[1]:.4f}, {arr[2]:.4f})"

    def savexl(self, url):
        from openpyxl import Workbook
        wb  = Workbook()
        ext_labels = ['AAI'] + self.alternatives + ['AI']

        # ── Sheet 1: Results Summary ─────────────────────────────────────────
        ws1 = wb.active
        ws1.title = "Results Summary"
        headers = ["Alternative", "Si (fuzzy)", "Ki- (fuzzy)", "Ki+ (fuzzy)",
                   "f(Ki) (fuzzy)", "D(f(Ki))", "Rank"]
        for j, h in enumerate(headers, 1):
            ws1.cell(row=1, column=j, value=h)
        for i, alt in enumerate(self.alternatives):
            ws1.cell(row=i+2, column=1, value=alt)
            ws1.cell(row=i+2, column=2, value=self._tfn_str(self.Si_fuzzy[i]))
            ws1.cell(row=i+2, column=3, value=self._tfn_str(self.Ki_minus_fuzzy[i]))
            ws1.cell(row=i+2, column=4, value=self._tfn_str(self.Ki_plus_fuzzy[i]))
            ws1.cell(row=i+2, column=5, value=self._tfn_str(self.f_Ki_fuzzy[i]))
            ws1.cell(row=i+2, column=6, value=round(float(self.D[i]), 4))
            ws1.cell(row=i+2, column=7, value=int(self.ranks[i]))

        # ── helper: write a fuzzy matrix sheet ──────────────────────────────
        def fill_fuzzy_sheet(ws, matrix, row_labels, col_labels):
            ws.cell(row=1, column=1, value="")
            for j, c in enumerate(col_labels, 2):
                ws.cell(row=1, column=j, value=c)
            for i, (label, row) in enumerate(zip(row_labels, matrix), 2):
                ws.cell(row=i, column=1, value=label)
                for j, val in enumerate(row, 2):
                    ws.cell(row=i, column=j, value=self._tfn_str(val))

        # ── Sheet 2: Initial Fuzzy Matrix ────────────────────────────────────
        ws2 = wb.create_sheet("Initial Fuzzy Matrix")
        fill_fuzzy_sheet(ws2, self.initial_matrix, self.alternatives, self.criteria)

        # ── Sheet 3: Extended Fuzzy Matrix ───────────────────────────────────
        ws3 = wb.create_sheet("Extended Fuzzy Matrix")
        fill_fuzzy_sheet(ws3, self.extended_matrix, ext_labels, self.criteria)

        # ── Sheet 4: Normalized Fuzzy Matrix ─────────────────────────────────
        ws4 = wb.create_sheet("Normalized Fuzzy Matrix")
        fill_fuzzy_sheet(ws4, self.normalized_matrix, ext_labels, self.criteria)

        # ── Sheet 5: Weighted Fuzzy Matrix ───────────────────────────────────
        ws5 = wb.create_sheet("Weighted Fuzzy Matrix")
        fill_fuzzy_sheet(ws5, self.weighted_matrix, ext_labels, self.criteria)

        wb.save(url + "/FuzzyMARCOSAnalysis.xlsx")
        print("Fuzzy Excel file successfully created.")

    # ── Test function (mirrors FuzzyDEMATELSolver.testFuction) ───────────────

    def testFunction(self):
        """
        Simple 3-alternative, 3-criteria example to verify all steps.
        Alternatives : Laptop A, Laptop B, Laptop C
        Criteria     : Price (C), RAM (B), Storage (B)
        Weights      : fuzzy ~ (0.35,0.40,0.45), (0.25,0.30,0.35), (0.20,0.25,0.30)
        """
        alternatives = ["Laptop A", "Laptop B", "Laptop C"]
        criteria     = ["Price", "RAM", "Storage"]
        types        = ['C', 'B', 'B']

        # Weights as TFN
        weights = [
            (0.35, 0.40, 0.45),
            (0.25, 0.30, 0.35),
            (0.20, 0.25, 0.30),
        ]

        # Decision matrix — each cell is a TFN from linguistic scale
        # Price        RAM           Storage
        matrix = [
            [(5,6,7),  (6,7,8),  (5,6,7) ],   # Laptop A  → MG, G, MG
            [(2,3,4),  (8,9,9),  (7,8,9) ],   # Laptop B  → B, AG, VG
            [(6,7,8),  (3,4,5),  (3,4,5) ],   # Laptop C  → G, MB, MB
        ]

        self.setAlternatives(alternatives)
        self.setCriteria(criteria)
        self.setNumberOfAlternatives(3)
        self.setNumberOfCriteria(3)
        self.setMatrix(matrix)
        self.setWeights(weights)
        self.setTypes(types)

        self.step1(); self.step2(); self.step3()
        self.step4(); self.step5(); self.step6()
        self.step7(); self.step8(); self.step9()

        print("── Fuzzy MARCOS Test Results ───────────────────────────────")
        print(f"\n{'Alt':>10}  {'Si (l,m,u)':>22}  {'D(f(Ki))':>10}  {'Rank':>5}")
        for i, alt in enumerate(self.alternatives):
            s = self.Si_fuzzy[i]
            print(f"{alt:>10}  ({s[0]:.3f},{s[1]:.3f},{s[2]:.3f})  "
                  f"{self.D[i]:10.4f}  {self.ranks[i]:>5}")
        print()
        print("── Final Ranking ───────────────────────────────────────────")
        for rank, idx in enumerate(self.ranking_indices, 1):
            print(f"  #{rank}  {self.alternatives[idx]:>10}  D = {self.D[idx]:.4f}")


if __name__ == "__main__":
    solver = FuzzyMARCOSSolver()
    solver.testFunction()