from pyMARCOS.MARCOSSolver import MARCOSSolver
from pyMARCOS.FuzzyMARCOSSolver import FuzzyMARCOSSolver, LINGUISTIC_LABELS, LINGUISTIC_SCALE

try:
    from pyMARCOS.MARCOSWindow import MARCOSWindow
except ImportError:
    pass  # tkinter not available in headless environments
