"""
Data Generation Module for Groningen Geospatial Analysis.
Generates synthetic yet realistic geospatial datasets for Groningen, Netherlands,
including municipal boundaries, population/demographics (100m grid),
flood depth rasters (2 scenarios), and JRC land-use classes.
"""

import numpy as np
import pandas as pd
import geopandas as gpd
from shapely.geometry import Polygon, Point, box
import os

# Groningen Municipalities list as identified in the spatial study
MUNICIPALITIES = [
    {"name": "Groningen", "type": "urban", "center": (234000, 582000), "size": 7000},
    {"name": "Reiderland", "type": "coastal", "center": (268000, 584000), "size": 6000},
    {"name": "Bellingwedde", "type": "coastal", "center": (272000, 574000), "size": 6500},
    {"name": "Eemsmond", "type": "coastal", "center": (236000, 604000), "size": 8000},
    {"name": "De Marne", "type": "coastal", "center": (218000, 596000), "size": 7500},
    {"name": "Loppersum", "type": "rural", "center": (244000, 594000), "size": 5500},
    {"name": "Appingedam", "type": "urban_small", "center": (252000, 592000), "size": 4000},
    {"name": "Delfzijl", "type": "port", "center": (258000, 594000), "size": 6000},
    {"name": "Bedum", "type": "rural", "center": (234000, 590000), "size": 5000},
    {"name": "Ten Boer", "type": "rural", "center": (242000, 586000), "size": 4500},
    {"name": "Slochteren", "type": "rural", "center": (250000, 580000), "size": 7000},
    {"name": "Scheemda", "type": "rural", "center": (260000, 580000), "size": 5500},
    {"name": "Winschoten", "type": "urban_small", "center": (266000, 578000), "size": 4500},
    {"name": "Grootegast", "type": "inland", "center": (212000, 576000), "size": 6000},
    {"name": "Leek", "type": "inland", "center": (220000, 572000), "size": 5500},
    {"name": "Marum", "type": "inland", "center": (212000, 568000), "size": 5000},
    {"name": "Haren", "type": "suburban", "center": (236000, 576000), "size": 5000},
    {"name": "Hoogezand-Sappemeer", "type": "urban_small", "center": (246000, 574000), "size": 5500},
    {"name": "Menterwolde", "type": "rural", "center": (254000, 574000), "size": 5000},
    {"name": "Veendam", "type": "urban_small", "center": (254000, 566000), "size": 5500},
    {"name": "Pekela", "type": "rural", "center": (262000, 566000), "size": 5500},
    {"name": "Stadskanaal", "type": "inland", "center": (260000, 556000), "size": 7000},
    {"name": "Vlagtwedde", "type": "inland", "center": (272000, 562000), "size": 7500},
]


def generate_municipalities_gdf(crs="EPSG:28992"):
    """
    Generates synthetic spatial polygons representing Groningen municipalities.
    """
    polygons = []
    names = []
    types = []

    for m in MUNICIPALITIES:
        cx, cy = m["center"]
        r = m["size"]
        # Create Voronoi-like polygonal boundaries with slight jitter
        num_pts = 8
        angles = np.linspace(0, 2 * np.pi, num_pts, endpoint=False)
        # Random radiuses for natural administrative shape feel
        np.random.seed(abs(hash(m["name"])) % 100000)
        radii = r * (0.75 + 0.35 * np.random.rand(num_pts))
        pts = [(cx + rad * np.cos(a), cy + rad * np.sin(a)) for rad, a in zip(radii, angles)]
        poly = Polygon(pts)
        polygons.append(poly)
        names.append(m["name"])
        types.append(m["type"])

    gdf = gpd.GeoDataFrame(
        {"municipality": names, "type": types},
        geometry=polygons,
        crs=crs
    )
    return gdf


def generate_spatial_grid(municipalities_gdf, cell_size=100, seed=42):
    """
    Generates a 100m resolution spatial grid covering Groningen region.
    Includes demography (total pop, elder pop), land-use, and flood depths.
    """
    np.random.seed(seed)
    
    bounds = municipalities_gdf.total_bounds
    minx, miny, maxx, maxy = bounds
    
    # Create regular grid points/boxes
    x_coords = np.arange(minx, maxx, cell_size)
    y_coords = np.arange(miny, maxy, cell_size)
    
    xx, yy = np.meshgrid(x_coords, y_coords)
    grid_x = xx.flatten()
    grid_y = yy.flatten()
    
    df = pd.DataFrame({"x": grid_x, "y": grid_y})
    
    # Distance to North Sea coast (north) and Dollart bay (east/north-east)
    dist_coast = np.maximum(0, (610000 - df["y"]) / 1000.0)  # km from north
    dist_east = np.maximum(0, (280000 - df["x"]) / 1000.0)   # km from east
    
    # 1. Demographics (CBS 100m grid style)
    # Higher population density near Groningen city center (234000, 582000)
    dist_city = np.sqrt((df["x"] - 234000)**2 + (df["y"] - 582000)**2) / 1000.0
    
    base_pop = np.where(dist_city < 5, np.random.poisson(80, len(df)),
               np.where(dist_city < 15, np.random.poisson(35, len(df)),
                        np.random.poisson(8, len(df))))
    
    # Mask out uninhabited rural cells randomly
    populated_mask = np.random.rand(len(df)) > 0.45
    total_pop = np.where(populated_mask, base_pop, 0)
    
    # Elder proportion (higher in peripheral rural/coastal regions like Reiderland, Bellingwedde)
    elder_ratio_base = 0.18 + 0.15 * (1.0 / (1.0 + np.exp(-0.1 * (dist_city - 10)))) + 0.1 * np.random.randn(len(df))
    elder_ratio = np.clip(elder_ratio_base, 0.05, 0.65)
    
    elder_pop = np.round(total_pop * elder_ratio).astype(int)
    elder_pop = np.minimum(total_pop, elder_pop)
    
    # 2. Flood Depth Scenarios (LIWO 100m grid style)
    # Worst-case flood depth (Scenario 2): max near coast & rivers up to 7.8m
    flood_depth_max = np.maximum(0.0, 7.8 - 0.12 * dist_coast - 0.08 * dist_east + 0.8 * np.random.randn(len(df)))
    # Inundation mask: coastal/lowland prone
    inundated = (dist_coast < 45) | (dist_east < 30) | (dist_city < 8)
    flood_depth_scen2 = np.where(inundated, flood_depth_max, 0.0)
    
    # Scenario 1 (Moderate flood: max depth minus 3 meters)
    flood_depth_scen1 = np.maximum(0.0, flood_depth_scen2 - 3.0)
    
    # 3. Land Use Recategorization (CBS / CORINE -> 4 JRC classes)
    # Classes: 1=Residential, 2=Industry, 3=Infrastructure, 4=Agriculture
    land_use = np.zeros(len(df), dtype=int)
    
    # Residential where population exists or city proximity
    land_use = np.where(total_pop > 10, 1, 4)
    # Industry near ports (Delfzijl/Eemsmond) or city edges
    dist_port = np.sqrt((df["x"] - 258000)**2 + (df["y"] - 594000)**2) / 1000.0
    land_use = np.where((dist_port < 4) & (total_pop <= 10), 2, land_use)
    # Infrastructure (roads/rail grid lines)
    infra_mask = ((df["x"] % 2000 < 100) | (df["y"] % 2000 < 100)) & (land_use == 4)
    land_use = np.where(infra_mask, 3, land_use)

    df["total_pop"] = total_pop
    df["elder_pop"] = elder_pop
    df["flood_depth_scen1"] = np.round(flood_depth_scen1, 2)
    df["flood_depth_scen2"] = np.round(flood_depth_scen2, 2)
    df["land_use"] = land_use
    
    # Convert to GeoDataFrame
    geometry = [box(x, y, x + cell_size, y + cell_size) for x, y in zip(df["x"], df["y"])]
    gdf = gpd.GeoDataFrame(df, geometry=geometry, crs=municipalities_gdf.crs)
    
    # Spatial join to tag each grid cell with municipality name
    grid_with_muni = gpd.sjoin(gdf, municipalities_gdf[["municipality", "geometry"]], how="inner", predicate="intersects")
    grid_with_muni = grid_with_muni.drop(columns=["index_right"])
    
    return grid_with_muni
