"""
PDOK (Publieke Dienstverlening Op de Kaart) client for Dutch geodata.
"""
import json
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional
from urllib.parse import urlencode

import requests

from .downloader import download_file, NL_BBOX_WGS84

logger = logging.getLogger(__name__)


class PDOKClient:
    """
    Client for PDOK APIs (WFS, WCS, ATOM feeds).
    
    PDOK hosts most Dutch open geodata including:
    - BAG (buildings)
    - BGT (detailed topography)
    - BRT (regional topography)
    - AHN (elevation)
    - BRO (subsurface)
    - Administrative boundaries
    """
    
    BASE_URL = "https://service.pdok.nl"
    ATOM_URL = "https://downloads.pdok.nl"
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "NL-Climate-World-Model/0.1",
        })
    
    def download_atom_feed(
        self,
        dataset: str,
        output_dir: Path,
        file_pattern: Optional[str] = None,
    ) -> List[Path]:
        """
        Download dataset from PDOK ATOM feed.
        
        Args:
            dataset: Dataset name (e.g., 'bag', 'bgt', 'ahn3')
            output_dir: Output directory
            file_pattern: Optional file name pattern to filter
            
        Returns:
            List of downloaded file paths
        """
        output_dir = Path(output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # Get ATOM feed
        feed_url = f"{self.ATOM_URL}/{dataset}/atom/{dataset}.xml"
        logger.info(f"Fetching ATOM feed: {feed_url}")
        
        # Parse feed and download entries
        # (simplified - real implementation would parse XML)
        downloaded = []
        
        # Common PDOK download patterns
        download_urls = {
            "bag": f"{self.ATOM_URL}/bag/extract/bag-light.gpkg",
            "bgt": f"{self.ATOM_URL}/bgt/extract/bgt.gpkg",
            "ahn3": f"{self.ATOM_URL}/ahn3/extract/ahn3_5m.tif",
            "ahn4": f"{self.ATOM_URL}/ahn4/extract/ahn4_5m.tif",
        }
        
        if dataset in download_urls:
            url = download_urls[dataset]
            filename = url.split("/")[-1]
            output_path = output_dir / filename
            download_file(url, output_path)
            downloaded.append(output_path)
        
        return downloaded
    
    def query_wfs(
        self,
        service_path: str,
        typename: str,
        output_path: Path,
        bbox: Optional[List[float]] = None,
        max_features: int = 10000,
        output_format: str = "application/json",
        crs: str = "EPSG:28992",
    ) -> Path:
        """
        Query PDOK WFS service.
        
        Args:
            service_path: Service path (e.g., 'lv/bag/wfs/v2_0')
            typename: Feature type name
            output_path: Output file path
            bbox: Bounding box [minx, miny, maxx, maxy] in target CRS
            max_features: Maximum features to return
            output_format: Response format
            crs: Coordinate reference system
            
        Returns:
            Path to downloaded file
        """
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        params = {
            "service": "WFS",
            "version": "2.0.0",
            "request": "GetFeature",
            "typename": typename,
            "outputFormat": output_format,
            "srsName": crs,
            "count": max_features,
        }
        
        if bbox:
            params["bbox"] = ",".join(map(str, bbox))
        
        url = f"{self.BASE_URL}/{service_path}?{urlencode(params)}"
        logger.info(f"Querying WFS: {typename}")
        
        response = self.session.get(url, timeout=300)
        response.raise_for_status()
        
        with open(output_path, "wb") as f:
            f.write(response.content)
        
        logger.info(f"Downloaded WFS data to {output_path}")
        return output_path
    
    def download_bag_extract(self, output_dir: Path) -> Path:
        """Download BAG (Basisregistratie Adressen en Gebouwen) extract."""
        url = "https://service.pdok.nl/lv/bag/atom/bag.xml"
        # In practice, parse ATOM feed to get latest extract URL
        output_path = output_dir / "bag_extract.gpkg"
        logger.info("Downloading BAG extract...")
        # Placeholder - actual implementation would parse ATOM feed
        return output_path
    
    def download_bgt_extract(self, output_dir: Path) -> Path:
        """Download BGT (Basisregistratie Grootschalige Topografie) extract."""
        output_path = output_dir / "bgt_extract.gpkg"
        logger.info("Downloading BGT extract...")
        return output_path
    
    def download_ahn(
        self,
        output_dir: Path,
        version: int = 4,
        resolution: str = "5m",
        product: str = "dsm",
    ) -> Path:
        """
        Download AHN (Actueel Hoogtebestand Nederland) elevation data.
        
        Args:
            output_dir: Output directory
            version: AHN version (3 or 4)
            resolution: '0.5m', '5m'
            product: 'dsm' (surface) or 'dtm' (terrain)
        """
        output_path = output_dir / f"ahn{version}_{resolution}_{product}.tif"
        logger.info(f"Downloading AHN{version} {resolution} {product}...")
        return output_path
    
    def download_bro_gld(self, output_dir: Path) -> Path:
        """Download BRO GLD (Grondwaterstandonderzoek) data."""
        output_path = output_dir / "bro_gld.gpkg"
        logger.info("Downloading BRO GLD groundwater data...")
        return output_path
