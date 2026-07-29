"""
Main Execution Script for Groningen Flood Vulnerability & Economic Damage Analysis.
Runs the complete geospatial data pipeline from data synthesis to spatial modeling,
vulnerability scoring, JRC damage assessment, and dashboard export.
"""

import sys
import os
import pandas as pd

from src.data_generator import generate_municipalities_gdf, generate_spatial_grid
from src.vulnerability import calculate_vulnerability_score, aggregate_municipal_vulnerability
from src.damage_assessment import run_damage_assessment, summarize_damage_by_land_use
from src.visualization import plot_vulnerability_maps, plot_damage_charts, create_interactive_dashboard


def main():
    print("=" * 70)
    print("  GRONINGEN FLOOD VULNERABILITY & ECONOMIC DAMAGE RISK PIPELINE  ")
    print("=" * 70)
    
    # Step 1: Synthesize Geospatial Data Layers
    print("\n[1/5] Synthesizing Spatial Data Layers for Groningen, Netherlands...")
    muni_gdf = generate_municipalities_gdf()
    grid_gdf = generate_spatial_grid(muni_gdf, cell_size=100, seed=42)
    print(f"      -> Generated {len(muni_gdf)} municipal boundary polygons.")
    print(f"      -> Generated {len(grid_gdf)} 100m grid cells with demography, land-use, & flood depth.")

    # Step 2: Multi-Criteria Vulnerability & Focal Statistics
    print("\n[2/5] Running Multi-Criteria Vulnerability Analysis (1km Focal Window)...")
    grid_vuln_gdf = calculate_vulnerability_score(grid_gdf)
    muni_vuln_gdf = aggregate_municipal_vulnerability(grid_vuln_gdf, muni_gdf)
    print("      -> Completed 1km moving window focal statistics for elderly demographic vulnerability.")
    print("      -> Zonal statistics aggregated (maximum vulnerability per district).")

    # Step 3: JRC Depth-Damage Assessment
    print("\n[3/5] Computing Economic Losses via JRC Depth-Damage Curves...")
    grid_damage_gdf = run_damage_assessment(grid_vuln_gdf)
    damage_summary = summarize_damage_by_land_use(grid_damage_gdf)
    
    # Print Summary Table
    print("\n" + "-" * 75)
    print("                 ECONOMIC DAMAGE ASSESSMENT SUMMARY TABLE                  ")
    print("-" * 75)
    print(f"{'Land Use Class':<18} | {'Scen 1 Total (EUR)':<16} | {'Scen 1 (EUR/ha)':<13} | {'Scen 2 Total (EUR)':<16} | {'Scen 2 (EUR/ha)':<13}")
    print("-" * 75)
    for _, row in damage_summary.iterrows():
        print(f"{row['land_use_name']:<18} | EUR {row['scen1_total_euro']:>10,.0f} | EUR {row['scen1_avg_euro_per_ha']:>7,.0f} | EUR {row['scen2_total_euro']:>10,.0f} | EUR {row['scen2_avg_euro_per_ha']:>7,.0f}")
    print("-" * 75)
    
    tot1 = damage_summary["scen1_total_euro"].sum()
    tot2 = damage_summary["scen2_total_euro"].sum()
    print(f"{'TOTAL DAMAGE':<18} | EUR {tot1:>10,.0f} | {'-':>11} | EUR {tot2:>10,.0f} | {'-':>11}")
    print("-" * 75)

    # Step 4: Display Top Vulnerable Municipalities
    print("\n[4/5] Top High-Vulnerability Municipalities:")
    top_muni = muni_vuln_gdf.sort_values(by="max_vuln_score", ascending=False)[["municipality", "vuln_category", "max_vuln_score"]].head(5)
    for idx, row in top_muni.iterrows():
        print(f"      - {row['municipality']:<20}: Tier = {row['vuln_category']:<15} (Max Vuln Score = {row['max_vuln_score']:.3f})")

    # Step 5: Render Static Maps and Web Dashboard
    print("\n[5/5] Exporting Visualizations and Web Map Dashboard...")
    map_path = plot_vulnerability_maps(grid_damage_gdf, muni_vuln_gdf, output_dir="outputs")
    chart_path = plot_damage_charts(damage_summary, output_dir="outputs")
    html_path = create_interactive_dashboard(muni_vuln_gdf, output_dir="reports")

    print("\n" + "=" * 70)
    print("  ANALYSIS PIPELINE COMPLETED SUCCESSFULLY!  ")
    print(f"  - Static Maps: {map_path}")
    print(f"  - Damage Charts: {chart_path}")
    print(f"  - Web Dashboard: {html_path}")
    print("=" * 70)


if __name__ == "__main__":
    main()
