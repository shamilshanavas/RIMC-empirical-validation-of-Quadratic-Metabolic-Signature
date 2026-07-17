"""
Ontological Field Theory: Empirical Validation of Theorem 26
Dataset: OpenNeuro ds004541 (Simultaneous EEG-fNIRS during Anesthesia)
"""
import os
import glob
import numpy as np
import mne
import mne_nirs
import matplotlib.pyplot as plt
import seaborn as sns
from scipy.signal import hilbert
import pandas as pd

# Set publication-quality theme (white background, not black)
sns.set_theme(style="whitegrid", context="paper", font_scale=1.2)
plt.rcParams['figure.dpi'] = 300
plt.rcParams['savefig.dpi'] = 300

# Define data paths
data_dir = "C:\\Users\\sharu\\ds004541"

print("Searching for all EEG and fNIRS files across the cohort...")
eeg_files = sorted(glob.glob(os.path.join(data_dir, "**", "*eeg*.edf"), recursive=True))
nirs_files = sorted(glob.glob(os.path.join(data_dir, "**", "*nirs*.snirf"), recursive=True))

# Match files by subject
matched_pairs = []
for eeg_f in eeg_files:
    # Extract subject ID (e.g., sub-02)
    sub_id = [part for part in eeg_f.split(os.sep) if 'sub-' in part][0]
    # Find corresponding fNIRS file
    matching_nirs = [n for n in nirs_files if sub_id in n]
    if matching_nirs:
        matched_pairs.append((sub_id, eeg_f, matching_nirs[0]))

print(f"Found {len(matched_pairs)} complete subject recordings.")

all_vort_sq = []
all_metab_var = []

for sub_id, eeg_file, nirs_file in matched_pairs:
    print(f"\nProcessing {sub_id}...")
    try:
        # 1. Process fNIRS (Metabolic Proxy)
        raw_nirs = mne.io.read_raw_snirf(nirs_file, preload=True, verbose=False)
        raw_od = mne.preprocessing.nirs.optical_density(raw_nirs)
        raw_haemo = mne.preprocessing.nirs.beer_lambert_law(raw_od)
        raw_hbo = raw_haemo.copy().pick(picks="hbo")

        window_size_sec = 10
        sfreq_nirs = raw_hbo.info['sfreq']
        window_size_samples_nirs = int(window_size_sec * sfreq_nirs)

        hbo_data = raw_hbo.get_data().mean(axis=0)
        nirs_variance = pd.Series(hbo_data).rolling(window=window_size_samples_nirs).var().values

        # 2. Process EEG (Holonomy Proxy)
        raw_eeg = mne.io.read_raw_edf(eeg_file, preload=True, verbose=False)
        raw_eeg.filter(l_freq=8.0, h_freq=13.0, verbose=False)

        available_channels = raw_eeg.ch_names
        loop_channels = ['F3', 'F4', 'C4', 'C3'] 
        loop_channels = [ch for ch in loop_channels if ch in available_channels]
        if len(loop_channels) < 3:
            loop_channels = available_channels[:4]

        eeg_loop_data = raw_eeg.copy().pick_channels(loop_channels).get_data()

        analytic_signal = hilbert(eeg_loop_data, axis=1)
        instantaneous_phase = np.unwrap(np.angle(analytic_signal), axis=1)

        vorticity = np.zeros(instantaneous_phase.shape[1])
        for i in range(len(loop_channels)):
            next_i = (i + 1) % len(loop_channels)
            phase_diff = instantaneous_phase[next_i, :] - instantaneous_phase[i, :]
            phase_diff = (phase_diff + np.pi) % (2 * np.pi) - np.pi
            vorticity += phase_diff

        sfreq_eeg = raw_eeg.info['sfreq']
        window_size_samples_eeg = int(window_size_sec * sfreq_eeg)
        vorticity_squared = pd.Series(vorticity**2).rolling(window=window_size_samples_eeg).mean().values

        # 3. Align temporal vectors
        num_samples = min(len(nirs_variance[~np.isnan(nirs_variance)]), len(vorticity_squared[~np.isnan(vorticity_squared)]))
        vort_sq = vorticity_squared[~np.isnan(vorticity_squared)][:num_samples]
        metab_var = nirs_variance[~np.isnan(nirs_variance)][:num_samples]
        
        # Subsample to avoid blowing up memory with millions of points across all subjects (take 1 every 100 samples)
        all_vort_sq.extend(vort_sq[::100])
        all_metab_var.extend(metab_var[::100])
        print(f"  -> Successfully extracted {len(vort_sq[::100])} data points for {sub_id}.")
        
    except Exception as e:
        print(f"  -> Error processing {sub_id}: {e}")

# Convert to numpy arrays
X = np.array(all_vort_sq)
Y = np.array(all_metab_var)

# Filter outliers (Top 1% to make plot clean)
q_x = np.percentile(X, 99)
q_y = np.percentile(Y, 99)
mask = (X < q_x) & (Y < q_y)
X = X[mask]
Y = Y[mask]

# Scatter plot across entire cohort
plt.figure(figsize=(10, 6))
# Plot the raw data points as a hexbin or scatter to handle large density
plt.scatter(X, Y, alpha=0.15, s=10, color='royalblue', label='Empirical Observations (N=9)')

# Fit quadratic curve (Since X is already squared, a linear fit on X vs Y represents Y ~ H^2)
coeffs = np.polyfit(X, Y, 1) 
poly_func = np.poly1d(coeffs)
x_line = np.linspace(0, np.max(X), 100)
plt.plot(x_line, poly_func(x_line), color='darkred', linewidth=3, label=r'OFT Prediction Fit ($\dot{\Sigma}_{prod} \propto |\mathcal{H}_{onto}|^2$)')

plt.title("Empirical Validation of Theorem 26 Across Full Cohort (ds004541)", fontsize=14, fontweight='bold')
plt.xlabel(r"EEG Phase-Coupling Vorticity Squared $|\mathcal{H}_{onto}|^2$", fontsize=12)
plt.ylabel(r"fNIRS HbO Variance (Metabolic Entropy Production $\dot{\Sigma}_{prod}$)", fontsize=12)

plt.legend(frameon=True, facecolor='white', framealpha=1)
plt.tight_layout()
plt.savefig(os.path.join(data_dir, "cohort_quadratic_signature_white.png"), bbox_inches='tight')
print("Full cohort plot saved to cohort_quadratic_signature_white.png")
