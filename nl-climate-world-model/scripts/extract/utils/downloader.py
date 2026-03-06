"""
Generic download utilities for dataset extraction.
"""
import hashlib
import logging
import time
from pathlib import Path
from typing import Optional
from urllib.parse import urlparse

import requests
from tqdm import tqdm

logger = logging.getLogger(__name__)

# Netherlands bounding box (for spatial queries)
NL_BBOX = {
    "north": 53.6,
    "south": 50.7,
    "east": 7.3,
    "west": 3.3,
}

NL_BBOX_WGS84 = [NL_BBOX["west"], NL_BBOX["south"], NL_BBOX["east"], NL_BBOX["north"]]


def download_file(
    url: str,
    output_path: Path,
    chunk_size: int = 8192,
    headers: Optional[dict] = None,
    timeout: int = 300,
    show_progress: bool = True,
) -> Path:
    """
    Download a file from URL to local path.
    
    Args:
        url: Source URL
        output_path: Destination file path
        chunk_size: Download chunk size in bytes
        headers: Optional HTTP headers
        timeout: Request timeout in seconds
        show_progress: Show progress bar
        
    Returns:
        Path to downloaded file
    """
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    
    logger.info(f"Downloading {url} -> {output_path}")
    
    response = requests.get(
        url,
        headers=headers or {},
        stream=True,
        timeout=timeout,
    )
    response.raise_for_status()
    
    total_size = int(response.headers.get("content-length", 0))
    
    with open(output_path, "wb") as f:
        if show_progress and total_size > 0:
            with tqdm(total=total_size, unit="B", unit_scale=True) as pbar:
                for chunk in response.iter_content(chunk_size=chunk_size):
                    f.write(chunk)
                    pbar.update(len(chunk))
        else:
            for chunk in response.iter_content(chunk_size=chunk_size):
                f.write(chunk)
    
    logger.info(f"Downloaded {output_path.name} ({output_path.stat().st_size:,} bytes)")
    return output_path


def download_with_retry(
    url: str,
    output_path: Path,
    max_retries: int = 3,
    retry_delay: float = 5.0,
    **kwargs,
) -> Path:
    """
    Download with exponential backoff retry.
    
    Args:
        url: Source URL
        output_path: Destination file path
        max_retries: Maximum retry attempts
        retry_delay: Initial delay between retries (doubles each retry)
        **kwargs: Additional arguments for download_file
        
    Returns:
        Path to downloaded file
    """
    last_error = None
    delay = retry_delay
    
    for attempt in range(max_retries):
        try:
            return download_file(url, output_path, **kwargs)
        except requests.RequestException as e:
            last_error = e
            logger.warning(f"Download attempt {attempt + 1}/{max_retries} failed: {e}")
            if attempt < max_retries - 1:
                logger.info(f"Retrying in {delay:.1f}s...")
                time.sleep(delay)
                delay *= 2
    
    raise RuntimeError(f"Download failed after {max_retries} attempts: {last_error}")


def compute_checksum(filepath: Path, algorithm: str = "md5") -> str:
    """Compute file checksum."""
    hasher = hashlib.new(algorithm)
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(8192), b""):
            hasher.update(chunk)
    return hasher.hexdigest()


def verify_checksum(filepath: Path, expected: str, algorithm: str = "md5") -> bool:
    """Verify file checksum matches expected value."""
    actual = compute_checksum(filepath, algorithm)
    if actual != expected:
        logger.error(f"Checksum mismatch for {filepath}: expected {expected}, got {actual}")
        return False
    return True
