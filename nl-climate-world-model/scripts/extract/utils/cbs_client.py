"""
CBS (Centraal Bureau voor de Statistiek) StatLine API client.
"""
import logging
from pathlib import Path
from typing import Any, Dict, List, Optional

import pandas as pd
import requests

logger = logging.getLogger(__name__)


class CBSClient:
    """
    Client for CBS StatLine Open Data API.
    
    CBS provides Dutch statistics on:
    - Population, demographics
    - Economy, national accounts
    - Agriculture
    - Energy
    - Transport
    - Land use
    - Health
    """
    
    BASE_URL = "https://opendata.cbs.nl/ODataApi/odata"
    CATALOG_URL = "https://opendata.cbs.nl/ODataCatalog/Tables"
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "NL-Climate-World-Model/0.1",
            "Accept": "application/json",
        })
    
    def search_tables(self, query: str, limit: int = 20) -> List[Dict]:
        """
        Search CBS tables by keyword.
        
        Args:
            query: Search query
            limit: Maximum results
            
        Returns:
            List of matching table metadata
        """
        url = f"{self.CATALOG_URL}?$filter=contains(Title,'{query}') or contains(ShortDescription,'{query}')"
        url += f"&$top={limit}"
        
        response = self.session.get(url)
        response.raise_for_status()
        
        data = response.json()
        return data.get("value", [])
    
    def get_table_info(self, table_id: str) -> Dict:
        """Get metadata for a specific table."""
        url = f"{self.BASE_URL}/{table_id}/TableInfos"
        response = self.session.get(url)
        response.raise_for_status()
        return response.json()
    
    def get_table_data(
        self,
        table_id: str,
        output_path: Optional[Path] = None,
        filters: Optional[Dict[str, List[str]]] = None,
        select_columns: Optional[List[str]] = None,
    ) -> pd.DataFrame:
        """
        Download CBS table data.
        
        Args:
            table_id: CBS table identifier
            output_path: Optional path to save CSV
            filters: Column filters (e.g., {'Perioden': ['2020JJ00', '2021JJ00']})
            select_columns: Columns to select
            
        Returns:
            DataFrame with table data
        """
        # Get typed data (main data)
        url = f"{self.BASE_URL}/{table_id}/TypedDataSet"
        
        # Build OData filter
        params = {}
        if filters:
            filter_parts = []
            for col, values in filters.items():
                value_filter = " or ".join([f"{col} eq '{v}'" for v in values])
                filter_parts.append(f"({value_filter})")
            params["$filter"] = " and ".join(filter_parts)
        
        if select_columns:
            params["$select"] = ",".join(select_columns)
        
        logger.info(f"Fetching CBS table {table_id}")
        
        # Paginate through results
        all_data = []
        while url:
            response = self.session.get(url, params=params)
            response.raise_for_status()
            data = response.json()
            all_data.extend(data.get("value", []))
            url = data.get("odata.nextLink")
            params = {}  # Clear params for next page
        
        df = pd.DataFrame(all_data)
        
        if output_path:
            output_path = Path(output_path)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            df.to_csv(output_path, index=False)
            logger.info(f"Saved CBS data to {output_path}")
        
        return df
    
    # Convenience methods for common tables
    
    def get_population(self, years: Optional[List[int]] = None) -> pd.DataFrame:
        """Get population key figures."""
        table_id = "37296ned"  # Bevolking; kerncijfers
        filters = {}
        if years:
            filters["Perioden"] = [f"{y}JJ00" for y in years]
        return self.get_table_data(table_id, filters=filters)
    
    def get_population_forecast(self) -> pd.DataFrame:
        """Get population forecast 2023-2070."""
        table_id = "84871NED"  # Prognose bevolking
        return self.get_table_data(table_id)
    
    def get_energy_balance(self, years: Optional[List[int]] = None) -> pd.DataFrame:
        """Get energy balance by sector."""
        table_id = "83140NED"  # Energiebalans; aanbod en verbruik
        filters = {}
        if years:
            filters["Perioden"] = [f"{y}JJ00" for y in years]
        return self.get_table_data(table_id, filters=filters)
    
    def get_electricity_balance(self, years: Optional[List[int]] = None) -> pd.DataFrame:
        """Get electricity balance."""
        table_id = "84575NED"  # Elektriciteitsbalans
        filters = {}
        if years:
            filters["Perioden"] = [f"{y}JJ00" for y in years]
        return self.get_table_data(table_id, filters=filters)
    
    def get_agricultural_census(self, years: Optional[List[int]] = None) -> pd.DataFrame:
        """Get agricultural census data."""
        table_id = "80783ned"  # Landbouw; gewassen, dieren
        filters = {}
        if years:
            filters["Perioden"] = [f"{y}JJ00" for y in years]
        return self.get_table_data(table_id, filters=filters)
    
    def get_land_use(self, years: Optional[List[int]] = None) -> pd.DataFrame:
        """Get land use statistics (BBG - Bodemgebruik)."""
        table_id = "70262ned"  # Bodemgebruik
        filters = {}
        if years:
            filters["Perioden"] = [str(y) for y in years]
        return self.get_table_data(table_id, filters=filters)
    
    def get_national_accounts(self, years: Optional[List[int]] = None) -> pd.DataFrame:
        """Get national accounts (GDP, GVA)."""
        table_id = "84087NED"  # Nationale rekeningen
        filters = {}
        if years:
            filters["Perioden"] = [f"{y}JJ00" for y in years]
        return self.get_table_data(table_id, filters=filters)
    
    def get_goods_transport(self, years: Optional[List[int]] = None) -> pd.DataFrame:
        """Get goods transport by mode."""
        table_id = "82515NED"  # Goederenvervoer
        filters = {}
        if years:
            filters["Perioden"] = [f"{y}JJ00" for y in years]
        return self.get_table_data(table_id, filters=filters)
    
    def get_tourism(self, years: Optional[List[int]] = None) -> pd.DataFrame:
        """Get tourism statistics."""
        table_id = "82061NED"  # Toerisme
        filters = {}
        if years:
            filters["Perioden"] = [f"{y}JJ00" for y in years]
        return self.get_table_data(table_id, filters=filters)
    
    def get_emissions_to_air(self, years: Optional[List[int]] = None) -> pd.DataFrame:
        """Get emissions to air by sector."""
        table_id = "83300NED"  # Emissies naar lucht
        filters = {}
        if years:
            filters["Perioden"] = [f"{y}JJ00" for y in years]
        return self.get_table_data(table_id, filters=filters)
