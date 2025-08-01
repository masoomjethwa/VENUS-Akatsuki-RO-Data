#!/usr/bin/env python3

# @author: codernumber1
# coding assistant: 94821 # This number is randomly generated

"""
This script performs advanced statistical analysis and visualization
on the combined Akatsuki Alpha Egress (AE) and Alpha Ingress (AI)
radio occultation data. It loads data from 'akatsuki_ae_data_combined.csv'
and 'akatsuki_ai_data_combined.csv' (if available), combines them,
and generates various scientific plots, saving them to a 'plots_and_data' subdirectory.

pip install pandas matplotlib seaborn scikit-learn scipy
"""

import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os
import random
import numpy as np
from scipy.interpolate import interp1d
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from sklearn.manifold import TSNE # For t-SNE embedding


def create_plots_and_data_folder():
    """Creates a subdirectory to save plots and associated data."""
    folder_name = "plots_and_data"
    if not os.path.exists(folder_name):
        os.makedirs(folder_name)
        print(f"Created directory: {folder_name}")
    else:
        print(f"Directory already exists: {folder_name}")
    return folder_name

def get_plot_filename(output_folder: str, plot_num: int, plot_name: str, suffix: str = "") -> str:
    """Helper to generate consistent plot filenames."""
    clean_name = plot_name.lower().replace(' ', '_').replace('-', '_').replace('/', '_').replace('.', '')
    return os.path.join(output_folder, f"{plot_num:02d}_{clean_name}{suffix}.png")

def get_data_filename(output_folder: str, plot_num: int, data_name: str, suffix: str = "") -> str:
    """Helper to generate consistent data CSV filenames."""
    clean_name = data_name.lower().replace(' ', '_').replace('-', '_').replace('/', '_').replace('.', '')
    return os.path.join(output_folder, f"{plot_num:02d}_{clean_name}{suffix}.csv")


# --- Plotting Functions ---

def plot_ridgeline_temperature_profiles(df: pd.DataFrame, output_folder: str, plot_num: int):
    """
    1. Ridgeline Plot: Shows stacked temperature profiles vs radius, visualizing structure across multiple occultations.
    Plots multiple temperature profiles with an offset in radius to give a similar visual, differentiating AI/AE.
    """
    print(f"\nGenerating Plot {plot_num:02d}: Ridgeline-like Temperature Profiles (AI & AE)")

    # Select a reasonable number of unique files to avoid overcrowding the plot
    unique_files_ae = df[df['Data_Type'] == 'AE']['FILE_SOURCE'].unique()
    unique_files_ai = df[df['Data_Type'] == 'AI']['FILE_SOURCE'].unique()

    selected_ae_files = np.random.choice(unique_files_ae, min(len(unique_files_ae), 8), replace=False)
    selected_ai_files = np.random.choice(unique_files_ai, min(len(unique_files_ai), 8), replace=False)
    
    all_selected_files = sorted(list(selected_ae_files) + list(selected_ai_files))

    if len(all_selected_files) < 2:
        print("  - Not enough unique profiles to generate ridgeline-like plot. Skipping.")
        return

    plt.figure(figsize=(12, 10))
    
    # Determine an offset for visual separation based on radius range
    min_radius = df['RADIUS'].min()
    max_radius = df['RADIUS'].max()
    radius_range = max_radius - min_radius
    offset_factor = 0.05 # Adjust as needed for visual clarity
    offset = radius_range * offset_factor

    for i, file_source in enumerate(all_selected_files):
        data_type = 'AE' if '_ae_' in file_source else 'AI'
        subset_df = df[(df['FILE_SOURCE'] == file_source) & (df['Data_Type'] == data_type)].dropna(subset=['RADIUS', 'TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)'])
        
        if not subset_df.empty:
            color = 'red' if data_type == 'AE' else 'blue'
            linestyle = '-' if data_type == 'AE' else '--'
            plt.plot(subset_df['TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)'], subset_df['RADIUS'] + i * offset, 
                     color=color, linestyle=linestyle, alpha=0.8,
                     label=f"{data_type}: {file_source.replace('.tab', '')}")
    
    plt.xlabel('Temperature (K)', fontsize=12)
    plt.ylabel('Radius (km) + Offset', fontsize=12)
    plt.title('Temperature Profiles (Offset for Clarity) - Akatsuki AI & AE', fontsize=14)
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.legend(title='Occultation Event', bbox_to_anchor=(1.05, 1), loc='upper left', fontsize='small')
    plt.tight_layout()

    plot_filename = get_plot_filename(output_folder, plot_num, "ridgeline_temperature_profiles")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")

def plot_vertical_gradient_heatmap(df: pd.DataFrame, output_folder: str, plot_num: int, parameter: str, param_label: str, data_type: str):
    """
    2. dT/dz Heatmap (Gradient Map) / dN/dz Heatmap.
    Calculates gradients and plots them as a heatmap across radius and occultation events.
    """
    print(f"\nGenerating Plot {plot_num:02d}: Vertical Gradient Heatmap (d{param_label}/dR for {data_type} data)")

    target_df = df[df['Data_Type'] == data_type].dropna(subset=['RADIUS', parameter])

    if target_df.empty:
        print(f"  - Insufficient {data_type} data for parameter '{parameter}' to calculate gradients. Skipping.")
        return

    min_radius = target_df['RADIUS'].min()
    max_radius = target_df['RADIUS'].max()
    radius_grid = np.arange(np.floor(min_radius), np.ceil(max_radius) + 0.1, 0.1)

    gradient_data = {}
    
    for file_source in target_df['FILE_SOURCE'].unique():
        subset_df = target_df[target_df['FILE_SOURCE'] == file_source].sort_values(by='RADIUS')
        
        if len(subset_df) < 2:
            continue

        try:
            f_param = interp1d(subset_df['RADIUS'], subset_df[parameter], 
                               kind='linear', fill_value=np.nan, bounds_error=False)
            interpolated_param = f_param(radius_grid)
            
            d_param_dr = np.gradient(interpolated_param, radius_grid)
            gradient_data[file_source.replace('.tab', '')] = d_param_dr
        except ValueError as ve:
            print(f"  - Skipping {file_source} for {parameter} gradient plot due to interpolation error: {ve}")
            continue

    if not gradient_data:
        print(f"  - No valid profiles to calculate and plot {parameter} gradients. Skipping heatmap.")
        return

    gradient_df = pd.DataFrame(gradient_data, index=radius_grid)
    gradient_df = gradient_df.dropna(axis=0, how='all')

    if gradient_df.empty:
        print(f"  - Gradient DataFrame for {parameter} is empty after processing. Skipping heatmap.")
        return

    plt.figure(figsize=(16, 10))
    sns.heatmap(gradient_df.T, cmap='coolwarm', center=0, cbar_kws={'label': f'd{param_label}/dR'})
    plt.xlabel('Radius (km)', fontsize=12)
    plt.ylabel(f'Occultation Event ({data_type})', fontsize=12)
    plt.title(f'Vertical {param_label} Gradient (d{param_label}/dR) Heatmap Across Akatsuki {data_type} Occultations', fontsize=14)
    plt.tight_layout()
    
    plot_filename = get_plot_filename(output_folder, plot_num, f"vertical_{param_label}_gradient_heatmap", suffix=f"_{data_type.lower()}")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")

    csv_filename = get_data_filename(output_folder, plot_num, f"{param_label}_gradients", suffix=f"_{data_type.lower()}")
    gradient_df.to_csv(csv_filename)
    print(f"  - Saved {param_label} gradient data to {csv_filename}")


def plot_correlation_heatmap(df: pd.DataFrame, output_folder: str, plot_num: int):
    """
    3. Correlation Matrix: Shows pairwise correlation of temp, pressure, density, etc.
    """
    print(f"\nGenerating Plot {plot_num:02d}: Correlation Heatmap (Combined Data)")

    # Select relevant numerical columns for correlation analysis using their exact names
    numeric_cols_for_corr = [
        'RADIUS', 'LATITUDE', 'LONGITUDE',
        'TEMPERATURE (LOWER TEMPERATURE AT BOUNDARY)',
        'TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)',
        'TEMPERATURE (HIGHER TEMPERATURE AT BOUNDARY)',
        'PRESSURE (LOWER TEMPERATURE AT BOUNDARY)',
        'PRESSURE (MEDIUM TEMPERATURE AT BOUNDARY)',
        'PRESSURE (HIGHER TEMPERATURE AT BOUNDARY)',
        'NUMBER_DENSITY',
        'SOLAR_ZENITH_ANGLE', 'LOCAL_SOLAR_TIME'
    ]
    
    # Add other potential numeric columns if they exist and have data
    additional_numeric_cols = ['BENDING_ANGLE', 'REFRACTIVITY', 'ELECTRON_DENSITY', 'ABSORPTION', 'NUMBER_DENSITY_H2SO4']
    for col in additional_numeric_cols:
        if col in df.columns:
            numeric_cols_for_corr.append(col)

    # Filter for columns that actually exist in the DataFrame and are numeric
    # Also, ensure they have non-null values to calculate meaningful correlations
    available_numeric_cols = [
        col for col in numeric_cols_for_corr
        if col in df.columns and pd.api.types.is_numeric_dtype(df[col]) and df[col].count() > 1
    ]

    if not available_numeric_cols:
        print("  - No suitable numeric columns found for correlation heatmap (or all are NaN). Skipping.")
        return

    correlation_matrix = df[available_numeric_cols].corr()

    plt.figure(figsize=(16, 14)) # Adjusted size for potentially more labels
    sns.heatmap(correlation_matrix, annot=True, cmap='coolwarm', fmt=".2f", linewidths=.5, annot_kws={"size": 8})
    plt.title('Correlation Heatmap of Atmospheric Parameters (Combined AI & AE Data)', fontsize=14)
    plt.xticks(rotation=45, ha='right', fontsize=10)
    plt.yticks(rotation=0, fontsize=10)
    plt.tight_layout()
    
    plot_filename = get_plot_filename(output_folder, plot_num, "correlation_heatmap")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")

    csv_filename = get_data_filename(output_folder, plot_num, "correlation_matrix")
    correlation_matrix.to_csv(csv_filename)
    print(f"  - Saved correlation matrix data to {csv_filename}")

def plot_dual_profile_panel(df: pd.DataFrame, output_folder: str, plot_num: int):
    """
    4. Dual Profile Panel: Side-by-side line plots for AI and AE (Temp/Pressure/Density).
    Selects a representative AE and AI profile (e.g., closest in time or just first available)
    and plots them side-by-side.
    """
    print(f"\nGenerating Plot {plot_num:02d}: Dual Profile Panel (AI vs AE)")

    # Find a representative AE and AI file
    ae_file = df[df['Data_Type'] == 'AE']['FILE_SOURCE'].unique()[0] if not df[df['Data_Type'] == 'AE']['FILE_SOURCE'].empty else None
    ai_file = df[df['Data_Type'] == 'AI']['FILE_SOURCE'].unique()[0] if not df[df['Data_Type'] == 'AI']['FILE_SOURCE'].empty else None

    if not ae_file or not ai_file:
        print("  - Could not find representative AE or AI file for dual profile panel. Skipping.")
        return

    df_ae_profile = df[(df['FILE_SOURCE'] == ae_file) & (df['Data_Type'] == 'AE')].dropna(subset=[
        'RADIUS', 'TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)',
        'PRESSURE (MEDIUM TEMPERATURE AT BOUNDARY)', 'NUMBER_DENSITY'
    ]).sort_values(by='RADIUS')

    df_ai_profile = df[(df['FILE_SOURCE'] == ai_file) & (df['Data_Type'] == 'AI')].dropna(subset=[
        'RADIUS', 'TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)',
        'PRESSURE (MEDIUM TEMPERATURE AT BOUNDARY)', 'NUMBER_DENSITY'
    ]).sort_values(by='RADIUS')

    if df_ae_profile.empty or df_ai_profile.empty:
        print("  - Representative AE or AI profile is empty after cleaning. Skipping dual profile panel.")
        return

    fig, axes = plt.subplots(1, 2, figsize=(14, 7), sharey=True)
    fig.suptitle(f'Comparison of Atmospheric Profiles: {ae_file.replace(".tab", "")} (AE) vs {ai_file.replace(".tab", "")} (AI)', fontsize=16)

    # Plot for AE
    axes[0].plot(df_ae_profile['TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)'], df_ae_profile['RADIUS'], color='red', label='Temperature')
    axes[0].plot(df_ae_profile['PRESSURE (MEDIUM TEMPERATURE AT BOUNDARY)'], df_ae_profile['RADIUS'], color='blue', label='Pressure (log)')
    axes[0].plot(df_ae_profile['NUMBER_DENSITY'], df_ae_profile['RADIUS'], color='green', label='Number Density (log)')
    axes[0].set_xlabel('Value', fontsize=12)
    axes[0].set_ylabel('Radius (km)', fontsize=12)
    axes[0].set_title(f'AE Profile ({ae_file.replace(".tab", "")})')
    axes[0].set_xscale('log') # Use log scale for pressure/density for better visualization
    axes[0].grid(True, linestyle='--', alpha=0.7)
    axes[0].legend()

    # Plot for AI
    axes[1].plot(df_ai_profile['TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)'], df_ai_profile['RADIUS'], color='red', label='Temperature')
    axes[1].plot(df_ai_profile['PRESSURE (MEDIUM TEMPERATURE AT BOUNDARY)'], df_ai_profile['RADIUS'], color='blue', label='Pressure (log)')
    axes[1].plot(df_ai_profile['NUMBER_DENSITY'], df_ai_profile['RADIUS'], color='green', label='Number Density (log)')
    axes[1].set_xlabel('Value', fontsize=12)
    axes[1].set_title(f'AI Profile ({ai_file.replace(".tab", "")})')
    axes[1].set_xscale('log')
    axes[1].grid(True, linestyle='--', alpha=0.7)
    axes[1].legend()

    plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    plot_filename = get_plot_filename(output_folder, plot_num, "dual_profile_panel")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")

def plot_ai_ae_difference_profile(df: pd.DataFrame, output_folder: str, plot_num: int):
    """
    5. AI–AE Difference Profile: Subtract AI from AE to highlight atmospheric asymmetries.
    Compares average profiles across a common radius grid.
    """
    print(f"\nGenerating Plot {plot_num:02d}: AI-AE Difference Profile (Average)")

    df_ae = df[df['Data_Type'] == 'AE'].dropna(subset=['RADIUS', 'TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)', 'PRESSURE (MEDIUM TEMPERATURE AT BOUNDARY)', 'NUMBER_DENSITY'])
    df_ai = df[df['Data_Type'] == 'AI'].dropna(subset=['RADIUS', 'TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)', 'PRESSURE (MEDIUM TEMPERATURE AT BOUNDARY)', 'NUMBER_DENSITY'])

    if df_ae.empty or df_ai.empty:
        print("  - Insufficient AI or AE data to compute difference profiles. Skipping.")
        return

    # Define a common radius grid for interpolation
    min_rad = max(df_ae['RADIUS'].min(), df_ai['RADIUS'].min())
    max_rad = min(df_ae['RADIUS'].max(), df_ai['RADIUS'].max())
    radius_grid = np.arange(min_rad, max_rad, 0.1)

    if len(radius_grid) < 2:
        print("  - Common radius range too small for interpolation. Skipping difference plot.")
        return

    # Interpolate average AE and AI profiles to the common radius grid
    avg_ae_temp = df_ae.groupby('RADIUS')['TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)'].mean().reset_index()
    avg_ai_temp = df_ai.groupby('RADIUS')['TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)'].mean().reset_index()
    
    f_ae_temp = interp1d(avg_ae_temp['RADIUS'], avg_ae_temp['TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)'], kind='linear', fill_value=np.nan, bounds_error=False)
    f_ai_temp = interp1d(avg_ai_temp['RADIUS'], avg_ai_temp['TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)'], kind='linear', fill_value=np.nan, bounds_error=False)

    interp_ae_temp = f_ae_temp(radius_grid)
    interp_ai_temp = f_ai_temp(radius_grid)

    temp_diff = interp_ae_temp - interp_ai_temp

    plt.figure(figsize=(8, 10))
    plt.plot(temp_diff, radius_grid, color='purple', linewidth=2)
    plt.axvline(0, color='gray', linestyle='--', alpha=0.7) # Zero difference line
    plt.xlabel('Temperature Difference (AE - AI) (K)', fontsize=12)
    plt.ylabel('Radius (km)', fontsize=12)
    plt.title('Average Temperature Difference (AE - AI) Profile', fontsize=14)
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.tight_layout()

    plot_filename = get_plot_filename(output_folder, plot_num, "ai_ae_temp_difference")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")

    diff_df = pd.DataFrame({'Radius_km': radius_grid, 'Temperature_Difference_K': temp_diff})
    csv_filename = get_data_filename(output_folder, plot_num, "ai_ae_temp_difference")
    diff_df.to_csv(csv_filename, index=False)
    print(f"  - Saved difference data to {csv_filename}")

def plot_joint_distribution(df: pd.DataFrame, output_folder: str, plot_num: int, data_type: str = 'AE'):
    """
    7. Joint Distribution (Hexbin / KDE): 2D density plots (e.g., Temp vs Pressure).
    Captures variable clustering patterns, visualizes AI/AE spread in value space.
    """
    print(f"\nGenerating Plot {plot_num:02d}: Joint Distribution (Temp vs Pressure for {data_type} data)")

    plot_df = df[df['Data_Type'] == data_type].dropna(subset=['TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)', 'PRESSURE (MEDIUM TEMPERATURE AT BOUNDARY)'])

    if plot_df.empty:
        print(f"  - Insufficient {data_type} data for joint distribution plot. Skipping.")
        return

    # Using jointplot for scatter plot with marginal histograms/KDEs
    g = sns.jointplot(
        x='PRESSURE (MEDIUM TEMPERATURE AT BOUNDARY)',
        y='TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)',
        data=plot_df,
        kind='hex', # Hexbin for density
        cmap='viridis',
        height=8,
        marginal_kws=dict(bins=50, kde=True)
    )
    g.set_axis_labels("Pressure (Pa)", "Temperature (K)", fontsize=12)
    g.ax_joint.set_xscale('log') # Pressure on log scale
    g.fig.suptitle(f'Temperature vs. Pressure Joint Distribution ({data_type} Data)', y=1.02, fontsize=14)
    
    plot_filename = get_plot_filename(output_folder, plot_num, "joint_distribution_temp_pressure", suffix=f"_{data_type.lower()}")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")

def plot_tsne_embedding(df: pd.DataFrame, output_folder: str, plot_num: int):
    """
    9. t-SNE Embedding: Projects high-dim profiles into 2D, captures nonlinear similarities.
    Differentiates AI vs AE in latent space.
    """
    print(f"\nGenerating Plot {plot_num:02d}: t-SNE Embedding")

    # Select numerical columns for t-SNE. Drop rows with any NaN in these columns.
    tsne_cols = [
        'RADIUS', 'LATITUDE', 'LONGITUDE',
        'TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)',
        'PRESSURE (MEDIUM TEMPERATURE AT BOUNDARY)',
        'NUMBER_DENSITY',
        'SOLAR_ZENITH_ANGLE', 'LOCAL_SOLAR_TIME'
    ]
    
    available_tsne_cols = [col for col in tsne_cols if col in df.columns and pd.api.types.is_numeric_dtype(df[col])]
    df_tsne = df.dropna(subset=available_tsne_cols)

    if df_tsne.empty or len(df_tsne) < 50: # t-SNE needs a reasonable number of samples
        print("  - Insufficient data for t-SNE after dropping NaNs (min 50 samples recommended). Skipping.")
        return

    X = df_tsne[available_tsne_cols]

    # Standardize the data
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    # Apply t-SNE
    # Reduce n_samples if data is too large for t-SNE computation time
    n_samples_tsne = min(len(X_scaled), 5000) # Limit samples for performance
    if len(X_scaled) > n_samples_tsne:
        print(f"  - Sampling {n_samples_tsne} points for t-SNE due to large dataset size.")
        sample_indices = np.random.choice(len(X_scaled), n_samples_tsne, replace=False)
        X_scaled_sampled = X_scaled[sample_indices]
        data_type_sampled = df_tsne['Data_Type'].iloc[sample_indices].values
    else:
        X_scaled_sampled = X_scaled
        data_type_sampled = df_tsne['Data_Type'].values

    tsne = TSNE(n_components=2, random_state=42, perplexity=30, n_iter=300) # Common t-SNE parameters
    tsne_results = tsne.fit_transform(X_scaled_sampled)

    tsne_df = pd.DataFrame(data=tsne_results, columns=['t-SNE Component 1', 't-SNE Component 2'])
    tsne_df['Data_Type'] = data_type_sampled

    plt.figure(figsize=(10, 8))
    sns.scatterplot(
        x='t-SNE Component 1', 
        y='t-SNE Component 2', 
        hue='Data_Type', 
        data=tsne_df, 
        alpha=0.7, 
        s=20
    )
    plt.xlabel('t-SNE Component 1', fontsize=12)
    plt.ylabel('t-SNE Component 2', fontsize=12)
    plt.title('t-SNE Embedding of Atmospheric Profiles (AI vs AE)', fontsize=14)
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.legend(title='Data Type')
    plt.tight_layout()

    plot_filename = get_plot_filename(output_folder, plot_num, "tsne_embedding")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")

    csv_filename = get_data_filename(output_folder, plot_num, "tsne_components")
    tsne_df.to_csv(csv_filename, index=False)
    print(f"  - Saved t-SNE components data to {csv_filename}")


def plot_scatterplot_matrix(df: pd.DataFrame, output_folder: str, plot_num: int):
    """
    10. Scatterplot Matrix: Pairwise variable plots with histograms.
    Explores correlations, trends, and outliers. Useful for multi-variable comparison.
    """
    print(f"\nGenerating Plot {plot_num:02d}: Scatterplot Matrix (Pairplot)")

    # Select key numerical columns for the pairplot
    pairplot_cols = [
        'RADIUS', 'LATITUDE', 'TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)',
        'PRESSURE (MEDIUM TEMPERATURE AT BOUNDARY)', 'NUMBER_DENSITY',
        'SOLAR_ZENITH_ANGLE'
    ]
    
    # Filter for columns that exist and are numeric, and have sufficient non-null values
    available_pairplot_cols = [
        col for col in pairplot_cols
        if col in df.columns and pd.api.types.is_numeric_dtype(df[col]) and df[col].count() > 1
    ]

    if len(available_pairplot_cols) < 2:
        print("  - Not enough suitable columns for scatter matrix. Skipping.")
        return

    # Limit the DataFrame size for pairplot for performance and readability
    if len(df) > 5000:
        sampled_df = df[available_pairplot_cols + ['Data_Type']].sample(n=5000, random_state=42).dropna()
    else:
        sampled_df = df[available_pairplot_cols + ['Data_Type']].dropna()

    if sampled_df.empty:
        print("  - Sampled DataFrame for scatter matrix is empty after dropping NaNs. Skipping.")
        return

    g = sns.pairplot(sampled_df, diag_kind='kde', plot_kws={'alpha': 0.6, 's': 10}, hue='Data_Type')
    g.fig.suptitle('Scatter Matrix of Key Atmospheric Parameters (AI vs AE)', y=1.02, fontsize=14)
    plt.tight_layout()

    plot_filename = get_plot_filename(output_folder, plot_num, "scatterplot_matrix")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")

def plot_wind_shear_proxy(df: pd.DataFrame, output_folder: str, plot_num: int, data_type: str = 'AE'):
    """
    11. Wind Shear Proxy Plot: d(log P)/dR or similar gradient.
    Detects possible wave or instability layers. Atmospheric dynamics insight tool.
    Plots d(log P)/dR for a few selected profiles.
    """
    print(f"\nGenerating Plot {plot_num:02d}: Wind Shear Proxy (d(log P)/dR for {data_type} data)")

    target_df = df[df['Data_Type'] == data_type].dropna(subset=['RADIUS', 'PRESSURE (MEDIUM TEMPERATURE AT BOUNDARY)'])

    if target_df.empty:
        print(f"  - Insufficient {data_type} data for wind shear proxy plot. Skipping.")
        return

    unique_files = target_df['FILE_SOURCE'].unique()
    selected_files = np.random.choice(unique_files, min(len(unique_files), 5), replace=False)

    plt.figure(figsize=(10, 7))

    for file_source in selected_files:
        subset_df = target_df[target_df['FILE_SOURCE'] == file_source].sort_values(by='RADIUS')
        
        if len(subset_df) < 2:
            continue

        # Calculate d(log P)/dR
        # Add a small constant to pressure to avoid log(0) if any pressure values are exactly zero
        log_pressure = np.log(subset_df['PRESSURE (MEDIUM TEMPERATURE AT BOUNDARY)'].replace(0, np.nan).dropna())
        radius = subset_df['RADIUS'].loc[log_pressure.index] # Align radius with non-NaN log_pressure
        
        if len(log_pressure) < 2:
            continue

        try:
            # Interpolate log pressure to a regular radius grid for gradient calculation
            f_log_p = interp1d(radius, log_pressure, kind='linear', fill_value=np.nan, bounds_error=False)
            interp_log_p = f_log_p(np.arange(radius.min(), radius.max(), 0.1))
            interp_radius = np.arange(radius.min(), radius.max(), 0.1)

            dlogp_dr = np.gradient(interp_log_p, interp_radius)
            
            plt.plot(dlogp_dr, interp_radius, label=file_source.replace('.tab', ''), alpha=0.8)
        except ValueError as ve:
            print(f"  - Skipping {file_source} for wind shear proxy plot due to interpolation error: {ve}")
            continue

    if not plt.gca().lines: # Check if any lines were actually plotted
        print(f"  - No valid profiles plotted for wind shear proxy for {data_type} data. Skipping.")
        plt.close()
        return

    plt.xlabel('d(ln P)/dR (1/km)', fontsize=12)
    plt.ylabel('Radius (km)', fontsize=12)
    plt.title(f'Wind Shear Proxy (d(ln P)/dR) for Akatsuki {data_type} Occultations', fontsize=14)
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.legend(title='Occultation Event', bbox_to_anchor=(1.05, 1), loc='upper left', fontsize='small')
    plt.tight_layout()

    plot_filename = get_plot_filename(output_folder, plot_num, "wind_shear_proxy", suffix=f"_{data_type.lower()}")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")

def plot_boxplot_violinplot(df: pd.DataFrame, output_folder: str, plot_num: int, parameter: str, param_label: str):
    """
    12. Boxplot / Violin Plot: Distributions of variables at fixed radius bins.
    Shows median, spread, and outliers. Ideal for side-by-side AI/AE comparison.
    """
    print(f"\nGenerating Plot {plot_num:02d}: Boxplot of {param_label} vs Radius Bins (AI vs AE)")

    plot_df = df.dropna(subset=['RADIUS', parameter, 'Data_Type'])

    if plot_df.empty:
        print(f"  - Insufficient data for {param_label} boxplot/violin plot. Skipping.")
        return

    # Create radius bins
    radius_bins = pd.cut(plot_df['RADIUS'], bins=np.arange(plot_df['RADIUS'].min(), plot_df['RADIUS'].max() + 5, 5))
    plot_df['Radius_Bin'] = radius_bins

    # Filter out bins with very few data points to avoid noisy plots
    plot_df = plot_df.groupby('Radius_Bin').filter(lambda x: len(x) > 10) # At least 10 points per bin

    if plot_df.empty:
        print(f"  - No sufficient data points in radius bins for {param_label} boxplot/violin plot after filtering. Skipping.")
        return

    plt.figure(figsize=(14, 8))
    sns.boxplot(
        x=parameter,
        y='Radius_Bin',
        hue='Data_Type',
        data=plot_df,
        orient='h', # Horizontal boxplots
        palette={'AE': 'red', 'AI': 'blue'}
    )
    plt.xlabel(param_label, fontsize=12)
    plt.ylabel('Radius Bin (km)', fontsize=12)
    plt.title(f'Distribution of {param_label} Across Radius Bins (AI vs AE)', fontsize=14)
    plt.grid(True, linestyle='--', alpha=0.7, axis='x')
    plt.tight_layout()

    plot_filename = get_plot_filename(output_folder, plot_num, f"boxplot_{param_label}", suffix="_radius_bins")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")


def plot_surface_plot_proxy(df: pd.DataFrame, output_folder: str, plot_num: int, data_type: str = 'AE'):
    """
    13. Surface Plot (Altitude vs Time vs Temp) - Implemented as a 2D heatmap.
    Tracks temporal trends of temperature profiles.
    """
    print(f"\nGenerating Plot {plot_num:02d}: Temperature vs. Radius vs. Time Heatmap ({data_type} Data)")

    plot_df = df[df['Data_Type'] == data_type].dropna(subset=['UTC_TIME', 'RADIUS', 'TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)'])
    
    if plot_df.empty:
        print(f"  - Insufficient {data_type} data for surface plot proxy. Skipping.")
        return

    # Convert UTC_TIME to a numerical representation (e.g., seconds since start)
    # Or, for simplicity, use a time bin or just plot by index if profiles are ordered
    # For a heatmap, we need a grid: Time_bin x Radius_bin -> Mean Temperature

    # Sort by time and radius
    plot_df = plot_df.sort_values(by=['UTC_TIME', 'RADIUS'])

    # Create time bins (e.g., daily or by event)
    # For this dataset, each file is an event, so we can use FILE_SOURCE as a proxy for time bins
    # Or, better, use actual time. Let's use the decimal day of year or similar for time axis.
    
    # For a heatmap, we need to resample data to a regular grid.
    # Let's use `UTC_TIME` (converted to numerical) and `RADIUS` as axes.
    # Binning `UTC_TIME` is crucial.
    plot_df['Time_Numeric'] = (plot_df['UTC_TIME'] - plot_df['UTC_TIME'].min()).dt.total_seconds() / (3600 * 24) # Days since first obs

    # Create a pivot table for the heatmap
    # Index: Radius, Columns: Time_Numeric (binned), Values: Mean Temperature
    # Need to bin time to avoid too many columns if many unique times
    time_bins = pd.cut(plot_df['Time_Numeric'], bins=50) # 50 time bins
    plot_df['Time_Bin'] = time_bins

    # Pivot table to get mean temperature for each (Radius, Time_Bin)
    heatmap_data = plot_df.pivot_table(
        values='TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)',
        index='RADIUS',
        columns='Time_Bin',
        aggfunc='mean'
    )
    
    # Sort index (Radius) for proper plotting
    heatmap_data = heatmap_data.sort_index(ascending=False)

    if heatmap_data.empty:
        print(f"  - Heatmap data for {data_type} is empty after pivoting. Skipping surface plot proxy.")
        return

    plt.figure(figsize=(14, 8))
    sns.heatmap(heatmap_data, cmap='viridis', cbar_kws={'label': 'Temperature (K)'})
    plt.xlabel('Time Bin (Days since start)', fontsize=12)
    plt.ylabel('Radius (km)', fontsize=12)
    plt.title(f'Temperature vs. Radius vs. Time Heatmap ({data_type} Data)', fontsize=14)
    
    # Adjust x-axis ticks to show meaningful time labels (e.g., start/end of bins)
    # Get the midpoints of the time bins for x-axis labels
    time_bin_labels = [f"{interval.left:.1f}-{interval.right:.1f}" for interval in heatmap_data.columns.categories]
    # Only show a subset of labels to avoid clutter
    num_labels = 10
    step = max(1, len(time_bin_labels) // num_labels)
    plt.xticks(np.arange(0, len(time_bin_labels), step), time_bin_labels[::step], rotation=45, ha='right', fontsize=8)
    
    plt.tight_layout()

    plot_filename = get_plot_filename(output_folder, plot_num, "surface_plot_temp_radius_time", suffix=f"_{data_type.lower()}")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")

    csv_filename = get_data_filename(output_folder, plot_num, "surface_plot_temp_radius_time_data", suffix=f"_{data_type.lower()}")
    heatmap_data.to_csv(csv_filename)
    print(f"  - Saved surface plot proxy data to {csv_filename}")


def plot_latitudinal_heatmap(df: pd.DataFrame, output_folder: str, plot_num: int, parameter: str, param_label: str, data_type: str):
    """
    15. Latitudinal Heatmap (AI vs AE): Mean temp or pressure vs latitude and radius.
    Examines global scale variation.
    """
    print(f"\nGenerating Plot {plot_num:02d}: Latitudinal Heatmap of {param_label} ({data_type} Data)")

    plot_df = df[df['Data_Type'] == data_type].dropna(subset=['RADIUS', 'LATITUDE', parameter])

    if plot_df.empty:
        print(f"  - Insufficient {data_type} data for latitudinal heatmap of {param_label}. Skipping.")
        return

    # Create a pivot table for the heatmap: Index=Radius, Columns=Latitude, Values=Mean Parameter
    # Bin Latitude to avoid too many columns if many unique latitudes
    lat_bins = pd.cut(plot_df['LATITUDE'], bins=np.arange(-90, 91, 5)) # 5-degree latitude bins
    plot_df['Latitude_Bin'] = lat_bins

    heatmap_data = plot_df.pivot_table(
        values=parameter,
        index='RADIUS',
        columns='Latitude_Bin',
        aggfunc='mean'
    )
    
    # Sort index (Radius) for proper plotting
    heatmap_data = heatmap_data.sort_index(ascending=False)

    if heatmap_data.empty:
        print(f"  - Heatmap data for {param_label} is empty after pivoting. Skipping latitudinal heatmap.")
        return

    plt.figure(figsize=(14, 8))
    sns.heatmap(heatmap_data, cmap='viridis', cbar_kws={'label': param_label})
    plt.xlabel('Latitude Bin (degrees)', fontsize=12)
    plt.ylabel('Radius (km)', fontsize=12)
    plt.title(f'Mean {param_label} vs. Radius and Latitude ({data_type} Data)', fontsize=14)
    
    # Adjust x-axis ticks to show meaningful latitude labels
    lat_bin_labels = [f"{interval.left:.0f}-{interval.right:.0f}" for interval in heatmap_data.columns.categories]
    num_labels = 10
    step = max(1, len(lat_bin_labels) // num_labels)
    plt.xticks(np.arange(0, len(lat_bin_labels), step), lat_bin_labels[::step], rotation=45, ha='right', fontsize=8)

    plt.tight_layout()

    plot_filename = get_plot_filename(output_folder, plot_num, f"latitudinal_heatmap_{param_label}", suffix=f"_{data_type.lower()}")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")

    csv_filename = get_data_filename(output_folder, plot_num, f"latitudinal_heatmap_{param_label}_data", suffix=f"_{data_type.lower()}")
    heatmap_data.to_csv(csv_filename)
    print(f"  - Saved latitudinal heatmap data to {csv_filename}")


def plot_sza_binned_profiles(df: pd.DataFrame, output_folder: str, plot_num: int, parameter: str, param_label: str):
    """
    16. SZA-Binned Profiles: Mean profiles grouped by Solar Zenith Angle.
    Separates day/night or dawn/dusk conditions. Shows solar-driven atmospheric behavior.
    """
    print(f"\nGenerating Plot {plot_num:02d}: SZA-Binned {param_label} Profiles")

    plot_df = df.dropna(subset=['RADIUS', 'SOLAR_ZENITH_ANGLE', parameter, 'Data_Type'])

    if plot_df.empty:
        print(f"  - Insufficient data for SZA-binned {param_label} profiles. Skipping.")
        return

    # Define SZA bins (e.g., day, twilight, night)
    sza_bins = pd.cut(plot_df['SOLAR_ZENITH_ANGLE'], 
                      bins=[0, 75, 105, 180], # Example bins: Day, Terminator, Night
                      labels=['Day (0-75°)', 'Terminator (75-105°)', 'Night (105-180°)'])
    plot_df['SZA_Bin'] = sza_bins

    plt.figure(figsize=(10, 7))

    for sza_bin in sorted(plot_df['SZA_Bin'].dropna().unique()):
        for data_type in ['AE', 'AI']:
            subset_df = plot_df[(plot_df['SZA_Bin'] == sza_bin) & (plot_df['Data_Type'] == data_type)]
            if not subset_df.empty:
                # Calculate mean profile for each bin
                mean_profile = subset_df.groupby('RADIUS')[parameter].mean().reset_index()
                if not mean_profile.empty:
                    linestyle = '-' if data_type == 'AE' else '--'
                    color = 'red' if 'Day' in str(sza_bin) else ('blue' if 'Terminator' in str(sza_bin) else 'green')
                    plt.plot(mean_profile[parameter], mean_profile['RADIUS'], 
                             label=f"{sza_bin} ({data_type})", linestyle=linestyle, color=color, alpha=0.8)
    
    plt.xlabel(param_label, fontsize=12)
    plt.ylabel('Radius (km)', fontsize=12)
    plt.title(f'Mean {param_label} Profiles Binned by Solar Zenith Angle', fontsize=14)
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.legend(title='SZA Bin (Data Type)', bbox_to_anchor=(1.05, 1), loc='upper left', fontsize='small')
    plt.tight_layout()

    plot_filename = get_plot_filename(output_folder, plot_num, f"sza_binned_profiles_{param_label}")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")

def plot_hovmoller_like_plot(df: pd.DataFrame, output_folder: str, plot_num: int):
    """
    17. Hovmöller-Like Plot: AI–AE difference vs radius and local solar time.
    Shows structure changes with time-of-day, excellent for identifying thermal tides.
    """
    print(f"\nGenerating Plot {plot_num:02d}: Hovmöller-Like Plot (Temp Difference vs Radius & Local Solar Time)")

    # Ensure we have both AI and AE data with necessary columns
    plot_df = df.dropna(subset=[
        'RADIUS', 'LOCAL_SOLAR_TIME',
        'TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)', 'Data_Type', 'FILE_SOURCE'
    ])

    if plot_df.empty:
        print("  - Insufficient data for Hovmöller-like plot. Skipping.")
        return

    # Create a common radius grid
    min_rad = plot_df['RADIUS'].min()
    max_rad = plot_df['RADIUS'].max()
    radius_grid = np.arange(np.floor(min_rad), np.ceil(max_rad) + 0.1, 0.5) # 0.5 km resolution

    # Create Local Solar Time bins (e.g., 1-hour bins)
    lst_bins = np.arange(0, 24.1, 1) # 0 to 24 hours
    plot_df['LST_Bin'] = pd.cut(plot_df['LOCAL_SOLAR_TIME'], bins=lst_bins, right=False)

    # Calculate mean temperature for each (Radius, LST_Bin, Data_Type)
    mean_temp_by_bin = plot_df.groupby(['RADIUS', 'LST_Bin', 'Data_Type'])['TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)'].mean().unstack(level='Data_Type')

    # Interpolate to the common radius grid
    interpolated_data = {}
    for lst_bin in mean_temp_by_bin.index.get_level_values('LST_Bin').unique():
        for data_type in ['AE', 'AI']:
            if data_type in mean_temp_by_bin.columns:
                profile = mean_temp_by_bin.loc[(slice(None), lst_bin), data_type].dropna()
                if not profile.empty and len(profile) > 1:
                    f_interp = interp1d(profile.index.get_level_values('RADIUS'), profile.values, kind='linear', fill_value=np.nan, bounds_error=False)
                    interpolated_data[(lst_bin, data_type)] = f_interp(radius_grid)
                else:
                    interpolated_data[(lst_bin, data_type)] = np.full_like(radius_grid, np.nan)
            else:
                interpolated_data[(lst_bin, data_type)] = np.full_like(radius_grid, np.nan)

    # Create DataFrame for interpolated data
    interp_df = pd.DataFrame(interpolated_data, index=radius_grid)
    
    # Calculate difference (AE - AI)
    temp_diff_matrix = pd.DataFrame(index=radius_grid, columns=sorted(plot_df['LST_Bin'].dropna().unique()))

    for lst_bin in sorted(plot_df['LST_Bin'].dropna().unique()):
        ae_profile = interp_df[(lst_bin, 'AE')]
        ai_profile = interp_df[(lst_bin, 'AI')]
        temp_diff_matrix[lst_bin] = ae_profile - ai_profile
    
    # Clean up column names for plotting (Interval to string)
    temp_diff_matrix.columns = [f"{interval.left:.0f}-{interval.right:.0f}" for interval in temp_diff_matrix.columns]

    # Drop rows/columns that are all NaN
    temp_diff_matrix = temp_diff_matrix.dropna(axis=0, how='all').dropna(axis=1, how='all')

    if temp_diff_matrix.empty:
        print("  - Difference matrix for Hovmöller-like plot is empty. Skipping.")
        return

    plt.figure(figsize=(16, 8))
    sns.heatmap(temp_diff_matrix, cmap='coolwarm', center=0, cbar_kws={'label': 'Temperature Difference (AE - AI) (K)'})
    plt.xlabel('Local Solar Time (Hours)', fontsize=12)
    plt.ylabel('Radius (km)', fontsize=12)
    plt.title('Hovmöller-like Plot: Avg. Temperature Difference (AE - AI) vs. Radius and LST', fontsize=14)
    plt.tight_layout()

    plot_filename = get_plot_filename(output_folder, plot_num, "hovmoller_temp_diff")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")

    csv_filename = get_data_filename(output_folder, plot_num, "hovmoller_temp_diff_data")
    temp_diff_matrix.to_csv(csv_filename)
    print(f"  - Saved Hovmöller-like plot data to {csv_filename}")


def plot_profile_variability_map(df: pd.DataFrame, output_folder: str, plot_num: int, parameter: str, param_label: str):
    """
    18. Profile Entropy or Variability Map: Standard deviation across events per radius.
    Measures vertical stability or noise. Differentiates calm vs turbulent layers.
    """
    print(f"\nGenerating Plot {plot_num:02d}: {param_label} Variability Map (Std Dev Across Events)")

    plot_df = df.dropna(subset=['RADIUS', parameter, 'Data_Type'])

    if plot_df.empty:
        print(f"  - Insufficient data for {param_label} variability map. Skipping.")
        return

    # Create a common radius grid for interpolation
    min_rad = plot_df['RADIUS'].min()
    max_rad = plot_df['RADIUS'].max()
    radius_grid = np.arange(np.floor(min_rad), np.ceil(max_rad) + 0.1, 0.1)

    variability_data = {}

    for data_type in ['AE', 'AI']:
        type_df = plot_df[plot_df['Data_Type'] == data_type]
        if type_df.empty:
            continue

        # Collect interpolated profiles for this data_type
        interpolated_profiles = []
        for file_source in type_df['FILE_SOURCE'].unique():
            subset_df = type_df[type_df['FILE_SOURCE'] == file_source].sort_values(by='RADIUS')
            if len(subset_df) > 1:
                try:
                    f_interp = interp1d(subset_df['RADIUS'], subset_df[parameter], kind='linear', fill_value=np.nan, bounds_error=False)
                    interpolated_profiles.append(f_interp(radius_grid))
                except ValueError as ve:
                    print(f"  - Skipping {file_source} for variability map due to interpolation error: {ve}")
                    continue
        
        if interpolated_profiles:
            # Convert list of arrays to a 2D numpy array
            profiles_array = np.array(interpolated_profiles)
            # Calculate standard deviation along the profile axis (axis=0)
            std_dev_profile = np.nanstd(profiles_array, axis=0)
            variability_data[data_type] = std_dev_profile
        else:
            variability_data[data_type] = np.full_like(radius_grid, np.nan)

    variability_df = pd.DataFrame(variability_data, index=radius_grid)
    variability_df = variability_df.dropna(axis=0, how='all')

    if variability_df.empty:
        print(f"  - Variability DataFrame for {param_label} is empty. Skipping variability map.")
        return

    plt.figure(figsize=(8, 10))
    plt.plot(variability_df['AE'], variability_df.index, label='AE Variability', color='red')
    plt.plot(variability_df['AI'], variability_df.index, label='AI Variability', color='blue', linestyle='--')
    
    plt.xlabel(f'Standard Deviation of {param_label}', fontsize=12)
    plt.ylabel('Radius (km)', fontsize=12)
    plt.title(f'Vertical Variability of {param_label} Across Occultations', fontsize=14)
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.legend(title='Data Type')
    plt.tight_layout()

    plot_filename = get_plot_filename(output_folder, plot_num, f"profile_variability_map_{param_label}")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")

    csv_filename = get_data_filename(output_folder, plot_num, f"profile_variability_data_{param_label}")
    variability_df.to_csv(csv_filename)
    print(f"  - Saved variability data to {csv_filename}")


def plot_refractivity_vs_radius_colored_by_sza(df: pd.DataFrame, output_folder: str, plot_num: int, data_type: str = 'AE'):
    """
    19. Refractivity vs Radius (Colored by SZA): Examines ionospheric behavior.
    Correlates with solar illumination. Key for upper-atmosphere studies.
    """
    print(f"\nGenerating Plot {plot_num:02d}: Refractivity vs. Radius (Colored by SZA for {data_type} data)")

    plot_df = df[df['Data_Type'] == data_type].dropna(subset=['RADIUS', 'REFRACTIVITY', 'SOLAR_ZENITH_ANGLE'])

    if plot_df.empty:
        print(f"  - Insufficient {data_type} data for Refractivity vs Radius (SZA colored) plot. Skipping.")
        return

    plt.figure(figsize=(10, 8))
    scatter = plt.scatter(
        plot_df['REFRACTIVITY'],
        plot_df['RADIUS'],
        c=plot_df['SOLAR_ZENITH_ANGLE'],
        cmap='plasma', # Good for showing SZA variation
        s=20, # Marker size
        alpha=0.7
    )
    
    plt.xlabel('Refractivity (N-units)', fontsize=12)
    plt.ylabel('Radius (km)', fontsize=12)
    plt.title(f'Refractivity vs. Radius (Colored by Solar Zenith Angle) - Akatsuki {data_type}', fontsize=14)
    plt.xscale('log') # Refractivity often on log scale
    plt.grid(True, linestyle='--', alpha=0.7)
    cbar = plt.colorbar(scatter, label='Solar Zenith Angle (degrees)')
    plt.tight_layout()

    plot_filename = get_plot_filename(output_folder, plot_num, "refractivity_vs_radius_sza_colored", suffix=f"_{data_type.lower()}")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")

def plot_pca(dataframe: pd.DataFrame, output_folder: str, plot_num: int):
    """
    Generates and saves a PCA plot.
    """
    print(f"Generating Plot {plot_num:02d}: PCA")
    import matplotlib.pyplot as plt

    # Ensure relevant columns exist and are numeric
    pca_cols = [
        'RADIUS', 'LATITUDE', 'LONGITUDE',
        'TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)',
        'PRESSURE (MEDIUM TEMPERATURE AT BOUNDARY)',
        'NUMBER_DENSITY',
        'SOLAR_ZENITH_ANGLE', 'LOCAL_SOLAR_TIME'
    ]
    
    available_pca_cols = [col for col in pca_cols if col in dataframe.columns and pd.api.types.is_numeric_dtype(dataframe[col])]
    df_pca = dataframe.dropna(subset=available_pca_cols)

    if df_pca.empty or len(df_pca) < 2:
        print("  - Insufficient data for PCA after dropping NaNs. Skipping.")
        return

    X = df_pca[available_pca_cols]

    # Standardize the data before PCA
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    pca = PCA(n_components=2) # Typically 2 components for visualization
    principal_components = pca.fit_transform(X_scaled)

    pca_df = pd.DataFrame(data=principal_components, columns=['Principal Component 1', 'Principal Component 2'])
    pca_df['Data_Type'] = df_pca['Data_Type'].values # Add Data_Type for hue

    plt.figure(figsize=(10, 8))
    sns.scatterplot(
        x='Principal Component 1',
        y='Principal Component 2',
        hue='Data_Type',
        data=pca_df,
        alpha=0.7,
        s=20
    )
    plt.xlabel(f'Principal Component 1 ({pca.explained_variance_ratio_[0]*100:.1f}% variance)', fontsize=12)
    plt.ylabel(f'Principal Component 2 ({pca.explained_variance_ratio_[1]*100:.1f}% variance)', fontsize=12)
    plt.title('PCA of Atmospheric Profiles (AI vs AE)', fontsize=14)
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.legend(title='Data Type')
    plt.tight_layout()

    plot_filename = get_plot_filename(output_folder, plot_num, "pca_embedding")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")

    csv_filename = get_data_filename(output_folder, plot_num, "pca_components")
    pca_df.to_csv(csv_filename, index=False)
    print(f"  - Saved PCA components data to {csv_filename}")


def plot_rmse_bias_profile(df: pd.DataFrame, output_folder: str, plot_num: int):
    """
    20. RMSE / Bias Profile: Root mean square error and bias between AI and AE.
    Quantifies average profile disagreement. Useful for error diagnostics and model comparison.
    Calculated for Temperature.
    """
    print(f"\nGenerating Plot {plot_num:02d}: RMSE and Bias Profile (Temperature)")

    df_ae = df[df['Data_Type'] == 'AE'].dropna(subset=['RADIUS', 'TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)'])
    df_ai = df[df['Data_Type'] == 'AI'].dropna(subset=['RADIUS', 'TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)'])

    if df_ae.empty or df_ai.empty:
        print("  - Insufficient AI or AE data to compute RMSE/Bias profiles. Skipping.")
        return

    # Define a common radius grid for interpolation
    min_rad = max(df_ae['RADIUS'].min(), df_ai['RADIUS'].min())
    max_rad = min(df_ae['RADIUS'].max(), df_ai['RADIUS'].max())
    radius_grid = np.arange(min_rad, max_rad, 0.1)

    if len(radius_grid) < 2:
        print("  - Common radius range too small for RMSE/Bias calculation. Skipping.")
        return

    # Interpolate all AE and AI temperature profiles to the common radius grid
    interpolated_ae_temps = []
    for file_source in df_ae['FILE_SOURCE'].unique():
        subset_df = df_ae[df_ae['FILE_SOURCE'] == file_source].sort_values(by='RADIUS')
        if len(subset_df) > 1:
            f_interp = interp1d(subset_df['RADIUS'], subset_df['TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)'], kind='linear', fill_value=np.nan, bounds_error=False)
            interpolated_ae_temps.append(f_interp(radius_grid))

    interpolated_ai_temps = []
    for file_source in df_ai['FILE_SOURCE'].unique():
        subset_df = df_ai[df_ai['FILE_SOURCE'] == file_source].sort_values(by='RADIUS')
        if len(subset_df) > 1:
            f_interp = interp1d(subset_df['RADIUS'], subset_df['TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)'], kind='linear', fill_value=np.nan, bounds_error=False)
            interpolated_ai_temps.append(f_interp(radius_grid))

    if not interpolated_ae_temps or not interpolated_ai_temps:
        print("  - No interpolated AE or AI temperature profiles found. Skipping RMSE/Bias.")
        return

    # Convert lists of arrays to 2D numpy arrays
    ae_profiles_array = np.array(interpolated_ae_temps)
    ai_profiles_array = np.array(interpolated_ai_temps)

    # Calculate mean profiles for bias and RMSE
    mean_ae_profile = np.nanmean(ae_profiles_array, axis=0)
    mean_ai_profile = np.nanmean(ai_profiles_array, axis=0)

    # Calculate Bias (Mean AE - Mean AI)
    bias_profile = mean_ae_profile - mean_ai_profile

    # FIX: Calculate RMSE based on the difference between the mean profiles.
    # The previous line caused a ValueError because ae_profiles_array and ai_profiles_array
    # have different numbers of profiles (rows), preventing direct element-wise subtraction
    # across the entire arrays.
    rmse_profile = np.sqrt((mean_ae_profile - mean_ai_profile)**2)
    # This simplifies to np.abs(mean_ae_profile - mean_ai_profile)
    # This calculates the RMSE (effectively the absolute difference) at each radius point
    # between the average AE and average AI temperature profiles.

    plt.figure(figsize=(12, 8))

    # Plot Bias
    plt.subplot(1, 2, 1)
    plt.plot(bias_profile, radius_grid, color='purple')
    plt.axvline(0, color='gray', linestyle='--', alpha=0.7)
    plt.xlabel('Bias (AE - AI) (K)', fontsize=12)
    plt.ylabel('Radius (km)', fontsize=12)
    plt.title('Temperature Bias Profile (AE - AI)', fontsize=14)
    plt.grid(True, linestyle='--', alpha=0.7)

    # Plot RMSE
    plt.subplot(1, 2, 2)
    plt.plot(rmse_profile, radius_grid, color='orange')
    plt.xlabel('RMSE (K)', fontsize=12)
    plt.ylabel('Radius (km)', fontsize=12)
    plt.title('Temperature RMSE Profile (AE vs AI)', fontsize=14)
    plt.grid(True, linestyle='--', alpha=0.7)

    plt.tight_layout()
    plot_filename = get_plot_filename(output_folder, plot_num, "rmse_bias_profile_temperature")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")

    # Save data to CSV
    rmse_bias_df = pd.DataFrame({
        'Radius_km': radius_grid,
        'Temperature_Bias_K': bias_profile,
        'Temperature_RMSE_K': rmse_profile
    })
    csv_filename = get_data_filename(output_folder, plot_num, "rmse_bias_profile_temperature_data")
    rmse_bias_df.to_csv(csv_filename, index=False)
    print(f"  - Saved RMSE/Bias data to {csv_filename}")

# --- NEW PLOTTING FUNCTIONS ---

def plot_latitude_vs_longitude(df: pd.DataFrame, output_folder: str, plot_num: int):
    """
    New Plot: Latitude vs Longitude (Map Projection)
    Shows the geographical distribution of occultation events.
    """
    print(f"\nGenerating Plot {plot_num:02d}: Latitude vs Longitude (Map Projection)")

    plot_df = df.dropna(subset=['LATITUDE', 'LONGITUDE', 'Data_Type'])

    if plot_df.empty:
        print("  - Insufficient data for Latitude vs Longitude plot. Skipping.")
        return

    plt.figure(figsize=(12, 8))
    sns.scatterplot(
        x='LONGITUDE',
        y='LATITUDE',
        hue='Data_Type',
        data=plot_df,
        s=20, # Marker size
        alpha=0.7,
        palette={'AE': 'red', 'AI': 'blue'}
    )
    plt.xlabel('Longitude (degrees)', fontsize=12)
    plt.ylabel('Latitude (degrees)', fontsize=12)
    plt.title('Occultation Event Locations (Latitude vs Longitude)', fontsize=14)
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.legend(title='Data Type')
    plt.tight_layout()

    plot_filename = get_plot_filename(output_folder, plot_num, "latitude_vs_longitude")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")

def plot_sza_vs_local_time(df: pd.DataFrame, output_folder: str, plot_num: int):
    """
    New Plot: SZA (Solar Zenith Angle) vs Local Time
    Shows the distribution of observations in the SZA-LST space, useful for understanding illumination conditions.
    """
    print(f"\nGenerating Plot {plot_num:02d}: SZA vs Local Time")

    plot_df = df.dropna(subset=['SOLAR_ZENITH_ANGLE', 'LOCAL_SOLAR_TIME', 'Data_Type'])

    if plot_df.empty:
        print("  - Insufficient data for SZA vs Local Time plot. Skipping.")
        return

    plt.figure(figsize=(12, 8))
    sns.scatterplot(
        x='LOCAL_SOLAR_TIME',
        y='SOLAR_ZENITH_ANGLE',
        hue='Data_Type',
        data=plot_df,
        s=20, # Marker size
        alpha=0.7,
        palette={'AE': 'red', 'AI': 'blue'}
    )
    plt.xlabel('Local Solar Time (Hours)', fontsize=12)
    plt.ylabel('Solar Zenith Angle (degrees)', fontsize=12)
    plt.title('Solar Zenith Angle vs Local Solar Time', fontsize=14)
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.legend(title='Data Type')
    plt.tight_layout()

    plot_filename = get_plot_filename(output_folder, plot_num, "sza_vs_local_time")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")

def plot_altitude_vs_latitude(df: pd.DataFrame, output_folder: str, plot_num: int):
    """
    New Plot: Altitude vs Latitude
    Shows the vertical distribution of measurements across different latitudes.
    """
    print(f"\nGenerating Plot {plot_num:02d}: Altitude vs Latitude")

    plot_df = df.dropna(subset=['GEOPOTENTIAL_HEIGHT', 'LATITUDE', 'Data_Type'])

    if plot_df.empty:
        print("  - Insufficient data for Altitude vs Latitude plot. Skipping.")
        return

    plt.figure(figsize=(12, 8))
    sns.scatterplot(
        x='LATITUDE',
        y='GEOPOTENTIAL_HEIGHT',
        hue='Data_Type',
        data=plot_df,
        s=20, # Marker size
        alpha=0.7,
        palette={'AE': 'red', 'AI': 'blue'}
    )
    plt.xlabel('Latitude (degrees)', fontsize=12)
    plt.ylabel('Geopotential Height (km)', fontsize=12)
    plt.title('Altitude vs Latitude of Occultation Events', fontsize=14)
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.legend(title='Data Type')
    plt.tight_layout()

    plot_filename = get_plot_filename(output_folder, plot_num, "altitude_vs_latitude")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")

def plot_altitude_vs_longitude(df: pd.DataFrame, output_folder: str, plot_num: int):
    """
    New Plot: Altitude vs Longitude
    Shows the vertical distribution of measurements across different longitudes.
    """
    print(f"\nGenerating Plot {plot_num:02d}: Altitude vs Longitude")

    plot_df = df.dropna(subset=['GEOPOTENTIAL_HEIGHT', 'LONGITUDE', 'Data_Type'])

    if plot_df.empty:
        print("  - Insufficient data for Altitude vs Longitude plot. Skipping.")
        return

    plt.figure(figsize=(12, 8))
    sns.scatterplot(
        x='LONGITUDE',
        y='GEOPOTENTIAL_HEIGHT',
        hue='Data_Type',
        data=plot_df,
        s=20, # Marker size
        alpha=0.7,
        palette={'AE': 'red', 'AI': 'blue'}
    )
    plt.xlabel('Longitude (degrees)', fontsize=12)
    plt.ylabel('Geopotential Height (km)', fontsize=12)
    plt.title('Altitude vs Longitude of Occultation Events', fontsize=14)
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.legend(title='Data Type')
    plt.tight_layout()

    plot_filename = get_plot_filename(output_folder, plot_num, "altitude_vs_longitude")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")

def plot_local_time_vs_longitude(df: pd.DataFrame, output_folder: str, plot_num: int):
    """
    New Plot: Local Time vs Longitude
    Visualizes the distribution of observations in local time and longitude, relevant for thermal tides.
    """
    print(f"\nGenerating Plot {plot_num:02d}: Local Time vs Longitude")

    plot_df = df.dropna(subset=['LOCAL_SOLAR_TIME', 'LONGITUDE', 'Data_Type'])

    if plot_df.empty:
        print("  - Insufficient data for Local Time vs Longitude plot. Skipping.")
        return

    plt.figure(figsize=(12, 8))
    sns.scatterplot(
        x='LONGITUDE',
        y='LOCAL_SOLAR_TIME',
        hue='Data_Type',
        data=plot_df,
        s=20, # Marker size
        alpha=0.7,
        palette={'AE': 'red', 'AI': 'blue'}
    )
    plt.xlabel('Longitude (degrees)', fontsize=12)
    plt.ylabel('Local Solar Time (Hours)', fontsize=12)
    plt.title('Local Solar Time vs Longitude of Occultation Events', fontsize=14)
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.legend(title='Data Type')
    plt.tight_layout()

    plot_filename = get_plot_filename(output_folder, plot_num, "local_time_vs_longitude")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")

def plot_temperature_vs_sza(df: pd.DataFrame, output_folder: str, plot_num: int):
    """
    New Plot: AI/AE Temperature vs SZA
    Shows the relationship between temperature and solar zenith angle.
    """
    print(f"\nGenerating Plot {plot_num:02d}: Temperature vs SZA")

    plot_df = df.dropna(subset=['SOLAR_ZENITH_ANGLE', 'TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)', 'Data_Type'])

    if plot_df.empty:
        print("  - Insufficient data for Temperature vs SZA plot. Skipping.")
        return

    plt.figure(figsize=(12, 8))
    sns.scatterplot(
        x='SOLAR_ZENITH_ANGLE',
        y='TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)',
        hue='Data_Type',
        data=plot_df,
        s=20, # Marker size
        alpha=0.7,
        palette={'AE': 'red', 'AI': 'blue'}
    )
    plt.xlabel('Solar Zenith Angle (degrees)', fontsize=12)
    plt.ylabel('Temperature (K)', fontsize=12)
    plt.title('Temperature vs Solar Zenith Angle (AI vs AE)', fontsize=14)
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.legend(title='Data Type')
    plt.tight_layout()

    plot_filename = get_plot_filename(output_folder, plot_num, "temperature_vs_sza")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")

def plot_sza_vs_latitude(df: pd.DataFrame, output_folder: str, plot_num: int):
    """
    New Plot: SZA vs Latitude
    Examines the distribution of solar zenith angle across different latitudes.
    """
    print(f"\nGenerating Plot {plot_num:02d}: SZA vs Latitude")

    plot_df = df.dropna(subset=['SOLAR_ZENITH_ANGLE', 'LATITUDE', 'Data_Type'])

    if plot_df.empty:
        print("  - Insufficient data for SZA vs Latitude plot. Skipping.")
        return

    plt.figure(figsize=(12, 8))
    sns.scatterplot(
        x='LATITUDE',
        y='SOLAR_ZENITH_ANGLE',
        hue='Data_Type',
        data=plot_df,
        s=20, # Marker size
        alpha=0.7,
        palette={'AE': 'red', 'AI': 'blue'}
    )
    plt.xlabel('Latitude (degrees)', fontsize=12)
    plt.ylabel('Solar Zenith Angle (degrees)', fontsize=12)
    plt.title('Solar Zenith Angle vs Latitude (AI vs AE)', fontsize=14)
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.legend(title='Data Type')
    plt.tight_layout()

    plot_filename = get_plot_filename(output_folder, plot_num, "sza_vs_latitude")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")

def plot_sza_vs_longitude(df: pd.DataFrame, output_folder: str, plot_num: int):
    """
    New Plot: SZA vs Longitude
    Examines the distribution of solar zenith angle across different longitudes.
    """
    print(f"\nGenerating Plot {plot_num:02d}: SZA vs Longitude")

    plot_df = df.dropna(subset=['SOLAR_ZENITH_ANGLE', 'LONGITUDE', 'Data_Type'])

    if plot_df.empty:
        print("  - Insufficient data for SZA vs Longitude plot. Skipping.")
        return

    plt.figure(figsize=(12, 8))
    sns.scatterplot(
        x='LONGITUDE',
        y='SOLAR_ZENITH_ANGLE',
        hue='Data_Type',
        data=plot_df,
        s=20, # Marker size
        alpha=0.7,
        palette={'AE': 'red', 'AI': 'blue'}
    )
    plt.xlabel('Longitude (degrees)', fontsize=12)
    plt.ylabel('Solar Zenith Angle (degrees)', fontsize=12)
    plt.title('Solar Zenith Angle vs Longitude (AI vs AE)', fontsize=14)
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.legend(title='Data Type')
    plt.tight_layout()

    plot_filename = get_plot_filename(output_folder, plot_num, "sza_vs_longitude")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")

def plot_temperature_altitude_latitude_contours(df: pd.DataFrame, output_folder: str, plot_num: int, data_type: str, contour_levels: list = None):
    """
    New Plot: Contours of Temperature vs Altitude vs Latitude
    Shows temperature distribution as contours on an altitude-latitude grid.
    Can specify exact contour levels.
    """
    print(f"\nGenerating Plot {plot_num:02d}: Temperature Contours (Altitude vs Latitude for {data_type} data)")

    plot_df = df[df['Data_Type'] == data_type].dropna(subset=[
        'LATITUDE', 'GEOPOTENTIAL_HEIGHT', 'TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)'
    ])

    if plot_df.empty:
        print(f"  - Insufficient {data_type} data for Temperature Contours (Altitude vs Latitude) plot. Skipping.")
        return

    # Define the full range of latitude and height bins
    min_lat = -90
    max_lat = 90
    lat_step = 5
    lat_bins = np.arange(min_lat, max_lat + lat_step, lat_step)

    # Ensure height bins cover the data range, and use a reasonable step
    min_height_data = plot_df['GEOPOTENTIAL_HEIGHT'].min()
    max_height_data = plot_df['GEOPOTENTIAL_HEIGHT'].max()
    height_step = 5
    height_bins = np.arange(np.floor(min_height_data), np.ceil(max_height_data) + height_step, height_step)

    # Create binned categories for height and latitude
    # Use pd.cut with the defined bins and ensure all categories are present
    plot_df['Height_Bin'] = pd.cut(plot_df['GEOPOTENTIAL_HEIGHT'], bins=height_bins, include_lowest=True)
    plot_df['Latitude_Bin'] = pd.cut(plot_df['LATITUDE'], bins=lat_bins, include_lowest=True)

    # Calculate mean temperature for each grid cell using groupby and unstack
    # This approach ensures that all combinations of bins are represented,
    # even if they are empty in the original data, by filling them with NaN.
    heatmap_data = plot_df.groupby(['Height_Bin', 'Latitude_Bin'])['TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)'].mean().unstack()

    # Ensure the index and columns are ordered correctly and contain all possible midpoints
    # This is crucial for matching the meshgrid dimensions with the heatmap data.
    full_height_midpoints = [interval.mid for interval in pd.IntervalIndex.from_breaks(height_bins)]
    full_lat_midpoints = [interval.mid for interval in pd.IntervalIndex.from_breaks(lat_bins)]

    # Reindex the heatmap_data to the full set of midpoints. This will fill missing bins with NaN.
    heatmap_data = heatmap_data.reindex(index=full_height_midpoints, columns=full_lat_midpoints)

    # Sort index (Height) for proper plotting (descending for altitude)
    heatmap_data = heatmap_data.sort_index(ascending=False)

    if heatmap_data.empty:
        print(f"  - Contouring data for {data_type} is empty after reindexing. Skipping temperature contour plot.")
        return

    # Create meshgrid for contour plot
    X, Y = np.meshgrid(heatmap_data.columns, heatmap_data.index)
    Z = heatmap_data.values

    plt.figure(figsize=(12, 8))
    
    # Use contour_levels if provided, otherwise default to 20 automatic levels
    if contour_levels:
        contourf = plt.contourf(X, Y, Z, levels=contour_levels, cmap='viridis', extend='both')
        # Also draw contour lines for the specified levels for clarity
        contour_lines = plt.contour(X, Y, Z, levels=contour_levels, colors='black', linewidths=0.8, linestyles='solid')
        plt.clabel(contour_lines, inline=1, fontsize=10, fmt='%1.0f') # Label the contour lines
    else:
        contourf = plt.contourf(X, Y, Z, levels=20, cmap='viridis', extend='both') # 20 contour levels
    
    plt.colorbar(contourf, label='Temperature (K)')
    plt.xlabel('Latitude (degrees)', fontsize=12)
    plt.ylabel('Geopotential Height (km)', fontsize=12)
    plt.title(f'Temperature Contours (Altitude vs Latitude) - Akatsuki {data_type}', fontsize=14)
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.tight_layout()

    plot_filename = get_plot_filename(output_folder, plot_num, f"temp_altitude_latitude_contours", suffix=f"_{data_type.lower()}")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")

    csv_filename = get_data_filename(output_folder, plot_num, f"temp_altitude_latitude_contours_data", suffix=f"_{data_type.lower()}")
    heatmap_data.to_csv(csv_filename)
    print(f"  - Saved contour data to {csv_filename}")

def plot_temp_vs_latitude_lt_binned(df: pd.DataFrame, output_folder: str, plot_num: int):
    """
    New Plot: Temperature vs Latitude (zonal mean for LT 6–18)
    Compares AE and AI mean temperature profiles binned by latitude for specific local time range.
    """
    print(f"\nGenerating Plot {plot_num:02d}: Temperature vs Latitude (LT 6-18 Zonal Mean)")

    plot_df = df.dropna(subset=['LATITUDE', 'LOCAL_SOLAR_TIME', 'TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)', 'Data_Type'])
    
    # Filter for Local Time between 6 and 18 hours (inclusive)
    plot_df = plot_df[(plot_df['LOCAL_SOLAR_TIME'] >= 6) & (plot_df['LOCAL_SOLAR_TIME'] <= 18)]

    if plot_df.empty:
        print("  - Insufficient data for Temperature vs Latitude (LT 6-18) plot. Skipping.")
        return

    # Bin by latitude
    lat_bins = np.arange(-90, 91, 10) # 10-degree latitude bins
    plot_df['Latitude_Bin'] = pd.cut(plot_df['LATITUDE'], bins=lat_bins, include_lowest=True)

    plt.figure(figsize=(10, 7))

    for data_type in ['AE', 'AI']:
        subset_df = plot_df[plot_df['Data_Type'] == data_type]
        if not subset_df.empty:
            # Calculate mean temperature for each latitude bin
            mean_temp_by_lat = subset_df.groupby('Latitude_Bin')['TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)'].mean().reset_index()
            # Convert interval to midpoint for plotting
            mean_temp_by_lat['Latitude_Mid'] = [interval.mid for interval in mean_temp_by_lat['Latitude_Bin']]
            
            if not mean_temp_by_lat.empty:
                linestyle = '-' if data_type == 'AE' else '--'
                plt.plot(mean_temp_by_lat['Latitude_Mid'], mean_temp_by_lat['TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)'], 
                         label=f"{data_type}", linestyle=linestyle, marker='o', markersize=4, alpha=0.8)
    
    if not plt.gca().lines: # Check if any lines were actually plotted
        print(f"  - No valid profiles plotted for Temperature vs Latitude (LT 6-18). Skipping.")
        plt.close()
        return

    plt.xlabel('Latitude (degrees)', fontsize=12)
    plt.ylabel('Mean Temperature (K)', fontsize=12)
    plt.title('Mean Temperature vs Latitude (Local Time 6-18 Hours)', fontsize=14)
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.legend(title='Data Type')
    plt.tight_layout()

    plot_filename = get_plot_filename(output_folder, plot_num, "temp_vs_latitude_lt_6_18")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")


def plot_pressure_vs_latitude_day_night(df: pd.DataFrame, output_folder: str, plot_num: int):
    """
    New Plot: Pressure vs Latitude (nighttime vs daytime)
    Compares AE and AI mean pressure profiles binned by latitude, stratified by day/night.
    """
    print(f"\nGenerating Plot {plot_num:02d}: Pressure vs Latitude (Day vs Night)")

    plot_df = df.dropna(subset=['LATITUDE', 'SOLAR_ZENITH_ANGLE', 'PRESSURE (MEDIUM TEMPERATURE AT BOUNDARY)', 'Data_Type'])

    if plot_df.empty:
        print("  - Insufficient data for Pressure vs Latitude (Day vs Night) plot. Skipping.")
        return

    # Define Day and Night based on SZA
    plot_df['SZA_Category'] = pd.cut(plot_df['SOLAR_ZENITH_ANGLE'], 
                                     bins=[0, 90, 180], 
                                     labels=['Day (SZA < 90°)', 'Night (SZA ≥ 90°)'],
                                     include_lowest=True)

    # Bin by latitude
    lat_bins = np.arange(-90, 91, 10) # 10-degree latitude bins
    plot_df['Latitude_Bin'] = pd.cut(plot_df['LATITUDE'], bins=lat_bins, include_lowest=True)

    plt.figure(figsize=(12, 8))

    for data_type in ['AE', 'AI']:
        for sza_cat in ['Day (SZA < 90°)', 'Night (SZA ≥ 90°)']:
            subset_df = plot_df[(plot_df['Data_Type'] == data_type) & (plot_df['SZA_Category'] == sza_cat)]
            if not subset_df.empty:
                mean_pressure_by_lat = subset_df.groupby('Latitude_Bin')['PRESSURE (MEDIUM TEMPERATURE AT BOUNDARY)'].mean().reset_index()
                mean_pressure_by_lat['Latitude_Mid'] = [interval.mid for interval in mean_pressure_by_lat['Latitude_Bin']]
                
                if not mean_pressure_by_lat.empty:
                    linestyle = '-' if data_type == 'AE' else '--'
                    color = 'orange' if 'Day' in sza_cat else 'purple'
                    plt.plot(mean_pressure_by_lat['Latitude_Mid'], mean_pressure_by_lat['PRESSURE (MEDIUM TEMPERATURE AT BOUNDARY)'], 
                             label=f"{data_type} - {sza_cat}", linestyle=linestyle, color=color, marker='o', markersize=4, alpha=0.8)
    
    if not plt.gca().lines:
        print(f"  - No valid profiles plotted for Pressure vs Latitude (Day vs Night). Skipping.")
        plt.close()
        return

    plt.xlabel('Latitude (degrees)', fontsize=12)
    plt.ylabel('Mean Pressure (Pa)', fontsize=12)
    plt.title('Mean Pressure vs Latitude (Day vs Night Conditions)', fontsize=14)
    plt.yscale('log') # Pressure often on log scale
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.legend(title='Data Type & SZA Category', bbox_to_anchor=(1.05, 1), loc='upper left', fontsize='small')
    plt.tight_layout()

    plot_filename = get_plot_filename(output_folder, plot_num, "pressure_vs_latitude_day_night")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")


def plot_density_vs_latitude_sza_bins(df: pd.DataFrame, output_folder: str, plot_num: int):
    """
    New Plot: Density vs Latitude (low SZA vs high SZA)
    Compares AE and AI mean number density profiles binned by latitude, stratified by low/high SZA.
    """
    print(f"\nGenerating Plot {plot_num:02d}: Density vs Latitude (Low SZA vs High SZA)")

    plot_df = df.dropna(subset=['LATITUDE', 'SOLAR_ZENITH_ANGLE', 'NUMBER_DENSITY', 'Data_Type'])

    if plot_df.empty:
        print("  - Insufficient data for Density vs Latitude (Low SZA vs High SZA) plot. Skipping.")
        return

    # Define Low SZA and High SZA categories
    plot_df['SZA_Category'] = pd.cut(plot_df['SOLAR_ZENITH_ANGLE'], 
                                     bins=[0, 45, 135, 180], 
                                     labels=['Low SZA (0-45°)', 'Mid SZA (45-135°)', 'High SZA (135-180°)'],
                                     include_lowest=True)

    # Bin by latitude
    lat_bins = np.arange(-90, 91, 10) # 10-degree latitude bins
    plot_df['Latitude_Bin'] = pd.cut(plot_df['LATITUDE'], bins=lat_bins, include_lowest=True)

    plt.figure(figsize=(12, 8))

    for data_type in ['AE', 'AI']:
        for sza_cat in ['Low SZA (0-45°)', 'High SZA (135-180°)']: # Focusing on low and high SZA as requested
            subset_df = plot_df[(plot_df['Data_Type'] == data_type) & (plot_df['SZA_Category'] == sza_cat)]
            if not subset_df.empty:
                mean_density_by_lat = subset_df.groupby('Latitude_Bin')['NUMBER_DENSITY'].mean().reset_index()
                mean_density_by_lat['Latitude_Mid'] = [interval.mid for interval in mean_density_by_lat['Latitude_Bin']]
                
                if not mean_density_by_lat.empty:
                    linestyle = '-' if data_type == 'AE' else '--'
                    color = 'teal' if 'Low SZA' in sza_cat else 'maroon'
                    plt.plot(mean_density_by_lat['Latitude_Mid'], mean_density_by_lat['NUMBER_DENSITY'], 
                             label=f"{data_type} - {sza_cat}", linestyle=linestyle, color=color, marker='o', markersize=4, alpha=0.8)
    
    if not plt.gca().lines:
        print(f"  - No valid profiles plotted for Density vs Latitude (Low SZA vs High SZA). Skipping.")
        plt.close()
        return

    plt.xlabel('Latitude (degrees)', fontsize=12)
    plt.ylabel('Mean Number Density (cm⁻³)', fontsize=12)
    plt.title('Mean Number Density vs Latitude (Low vs High SZA Conditions)', fontsize=14)
    plt.yscale('log') # Number density often on log scale
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.legend(title='Data Type & SZA Category', bbox_to_anchor=(1.05, 1), loc='upper left', fontsize='small')
    plt.tight_layout()

    plot_filename = get_plot_filename(output_folder, plot_num, "density_vs_latitude_sza_bins")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")


def plot_temp_latitude_sza_contour(df: pd.DataFrame, output_folder: str, plot_num: int, data_type: str, contour_levels: list = None):
    """
    New Plot: 2D contour: Latitude vs SZA → colored by temperature
    Shows temperature distribution as contours on a Latitude-SZA grid.
    """
    print(f"\nGenerating Plot {plot_num:02d}: Temperature Contours (Latitude vs SZA for {data_type} data)")

    plot_df = df[df['Data_Type'] == data_type].dropna(subset=[
        'LATITUDE', 'SOLAR_ZENITH_ANGLE', 'TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)'
    ])

    if plot_df.empty:
        print(f"  - Insufficient {data_type} data for Temperature Contours (Latitude vs SZA) plot. Skipping.")
        return

    # Define the full range of latitude and SZA bins
    lat_bins = np.arange(-90, 91, 5) # 5-degree latitude bins
    sza_bins = np.arange(0, 181, 5) # 5-degree SZA bins

    # Create binned categories
    plot_df['Latitude_Bin'] = pd.cut(plot_df['LATITUDE'], bins=lat_bins, include_lowest=True)
    plot_df['SZA_Bin'] = pd.cut(plot_df['SOLAR_ZENITH_ANGLE'], bins=sza_bins, include_lowest=True)

    # Calculate mean temperature for each grid cell
    heatmap_data = plot_df.groupby(['Latitude_Bin', 'SZA_Bin'])['TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)'].mean().unstack()

    # Ensure the index and columns are ordered correctly and contain all possible midpoints
    full_lat_midpoints = [interval.mid for interval in pd.IntervalIndex.from_breaks(lat_bins)]
    full_sza_midpoints = [interval.mid for interval in pd.IntervalIndex.from_breaks(sza_bins)]

    heatmap_data = heatmap_data.reindex(index=full_lat_midpoints, columns=full_sza_midpoints)

    if heatmap_data.empty:
        print(f"  - Contouring data for {data_type} is empty after reindexing. Skipping temperature contour (Lat vs SZA) plot.")
        return

    # Create meshgrid for contour plot
    X, Y = np.meshgrid(heatmap_data.columns, heatmap_data.index)
    Z = heatmap_data.values

    plt.figure(figsize=(12, 8))
    
    if contour_levels:
        contourf = plt.contourf(X, Y, Z, levels=contour_levels, cmap='viridis', extend='both')
        contour_lines = plt.contour(X, Y, Z, levels=contour_levels, colors='black', linewidths=0.8, linestyles='solid')
        plt.clabel(contour_lines, inline=1, fontsize=10, fmt='%1.0f')
    else:
        contourf = plt.contourf(X, Y, Z, levels=20, cmap='viridis', extend='both')
    
    plt.colorbar(contourf, label='Temperature (K)')
    plt.xlabel('Solar Zenith Angle (degrees)', fontsize=12)
    plt.ylabel('Latitude (degrees)', fontsize=12)
    plt.title(f'Temperature Contours (Latitude vs SZA) - Akatsuki {data_type}', fontsize=14)
    plt.grid(True, linestyle='--', alpha=0.7)
    plt.tight_layout()

    plot_filename = get_plot_filename(output_folder, plot_num, f"temp_latitude_sza_contours", suffix=f"_{data_type.lower()}")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")

    csv_filename = get_data_filename(output_folder, plot_num, f"temp_latitude_sza_contours_data", suffix=f"_{data_type.lower()}")
    heatmap_data.to_csv(csv_filename)
    print(f"  - Saved contour data to {csv_filename}")


def plot_multi_parameter_ae_ai_difference_profiles(df: pd.DataFrame, output_folder: str, plot_num: int):
    """
    New Plot: Difference plot: AE minus AI profiles for Temperature, Pressure, and Density.
    Compares average profiles across a common radius grid for multiple parameters.
    """
    print(f"\nGenerating Plot {plot_num:02d}: AE-AI Difference Profiles (Temp, Pressure, Density)")

    parameters = {
        'TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)': 'Temperature (K)',
        'PRESSURE (MEDIUM TEMPERATURE AT BOUNDARY)': 'Pressure (Pa)',
        'NUMBER_DENSITY': 'Number Density (cm⁻³)'
    }

    fig, axes = plt.subplots(1, len(parameters), figsize=(6 * len(parameters), 10), sharey=True)
    fig.suptitle('Average Difference Profiles (AE - AI)', fontsize=16)

    # Define a common radius grid for interpolation
    min_rad = df['RADIUS'].min()
    max_rad = df['RADIUS'].max()
    radius_grid = np.arange(np.floor(min_rad), np.ceil(max_rad) + 0.1, 0.1)

    if len(radius_grid) < 2:
        print("  - Common radius range too small for difference profiles. Skipping.")
        plt.close(fig)
        return

    for i, (param_col, param_label) in enumerate(parameters.items()):
        df_ae = df[df['Data_Type'] == 'AE'].dropna(subset=['RADIUS', param_col])
        df_ai = df[df['Data_Type'] == 'AI'].dropna(subset=['RADIUS', param_col])

        if df_ae.empty or df_ai.empty:
            print(f"  - Insufficient AE or AI data for {param_label} difference profile. Skipping this parameter.")
            axes[i].set_title(f'{param_label} (No Data)')
            continue

        avg_ae_param = df_ae.groupby('RADIUS')[param_col].mean().reset_index()
        avg_ai_param = df_ai.groupby('RADIUS')[param_col].mean().reset_index()

        f_ae_param = interp1d(avg_ae_param['RADIUS'], avg_ae_param[param_col], kind='linear', fill_value=np.nan, bounds_error=False)
        f_ai_param = interp1d(avg_ai_param['RADIUS'], avg_ai_param[param_col], kind='linear', fill_value=np.nan, bounds_error=False)

        interp_ae_param = f_ae_param(radius_grid)
        interp_ai_param = f_ai_param(radius_grid)

        param_diff = interp_ae_param - interp_ai_param

        axes[i].plot(param_diff, radius_grid, color='blue', linewidth=2)
        axes[i].axvline(0, color='gray', linestyle='--', alpha=0.7)
        axes[i].set_xlabel(f'Difference (AE - AI) ({param_label.split(" ")[-1].replace(")", "")})', fontsize=12)
        if i == 0: # Only set ylabel for the first subplot
            axes[i].set_ylabel('Radius (km)', fontsize=12)
        axes[i].set_title(f'{param_label} Difference', fontsize=14)
        axes[i].grid(True, linestyle='--', alpha=0.7)

        # Save individual difference data to CSV
        diff_df = pd.DataFrame({'Radius_km': radius_grid, f'{param_label.replace(" ", "_")}_Difference': param_diff})
        csv_filename = get_data_filename(output_folder, plot_num, f"ae_ai_diff_{param_label.lower().replace(' ', '_')}")
        diff_df.to_csv(csv_filename, index=False)
        print(f"  - Saved {param_label} difference data to {csv_filename}")

    plt.tight_layout(rect=[0, 0.03, 1, 0.95])
    plot_filename = get_plot_filename(output_folder, plot_num, "ae_ai_multi_diff_profiles")
    plt.savefig(plot_filename, dpi=300)
    plt.close()
    print(f"  - Saved plot to {plot_filename}")


def main():
    """
    Main function to orchestrate the analysis and visualization for Akatsuki data.
    """
    coding_assistant_id = random.randint(10000, 99999)
    print(f"coding assistant: {coding_assistant_id}")

    # --- IMPORTANT: Configure your CSV file paths here ---
    csv_file_path_ae = "akatsuki_ae_data_combined.csv"
    csv_file_path_ai = "akatsuki_ai_data_combined.csv"
    
    # Create folder for plots and data
    output_folder = create_plots_and_data_folder()

    combined_df = pd.DataFrame()

    # Load AE data
    if os.path.exists(csv_file_path_ae):
        print(f"Loading AE data from {csv_file_path_ae}...")
        df_ae = pd.read_csv(csv_file_path_ae)
        df_ae['Data_Type'] = 'AE'
        combined_df = pd.concat([combined_df, df_ae], ignore_index=True)
        print("AE data loaded.")
    else:
        print(f"Warning: AE CSV file '{csv_file_path_ae}' not found. Some plots may be skipped or incomplete.")

    # Load AI data
    if os.path.exists(csv_file_path_ai):
        print(f"Loading AI data from {csv_file_path_ai}...")
        df_ai = pd.read_csv(csv_file_path_ai)
        df_ai['Data_Type'] = 'AI'
        combined_df = pd.concat([combined_df, df_ai], ignore_index=True)
        print("AI data loaded.")
    else:
        print(f"Warning: AI CSV file '{csv_file_path_ai}' not found. Some plots may be skipped or incomplete.")

    if combined_df.empty:
        print("No data loaded from either AE or AI CSV files. Exiting analysis.")
        return

    print(f"\nTotal rows in combined DataFrame: {len(combined_df)}")
    print("Combined DataFrame Head:\n", combined_df.head())
    print("\nCombined DataFrame Info:")
    combined_df.info()

    # --- Data Cleaning and Type Conversion for Combined DataFrame ---
    columns_to_convert = [
        'EPHEMERIS_SECONDS', 'RADIUS', 'LATITUDE', 'LONGITUDE',
        'GEOPOTENTIAL', 'GEOPOTENTIAL_HEIGHT',
        'PRESSURE (LOWER TEMPERATURE AT BOUNDARY)',
        'PRESSURE (MEDIUM TEMPERATURE AT BOUNDARY)',
        'PRESSURE (HIGHER TEMPERATURE AT BOUNDARY)',
        'TEMPERATURE (LOWER TEMPERATURE AT BOUNDARY)',
        'TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)',
        'TEMPERATURE (HIGHER TEMPERATURE AT BOUNDARY)',
        'NUMBER_DENSITY',
        'SOLAR_ZENITH_ANGLE', 'LOCAL_SOLAR_TIME'
    ]
    
    additional_potential_numeric_cols = [
        'BENDING_ANGLE', 'REFRACTIVITY', 'ELECTRON_DENSITY', 'ABSORPTION', 'NUMBER_DENSITY_H2SO4'
    ]
    for col in additional_potential_numeric_cols:
        if col in combined_df.columns and col not in columns_to_convert:
            columns_to_convert.append(col)

    for col in columns_to_convert:
        if col in combined_df.columns:
            combined_df[col] = pd.to_numeric(combined_df[col], errors='coerce')
    
    if 'UTC_TIME' in combined_df.columns:
        combined_df['UTC_TIME'] = pd.to_datetime(combined_df['UTC_TIME'], errors='coerce')

    # Drop rows where essential plotting columns are NaN for general analysis
    df_cleaned = combined_df.dropna(subset=[
        'RADIUS',
        'TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)',
        'PRESSURE (MEDIUM TEMPERATURE AT BOUNDARY)',
        'NUMBER_DENSITY',
        'FILE_SOURCE',
        'Data_Type'
    ])
    
    if df_cleaned.empty:
        print("Cleaned DataFrame is empty after dropping NaNs for essential plotting columns. Cannot generate plots. Exiting.")
        return

    # --- Information about missing sigma data ---
    print("\n--- Important Note on Sigma (Uncertainty) Data ---")
    sigma_cols = [col for col in combined_df.columns if 'SIGMA' in col.upper()]
    for s_col in sigma_cols:
        if combined_df[s_col].isnull().all():
            print(f"Column '{s_col}' contains only NaN values. Plots requiring this uncertainty data (e.g., Error Bar Envelopes, Error Propagation Bands) cannot be generated with the current data.")
    print("--------------------------------------------------")

    # --- Generate Visualizations ---
    plot_counter = 1

    # 1. Ridgeline Plot (Temperature)
    plot_ridgeline_temperature_profiles(df_cleaned, output_folder, plot_counter)
    plot_counter += 1

    # 2. dT/dz Heatmap (Gradient Map)
    plot_vertical_gradient_heatmap(df_cleaned, output_folder, plot_counter,
                                   parameter='TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)',
                                   param_label='Temperature', data_type='AE')
    plot_counter += 1
    plot_vertical_gradient_heatmap(df_cleaned, output_folder, plot_counter,
                                   parameter='TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)',
                                   param_label='Temperature', data_type='AI')
    plot_counter += 1
    # dN/dz Heatmap (Gradient Map)
    plot_vertical_gradient_heatmap(df_cleaned, output_folder, plot_counter,
                                   parameter='NUMBER_DENSITY',
                                   param_label='Number_Density', data_type='AE')
    plot_counter += 1
    plot_vertical_gradient_heatmap(df_cleaned, output_folder, plot_counter,
                                   parameter='NUMBER_DENSITY',
                                   param_label='Number_Density', data_type='AI')
    plot_counter += 1

    # 3. Correlation Matrix
    plot_correlation_heatmap(df_cleaned, output_folder, plot_counter)
    plot_counter += 1

    # 4. Dual Profile Panel (AE vs AI)
    plot_dual_profile_panel(df_cleaned, output_folder, plot_counter)
    plot_counter += 1

    # 5. AI–AE Difference Profile
    plot_ai_ae_difference_profile(df_cleaned, output_folder, plot_counter)
    plot_counter += 1

    # 6. Shaded Error Bands (SKIPPED due to null sigma data)
    print(f"\nSkipping Plot {plot_counter:02d}: Shaded Error Bands (No valid 'SIGMA' data available).")
    plot_counter += 1

    # 7. Joint Distribution (Temp vs Pressure)
    plot_joint_distribution(df_cleaned, output_folder, plot_counter, data_type='AE')
    plot_counter += 1
    plot_joint_distribution(df_cleaned, output_folder, plot_counter, data_type='AI')
    plot_counter += 1

    # 8. Principal Component Analysis (PCA)
    plot_pca(df_cleaned, output_folder, plot_counter)
    plot_counter += 1
    
    # 9. t-SNE or UMAP Embedding (Using t-SNE)
    plot_tsne_embedding(df_cleaned, output_folder, plot_counter)
    plot_counter += 1

    # 10. Scatterplot Matrix
    plot_scatterplot_matrix(df_cleaned, output_folder, plot_counter)
    plot_counter += 1

    # 11. Wind Shear Proxy Plot (d(log P)/dR)
    plot_wind_shear_proxy(df_cleaned, output_folder, plot_counter, data_type='AE')
    plot_counter += 1
    plot_wind_shear_proxy(df_cleaned, output_folder, plot_counter, data_type='AI')
    plot_counter += 1

    # 12. Boxplot / Violin Plot (Temperature)
    plot_boxplot_violinplot(df_cleaned, output_folder, plot_counter,
                            parameter='TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)',
                            param_label='Temperature')
    plot_counter += 1
    # Boxplot / Violin Plot (Pressure)
    plot_boxplot_violinplot(df_cleaned, output_folder, plot_counter,
                            parameter='PRESSURE (MEDIUM TEMPERATURE AT BOUNDARY)',
                            param_label='Pressure')
    plot_counter += 1

    # 13. Surface Plot (Altitude vs Time vs Temp) - as 2D Heatmap
    plot_surface_plot_proxy(df_cleaned, output_folder, plot_counter, data_type='AE')
    plot_counter += 1
    plot_surface_plot_proxy(df_cleaned, output_folder, plot_counter, data_type='AI')
    plot_counter += 1

    # 14. Quiver Plot (SKIPPED - not directly applicable to scalar profiles)
    print(f"\nSkipping Plot {plot_counter:02d}: Quiver Plot (Requires vector fields, not directly applicable to scalar profiles).")
    plot_counter += 1

    # 15. Latitudinal Heatmap (Mean Temp vs Latitude and Radius)
    plot_latitudinal_heatmap(df_cleaned, output_folder, plot_counter,
                             parameter='TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)',
                             param_label='Temperature', data_type='AE')
    plot_counter += 1
    plot_latitudinal_heatmap(df_cleaned, output_folder, plot_counter,
                             parameter='TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)',
                             param_label='Temperature', data_type='AI')
    plot_counter += 1

    # 16. SZA-Binned Profiles (Temperature)
    plot_sza_binned_profiles(df_cleaned, output_folder, plot_counter,
                             parameter='TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)',
                             param_label='Temperature')
    plot_counter += 1

    # 17. Hovmöller-Like Plot (Temp Difference)
    plot_hovmoller_like_plot(df_cleaned, output_folder, plot_counter)
    plot_counter += 1

    # 18. Profile Entropy or Variability Map (Temperature)
    plot_profile_variability_map(df_cleaned, output_folder, plot_counter,
                                 parameter='TEMPERATURE (MEDIUM TEMPERATURE AT BOUNDARY)',
                                 param_label='Temperature')
    plot_counter += 1

    # 19. Refractivity vs Radius (Colored by SZA)
    if 'REFRACTIVITY' in df_cleaned.columns and df_cleaned['REFRACTIVITY'].count() > 0:
        plot_refractivity_vs_radius_colored_by_sza(df_cleaned, output_folder, plot_counter, data_type='AE')
        plot_counter += 1
        plot_refractivity_vs_radius_colored_by_sza(df_cleaned, output_folder, plot_counter, data_type='AI')
        plot_counter += 1
    else:
        print(f"\nSkipping Plot {plot_counter:02d}: Refractivity vs Radius (Colored by SZA) (Refractivity column not found or all null).")
        plot_counter += 1

    # 20. RMSE / Bias Profile (Temperature)
    plot_rmse_bias_profile(df_cleaned, output_folder, plot_counter)
    plot_counter += 1

    # --- EXISTING NEW PLOTS ---
    # 21. Latitude vs Longitude (Map Projection)
    plot_latitude_vs_longitude(df_cleaned, output_folder, plot_counter)
    plot_counter += 1

    # 22. SZA (Solar Zenith Angle) vs Local Time
    plot_sza_vs_local_time(df_cleaned, output_folder, plot_counter)
    plot_counter += 1

    # 23. Altitude vs Latitude
    plot_altitude_vs_latitude(df_cleaned, output_folder, plot_counter)
    plot_counter += 1

    # 24. Altitude vs Longitude
    plot_altitude_vs_longitude(df_cleaned, output_folder, plot_counter)
    plot_counter += 1

    # 25. Local Time vs Longitude
    plot_local_time_vs_longitude(df_cleaned, output_folder, plot_counter)
    plot_counter += 1

    # 26. AI/AE Temperature vs SZA
    plot_temperature_vs_sza(df_cleaned, output_folder, plot_counter)
    plot_counter += 1

    # 27. SZA vs Latitude
    plot_sza_vs_latitude(df_cleaned, output_folder, plot_counter)
    plot_counter += 1

    # 28. SZA vs Longitude
    plot_sza_vs_longitude(df_cleaned, output_folder, plot_counter)
    plot_counter += 1

    # 29. Temperature Contours (Altitude vs Latitude) - FIX APPLIED HERE
    temperature_contour_levels = [180, 200, 220] # Example temperature levels in Kelvin
    plot_temperature_altitude_latitude_contours(df_cleaned, output_folder, plot_counter, data_type='AE', contour_levels=temperature_contour_levels)
    plot_counter += 1
    plot_temperature_altitude_latitude_contours(df_cleaned, output_folder, plot_counter, data_type='AI', contour_levels=temperature_contour_levels)
    plot_counter += 1

    # --- NEWLY ADDED PLOTS FOR ZONAL/LT/SZA AVERAGING ---

    # 30. Temperature vs Latitude (zonal mean for LT 6–18)
    plot_temp_vs_latitude_lt_binned(df_cleaned, output_folder, plot_counter)
    plot_counter += 1

    # 31. Pressure vs Latitude (nighttime vs daytime)
    plot_pressure_vs_latitude_day_night(df_cleaned, output_folder, plot_counter)
    plot_counter += 1

    # 32. Density vs Latitude (low SZA vs high SZA)
    plot_density_vs_latitude_sza_bins(df_cleaned, output_folder, plot_counter)
    plot_counter += 1

    # 33. 2D contour: Latitude vs SZA → colored by temperature (for AE)
    plot_temp_latitude_sza_contour(df_cleaned, output_folder, plot_counter, data_type='AE', contour_levels=[180, 200, 220])
    plot_counter += 1
    # 34. 2D contour: Latitude vs SZA → colored by temperature (for AI)
    plot_temp_latitude_sza_contour(df_cleaned, output_folder, plot_counter, data_type='AI', contour_levels=[180, 200, 220])
    plot_counter += 1

    # 35. Difference plot: AE minus AI profiles (Temperature, Pressure, Density)
    plot_multi_parameter_ae_ai_difference_profiles(df_cleaned, output_folder, plot_counter)
    plot_counter += 1


    print("\n--- All requested visualizations generated and saved. ---")

if __name__ == "__main__":
    main()
