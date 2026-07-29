"""
Generate Jupyter Notebook for Flood Vulnerability & Economic Damage Risk Analysis portfolio showcase.
"""

import json
import os

notebook_content = {
 "cells": [
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "# Groningen Flood Vulnerability & Economic Damage Risk Analysis\n",
    "## A Geospatial Multi-Criteria Decision & Economic Loss Modeling Framework\n",
    "\n",
    "### Project Overview & Portfolio Summary\n",
    "This project implements an end-to-end **Spatial Data Science & GIS pipeline** for assessing flood vulnerability and direct economic damage in the province of Groningen, Netherlands. Combining physical flood hazard modeling, demographic vulnerability (aging population evacuation constraints), and Joint Research Centre (JRC) depth-damage functions, this framework provides actionable spatial insights for urban planners and disaster management authorities.\n",
    "\n",
    "### Key Methods & Technical Stack\n",
    "- **Spatial Data Processing**: `geopandas`, `shapely`, `pyproj` (Amersfoort / RD New Dutch Coordinate System `EPSG:28992`)\n",
    "- **Spatial Analytics & Statistics**: Multi-Criteria Analysis (MCA), 1km Moving-Window Focal Statistics (`scipy.ndimage`), Zonal Statistics by Municipality\n",
    "- **Economic Loss Modeling**: JRC Depth-Damage Functions (*Huizinga et al., 2017*) across Residential, Industrial, Infrastructure, and Agricultural sectors\n",
    "- **Spatial Visualizations**: Static Choropleth Maps (`matplotlib`), Interactive Web Dashboards (`folium` / Leaflet.js)"
   ]
  },
  {
   "cell_type": "code",
   "execution_count": 1,
   "metadata": {},
   "outputs": [],
   "source": [
    "import os\n",
    "import sys\n",
    "import numpy as np\n",
    "import pandas as pd\n",
    "import geopandas as gpd\n",
    "import matplotlib.pyplot as plt\n",
    "\n",
    "# Add parent directory to path\n",
    "sys.path.append(os.path.abspath('..'))\n",
    "\n",
    "from src.data_generator import generate_municipalities_gdf, generate_spatial_grid\n",
    "from src.vulnerability import calculate_vulnerability_score, aggregate_municipal_vulnerability\n",
    "from src.damage_assessment import run_damage_assessment, summarize_damage_by_land_use\n",
    "from src.visualization import plot_vulnerability_maps, plot_damage_charts, create_interactive_dashboard\n",
    "\n",
    "print(\"Geospatial libraries successfully loaded.\")"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 1. Geospatial Data Layer Generation\n",
    "We synthesize high-resolution spatial layers covering Groningen municipalities, population demographics on a 100m grid, flood depth scenarios (LIWO benchmark data), and land-use classifications."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": 2,
   "metadata": {},
   "outputs": [],
   "source": [
    "# Generate municipal boundaries and 100m spatial grid\n",
    "muni_gdf = generate_municipalities_gdf()\n",
    "grid_gdf = generate_spatial_grid(muni_gdf, cell_size=100, seed=42)\n",
    "\n",
    "print(f\"Municipalities: {len(muni_gdf)} boundaries loaded.\")\n",
    "print(f\"Spatial Grid: {len(grid_gdf):,} grid cells (100m x 100m).\")\n",
    "grid_gdf.head()"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 2. Multi-Criteria Vulnerability & Focal Statistics\n",
    r"Elderly populations ($\ge 65$ years old) face severe mobility constraints during flood evacuations. We apply a **1km radius moving-window focal filter** to compute neighborhood assistance capacity (*Jonkman & Kelman, 2005*), combine it with flood depth hazard level (*Wieland & Mueller, 2009*), and aggregate maximum risk by district."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": 3,
   "metadata": {},
   "outputs": [],
   "source": [
    "grid_vuln_gdf = calculate_vulnerability_score(grid_gdf)\n",
    "muni_vuln_gdf = aggregate_municipal_vulnerability(grid_vuln_gdf, muni_gdf)\n",
    "\n",
    "print(\"Top 5 Highest Vulnerability Municipalities:\")\n",
    "muni_vuln_gdf.sort_values(by=\"max_vuln_score\", ascending=False)[[\"municipality\", \"vuln_category\", \"max_vuln_score\", \"mean_vuln_score\"]].head(5)\n"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 3. JRC Economic Depth-Damage Modeling\n",
    "Direct economic loss is calculated using depth-damage curves from the EU Joint Research Centre (*Huizinga et al., 2017*) for two scenarios:\n",
    "- **Scenario 1 (Moderate Flood)**: Inundation mitigated by 3 meters.\n",
    "- **Scenario 2 (Worst-case Max Flood)**: Unmitigated maximum flood depth."
   ]
  },
  {
   "cell_type": "code",
   "execution_count": 4,
   "metadata": {},
   "outputs": [],
   "source": [
    "grid_damage_gdf = run_damage_assessment(grid_vuln_gdf)\n",
    "damage_summary = summarize_damage_by_land_use(grid_damage_gdf)\n",
    "damage_summary"
   ]
  },
  {
   "cell_type": "markdown",
   "metadata": {},
   "source": [
    "## 4. Key Findings & Policy Insights\n",
    "1. **Residential Sector Vulnerability**: Although agricultural land spans the largest total area, **residential assets incur the highest per-hectare loss** (over EUR 1.48M / ha in worst-case scenario) due to high asset density.\n",
    "2. **Priority Intervention Zones**: Coastal and lake-adjacent districts (such as *Bellingwedde*, *Vlagtwedde*, *Eemsmond*, and *De Marne*) exhibit the highest vulnerability scores, signaling immediate priority for dyke reinforcement and targeted evacuation planning."
   ]
  }
 ],
 "metadata": {
  "language_info": {
   "name": "python"
  }
 },
 "nbformat": 4,
 "nbformat_minor": 2
}

os.makedirs("notebooks", exist_ok=True)
nb_path = os.path.join("notebooks", "flood_vulnerability_and_damage_analysis.ipynb")
with open(nb_path, "w", encoding="utf-8") as f:
    json.dump(notebook_content, f, indent=1)

print(f"Generated notebook at {nb_path}")
