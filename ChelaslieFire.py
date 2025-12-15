import ee
import numpy as np
import matplotlib.pyplot as plt
# init GEE 
ee.Authenticate()
# Replace "gee-fires" with your own Google Cloud Project ID
ee.Initialize(project="your-project-id-here")
#250 minimum scale or too many pixels 
DNBR_SCALE = 500 # meters

# --- Compute NBR ---
def compute_nbr(img):
    # NIR - SWIR / NIR + SWIR
    #normalizedDifference method computes (B5 - B7) / (B5 + B7)
    return img.normalizedDifference(['SR_B5', 'SR_B7']).rename('NBR') # NIR is band 5, SWIR is band 7

# Polygon around Chelaslie River fire
aoi_coords = [
    [-124.93069589903129, 53.2547494183772],
    [-124.97464121153129, 53.437570238762],
    [-125.47863901426567, 53.508682493215645],
    [-125.96478403379692, 53.50051473140878],
    [-126.09661997129692, 53.37289377744909],
    [-126.01834238340629, 53.11732498842658],
    [-125.51846445371879, 52.9959939105011],
    [-124.93069589903129, 53.2547494183772]
]
# area of interest
# ee.Geometry.Polygon create gee object 
aoi = ee.Geometry.Polygon([aoi_coords])


# Pre-fire Landsat 8 image
pre_fire = (
    ee.ImageCollection("LANDSAT/LC08/C02/T1_L2")
    .filterBounds(aoi)
    .filterDate("2013-05-01", "2014-05-01")
    .map(compute_nbr)
).median()

# Post-fire Landsat 8 image
post_fire = (
    ee.ImageCollection("LANDSAT/LC08/C02/T1_L2")
    .filterBounds(aoi)
    .filterDate("2016-06-01", "2016-09-30")
    .map(compute_nbr)
).median()

# Compute dNBR (Pre - Post)
# Standard dNBR formula is Pre-fire NBR - Post-fire NBR.
# High positive values indicate high burn severity.
dnbr = pre_fire.select("NBR").subtract(post_fire.select("NBR")).rename("dNBR")

# Convert to NumPy

dnbr = dnbr.reproject(crs='EPSG:3857', scale=DNBR_SCALE)
rect = dnbr.sampleRectangle(region=aoi, defaultValue=0)
np_array = np.array(rect.get('dNBR').getInfo())

# Plot
plt.imshow(np_array, cmap="RdYlGn_r")
plt.colorbar()
plt.title("dNBR Burn Severity")
plt.show()
