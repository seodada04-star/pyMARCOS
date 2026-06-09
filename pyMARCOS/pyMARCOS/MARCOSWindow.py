import tkinter as tk
from tkinter import ttk
from tkinter import filedialog
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from pyMARCOS.MARCOSSolver import MARCOSSolver
from pyMARCOS.FuzzyMARCOSSolver import FuzzyMARCOSSolver, LINGUISTIC_LABELS, LINGUISTIC_SCALE


class MARCOSWindow:
    def __init__(self):
        self.window = tk.Tk()
        self.window.title("pyMARCOS")
        self.window.geometry("1200x700")
        self.window.attributes("-fullscreen", False)
        self.window.grid_columnconfigure(0, weight=1)

        self.MatrixEntries = []
        self.typesCombos   = []
        self.weightEntries = []
        self.fuzzy_mode    = False     # False = crisp MARCOS  |  True = Fuzzy MARCOS

        titre = tk.Label(
            self.window,
            text="pyMARCOS : Measurement Alternatives and Ranking according to COmpromise Solution",
            font=('Helvetica', 16, 'bold'),
            fg='#2E4053'
        )
        titre.grid(row=0, column=0, padx=10, pady=10, sticky="n")

        self.createInputFrames()

    # ── Top frames (identical layout to pyDEMATEL) ────────────────────────────

    def createInputFrames(self):
        self.inputFrames = tk.Frame(self.window)
        self.inputFrames.grid(row=1, column=0, padx=10, pady=(0, 5), sticky="nsew")
        self.inputFrames.grid_columnconfigure((0, 1 ,2 , 3), weight=1)
        self.createInputNumbersFrame()
        self.createInputNamesFrame()
        self.createButtonsMARCOSFrame()

    def createInputNumbersFrame(self):
        frmNumbers = tk.LabelFrame(
            self.inputFrames, text="Input Numbers",
            bg="#ECF0F1", padx=10, pady=10, relief='groove', bd=2
        )
        frmNumbers.grid(row=0, column=0, padx=10, pady=(0, 5), sticky="nsew")

        tk.Label(frmNumbers, text="Number of alternatives:",
                 font=('sans serif', 10, 'bold')).grid(row=1, column=0, padx=10, pady=5, sticky="w")
        self.txtAlternatives = tk.Entry(frmNumbers, font=('sans serif', 10, 'bold'), bg='#D2D4CF')
        self.txtAlternatives.grid(row=1, column=1, padx=10, pady=5)

        tk.Label(frmNumbers, text="Number of criteria:",
                 font=('sans serif', 10, 'bold')).grid(row=2, column=0, padx=10, pady=5, sticky="w")
        self.txtCriteria = tk.Entry(frmNumbers, font=('sans serif', 10, 'bold'), bg='#D2D4CF')
        self.txtCriteria.grid(row=2, column=1, padx=10, pady=5)

        tk.Button(
            frmNumbers, text="           Add           ",
            font=("sans serif", 10, "bold"), command=self.on_btnAdd_click,
            bg="#CDD3C4", fg="black", relief="flat", padx=10, pady=5
        ).grid(row=3, column=1, columnspan=2, padx=10, pady=(0, 5))

    def createInputNamesFrame(self):
        self.frmNames = tk.LabelFrame(
            self.inputFrames, text="Input Names",
            bg="#ECF0F1", padx=10, pady=10, relief='groove', bd=2
        )
        # NOT gridded yet — will appear only after [Add] is clicked

        scrollbar = ttk.Scrollbar(self.frmNames, orient="vertical")
        scrollbar.pack(side="right", fill="y")
        canvas = tk.Canvas(self.frmNames, yscrollcommand=scrollbar.set, height=100)
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.config(command=canvas.yview)
        self.frmInnerNames = ttk.Frame(canvas)
        canvas.create_window((0, 0), window=self.frmInnerNames, anchor="nw")
        self.frmInnerNames.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

    def createButtonsMARCOSFrame(self):
        self.frmButtons = tk.Frame(
            self.inputFrames, bg="#ECF0F1", padx=10, pady=10, relief='groove'
        )
        self.frmButtons.grid(row=0, column=2, padx=10, pady=(0, 5), sticky="nsew")
    # ── Middle frames (identical structure to pyDEMATEL) ──────────────────────

    def createInputValuesAndResaulsFrames(self):
        self.InputValuesAndResaulsFrames = tk.Frame(self.window)
        self.InputValuesAndResaulsFrames.grid(row=3, column=0, padx=10, pady=(0, 5), sticky="nsew")
        self.InputValuesAndResaulsFrames.grid_columnconfigure((0, 1), weight=1)
        self.createInputValuesFrame()
        self.createResultsFrame()

    def createInputValuesFrame(self):
        self.frmValues = tk.LabelFrame(
            self.InputValuesAndResaulsFrames, text="Input Values", height=400, width=400
        )
        self.frmValues.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        self.frmValues.pack_propagate(False)
        self.frmValues.grid_columnconfigure((0, 1), weight=1)

        vScrollbar = ttk.Scrollbar(self.frmValues, orient="vertical")
        vScrollbar.pack(side="right", fill="y")
        hScrollbar = ttk.Scrollbar(self.frmValues, orient="horizontal")
        hScrollbar.pack(side="bottom", fill="x")
        canvas = tk.Canvas(
            self.frmValues,
            yscrollcommand=vScrollbar.set, xscrollcommand=hScrollbar.set, height=100
        )
        canvas.pack(side="left", fill="both", expand=True)
        vScrollbar.config(command=canvas.yview)
        hScrollbar.config(command=canvas.xview)
        self.frmInnerValues = ttk.Frame(canvas)
        canvas.create_window((0, 0), window=self.frmInnerValues, anchor="nw")
        self.frmInnerValues.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

    def createResultsFrame(self):
        self.frmResults = tk.LabelFrame(
            self.InputValuesAndResaulsFrames, text="Results", height=400, width=400
        )
        self.frmResults.grid(row=0, column=1, padx=10, pady=(0, 5), sticky="nsew")
        self.frmResults.grid_columnconfigure((0, 1), weight=1)

        vScrollbar = ttk.Scrollbar(self.frmResults, orient="vertical")
        vScrollbar.pack(side="right", fill="y")
        hScrollbar = ttk.Scrollbar(self.frmResults, orient="horizontal")
        hScrollbar.pack(side="bottom", fill="x")
        canvas = tk.Canvas(
            self.frmResults,
            yscrollcommand=vScrollbar.set, xscrollcommand=hScrollbar.set, height=100
        )
        canvas.pack(side="left", fill="both", expand=True)
        vScrollbar.config(command=canvas.yview)
        hScrollbar.config(command=canvas.xview)
        self.frmInnerResults = ttk.Frame(canvas)
        canvas.create_window((0, 0), window=self.frmInnerResults, anchor="nw")
        self.frmInnerResults.bind(
            "<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

    # ── generate_table – identical to pyDEMATEL ───────────────────────────────

    def generate_table(self, parent_frame, nRows, nCols):
        table_frames = []
        for i in range(nRows + 1):          # +1 for header row
            row_frames = []
            for j in range(nCols + 1):      # +1 for label column
                outer = tk.Frame(
                    parent_frame,
                    highlightbackground="black", highlightcolor="black",
                    highlightthickness=1, bd=0
                )
                outer.grid(row=i, column=j, sticky="nsew")
                inner = ttk.Frame(outer)
                inner.pack(fill="both", expand=True, padx=1, pady=1)
                row_frames.append(inner)
            table_frames.append(row_frames)
        return table_frames

    # ── Name creation (mirrors createExperts / createFactors) ─────────────────

    def createAlternatives(self):
        self.alternativeNames = []
        for i in range(self.num_alternatives):
            tk.Label(
                self.frmInnerNames, text="Alternative " + str(i + 1),
                font=('sans serif', 10, 'bold')
            ).grid(row=1 + i, column=0, padx=10, pady=5, sticky="w")
            e = tk.Entry(self.frmInnerNames, font=('sans serif', 10, 'bold'), bg='#D2D4CF')
            e.insert(0, "A" + str(i + 1))
            e.grid(row=1 + i, column=1, padx=10, pady=5)
            self.alternativeNames.append(e)

    def createCriteria(self):
        self.criteriaNames = []
        for i in range(self.num_criteria):
            tk.Label(
                self.frmInnerNames, text="Criterion " + str(i + 1),
                font=('sans serif', 10, 'bold')
            ).grid(row=1 + i, column=2, padx=10, pady=5, sticky="w")
            e = tk.Entry(self.frmInnerNames, font=('sans serif', 10, 'bold'), bg='#D2D4CF')
            e.insert(0, "C" + str(i + 1))
            e.grid(row=1 + i, column=3, padx=10, pady=5)
            self.criteriaNames.append(e)

    # ── Tabs (mirrors createTabs in pyDEMATEL) ────────────────────────────────

    def createTabs(self):
        tk.Button(
            self.window, text="              Resolve              ",
            command=self.on_btnResolve_click, font=("sans serif", 10, "bold"),
            bg="#CDD3C4", fg="black", relief="flat", padx=10, pady=5
        ).grid(row=4, column=0, columnspan=2, padx=10, pady=(0, 5))

        self.notebook = ttk.Notebook(self.frmInnerValues)
        self.notebook.grid(row=1, column=0, columnspan=5, padx=10, pady=10, sticky="nsew")

        # Single tab: decision matrix  (one tab, no multiple experts)
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Decision Matrix")

        # Table = num_alternatives rows + 2 extra rows (Type & Weight)
        table_frames = self.generate_table(
            frame, self.num_alternatives + 2, self.num_criteria
        )
        self.matrixTab(table_frames)

    # ── Matrix tab (mirrors matrixExpertTab) ──────────────────────────────────

    def matrixTab(self, table_frames):
        self.MatrixEntries = []
        self.typesCombos   = []
        self.weightEntries = []

        # ── Header row (row 0): criteria names
        for j, e in enumerate(self.criteriaNames):
            ttk.Label(table_frames[0][j + 1], text=e.get()).grid(
                row=0, column=0, padx=5, pady=5
            )

        # ── Alternative rows (rows 1 .. num_alternatives)
        for i, alt_entry in enumerate(self.alternativeNames):
            ttk.Label(table_frames[i + 1][0], text=alt_entry.get()).grid(
                row=0, column=0, padx=5, pady=5
            )
            row_entries = []
            for j in range(self.num_criteria):
                if self.fuzzy_mode:
                    # Linguistic combobox  (like pyDEMATEL Fuzzy)
                    widget = ttk.Combobox(
                        table_frames[i + 1][j + 1],
                        values=LINGUISTIC_LABELS,
                        state="readonly", width=13
                    )
                    widget.current(4)   # default: "Medium"
                else:
                    # Numeric entry  (crisp MARCOS)
                    widget = tk.Entry(
                        table_frames[i + 1][j + 1],
                        width=6, font=('sans serif', 9),
                        bg='#D2D4CF', justify='center'
                    )
                widget.grid(row=0, column=0, padx=3, pady=3)
                row_entries.append(widget)
            self.MatrixEntries.append(row_entries)

        # ── Type row
        ttk.Label(table_frames[self.num_alternatives + 1][0], text="Type").grid(
            row=0, column=0, padx=5, pady=5
        )
        for j in range(self.num_criteria):
            combo = ttk.Combobox(
                table_frames[self.num_alternatives + 1][j + 1],
                values=["Benefit", "Cost"], state="readonly", width=7
            )
            combo.current(0)
            combo.grid(row=0, column=0, padx=3, pady=3)
            self.typesCombos.append(combo)

        # ── Weight row
        ttk.Label(table_frames[self.num_alternatives + 2][0], text="Weight").grid(
            row=0, column=0, padx=5, pady=5
        )
        default_w = f"{1 / self.num_criteria:.3f}"
        for j in range(self.num_criteria):
            entry = tk.Entry(
                table_frames[self.num_alternatives + 2][j + 1],
                width=6, font=('sans serif', 9),
                bg='#D2D4CF', justify='center'
            )
            entry.insert(0, default_w)
            entry.grid(row=0, column=0, padx=3, pady=3)
            self.weightEntries.append(entry)

    # ── Fill solver (mirrors fillExperts / fillFactors / fillMatrix) ──────────

    def fillAlternatives(self):
        for e in self.alternativeNames:
            self.solver.addAlternative(e.get())
        self.solver.setNumberOfAlternatives(len(self.solver.alternatives))

    def fillCriteria(self):
        for e in self.criteriaNames:
            self.solver.addCriterion(e.get())
        self.solver.setNumberOfCriteria(len(self.solver.criteria))

    def fillMatrix(self):
        if self.fuzzy_mode:
            matrix = [
                [LINGUISTIC_SCALE[e.get()] for e in row]
                for row in self.MatrixEntries
            ]
        else:
            matrix = [[float(e.get()) for e in row] for row in self.MatrixEntries]
        self.solver.setMatrix(matrix)

    def fillWeightsAndTypes(self):
        types = ['B' if c.get() == 'Benefit' else 'C' for c in self.typesCombos]
        self.solver.setTypes(types)

        if self.fuzzy_mode:
            # Parse fuzzy weight "(l, m, u)" or single float → symmetric TFN
            weights = []
            for e in self.weightEntries:
                raw = e.get().strip()
                if raw.startswith('('):
                    parts = raw.strip('()').split(',')
                    weights.append(tuple(float(p) for p in parts))
                else:
                    v = float(raw)
                    weights.append((v * 0.9, v, v * 1.1))
            self.solver.setWeights(weights)
        else:
            weights = [float(e.get()) for e in self.weightEntries]
            self.solver.setWeights(weights)

    # ── Shared helper: fill a rectangular matrix tab ──────────────────────────

    def _fill_rect_matrix_tab(self, tab_name, matrix, row_labels, col_labels):
        tab_frame = self.tabsIDs.get(tab_name)
        if not tab_frame:
            return
        nR = len(row_labels)
        nC = len(col_labels)
        tf = self.generate_table(tab_frame, nR, nC)

        for j, title in enumerate(col_labels):
            ttk.Label(tf[0][j + 1], text=title).grid(row=0, column=0, padx=5, pady=5)
        for i, title in enumerate(row_labels):
            ttk.Label(tf[i + 1][0], text=title).grid(row=0, column=0, padx=5, pady=5)
        for i in range(nR):
            for j in range(nC):
                ttk.Label(tf[i + 1][j + 1],
                          text=f"{matrix[i, j]:.3f}").grid(row=0, column=0, padx=5, pady=5)

    # ── Fill result tabs (mirrors fillMatrixZ / fillMatrixX / fillMatrixT) ────

    def fillExtendedMatrix(self, tab_name):
        row_labels = ['AAI'] + [e.get() for e in self.alternativeNames] + ['AI']
        col_labels = [e.get() for e in self.criteriaNames]
        self._fill_rect_matrix_tab(tab_name, self.solver.extended_matrix, row_labels, col_labels)

    def fillNormalizedMatrix(self, tab_name):
        row_labels = ['AAI'] + [e.get() for e in self.alternativeNames] + ['AI']
        col_labels = [e.get() for e in self.criteriaNames]
        self._fill_rect_matrix_tab(tab_name, self.solver.normalized_matrix, row_labels, col_labels)

    def fillWeightedMatrix(self, tab_name):
        row_labels = ['AAI'] + [e.get() for e in self.alternativeNames] + ['AI']
        col_labels = [e.get() for e in self.criteriaNames]
        self._fill_rect_matrix_tab(tab_name, self.solver.weighted_matrix, row_labels, col_labels)

    def fillResultsSummary(self, tab_name):
        """Mirrors fillMatrixIRM – shows Si, Ki-, Ki+, f(K-), f(K+), f(Ki), Rank."""
        indicators = ["Si", "Ki-", "Ki+", "f(K-)", "f(K+)", "f(Ki)", "Rank"]
        tab_frame  = self.tabsIDs.get(tab_name)
        if not tab_frame:
            return

        n  = self.num_alternatives
        tf = self.generate_table(tab_frame, n, len(indicators))

        # Headers
        for j, ind in enumerate(indicators):
            ttk.Label(tf[0][j + 1], text=ind).grid(row=0, column=0, padx=5, pady=5)
        # Alternative labels
        for i, e in enumerate(self.alternativeNames):
            ttk.Label(tf[i + 1][0], text=e.get()).grid(row=0, column=0, padx=5, pady=5)

        # Values
        for i in range(n):
            row_vals = [
                f"{self.solver.Si[i]:.3f}",
                f"{self.solver.Ki_minus[i]:.3f}",
                f"{self.solver.Ki_plus[i]:.3f}",
                f"{self.solver.f_Ki_minus[i]:.3f}",
                f"{self.solver.f_Ki_plus[i]:.3f}",
                f"{self.solver.f_Ki[i]:.3f}",
                str(self.solver.ranks[i]),
            ]
            for j, val in enumerate(row_vals):
                ttk.Label(tf[i + 1][j + 1], text=val).grid(row=0, column=0, padx=5, pady=5)

    def drawRankingChart(self, tab_name):
        """Mirrors drawCurve – embeds matplotlib chart in the tab."""
        tab_frame = self.tabsIDs.get(tab_name)
        if tab_frame:
            fig = self.solver.drawRankingChart()
            canvas = FigureCanvasTkAgg(fig, master=tab_frame)
            canvas.draw()
            widget = canvas.get_tk_widget()
            widget.pack(fill=tk.BOTH, expand=True)
            widget.config(width=350, height=450)

    # ── Result tabs (mirrors createResultTabs) ────────────────────────────────

    def createResultTabs(self):
        self.notebookResult = ttk.Notebook(self.frmInnerResults)

        if self.fuzzy_mode:
            result_tab_titles = [
                "Ranking Chart",
                "Results Summary",
                "Extended Fuzzy Matrix",
                "Normalized Fuzzy Matrix",
                "Weighted Fuzzy Matrix",
            ]
        else:
            result_tab_titles = [
                "Ranking Chart",
                "Results Summary",
                "Extended Matrix",
                "Normalized Matrix",
                "Weighted Matrix",
            ]

        nb = len(result_tab_titles)
        self.notebookResult.grid(
            row=1, column=0, columnspan=nb, padx=10, pady=10, sticky="nsew"
        )

        self.tabsIDs = {}
        for title in result_tab_titles:
            frame = ttk.Frame(self.notebookResult)
            self.notebookResult.add(frame, text=title)
            self.tabsIDs[title] = frame

        if self.fuzzy_mode:
            self.fillFuzzyResultsSummary("Results Summary")
            self.fillFuzzyMatrix("Extended Fuzzy Matrix",   self.solver.extended_matrix)
            self.fillFuzzyMatrix("Normalized Fuzzy Matrix", self.solver.normalized_matrix)
            self.fillFuzzyMatrix("Weighted Fuzzy Matrix",   self.solver.weighted_matrix)
        else:
            self.fillResultsSummary("Results Summary")
            self.fillExtendedMatrix("Extended Matrix")
            self.fillNormalizedMatrix("Normalized Matrix")
            self.fillWeightedMatrix("Weighted Matrix")

        self.drawRankingChart("Ranking Chart")

        tk.Button(
            self.window, text="   Export Results   ",
            command=self.on_btnExport_click, font=("sans serif", 10, "bold"),
            bg="#CDD3C4", fg="black", relief="flat", padx=10, pady=5
        ).grid(row=5, column=0, columnspan=2, padx=10, pady=(0, 5))

    # ── Button callbacks (mirrors pyDEMATEL callbacks) ────────────────────────

    def fillFuzzyResultsSummary(self, tab_name):
        """Results table for Fuzzy MARCOS — shows TFN + defuzzified score."""
        indicators = ["Si (l,m,u)", "Ki- (l,m,u)", "Ki+ (l,m,u)",
                      "f(Ki) (l,m,u)", "D(f(Ki))", "Rank"]
        tab_frame = self.tabsIDs.get(tab_name)
        if not tab_frame:
            return
        n  = self.num_alternatives
        tf = self.generate_table(tab_frame, n, len(indicators))

        for j, ind in enumerate(indicators):
            ttk.Label(tf[0][j + 1], text=ind).grid(row=0, column=0, padx=5, pady=5)
        for i, e in enumerate(self.alternativeNames):
            ttk.Label(tf[i + 1][0], text=e.get()).grid(row=0, column=0, padx=5, pady=5)

        def fmt(arr):
            return f"({arr[0]:.3f},{arr[1]:.3f},{arr[2]:.3f})"

        for i in range(n):
            row_vals = [
                fmt(self.solver.Si_fuzzy[i]),
                fmt(self.solver.Ki_minus_fuzzy[i]),
                fmt(self.solver.Ki_plus_fuzzy[i]),
                fmt(self.solver.f_Ki_fuzzy[i]),
                f"{self.solver.D[i]:.3f}",
                str(self.solver.ranks[i]),
            ]
            for j, val in enumerate(row_vals):
                ttk.Label(tf[i + 1][j + 1], text=val).grid(
                    row=0, column=0, padx=5, pady=5
                )

    def fillFuzzyMatrix(self, tab_name, matrix):
        """Generic fuzzy matrix tab — shows (l, m, u) per cell."""
        tab_frame = self.tabsIDs.get(tab_name)
        if not tab_frame:
            return
        ext_labels = ['AAI'] + [e.get() for e in self.alternativeNames] + ['AI']
        col_labels  = [e.get() for e in self.criteriaNames]
        nR = len(ext_labels)
        nC = len(col_labels)
        tf = self.generate_table(tab_frame, nR, nC)

        for j, title in enumerate(col_labels):
            ttk.Label(tf[0][j + 1], text=title).grid(row=0, column=0, padx=5, pady=5)
        for i, title in enumerate(ext_labels):
            ttk.Label(tf[i + 1][0], text=title).grid(row=0, column=0, padx=5, pady=5)
        for i in range(nR):
            for j in range(nC):
                val = matrix[i, j]
                text = f"({val[0]:.3f},{val[1]:.3f},{val[2]:.3f})"
                ttk.Label(tf[i + 1][j + 1], text=text).grid(
                    row=0, column=0, padx=5, pady=5
                )

    def on_btnExport_click(self):
        folder_path = filedialog.askdirectory()
        if folder_path:
            self.solver.savexl(folder_path)
            filename = "FuzzyMARCOSAnalysis.xlsx" if self.fuzzy_mode else "MARCOSAnalysis.xlsx"
            tk.Label(
                self.window,
                text="Your file has been saved at: " + folder_path + "/" + filename,
                font=('Helvetica', 12, 'bold'), fg='#2E4053'
            ).grid(row=6, column=0, columnspan=4, padx=10, pady=(0, 5))

    def on_btnAdd_click(self):
        self.num_alternatives = int(self.txtAlternatives.get())
        self.num_criteria     = int(self.txtCriteria.get())
        # Show Input Names frame now that Add was clicked
        self.frmNames.grid(row=0, column=1, padx=10, pady=(0, 5), sticky="nsew")
        self.createAlternatives()
        self.createCriteria()

        # ── 2 buttons like pyDEMATEL ──────────────────────────────────────────
        tk.Button(
            self.frmButtons, text="   MARCOS Solver   ",
            command=self.on_btnGenerate_click, font=("sans serif", 10, "bold"),
            bg="#CDD3C4", fg="black", relief="flat", padx=10, pady=5
        ).grid(row=0, column=0, columnspan=2, padx=10, pady=(0, 5))

        tk.Button(
            self.frmButtons, text=" Fuzzy MARCOS Solver ",
            command=self.on_btnFuzzyGenerate_click, font=("sans serif", 10, "bold"),
            bg="#CDD3C4", fg="black", relief="flat", padx=10, pady=5
        ).grid(row=1, column=0, columnspan=2, padx=10, pady=(0, 5))

    def on_btnGenerate_click(self):
        self.fuzzy_mode = False
        self.solver = MARCOSSolver()
        self.createInputValuesAndResaulsFrames()
        self.createTabs()

    def on_btnFuzzyGenerate_click(self):
        self.fuzzy_mode = True
        self.solver = FuzzyMARCOSSolver()
        self.createInputValuesAndResaulsFrames()
        self.createTabs()

    def on_btnResolve_click(self):
        if self.fuzzy_mode:
            self.solver = FuzzyMARCOSSolver()
        else:
            self.solver = MARCOSSolver()

        self.fillAlternatives()
        self.fillCriteria()
        self.fillMatrix()
        self.fillWeightsAndTypes()

        if self.fuzzy_mode:
            self.solver.step1(); self.solver.step2(); self.solver.step3()
            self.solver.step4(); self.solver.step5(); self.solver.step6()
            self.solver.step7(); self.solver.step8(); self.solver.step9()
        else:
            self.solver.step1(); self.solver.step2(); self.solver.step3()
            self.solver.step4(); self.solver.step5(); self.solver.step6()
            self.solver.step7()

        self.createResultTabs()


# ── Entry point ───────────────────────────────────────────────────────────────

def main():
    app = MARCOSWindow()
    app.window.mainloop()


if __name__ == '__main__':
    main()
