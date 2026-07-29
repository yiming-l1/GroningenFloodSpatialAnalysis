"""
Visualization Module for Groningen Spatial Analysis.
Generates publication-quality static maps (Matplotlib/GeoPandas)
and interactive Folium web dashboards for spatial analytics portfolios.
"""

import os
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors
import geopandas as gpd
import folium


def plot_vulnerability_maps(grid_gdf, municipal_vuln_gdf, output_dir="outputs"):
    """
    Generates static publication-ready maps of flood vulnerability in Groningen.
    """
    os.makedirs(output_dir, exist_ok=True)
    
    fig, axes = plt.subplots(1, 2, figsize=(18, 8), dpi=300)
    
    # 1. Municipal Flood Vulnerability Classification Map
    ax1 = axes[0]
    vuln_colors = {
        "Extremely Low": "#ffffcc",
        "Low": "#a1dab4",
        "Mid": "#41b6c4",
        "High": "#2c7fb8",
        "Extremely High": "#253494"
    }
    
    municipal_vuln_gdf.plot(
        column="vuln_category",
        categorical=True,
        cmap=mcolors.ListedColormap([vuln_colors.get(c, "#cccccc") for c in ["Extremely Low", "Low", "Mid", "High", "Extremely High"]]),
        edgecolor="#333333",
        linewidth=0.8,
        legend=True,
        legend_kwds={"title": "Vulnerability Tier", "loc": "lower right"},
        ax=ax1
    )
    
    # Label top high vulnerability municipalities
    for _, row in municipal_vuln_gdf.iterrows():
        cent = row.geometry.centroid
        ax1.annotate(
            text=row["municipality"],
            xy=(cent.x, cent.y),
            fontsize=7,
            fontweight="bold",
            ha="center",
            va="center",
            bbox=dict(boxstyle="round,pad=0.2", facecolor="white", alpha=0.7, edgecolor="none")
        )
        
    ax1.set_title("Groningen Municipal Flood Vulnerability Classification", fontsize=12, fontweight="bold", pad=10)
    ax1.set_axis_off()
    
    # 2. Grid-level Composite Vulnerability Heatmap
    ax2 = axes[1]
    grid_plot = grid_gdf.plot(
        column="vulnerability_score",
        cmap="YlOrRd",
        linewidth=0,
        legend=True,
        legend_kwds={"label": "Normalized Vulnerability Index (0-1)", "orientation": "horizontal", "pad": 0.05},
        ax=ax2
    )
    municipal_vuln_gdf.boundary.plot(ax=ax2, edgecolor="#222222", linewidth=0.6)
    
    ax2.set_title("Grid-Level Composite Vulnerability Score (100m Resolution)", fontsize=12, fontweight="bold", pad=10)
    ax2.set_axis_off()
    
    plt.tight_layout()
    map_path = os.path.join(output_dir, "vulnerability_maps.png")
    plt.savefig(map_path, bbox_inches="tight", dpi=300)
    plt.close()
    
    print(f"[Visualization] Saved static vulnerability map to {map_path}")
    return map_path


def plot_damage_charts(damage_summary_df, output_dir="outputs"):
    """
    Generates comparative bar charts for Total Damage (€) and Average Unit Damage (€/ha).
    """
    os.makedirs(output_dir, exist_ok=True)
    
    fig, axes = plt.subplots(1, 2, figsize=(14, 6), dpi=300)
    
    df = damage_summary_df.copy()
    categories = df["land_use_name"]
    x = range(len(categories))
    width = 0.35
    
    # Chart 1: Total Damage (€ Millions)
    ax1 = axes[0]
    rects1 = ax1.bar([i - width/2 for i in x], df["scen1_total_euro"] / 1e6, width, label="Scenario 1 (Moderate -3m)", color="#4575b4")
    rects2 = ax1.bar([i + width/2 for i in x], df["scen2_total_euro"] / 1e6, width, label="Scenario 2 (Worst-case Max)", color="#d73027")
    
    ax1.set_ylabel("Total Economic Loss (€ Millions)", fontsize=11, fontweight="bold")
    ax1.set_title("Total Economic Damage by Land-Use Class", fontsize=12, fontweight="bold")
    ax1.set_xticks(x)
    ax1.set_xticklabels(categories, fontsize=10)
    ax1.legend(frameon=True)
    ax1.grid(axis="y", linestyle="--", alpha=0.5)
    
    # Chart 2: Average Damage per Hectare (€ Millions / ha)
    ax2 = axes[1]
    rects3 = ax2.bar([i - width/2 for i in x], df["scen1_avg_euro_per_ha"] / 1e6, width, label="Scenario 1 (Moderate -3m)", color="#4575b4")
    rects4 = ax2.bar([i + width/2 for i in x], df["scen2_avg_euro_per_ha"] / 1e6, width, label="Scenario 2 (Worst-case Max)", color="#d73027")
    
    ax2.set_ylabel("Average Damage per Hectare (€ Millions / ha)", fontsize=11, fontweight="bold")
    ax2.set_title("Average Damage Intensity per Hectare (€/ha)", fontsize=12, fontweight="bold")
    ax2.set_xticks(x)
    ax2.set_xticklabels(categories, fontsize=10)
    ax2.legend(frameon=True)
    ax2.grid(axis="y", linestyle="--", alpha=0.5)
    
    plt.tight_layout()
    chart_path = os.path.join(output_dir, "damage_assessment_charts.png")
    plt.savefig(chart_path, bbox_inches="tight", dpi=300)
    plt.close()
    
    print(f"[Visualization] Saved damage assessment charts to {chart_path}")
    return chart_path


def create_interactive_dashboard(municipal_vuln_gdf, output_dir="reports"):
    """
    Creates an interactive HTML Leaflet map using Folium for spatial web preview.
    """
    os.makedirs(output_dir, exist_ok=True)
    
    # Reproject to EPSG:4326 for Leaflet map rendering
    muni_4326 = municipal_vuln_gdf.to_crs(epsg=4326)
    
    # Map center around Groningen, Netherlands
    centroid = muni_4326.geometry.union_all().centroid
    center_lat, center_lon = centroid.y, centroid.x
    
    m = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=10,
        tiles="CartoDB positron"
    )
    
    # Color dict for municipal vulnerability tiers
    color_dict = {
        "Extremely Low": "#ffffcc",
        "Low": "#a1dab4",
        "Mid": "#41b6c4",
        "High": "#2c7fb8",
        "Extremely High": "#d73027"
    }
    
    # GeoJSON layer for municipal vulnerability
    folium.GeoJson(
        muni_4326,
        name="Municipal Vulnerability Tiers",
        style_function=lambda feature: {
            "fillColor": color_dict.get(feature["properties"]["vuln_category"], "#888888"),
            "color": "#222222",
            "weight": 1.5,
            "fillOpacity": 0.7
        },
        tooltip=folium.GeoJsonTooltip(
            fields=["municipality", "vuln_category", "max_vuln_score", "mean_vuln_score"],
            aliases=["Municipality:", "Vulnerability Tier:", "Max Vuln Index:", "Mean Vuln Index:"],
            localize=True
        ),
        popup=folium.GeoJsonPopup(
            fields=["municipality", "vuln_category", "max_vuln_score", "mean_vuln_score"],
            aliases=["District:", "Category:", "Max Risk Score:", "Mean Score:"]
        )
    ).add_to(m)
    
    # Add Layer Control
    folium.LayerControl().add_to(m)
    
    # Title overlay
    title_html = """
    <div style="position: fixed; top: 10px; left: 50px; width: 420px; height: 55px; 
                background-color: white; border:2px solid grey; z-index:9999; font-size:14px;
                padding: 6px; border-radius: 5px; box-shadow: 2px 2px 5px rgba(0,0,0,0.3);">
        <b>Groningen Spatial Flood Risk Dashboard</b><br>
        <i>Multi-Criteria Spatial Vulnerability Assessment</i>
    </div>
    """
    m.get_root().html.add_child(folium.Element(title_html))
    
    html_path = os.path.join(output_dir, "interactive_flood_map.html")
    m.save(html_path)
    print(f"[Visualization] Saved interactive HTML dashboard to {html_path}")
    return html_path
