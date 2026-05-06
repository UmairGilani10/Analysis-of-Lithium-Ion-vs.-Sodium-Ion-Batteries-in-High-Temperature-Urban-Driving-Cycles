import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.io import loadmat

# --- NASA DATA PARSER ---
def load_nasa_data(file_path):
    """
    NASA files are stored in .mat (MATLAB) format with a deeply nested structure.
    Hierarchy: Data -> Battery ID -> cycle -> type / data
    """
    # Load the MATLAB file into a Python dictionary
    data = loadmat(file_path)
    
    # Extract the battery identifier (e.g., 'B0005')
    battery_id = list(data.keys())[-1]
    
    # Navigate the nested structure to reach the cycle data
    cycles = data[battery_id][0][0][0]
    
    capacity = []
    cycle_count = []
    
    for i in range(len(cycles)):
        # Check the 'type' of cycle; we only want 'discharge' for SOH analysis
        cycle_type = cycles[i][0][0]
        
        if cycle_type == 'discharge':
            # Index 6 typically contains the 'capacity' measurement in Ah
            cap = cycles[i][6][0][0]
            capacity.append(cap)
            cycle_count.append(len(capacity))
            
    return pd.DataFrame({'Cycle': cycle_count, 'Capacity': capacity})

# --- MENDELEY DATA PARSER ---
def load_mendeley_data(file_path):
    """
    Mendeley datasets are usually CSVs with thousands of rows per cycle.
    We need to 'collapse' these rows to find the max capacity per cycle index.
    """
    df = pd.read_csv(file_path)
    
    # Group by the cycle number and take the maximum Discharge Capacity recorded
    # This represents the total energy the battery held for that specific cycle
    summary = df.groupby('Cycle_Index')['Discharge_Capacity(Ah)'].max().reset_index()
    
    return summary

# --- VISUALIZATION ENGINE ---
def plot_aging_comparison(nasa_df, mendeley_df):
    plt.figure(figsize=(10, 5))
    
    # Plotting NASA trend (typically shows 'capacity fade' over ~160 cycles)
    plt.plot(nasa_df['Cycle'], nasa_df['Capacity'], label='NASA Dataset', color='#1f77b4')
    
    # Plotting Mendeley trend (often higher cycle counts, e.g., 1000+)
    plt.plot(mendeley_df['Cycle_Index'], mendeley_df['Discharge_Capacity(Ah)'], label='Mendeley Dataset', color='#d62728')
    
    # Add a horizontal line at 80% of the initial capacity (Standard End-of-Life marker)
    initial_cap = nasa_df['Capacity'].iloc[0]
    plt.axhline(y=initial_cap * 0.8, color='black', linestyle='--', label='80% SOH (EOL)')
    
    plt.title('Lithium-ion Capacity Degradation Comparison')
    plt.xlabel('Cycle Number')
    plt.ylabel('Discharge Capacity (Ah)')
    plt.legend()
    plt.grid(alpha=0.3)
    plt.show()

# --- EXAMPLE USAGE ---
# nasa_results = load_nasa_data('B0005.mat')
# mendeley_results = load_mendeley_data('HNEI_data.csv')
# plot_aging_comparison(nasa_results, mendeley_results)