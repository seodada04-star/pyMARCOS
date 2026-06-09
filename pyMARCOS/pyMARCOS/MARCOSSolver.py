import numpy as np
import matplotlib.pyplot as plt


class MARCOSSolver:
    def __init__(self):
        self.alternatives = []
        self.criteria = []
        self.numberOfAlternatives = 0
        self.numberOfCriteria = 0
        self.weights = []
        self.types = []
        self.matrix = None

    # ── Setters / Getters ─────────────────────────────────────────────────────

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
        self.weights = np.array(weights, dtype=float)

    def setTypes(self, types):
        self.types = types   # list of 'B' (benefit) or 'C' (cost)

    def setMatrix(self, matrix):
        self.matrix = np.array(matrix, dtype=float)

    def getInitialMatrix(self):
        return self.initial_matrix

    def getExtendedMatrix(self):
        return self.extended_matrix

    def getNormalizedMatrix(self):
        return self.normalized_matrix

    def getWeightedMatrix(self):
        return self.weighted_matrix

    # ── Steps ─────────────────────────────────────────────────────────────────

    def step1(self):
        """Step 1 – Initial decision-making matrix (already provided by user)."""
        self.initial_matrix = self.matrix.copy()

    def step2(self):
        """Step 2 – Extended initial matrix: add AAI and AI rows."""
        n = self.numberOfCriteria
        aai = np.zeros(n)
        ai  = np.zeros(n)

        for j in range(n):
            col = self.initial_matrix[:, j]
            if self.types[j] == 'B':          # Benefit criterion
                aai[j] = np.min(col)
                ai[j]  = np.max(col)
            else:                              # Cost criterion
                aai[j] = np.max(col)
                ai[j]  = np.min(col)

        self.AAI = aai
        self.AI  = ai
        # Extended matrix: [AAI ; A1 ; A2 ; ... ; Am ; AI]
        self.extended_matrix = np.vstack([aai, self.initial_matrix, ai])

    def step3(self):
        """Step 3 – Normalize the extended matrix."""
        rows, cols = self.extended_matrix.shape
        self.normalized_matrix = np.zeros((rows, cols))

        for j in range(cols):
            x_ai = self.AI[j]
            for i in range(rows):
                x_ij = self.extended_matrix[i, j]
                if self.types[j] == 'C':
                    self.normalized_matrix[i, j] = (x_ai / x_ij) if x_ij != 0 else 0
                else:
                    self.normalized_matrix[i, j] = (x_ij / x_ai) if x_ai != 0 else 0

    def step4(self):
        """Step 4 – Weighted normalized matrix."""
        self.weighted_matrix = self.normalized_matrix * self.weights

    def step5(self):
        """Step 5 – Utility degrees Ki- and Ki+."""
        self.S = np.sum(self.weighted_matrix, axis=1)
        # S[0] = S_AAI  |  S[1..m] = S_Ai  |  S[-1] = S_AI
        S_aai = self.S[0]
        S_ai  = self.S[-1]

        self.Si       = self.S[1:-1]
        self.Ki_minus = self.Si / S_aai
        self.Ki_plus  = self.Si / S_ai

    def step6(self):
        """Step 6 – Utility functions f(Ki)."""
        # f(Ki-)  =  Ki+ / (Ki+ + Ki-)
        self.f_Ki_minus = self.Ki_plus  / (self.Ki_plus + self.Ki_minus)
        # f(Ki+)  =  Ki- / (Ki+ + Ki-)
        self.f_Ki_plus  = self.Ki_minus / (self.Ki_plus + self.Ki_minus)

        # f(Ki)  =  (Ki+ + Ki-) / ( 1 + (1-f(Ki+))/f(Ki+) + (1-f(Ki-))/f(Ki-) )
        numerator   = self.Ki_plus + self.Ki_minus
        denominator = (1
                       + (1 - self.f_Ki_plus)  / self.f_Ki_plus
                       + (1 - self.f_Ki_minus) / self.f_Ki_minus)
        self.f_Ki = numerator / denominator

    def step7(self):
        """Step 7 – Rank alternatives (descending f(Ki))."""
        self.ranking_indices = np.argsort(self.f_Ki)[::-1]
        self.ranks = np.zeros(self.numberOfAlternatives, dtype=int)
        for rank, idx in enumerate(self.ranking_indices, 1):
            self.ranks[idx] = rank

    # ── Visualisation ─────────────────────────────────────────────────────────

    def drawRankingChart(self):
        """Horizontal bar chart ordered best → worst (top → bottom)."""
        fig, ax = plt.subplots(figsize=(4, 3))
        names  = [self.alternatives[i] for i in self.ranking_indices]
        values = [self.f_Ki[i]         for i in self.ranking_indices]

        bars = ax.barh(names[::-1], values[::-1], color='#CDD3C4', edgecolor='black')
        ax.set_xlabel('f(Ki)')
        ax.set_title('MARCOS Ranking')

        for bar, val in zip(bars, values[::-1]):
            ax.text(bar.get_width() + 0.005,
                    bar.get_y() + bar.get_height() / 2,
                    f'{val:.3f}', va='center', fontsize=8)
        plt.tight_layout()
        return fig

    # ── Export ────────────────────────────────────────────────────────────────

    def savexl(self, url):
        from openpyxl import Workbook
        wb  = Workbook()
        ext_labels = ['AAI'] + self.alternatives + ['AI']

        # ── helper ───────────────────────────────────────────────────────────
        def fill_matrix_sheet(ws, matrix, row_labels, col_labels):
            ws.cell(row=1, column=1, value="")
            for j, c in enumerate(col_labels, 2):
                ws.cell(row=1, column=j, value=c)
            for i, (label, row) in enumerate(zip(row_labels, matrix), 2):
                ws.cell(row=i, column=1, value=label)
                for j, val in enumerate(row, 2):
                    ws.cell(row=i, column=j, value=round(float(val), 3))

        # Sheet 1 – Results Summary
        ws1 = wb.active
        ws1.title = "Results Summary"
        headers = ["Alternative", "Si", "Ki-", "Ki+", "f(K-)", "f(K+)", "f(Ki)", "Rank"]
        for j, h in enumerate(headers, 1):
            ws1.cell(row=1, column=j, value=h)
        for i, alt in enumerate(self.alternatives):
            ws1.cell(row=i+2, column=1, value=alt)
            ws1.cell(row=i+2, column=2, value=round(float(self.Si[i]),       3))
            ws1.cell(row=i+2, column=3, value=round(float(self.Ki_minus[i]), 3))
            ws1.cell(row=i+2, column=4, value=round(float(self.Ki_plus[i]),  3))
            ws1.cell(row=i+2, column=5, value=round(float(self.f_Ki_minus[i]),3))
            ws1.cell(row=i+2, column=6, value=round(float(self.f_Ki_plus[i]), 3))
            ws1.cell(row=i+2, column=7, value=round(float(self.f_Ki[i]),      3))
            ws1.cell(row=i+2, column=8, value=int(self.ranks[i]))

        # Sheet 2 – Initial Matrix
        ws2 = wb.create_sheet("Initial Matrix")
        fill_matrix_sheet(ws2, self.initial_matrix, self.alternatives, self.criteria)

        # Sheet 3 – Extended Matrix
        ws3 = wb.create_sheet("Extended Matrix")
        fill_matrix_sheet(ws3, self.extended_matrix, ext_labels, self.criteria)

        # Sheet 4 – Normalized Matrix
        ws4 = wb.create_sheet("Normalized Matrix")
        fill_matrix_sheet(ws4, self.normalized_matrix, ext_labels, self.criteria)

        # Sheet 5 – Weighted Matrix
        ws5 = wb.create_sheet("Weighted Matrix")
        fill_matrix_sheet(ws5, self.weighted_matrix, ext_labels, self.criteria)

        wb.save(url + "/MARCOSAnalysis.xlsx")
        print("Excel file successfully created.")

    # ── Test ──────────────────────────────────────────────────────────────────

    def testFunction(self):
        """Reproduce Table 5 & 8 from Stević et al. (2019) – MARCOS paper."""
        alternatives = ["A1","A2","A3","A4","A5","A6","A7","A8"]
        criteria     = ["C11","C12","C13","C14","C15","C16","C17",
                        "C21","C22","C23","C24","C25","C26","C27",
                        "C31","C32","C33","C34","C35","C36","C37"]
        types = ['C','B','B','C','B','B','B',
                 'B','B','B','B','B','B','B',
                 'B','B','B','B','B','B','B']
        weights = [0.127,0.159,0.060,0.075,0.043,0.051,0.075,
                   0.061,0.053,0.020,0.039,0.022,0.017,0.027,
                   0.022,0.039,0.017,0.035,0.015,0.024,0.016]
        matrix = [
            [6.257,4.217,4.217,6.257,3.000,4.217,5.000,3.557,3.557,3.557,3.000,5.000,4.718,3.557,3.557,2.080,3.557,3.000,4.718,3.557,2.080],
            [4.217,6.804,7.000,5.000,7.000,6.804,5.593,5.593,6.804,7.000,5.000,7.612,5.593,6.257,5.000,7.000,5.593,5.593,6.804,5.593,5.593],
            [4.718,5.593,6.257,5.000,4.718,5.000,5.593,4.718,5.593,5.000,3.557,6.257,5.000,4.718,4.718,5.000,3.557,5.593,5.593,3.557,4.217],
            [5.000,6.804,5.000,3.000,5.000,6.257,7.612,3.557,5.000,6.257,6.257,5.593,6.257,5.000,5.593,7.000,5.000,6.257,5.000,3.557,4.217],
            [3.557,5.593,6.804,3.000,5.000,7.000,5.593,5.000,6.257,7.000,5.593,7.612,6.257,6.257,5.000,6.257,5.593,7.000,5.000,4.718,5.000],
            [6.257,3.000,4.217,5.000,3.557,3.000,4.217,3.000,4.217,3.000,2.466,3.000,4.217,3.557,5.000,3.000,4.217,3.557,2.080,5.000,3.000],
            [4.217,5.000,6.257,5.593,3.557,5.593,4.217,5.593,5.000,6.257,3.557,5.000,6.257,5.593,5.593,7.000,6.257,5.000,6.257,5.593,5.000],
            [7.612,1.442,3.000,9.000,2.080,3.000,1.442,2.080,1.442,3.000,1.000,1.442,2.080,3.000,3.000,1.000,1.442,1.442,3.000,2.080,1.000],
        ]

        self.setAlternatives(alternatives)
        self.setCriteria(criteria)
        self.setNumberOfAlternatives(8)
        self.setNumberOfCriteria(21)
        self.setMatrix(matrix)
        self.setWeights(weights)
        self.setTypes(types)

        self.step1(); self.step2(); self.step3()
        self.step4(); self.step5(); self.step6(); self.step7()

        print("── Results (Table 8) ──────────────────────────")
        print(f"{'Alt':>4} {'Si':>8} {'Ki-':>8} {'Ki+':>8} "
              f"{'f(K-)':>8} {'f(K+)':>8} {'f(Ki)':>8} {'Rank':>5}")
        for i, alt in enumerate(self.alternatives):
            print(f"{alt:>4} {self.Si[i]:8.3f} {self.Ki_minus[i]:8.3f} "
                  f"{self.Ki_plus[i]:8.3f} {self.f_Ki_minus[i]:8.3f} "
                  f"{self.f_Ki_plus[i]:8.3f} {self.f_Ki[i]:8.3f} "
                  f"{self.ranks[i]:>5}")



if __name__ == "__main__":
    solver = MARCOSSolver()
    solver.testFunction()