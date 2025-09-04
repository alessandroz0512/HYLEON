import pandas as pd
import numpy as np
import os

# Parameters
num_cells = 10
efficiency_threshold = 10  # Minimum acceptable efficiency (percentage)
degradation_factor_min = 0.998
degradation_factor_max = 0.99995

# Function to generate cell data with realistic degradation and rare damage
def generate_cell_data_with_degradation(total_irradiance, num_cells, efficiency_threshold, degradation_factor):
    cell_data = {}

    if total_irradiance > 0:
        cell_irradiance = np.random.uniform(
            low=total_irradiance / num_cells * 0.9,  
            high=total_irradiance / num_cells * 1.1,
            size=num_cells
        )
    else:
        cell_irradiance = np.zeros(num_cells)

    cell_efficiencies = []
    for cell in range(num_cells):
        # Apply degradation factor
        cell_irr = cell_irradiance[cell] * degradation_factor[cell]

        # Normal efficiency calculation
        efficiency = (np.random.uniform(90, 100) * degradation_factor[cell]) if cell_irr > 0 else 0

        # 1% probability of extreme degradation (rare damage event)
        if np.random.rand() < 0.01:
            efficiency = 1  # Critical damage to the cell

        cell_efficiencies.append(efficiency)
        cell_data[f"Cell{cell+1}_Irradiance"] = cell_irr
        cell_data[f"Cell{cell+1}_Efficiency"] = efficiency
        cell_data[f"Cell{cell+1}_Voltage"] = cell_irr * np.random.uniform(0.1, 0.2) if cell_irr > 0 else 0
        cell_data[f"Cell{cell+1}_Current"] = cell_irr * np.random.uniform(0.5, 1.5) if cell_irr > 0 else 0

    # System Status Logic
    avg_efficiency = np.mean(cell_efficiencies) if len(cell_efficiencies) > 0 else 0
    if total_irradiance < 150:
        system_status = "Green"
    elif any(eff < efficiency_threshold for eff in cell_efficiencies):
        system_status = "Red"
    elif any(eff < avg_efficiency * 0.95 for eff in cell_efficiencies):
        system_status = "Yellow"
    else:
        system_status = "Green"

    cell_data["System_Status"] = system_status
    return cell_data

# Process all station files
data_folder = "path_to_your_folder"
final_dataset = []

for file in os.listdir(data_folder):
    if file.endswith(".csv"):
        file_path = os.path.join(data_folder, file)
        station_id = file.split(".")[0]

        print(f"Processing {file}...")

        df = pd.read_csv(file_path)
        df["Station"] = station_id  

        # Generate Gaussian degradation factor per day
        degradation_factor = np.random.normal(loc=0.9999, scale=0.0001, size=num_cells)
        
        # Ensure degradation factor stays within min and max bounds
        degradation_factor = np.clip(degradation_factor, degradation_factor_min, degradation_factor_max)

        cell_data_list = []
        for _, row in df.iterrows():
            cell_data = generate_cell_data_with_degradation(row["lmd_totalirrad"], num_cells, efficiency_threshold, degradation_factor)
            cell_data_list.append(cell_data)

            # Update degradation factor for the next row with small random decay
            daily_degradation = np.random.uniform(degradation_factor_min, degradation_factor_max, num_cells)
            degradation_factor *= daily_degradation
            degradation_factor = np.clip(degradation_factor, degradation_factor_min, degradation_factor_max)

        new_cell_data_df = pd.DataFrame(cell_data_list)
        df = pd.concat([df, new_cell_data_df], axis=1)
        final_dataset.append(df)

df_final = pd.concat(final_dataset, ignore_index=True)
df_final.to_csv("merged_dataset.csv", index=False)

print("Merged dataset created and saved as 'merged_dataset.csv'!")
