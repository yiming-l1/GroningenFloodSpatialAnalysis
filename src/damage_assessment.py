"""
Economic Flood Damage Assessment Module.
Implements Joint Research Centre (JRC) global/EU depth-damage curves
(Huizinga et al., 2017) for Residential, Industry, Infrastructure, and Agriculture classes.
Calculates direct monetary loss (EUR total) and average unit damage (EUR/hectare).
Optimized with NumPy vectorization for high performance.
"""

import numpy as np
import pandas as pd


# JRC Depth-Damage curves for Netherlands assets (Huizinga et al., 2017)
JRC_DAMAGE_CURVES = {
    1: {
        "name": "Residential",
        "max_value_sqm": 1315.8,
        "depths": [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0],
        "factors": [0.0, 0.08, 0.11, 0.21, 0.42, 0.55, 0.57]
    },
    2: {
        "name": "Industry",
        "max_value_sqm": 100.0,
        "depths": [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0],
        "factors": [0.0, 0.05, 0.18, 0.22, 0.60, 1.00, 1.00]
    },
    3: {
        "name": "Infrastructure",
        "max_value_sqm": 60.0,
        "depths": [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0],
        "factors": [0.0, 0.30, 0.43, 0.65, 0.82, 1.00, 1.00]
    },
    4: {
        "name": "Agriculture",
        "max_value_sqm": 1.55,
        "depths": [0.0, 1.0, 2.0, 3.0, 4.0, 5.0, 6.0],
        "factors": [0.0, 0.65, 0.90, 0.97, 1.00, 1.00, 1.00]
    }
}


def _compute_vectorized_damage_for_scenario(gdf, scenario_col, cell_area_sqm):
    """
    Vectorized calculation of damage factors and euro values across all cells.
    """
    factors = np.zeros(len(gdf), dtype=float)
    damages = np.zeros(len(gdf), dtype=float)
    
    land_uses = gdf["land_use"].values
    depths = gdf[scenario_col].values
    
    for code, info in JRC_DAMAGE_CURVES.items():
        mask = (land_uses == code) & (depths > 0.0)
        if not np.any(mask):
            continue
            
        sub_depths = depths[mask]
        # Interpolate damage factors for depth array
        sub_factors = np.interp(sub_depths, info["depths"], info["factors"], left=0.0, right=info["factors"][-1])
        sub_damages = sub_factors * info["max_value_sqm"] * cell_area_sqm
        
        factors[mask] = sub_factors
        damages[mask] = sub_damages
        
    return np.round(factors, 4), np.round(damages, 2)


def run_damage_assessment(grid_gdf, cell_area_sqm=10000.0):
    """
    Runs damage assessment across the grid for Scenario 1 and Scenario 2.
    """
    gdf = grid_gdf.copy()
    
    f1, d1 = _compute_vectorized_damage_for_scenario(gdf, "flood_depth_scen1", cell_area_sqm)
    f2, d2 = _compute_vectorized_damage_for_scenario(gdf, "flood_depth_scen2", cell_area_sqm)
    
    gdf["damage_factor_scen1"] = f1
    gdf["damage_euro_scen1"] = d1
    gdf["damage_factor_scen2"] = f2
    gdf["damage_euro_scen2"] = d2
    
    return gdf


def summarize_damage_by_land_use(grid_gdf):
    """
    Generates summary table comparing total loss (EUR) and average loss (EUR/ha)
    by land-use category for Scenario 1 vs Scenario 2.
    """
    records = []
    
    for code, info in JRC_DAMAGE_CURVES.items():
        sub = grid_gdf[grid_gdf["land_use"] == code]
        count = len(sub)
        area_ha = count  # 1 cell = 1 hectare
        
        tot_d1 = sub["damage_euro_scen1"].sum()
        avg_d1 = sub["damage_euro_scen1"].mean() if count > 0 else 0.0
        
        tot_d2 = sub["damage_euro_scen2"].sum()
        avg_d2 = sub["damage_euro_scen2"].mean() if count > 0 else 0.0
        
        records.append({
            "land_use_code": code,
            "land_use_name": info["name"],
            "cell_count": count,
            "area_hectares": area_ha,
            "scen1_total_euro": tot_d1,
            "scen1_avg_euro_per_ha": avg_d1,
            "scen2_total_euro": tot_d2,
            "scen2_avg_euro_per_ha": avg_d2
        })
        
    summary_df = pd.DataFrame(records)
    return summary_df
