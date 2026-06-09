from setuptools import setup, find_packages

setup(
    name='pyMARCOS',
    version='1.0.0',
    packages=find_packages(),
    install_requires=[
        'numpy',
        'matplotlib',
        'openpyxl',
    ],
    author='pyMARCOS contributors',
    description=(
        'A Python/Tkinter implementation of the MARCOS multi-criteria '
        'decision-making method (Measurement Alternatives and Ranking '
        'according to COmpromise Solution).'
    ),
    python_requires='>=3.7',
)
