# RIMC-empirical-validation-of-Quadratic-Metabolic-Signature
Empirical validation pipeline for Ontological Field Theory (OFT), confirming the quadratic scaling law between topological holonomy (EEG) and metabolic entropy production (fNIRS) during anesthesia.
# RIMC: Empirical Validation of the Quadratic Metabolic Signature

Empirical validation pipeline for Ontological Field Theory (OFT), confirming the quadratic scaling law between topological holonomy (EEG) and metabolic entropy production (fNIRS) during anesthesia.

## Overview
This code empirically tests **Theorem 26** of the OFT framework, which derives a strict thermodynamic coupling between macroscopic metabolic entropy production ($\dot{\Sigma}_{prod}$) and the geometric maintenance of the topological boundary ($\mathcal{H}_{onto}$).

> **Theorem 26 Prediction:** $\dot{\Sigma}_{prod} \propto |\mathcal{H}_{onto}|^2$

By processing simultaneous EEG and fNIRS recordings from a clinical cohort of 9 human subjects (OpenNeuro `ds004541`), the script extracts continuous physical proxies for both values and plots their collapse during the loss of consciousness, demonstrating a clear data-driven correlation.

## Installation & Usage

**1. Install Dependencies:**
```bash
pip install mne mne-nirs openneuro-py numpy scipy pandas matplotlib seaborn
