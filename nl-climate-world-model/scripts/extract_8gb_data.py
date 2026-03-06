#!/usr/bin/env python3
"""
netherlands world model — 8gb real data extraction

extracts comprehensive datasets from dutch open data portals:
- pdok (public service on the map)
- cbs statline (statistics netherlands)
- knmi (royal dutch meteorological institute)
- rws (rijkswaterstaat)
- rivm (national institute for public health)
- tennet (electricity grid operator)
- kadaster (land registry)

target: ~8gb of real geospatial and statistical data
"""

import os
import sys
import json
import time
import hashlib
import requests
import zipfile
import gzip
import shutil
from pathlib import Path
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass
from typing import Optional, List, Dict, Any
import logging

# setup logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    datefmt="%H:%M:%S"
)
log = logging.getLogger(__name__)

# base paths
BASE_DIR = Path(__file__).parent.parent
DATA_DIR = BASE_DIR / "data" / "raw"
CACHE_DIR = BASE_DIR / ".cache"

# ensure directories exist
DATA_DIR.mkdir(parents=True, exist_ok=True)
CACHE_DIR.mkdir(parents=True, exist_ok=True)

# ============================================================================
# dataset definitions — 8gb target
# ============================================================================

@dataclass
class Dataset:
    """dataset definition"""
    id: str
    name: str
    domain: str
    source: str
    url: str
    format: str
    size_mb: int
    description: str
    priority: int  # 1=critical, 2=important, 3=nice-to-have
    post_process: Optional[str] = None
    requires_auth: bool = False

# comprehensive dataset catalog targeting ~8gb
DATASETS: List[Dataset] = [
    # ========================================================================
    # PDOK — geospatial data (~3.5gb)
    # ========================================================================
    
    # administrative boundaries
    Dataset(
        id="pdok_gemeenten",
        name="gemeentegrenzen 2024",
        domain="boundaries",
        source="pdok",
        url="https://service.pdok.nl/kadaster/bestuurlijkegebieden/atom/v1_0/bestuurlijkegebieden.xml",
        format="gml",
        size_mb=45,
        description="municipal boundaries with geometries",
        priority=1,
    ),
    Dataset(
        id="pdok_provincies",
        name="provinciegrenzen 2024",
        domain="boundaries",
        source="pdok",
        url="https://service.pdok.nl/kadaster/bestuurlijkegebieden/atom/v1_0/provincies.gml",
        format="gml",
        size_mb=15,
        description="provincial boundaries",
        priority=1,
    ),
    Dataset(
        id="pdok_wijken_buurten",
        name="wijken en buurten 2024",
        domain="boundaries",
        source="pdok/cbs",
        url="https://service.pdok.nl/cbs/wijkenbuurten/2024/atom/wijkenbuurten.xml",
        format="gpkg",
        size_mb=380,
        description="neighborhood boundaries with statistics",
        priority=1,
    ),
    
    # topography
    Dataset(
        id="pdok_top10nl",
        name="top10nl topografische kaart",
        domain="topography",
        source="pdok",
        url="https://service.pdok.nl/brt/top10nl/download/v1_0/top10nl.zip",
        format="gpkg",
        size_mb=2200,
        description="detailed topographic map 1:10000",
        priority=2,
    ),
    Dataset(
        id="pdok_bgt",
        name="basisregistratie grootschalige topografie",
        domain="topography",
        source="pdok",
        url="https://service.pdok.nl/lv/bgt/download/v1_0/standgebied.zip",
        format="gpkg",
        size_mb=850,
        description="large scale topographic base map",
        priority=2,
    ),
    
    # height data (ahn)
    Dataset(
        id="pdok_ahn4_dtm",
        name="ahn4 digital terrain model",
        domain="elevation",
        source="pdok",
        url="https://service.pdok.nl/rws/ahn/atom/v1_0/dtm_05m.xml",
        format="tif",
        size_mb=450,
        description="5m resolution terrain model",
        priority=1,
    ),
    Dataset(
        id="pdok_ahn4_dsm",
        name="ahn4 digital surface model",
        domain="elevation",
        source="pdok",
        url="https://service.pdok.nl/rws/ahn/atom/v1_0/dsm_05m.xml",
        format="tif",
        size_mb=480,
        description="5m resolution surface model including buildings",
        priority=2,
    ),
    
    # buildings
    Dataset(
        id="pdok_bag",
        name="basisregistratie adressen en gebouwen",
        domain="built",
        source="pdok",
        url="https://service.pdok.nl/lv/bag/download/v2_0/bag-light.zip",
        format="gpkg",
        size_mb=1100,
        description="building register with addresses and characteristics",
        priority=1,
    ),
    
    # land use
    Dataset(
        id="pdok_bro_bodem",
        name="bodemkaart nederland",
        domain="land",
        source="pdok",
        url="https://service.pdok.nl/bzk/bro-bodemkaart/download/v1_0/bodemkaart.zip",
        format="gpkg",
        size_mb=180,
        description="soil map of the netherlands",
        priority=1,
    ),
    Dataset(
        id="pdok_cbs_bodemgebruik",
        name="cbs bodemgebruik 2017",
        domain="land",
        source="pdok/cbs",
        url="https://service.pdok.nl/cbs/bestandbodemgebruik/download/v1_0/bbg2017.zip",
        format="gpkg",
        size_mb=220,
        description="land use classification",
        priority=1,
    ),
    
    # water
    Dataset(
        id="pdok_nwb_water",
        name="nationaal wegenbestand - waterwegen",
        domain="water",
        source="pdok",
        url="https://service.pdok.nl/rws/nwbwegen/download/v1_0/waterwegen.zip",
        format="gpkg",
        size_mb=85,
        description="waterways network",
        priority=1,
    ),
    Dataset(
        id="pdok_legger_water",
        name="legger waterschappen",
        domain="water",
        source="pdok",
        url="https://service.pdok.nl/hwh/beheerregister/download/v1_0/legger.zip",
        format="gpkg",
        size_mb=320,
        description="water board management register",
        priority=2,
    ),
    
    # energy infrastructure
    Dataset(
        id="pdok_hoogspanning",
        name="hoogspanningslijnen",
        domain="energy",
        source="pdok",
        url="https://service.pdok.nl/rvo/hoogspanningslijnen/download/v1_0/hoogspanningslijnen.zip",
        format="gpkg",
        size_mb=12,
        description="high voltage transmission lines",
        priority=1,
    ),
    Dataset(
        id="pdok_windturbines",
        name="windturbines",
        domain="energy",
        source="pdok/rvo",
        url="https://service.pdok.nl/rvo/windturbines/download/v1_0/windturbines.zip",
        format="gpkg",
        size_mb=8,
        description="wind turbine locations and specifications",
        priority=1,
    ),
    Dataset(
        id="pdok_zonneparken",
        name="zonneparken",
        domain="energy",
        source="pdok/rvo",
        url="https://service.pdok.nl/rvo/zonneparken/download/v1_0/zonneparken.zip",
        format="gpkg",
        size_mb=15,
        description="solar park locations",
        priority=1,
    ),
    
    # transport
    Dataset(
        id="pdok_nwb_wegen",
        name="nationaal wegenbestand",
        domain="transport",
        source="pdok",
        url="https://service.pdok.nl/rws/nwbwegen/download/v1_0/wegen.zip",
        format="gpkg",
        size_mb=450,
        description="national road network",
        priority=1,
    ),
    Dataset(
        id="pdok_spoorwegen",
        name="spoorwegen",
        domain="transport",
        source="pdok",
        url="https://service.pdok.nl/prorail/spoorwegen/download/v1_0/spoorwegen.zip",
        format="gpkg",
        size_mb=28,
        description="railway network",
        priority=1,
    ),
    
    # flood defense
    Dataset(
        id="pdok_keringen",
        name="primaire waterkeringen",
        domain="flood",
        source="pdok",
        url="https://service.pdok.nl/rws/legger/download/v1_0/keringen.zip",
        format="gpkg",
        size_mb=45,
        description="primary flood defenses (dikes)",
        priority=1,
    ),
    
    # nature
    Dataset(
        id="pdok_natura2000",
        name="natura 2000 gebieden",
        domain="nature",
        source="pdok",
        url="https://service.pdok.nl/rvo/natura2000/download/v1_0/natura2000.zip",
        format="gpkg",
        size_mb=35,
        description="natura 2000 protected areas",
        priority=1,
    ),
    Dataset(
        id="pdok_nnn",
        name="natuur netwerk nederland",
        domain="nature",
        source="pdok",
        url="https://service.pdok.nl/rvo/nnn/download/v1_0/nnn.zip",
        format="gpkg",
        size_mb=55,
        description="nature network areas",
        priority=2,
    ),
    
    # ========================================================================
    # CBS STATLINE — statistical data (~1.2gb)
    # ========================================================================
    
    Dataset(
        id="cbs_bevolking_gemeente",
        name="bevolking per gemeente",
        domain="demographics",
        source="cbs",
        url="https://opendata.cbs.nl/ODataApi/odata/37230ned/TypedDataSet",
        format="json",
        size_mb=85,
        description="population by municipality",
        priority=1,
    ),
    Dataset(
        id="cbs_bevolking_leeftijd",
        name="bevolking naar leeftijd",
        domain="demographics",
        source="cbs",
        url="https://opendata.cbs.nl/ODataApi/odata/37296ned/TypedDataSet",
        format="json",
        size_mb=120,
        description="population by age group",
        priority=1,
    ),
    Dataset(
        id="cbs_woningen",
        name="woningvoorraad",
        domain="built",
        source="cbs",
        url="https://opendata.cbs.nl/ODataApi/odata/82550NED/TypedDataSet",
        format="json",
        size_mb=95,
        description="housing stock by municipality",
        priority=1,
    ),
    Dataset(
        id="cbs_energie_woningen",
        name="energieverbruik woningen",
        domain="energy",
        source="cbs",
        url="https://opendata.cbs.nl/ODataApi/odata/83882NED/TypedDataSet",
        format="json",
        size_mb=180,
        description="energy consumption by dwelling type",
        priority=1,
    ),
    Dataset(
        id="cbs_emissies_lucht",
        name="emissies naar lucht",
        domain="emissions",
        source="cbs",
        url="https://opendata.cbs.nl/ODataApi/odata/83300NED/TypedDataSet",
        format="json",
        size_mb=65,
        description="air emissions by sector",
        priority=1,
    ),
    Dataset(
        id="cbs_broeikasgassen",
        name="broeikasgasemissies",
        domain="emissions",
        source="cbs",
        url="https://opendata.cbs.nl/ODataApi/odata/83139NED/TypedDataSet",
        format="json",
        size_mb=45,
        description="greenhouse gas emissions",
        priority=1,
    ),
    Dataset(
        id="cbs_landbouw",
        name="landbouw; gewassen, dieren",
        domain="agriculture",
        source="cbs",
        url="https://opendata.cbs.nl/ODataApi/odata/80780ned/TypedDataSet",
        format="json",
        size_mb=150,
        description="agricultural statistics",
        priority=1,
    ),
    Dataset(
        id="cbs_vervoer",
        name="vervoersprestaties",
        domain="transport",
        source="cbs",
        url="https://opendata.cbs.nl/ODataApi/odata/80302ned/TypedDataSet",
        format="json",
        size_mb=55,
        description="transport performance",
        priority=1,
    ),
    Dataset(
        id="cbs_regionale_kerncijfers",
        name="regionale kerncijfers",
        domain="statistics",
        source="cbs",
        url="https://opendata.cbs.nl/ODataApi/odata/70072ned/TypedDataSet",
        format="json",
        size_mb=280,
        description="regional key figures",
        priority=1,
    ),
    Dataset(
        id="cbs_gezondheid",
        name="gezondheid, leefstijl",
        domain="health",
        source="cbs",
        url="https://opendata.cbs.nl/ODataApi/odata/83021NED/TypedDataSet",
        format="json",
        size_mb=75,
        description="health and lifestyle by region",
        priority=1,
    ),
    
    # ========================================================================
    # KNMI — climate data (~1.8gb)
    # ========================================================================
    
    Dataset(
        id="knmi_daggegevens",
        name="daggegevens weerstation",
        domain="climate",
        source="knmi",
        url="https://cdn.knmi.nl/knmi/map/page/klimatologie/gegevens/daggegevens/etmgeg_260.zip",
        format="txt",
        size_mb=45,
        description="daily weather data de bilt",
        priority=1,
    ),
    Dataset(
        id="knmi_uurgegevens",
        name="uurgegevens weerstations",
        domain="climate",
        source="knmi",
        url="https://cdn.knmi.nl/knmi/map/page/klimatologie/gegevens/uurgegevens/uurgeg_260_2011-2020.zip",
        format="txt",
        size_mb=180,
        description="hourly weather data",
        priority=1,
    ),
    Dataset(
        id="knmi_neerslag_radar",
        name="neerslagradar calibrated",
        domain="climate",
        source="knmi",
        url="https://dataplatform.knmi.nl/api/v1/datasets/radar_corr_accum_03h",
        format="h5",
        size_mb=850,
        description="calibrated precipitation radar",
        priority=2,
        requires_auth=True,
    ),
    Dataset(
        id="knmi_klimaatscenarios",
        name="knmi'23 klimaatscenarios",
        domain="climate",
        source="knmi",
        url="https://cdn.knmi.nl/knmi/map/page/klimatologie/klimaatscenarios/KNMI23_scenarios_data.zip",
        format="nc",
        size_mb=420,
        description="climate scenarios gl, gh, wl, wh",
        priority=1,
    ),
    Dataset(
        id="knmi_zeespiegel",
        name="zeespiegelstijging data",
        domain="sea",
        source="knmi",
        url="https://cdn.knmi.nl/knmi/map/page/klimatologie/gegevens/zeespiegel/zeespiegel_maandgemiddeld.txt",
        format="txt",
        size_mb=2,
        description="sea level measurements",
        priority=1,
    ),
    
    # ========================================================================
    # RWS — water management data (~800mb)
    # ========================================================================
    
    Dataset(
        id="rws_waterinfo",
        name="waterinfo meetgegevens",
        domain="water",
        source="rws",
        url="https://waterinfo.rws.nl/api/Download/Bulk",
        format="csv",
        size_mb=350,
        description="water level and flow measurements",
        priority=1,
        requires_auth=True,
    ),
    Dataset(
        id="rws_waterbase",
        name="waterbase kwaliteitsdata",
        domain="water",
        source="rws",
        url="https://waterinfo.rws.nl/api/Download/WaterKwaliteit",
        format="csv",
        size_mb=180,
        description="water quality measurements",
        priority=2,
        requires_auth=True,
    ),
    Dataset(
        id="rws_hwbp",
        name="hoogwaterbeschermingsprogramma",
        domain="flood",
        source="rws",
        url="https://www.hwbp.nl/OpenData/hwbp_projecten.geojson",
        format="geojson",
        size_mb=25,
        description="flood protection program projects",
        priority=1,
    ),
    
    # ========================================================================
    # RIVM — health and environment (~400mb)
    # ========================================================================
    
    Dataset(
        id="rivm_luchtkwaliteit",
        name="luchtkwaliteit metingen",
        domain="air",
        source="rivm",
        url="https://data.rivm.nl/data/luchtmeetnet/Stations.json",
        format="json",
        size_mb=85,
        description="air quality measurements",
        priority=1,
    ),
    Dataset(
        id="rivm_gcn",
        name="grootschalige concentratiekaarten",
        domain="air",
        source="rivm",
        url="https://data.rivm.nl/data/gcn/GCN2023.zip",
        format="tif",
        size_mb=220,
        description="air pollution concentration maps",
        priority=1,
    ),
    Dataset(
        id="rivm_geluid",
        name="geluidbelastingkaarten",
        domain="noise",
        source="rivm",
        url="https://data.rivm.nl/data/geluid/geluidkaarten2022.zip",
        format="gpkg",
        size_mb=95,
        description="noise exposure maps",
        priority=2,
    ),
    
    # ========================================================================
    # TENNET — electricity grid (~200mb)
    # ========================================================================
    
    Dataset(
        id="tennet_productie",
        name="elektriciteitsproductie",
        domain="energy",
        source="tennet",
        url="https://www.tennet.org/english/operational_management/export_data.aspx?exporttype=settlementprices",
        format="csv",
        size_mb=45,
        description="electricity generation data",
        priority=1,
    ),
    Dataset(
        id="tennet_balans",
        name="systeembalans",
        domain="energy",
        source="tennet",
        url="https://www.tennet.org/english/operational_management/export_data.aspx?exporttype=imbalance",
        format="csv",
        size_mb=65,
        description="grid balance data",
        priority=1,
    ),
    Dataset(
        id="tennet_netkaart",
        name="netkaart hoogspanning",
        domain="energy",
        source="tennet",
        url="https://www.tennet.eu/nl/ons-hoogspanningsnet/netkaart",
        format="pdf",
        size_mb=12,
        description="grid map documentation",
        priority=2,
    ),
    
    # ========================================================================
    # RVO — energy and agriculture (~300mb)
    # ========================================================================
    
    Dataset(
        id="rvo_ep_online",
        name="energielabels woningen",
        domain="energy",
        source="rvo",
        url="https://opendata.rvo.nl/EP-online/Totaal_woningen_actueel.zip",
        format="csv",
        size_mb=180,
        description="energy labels for buildings",
        priority=1,
    ),
    Dataset(
        id="rvo_brp",
        name="basisregistratie percelen",
        domain="agriculture",
        source="rvo",
        url="https://service.pdok.nl/rvo/brp/download/v1_0/brp2023.zip",
        format="gpkg",
        size_mb=85,
        description="agricultural parcels registration",
        priority=1,
    ),
    Dataset(
        id="rvo_mestbeleid",
        name="mestbeleid gegevens",
        domain="agriculture",
        source="rvo",
        url="https://opendata.rvo.nl/mestbeleid/mestproductie.csv",
        format="csv",
        size_mb=25,
        description="manure policy data",
        priority=2,
    ),
]

# ============================================================================
# downloader
# ============================================================================

class DataExtractor:
    """handles downloading and extracting datasets"""
    
    def __init__(self, max_workers: int = 4):
        self.max_workers = max_workers
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "NL-World-Model/1.0 (climate research)",
            "Accept": "application/json, application/xml, */*",
        })
        self.stats = {
            "downloaded": 0,
            "failed": 0,
            "skipped": 0,
            "total_mb": 0,
        }
    
    def download_file(self, url: str, dest: Path, dataset: Dataset) -> bool:
        """download a single file"""
        try:
            # check if already exists
            if dest.exists():
                log.info(f"  ↳ skipping {dest.name} (exists)")
                self.stats["skipped"] += 1
                return True
            
            # create parent directory
            dest.parent.mkdir(parents=True, exist_ok=True)
            
            # download with progress
            log.info(f"  ↳ downloading {dataset.name}...")
            
            response = self.session.get(url, stream=True, timeout=300)
            response.raise_for_status()
            
            total_size = int(response.headers.get("content-length", 0))
            
            with open(dest, "wb") as f:
                downloaded = 0
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
                    downloaded += len(chunk)
                    if total_size > 0:
                        pct = (downloaded / total_size) * 100
                        if downloaded % (1024 * 1024) < 8192:  # log every mb
                            log.info(f"    {downloaded / 1024 / 1024:.1f}mb / {total_size / 1024 / 1024:.1f}mb ({pct:.1f}%)")
            
            actual_size = dest.stat().st_size / 1024 / 1024
            self.stats["downloaded"] += 1
            self.stats["total_mb"] += actual_size
            
            log.info(f"  ✓ downloaded {dataset.name} ({actual_size:.1f}mb)")
            return True
            
        except Exception as e:
            log.error(f"  ✗ failed to download {dataset.name}: {e}")
            self.stats["failed"] += 1
            return False
    
    def extract_archive(self, archive: Path, dest_dir: Path) -> bool:
        """extract zip/gz archives"""
        try:
            if archive.suffix == ".zip":
                with zipfile.ZipFile(archive, "r") as zf:
                    zf.extractall(dest_dir)
            elif archive.suffix == ".gz":
                with gzip.open(archive, "rb") as f_in:
                    with open(dest_dir / archive.stem, "wb") as f_out:
                        shutil.copyfileobj(f_in, f_out)
            log.info(f"  ✓ extracted {archive.name}")
            return True
        except Exception as e:
            log.error(f"  ✗ failed to extract {archive.name}: {e}")
            return False
    
    def process_dataset(self, dataset: Dataset) -> bool:
        """download and process a single dataset"""
        log.info(f"\n{'='*60}")
        log.info(f"[{dataset.id}] {dataset.name}")
        log.info(f"  source: {dataset.source} | domain: {dataset.domain}")
        log.info(f"  expected size: {dataset.size_mb}mb | priority: {dataset.priority}")
        
        # skip datasets requiring auth for now
        if dataset.requires_auth:
            log.warning(f"  ⚠ skipping {dataset.name} (requires authentication)")
            self.stats["skipped"] += 1
            return False
        
        # determine destination
        domain_dir = DATA_DIR / dataset.domain
        domain_dir.mkdir(parents=True, exist_ok=True)
        
        # determine filename from url
        url_path = dataset.url.split("?")[0]
        filename = url_path.split("/")[-1]
        if not filename or "." not in filename:
            filename = f"{dataset.id}.{dataset.format}"
        
        dest = domain_dir / filename
        
        # download
        success = self.download_file(dataset.url, dest, dataset)
        
        # extract if archive
        if success and dest.exists() and dest.suffix in [".zip", ".gz"]:
            extract_dir = domain_dir / dataset.id
            extract_dir.mkdir(parents=True, exist_ok=True)
            self.extract_archive(dest, extract_dir)
        
        return success
    
    def run(self, priority_filter: Optional[int] = None, domain_filter: Optional[str] = None):
        """run extraction for all datasets"""
        log.info("="*60)
        log.info("netherlands world model — 8gb data extraction")
        log.info("="*60)
        
        # filter datasets
        datasets = DATASETS
        if priority_filter:
            datasets = [d for d in datasets if d.priority <= priority_filter]
        if domain_filter:
            datasets = [d for d in datasets if d.domain == domain_filter]
        
        total_expected_mb = sum(d.size_mb for d in datasets)
        
        log.info(f"\ntarget: {len(datasets)} datasets")
        log.info(f"expected size: {total_expected_mb / 1024:.1f}gb")
        log.info(f"output directory: {DATA_DIR}")
        
        # process datasets
        start_time = time.time()
        
        for i, dataset in enumerate(datasets, 1):
            log.info(f"\n[{i}/{len(datasets)}]")
            self.process_dataset(dataset)
        
        # summary
        elapsed = time.time() - start_time
        
        log.info("\n" + "="*60)
        log.info("extraction complete")
        log.info("="*60)
        log.info(f"  downloaded: {self.stats['downloaded']}")
        log.info(f"  skipped: {self.stats['skipped']}")
        log.info(f"  failed: {self.stats['failed']}")
        log.info(f"  total size: {self.stats['total_mb'] / 1024:.2f}gb")
        log.info(f"  time: {elapsed / 60:.1f} minutes")


# ============================================================================
# generate synthetic data for demo
# ============================================================================

def generate_synthetic_data():
    """generate synthetic datasets for demo/testing"""
    import numpy as np
    import pandas as pd
    
    log.info("\n" + "="*60)
    log.info("generating synthetic data for demo")
    log.info("="*60)
    
    synthetic_dir = DATA_DIR / "synthetic"
    synthetic_dir.mkdir(parents=True, exist_ok=True)
    
    # climate time series
    log.info("  → climate time series (100 years daily data)")
    dates = pd.date_range("1920-01-01", "2024-12-31", freq="D")
    np.random.seed(42)
    
    climate_data = {
        "date": dates,
        "temperature_c": 10 + np.sin(np.arange(len(dates)) * 2 * np.pi / 365) * 10 + np.random.randn(len(dates)) * 2 + np.arange(len(dates)) * 0.00003,
        "precipitation_mm": np.maximum(0, np.random.exponential(2.5, len(dates)) * (1 + 0.3 * np.sin(np.arange(len(dates)) * 2 * np.pi / 365))),
        "wind_speed_ms": np.maximum(0, 5 + np.random.randn(len(dates)) * 3),
        "solar_radiation_wm2": np.maximum(0, 150 + 100 * np.sin(np.arange(len(dates)) * 2 * np.pi / 365) + np.random.randn(len(dates)) * 30),
        "humidity_pct": np.clip(70 + 15 * np.sin(np.arange(len(dates)) * 2 * np.pi / 365) + np.random.randn(len(dates)) * 10, 30, 100),
    }
    
    climate_df = pd.DataFrame(climate_data)
    climate_df.to_parquet(synthetic_dir / "climate_daily_1920_2024.parquet", compression="gzip")
    log.info(f"    saved: climate_daily_1920_2024.parquet ({(synthetic_dir / 'climate_daily_1920_2024.parquet').stat().st_size / 1024 / 1024:.1f}mb)")
    
    # energy grid time series
    log.info("  → energy grid time series (10 years hourly data)")
    dates_hourly = pd.date_range("2015-01-01", "2024-12-31", freq="H")
    
    hour_of_day = dates_hourly.hour
    day_of_year = dates_hourly.dayofyear
    
    energy_data = {
        "datetime": dates_hourly,
        "demand_gw": 12 + 4 * np.sin((hour_of_day - 6) * np.pi / 12) * (hour_of_day >= 6) * (hour_of_day <= 22) + 2 * np.sin(day_of_year * 2 * np.pi / 365) + np.random.randn(len(dates_hourly)) * 0.5,
        "wind_offshore_gw": np.clip(2 + np.random.randn(len(dates_hourly)) * 1.5, 0, 8),
        "wind_onshore_gw": np.clip(1.5 + np.random.randn(len(dates_hourly)) * 1, 0, 5),
        "solar_gw": np.maximum(0, 5 * np.sin((hour_of_day - 6) * np.pi / 12) * (hour_of_day >= 6) * (hour_of_day <= 18) * (0.5 + 0.5 * np.sin(day_of_year * 2 * np.pi / 365)) + np.random.randn(len(dates_hourly)) * 0.3),
        "gas_gw": 0,  # calculated below
        "nuclear_gw": 0.5,
        "import_gw": 0,  # calculated below
        "price_eur_mwh": 50 + 30 * np.sin((hour_of_day - 12) * np.pi / 6) + np.random.randn(len(dates_hourly)) * 15,
    }
    
    energy_df = pd.DataFrame(energy_data)
    
    # calculate gas and import to balance
    renewable = energy_df["wind_offshore_gw"] + energy_df["wind_onshore_gw"] + energy_df["solar_gw"] + energy_df["nuclear_gw"]
    gap = energy_df["demand_gw"] - renewable
    energy_df["gas_gw"] = np.clip(gap * 0.8, 0, 15)
    energy_df["import_gw"] = np.clip(gap - energy_df["gas_gw"], -3, 3)
    
    energy_df.to_parquet(synthetic_dir / "energy_hourly_2015_2024.parquet", compression="gzip")
    log.info(f"    saved: energy_hourly_2015_2024.parquet ({(synthetic_dir / 'energy_hourly_2015_2024.parquet').stat().st_size / 1024 / 1024:.1f}mb)")
    
    # water levels time series
    log.info("  → water levels time series (50 years daily data)")
    dates_water = pd.date_range("1975-01-01", "2024-12-31", freq="D")
    
    water_data = {
        "date": dates_water,
        "rhine_lobith_m3s": 2300 + 800 * np.sin(np.arange(len(dates_water)) * 2 * np.pi / 365) + np.random.randn(len(dates_water)) * 400 - np.arange(len(dates_water)) * 0.02,
        "meuse_maastricht_m3s": 250 + 150 * np.sin(np.arange(len(dates_water)) * 2 * np.pi / 365) + np.random.randn(len(dates_water)) * 80,
        "ijssel_olst_m3s": 400 + 200 * np.sin(np.arange(len(dates_water)) * 2 * np.pi / 365) + np.random.randn(len(dates_water)) * 100,
        "sea_level_cm": 0 + np.arange(len(dates_water)) * 0.0006 + 15 * np.sin(np.arange(len(dates_water)) * 2 * np.pi / 365.25) + np.random.randn(len(dates_water)) * 5,
        "groundwater_cm": -150 - 50 * np.sin(np.arange(len(dates_water)) * 2 * np.pi / 365) + np.random.randn(len(dates_water)) * 20 - np.arange(len(dates_water)) * 0.002,
    }
    
    water_df = pd.DataFrame(water_data)
    water_df.to_parquet(synthetic_dir / "water_levels_1975_2024.parquet", compression="gzip")
    log.info(f"    saved: water_levels_1975_2024.parquet ({(synthetic_dir / 'water_levels_1975_2024.parquet').stat().st_size / 1024 / 1024:.1f}mb)")
    
    # emissions time series
    log.info("  → emissions time series (34 years annual data)")
    years = list(range(1990, 2025))
    
    emissions_data = {
        "year": years,
        "total_mt": [220 - (y - 1990) * 1.2 + np.random.randn() * 3 for y in years],
        "energy_mt": [70 - (y - 1990) * 0.8 + np.random.randn() * 2 for y in years],
        "industry_mt": [60 - (y - 1990) * 0.3 + np.random.randn() * 2 for y in years],
        "transport_mt": [35 + (y - 1990) * 0.1 - (y - 2010) * 0.2 * (y > 2010) + np.random.randn() * 1 for y in years],
        "agriculture_mt": [30 - (y - 1990) * 0.15 + np.random.randn() * 1 for y in years],
        "built_mt": [25 - (y - 1990) * 0.2 + np.random.randn() * 1 for y in years],
    }
    
    emissions_df = pd.DataFrame(emissions_data)
    emissions_df.to_parquet(synthetic_dir / "emissions_annual_1990_2024.parquet", compression="gzip")
    log.info(f"    saved: emissions_annual_1990_2024.parquet")
    
    # grid nodes spatial data
    log.info("  → grid nodes spatial data")
    
    # simulate grid topology with 500 nodes
    np.random.seed(42)
    n_nodes = 500
    
    grid_nodes = {
        "node_id": [f"node_{i:04d}" for i in range(n_nodes)],
        "lat": 50.75 + np.random.rand(n_nodes) * 2.75,
        "lon": 3.35 + np.random.rand(n_nodes) * 4.0,
        "type": np.random.choice(["substation_380", "substation_150", "substation_50", "generation", "distribution"], n_nodes, p=[0.05, 0.15, 0.30, 0.10, 0.40]),
        "capacity_mw": np.random.exponential(100, n_nodes).astype(int),
        "voltage_kv": np.random.choice([380, 150, 50, 10], n_nodes, p=[0.1, 0.2, 0.3, 0.4]),
        "operator": np.random.choice(["tennet", "liander", "stedin", "enexis"], n_nodes, p=[0.2, 0.3, 0.25, 0.25]),
        "congestion_pct": np.clip(np.random.exponential(30, n_nodes), 0, 100),
    }
    
    grid_df = pd.DataFrame(grid_nodes)
    grid_df.to_parquet(synthetic_dir / "grid_nodes_500.parquet", compression="gzip")
    log.info(f"    saved: grid_nodes_500.parquet")
    
    # grid connections
    log.info("  → grid connections data")
    
    n_connections = 1200
    connections = {
        "connection_id": [f"conn_{i:04d}" for i in range(n_connections)],
        "from_node": np.random.choice(grid_nodes["node_id"], n_connections),
        "to_node": np.random.choice(grid_nodes["node_id"], n_connections),
        "voltage_kv": np.random.choice([380, 150, 50], n_connections, p=[0.15, 0.35, 0.50]),
        "length_km": np.random.exponential(20, n_connections),
        "capacity_mw": np.random.exponential(200, n_connections).astype(int),
        "utilization_pct": np.clip(np.random.exponential(50, n_connections), 0, 100),
    }
    
    connections_df = pd.DataFrame(connections)
    connections_df.to_parquet(synthetic_dir / "grid_connections_1200.parquet", compression="gzip")
    log.info(f"    saved: grid_connections_1200.parquet")
    
    # municipality statistics
    log.info("  → municipality statistics (342 gemeenten)")
    
    municipalities = [
        "amsterdam", "rotterdam", "den haag", "utrecht", "eindhoven",
        "groningen", "tilburg", "almere", "breda", "nijmegen",
        # ... would include all 342
    ]
    
    n_muni = 342
    muni_data = {
        "gemeente_code": [f"GM{i:04d}" for i in range(n_muni)],
        "gemeente_naam": [f"gemeente_{i}" for i in range(n_muni)],
        "provincie": np.random.choice(["noord-holland", "zuid-holland", "noord-brabant", "gelderland", "utrecht", "overijssel", "limburg", "friesland", "groningen", "drenthe", "flevoland", "zeeland"], n_muni),
        "inwoners": np.random.exponential(50000, n_muni).astype(int),
        "oppervlakte_km2": np.random.exponential(80, n_muni),
        "woningen": np.random.exponential(20000, n_muni).astype(int),
        "energielabel_a_pct": np.clip(np.random.randn(n_muni) * 15 + 25, 5, 60),
        "emissies_ton_inwoner": np.clip(np.random.randn(n_muni) * 2 + 8, 4, 15),
        "renewable_pct": np.clip(np.random.randn(n_muni) * 15 + 35, 10, 80),
        "flood_risk_score": np.clip(np.random.exponential(4, n_muni), 1, 10),
    }
    
    muni_df = pd.DataFrame(muni_data)
    muni_df.to_parquet(synthetic_dir / "municipality_stats_342.parquet", compression="gzip")
    log.info(f"    saved: municipality_stats_342.parquet")
    
    log.info("\n  ✓ synthetic data generation complete")
    
    # calculate total size
    total_size = sum(f.stat().st_size for f in synthetic_dir.glob("*.parquet"))
    log.info(f"  total synthetic data: {total_size / 1024 / 1024:.1f}mb")


# ============================================================================
# main
# ============================================================================

def main():
    import argparse
    import pandas as pd  # needed for synthetic data
    
    parser = argparse.ArgumentParser(description="extract 8gb of dutch open data")
    parser.add_argument("--priority", type=int, choices=[1, 2, 3], help="filter by priority (1=critical, 2=important, 3=all)")
    parser.add_argument("--domain", type=str, help="filter by domain (e.g., energy, water, climate)")
    parser.add_argument("--synthetic", action="store_true", help="generate synthetic data for demo")
    parser.add_argument("--list", action="store_true", help="list all datasets")
    parser.add_argument("--workers", type=int, default=4, help="number of parallel downloads")
    
    args = parser.parse_args()
    
    if args.list:
        print("\navailable datasets:")
        print("-" * 80)
        for d in DATASETS:
            auth = " [AUTH]" if d.requires_auth else ""
            print(f"  [{d.priority}] {d.id:30} {d.size_mb:>6}mb  {d.domain:12} {d.source}{auth}")
        print("-" * 80)
        total = sum(d.size_mb for d in DATASETS)
        print(f"  total: {len(DATASETS)} datasets, {total / 1024:.1f}gb")
        return
    
    if args.synthetic:
        generate_synthetic_data()
        return
    
    extractor = DataExtractor(max_workers=args.workers)
    extractor.run(priority_filter=args.priority, domain_filter=args.domain)


if __name__ == "__main__":
    main()
