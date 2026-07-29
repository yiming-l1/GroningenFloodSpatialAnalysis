# Spatial Analysis of Flood Vulnerability & Economic Damage in Groningen

[![Python 3.12](https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![GeoPandas](https://img.shields.io/badge/GeoPandas-Spatial_Data-139C55?style=for-the-badge&logo=python&logoColor=white)](https://geopandas.org)
[![Folium](https://img.shields.io/badge/Folium-Interactive_Dashboard-77B800?style=for-the-badge&logo=leaflet&logoColor=white)](https://python-visualization.github.io/folium/)

An end-to-end **Spatial Data Science & Geospatial AI framework** for evaluating flood vulnerability, demographic evacuation risk, and monetary economic damage in the province of Groningen, Netherlands.

---

## 🌟 Executive Summary

Due to global warming, sea-level rise, and increasing extreme precipitation events, two-thirds of the Netherlands is vulnerable to flooding. The province of **Groningen**—located along the North Sea coast with major rivers and estuarine bays—faces severe flood risk impacting over 230,000 residents, critical infrastructure, agriculture, and coastal ports.

This project reconstructs and elevates static GIS spatial models into a **modular, high-performance Python spatial analysis pipeline**. It integrates physical flood depth scenarios with social vulnerability metrics and Joint Research Centre (JRC) depth-damage functions.

---

## 🛠️ Tools, Methods & Technical Stack

For job application showcases, the core methods and technical competencies demonstrated in this project include:

| Category | Tools & Libraries Used | Methodology / Techniques |
| :--- | :--- | :--- |
| **Spatial Data Processing** | `GeoPandas`, `Shapely`, `PyPROJ`, `Rasterio` | Coordinate reference transformations (Dutch `EPSG:28992`), polygon geometry operations, grid indexing |
| **Spatial Statistics & AI** | `SciPy` (`ndimage`), `NumPy`, `Pandas` | **Focal Moving-Window Statistics** (1km neighborhood assistance window), **Zonal Statistics** |
| **Decision Science & Risk** | Custom Python Risk Engine | **Multi-Criteria Analysis (MCA)** combining social and physical hazards |
| **Economic Loss Assessment**| JRC EU Benchmark Functions | **Depth-Damage Curves** (*Huizinga et al., 2017*) for Residential, Industrial, Infrastructure, & Agricultural land use |
| **Visualization & Reporting**| `Matplotlib`, `Seaborn`, `Folium` (Leaflet.js) | Static publication-grade choropleths & **Interactive Web Map Dashboards** |

---

## 📐 Methodology Architecture

```
                                 ┌─────────────────────────────────┐
                                 │ Population Demographics (100m)  │
                                 └────────────────┬────────────────┘
                                                  │
                                                  ▼
                                 ┌─────────────────────────────────┐
                                 │ 1km Focal Moving Window Filter  │
                                 │ (Elderly Evacuation Capacity)   │
                                 └────────────────┬────────────────┘
                                                  │
 ┌───────────────────────────────┐                │
 │ LIWO Inundation Raster (100m) │                │
 └───────────────┬───────────────┘                │
                 │                                │
                 ▼                                ▼
 ┌───────────────────────────────┐ ┌───────────────────────────────┐
 │ Multi-Criteria Risk Analysis  ├─┤ Composite Vulnerability Score │
 └───────────────┬───────────────┘ └───────────────┬───────────────┘
                 │                                │
                 ▼                                ▼
 ┌───────────────────────────────┐ ┌───────────────────────────────┐
 │   JRC Depth-Damage Curves     │ │ Municipal Zonal Statistics    │
 │ (Huizinga et al., 2017 Model) │ │  (Max District Risk Tiers)    │
 └───────────────┬───────────────┘ └───────────────────────────────┘
                 │
                 ▼
 ┌───────────────────────────────┐
 │ Total (€) & Unit (€/ha) Damage│
 └───────────────────────────────┘
```

### 1. Social Vulnerability & Focal Statistics
- **Demographic Mobility Index**: Elderly residents ($\ge 65$ years) face physical evacuation limitations during emergency flood events (*Jonkman & Kelman, 2005*).
- **1km Focal Moving Window**: Calculates the localized mean percentage of elders within a 1km neighborhood using Gaussian/uniform moving window filters (`scipy.ndimage.uniform_filter`), modeling whether local populations can self-evacuate or require emergency assistance.

### 2. Multi-Criteria Vulnerability Classification
Combines demographic vulnerability with physical inundation hazard levels (*Wieland & Mueller, 2009*):
$$\text{Composite Vulnerability Index} = \frac{\text{Elder Vulnerability Class} \times \text{Flood Depth Risk Level}}{9.0}$$

### 3. JRC Depth-Damage Modeling
Direct monetary loss is calculated cell-by-cell ($100\text{m} \times 100\text{m} = 1\text{ hectare}$) across two flooding scenarios:
- **Scenario 1 (Moderate Flood)**: Hazard mitigated by 3m levee protection.
- **Scenario 2 (Worst-case Flood)**: Unmitigated maximum inundation depth.

| Land Use Class | Max Asset Value (€/m²) | 1m Depth Factor | 3m Depth Factor | 6m Depth Factor |
| :--- | :---: | :---: | :---: | :---: |
| **Residential** | €1,315.80 | 0.08 | 0.21 | 0.57 |
| **Industry** | €100.00 | 0.05 | 0.22 | 1.00 |
| **Infrastructure** | €60.00 | 0.30 | 0.65 | 1.00 |
| **Agriculture** | €1.55 | 0.65 | 0.97 | 1.00 |

---

## 📊 Key Findings & Economic Results

From the automated execution of the pipeline:

| Land Use Class | Scenario 1 Total (€) | Scenario 1 (€/ha) | Scenario 2 Total (€) | Scenario 2 (€/ha) |
| :--- | :---: | :---: | :---: | :---: |
| **Residential** | EUR 4.18 Billion | EUR 108,512 / ha | **EUR 57.19 Billion** | **EUR 1,484,878 / ha** |
| **Industry** | EUR 409.1 Million | EUR 84,813 / ha | EUR 3.08 Billion | EUR 637,642 / ha |
| **Infrastructure** | EUR 464.0 Million | EUR 31,182 / ha | EUR 3.30 Billion | EUR 221,861 / ha |
| **Agriculture** | EUR 223.5 Million | EUR 1,631 / ha | EUR 1.26 Billion | EUR 9,228 / ha |
| **TOTAL LOSS** | **EUR 5.28 Billion** | - | **EUR 64.83 Billion** | - |

### Core Insights for Spatial Planning
1. **Residential Exposure**: While agriculture occupies the largest land area, **residential assets account for over 88% of total monetary damage** and suffer an extreme intensity of **~€1.48M / hectare** in unmitigated flood events.
2. **High-Risk Districts**: Municipalities situated near coastal dykes and estuarine lakes—specifically **Bellingwedde**, **Vlagtwedde**, **Pekela**, **Eemsmond**, and **De Marne**—exhibit the highest max vulnerability tiers, marking them as critical targets for dyke reinforcement and emergency preparedness.

---

## 📁 Repository Structure

```
FloodRisk/
│
├── main.py                      # Main CLI driver script executing end-to-end pipeline
├── requirements.txt             # Project dependencies (GeoPandas, Rasterio, Folium, etc.)
│
├── src/                         # Modular Python GIS Engine
│   ├── __init__.py
│   ├── data_generator.py        # Synthesizes Groningen administrative vector & 100m grid layers
│   ├── vulnerability.py         # Implements 1km focal moving window & MCA vulnerability index
│   ├── damage_assessment.py     # JRC depth-damage loss assessment & vectorized calculators
│   └── visualization.py         # Matplotlib choropleths & Folium interactive web dashboard
│
├── notebooks/                   # Interactive Portfolio Notebook
│   └── flood_vulnerability_and_damage_analysis.ipynb
│
├── outputs/                     # Exported Publication Visualizations
│   ├── vulnerability_maps.png
│   └── damage_assessment_charts.png
│
└── reports/                     # Exported Interactive Web Dashboard
    └── interactive_flood_map.html
```

---

## 🚀 Quick Start Guide

### 1. Clone & Setup Environment
```bash
git clone https://github.com/your-username/Groningen-Flood-Risk-Analysis.git
cd Groningen-Flood-Risk-Analysis

# Create & activate virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Run Analysis Pipeline
```bash
python main.py
```

### 3. Open Interactive Dashboard
Open `reports/interactive_flood_map.html` in any modern browser to explore municipal risk layers interactively.

---

## 📄 License

This project is open-source under the [MIT License](LICENSE).
