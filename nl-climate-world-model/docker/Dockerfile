# Netherlands World Model - Docker Image
FROM python:3.11-slim-bookworm

# System dependencies for geospatial libraries
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    curl \
    git \
    libgdal-dev \
    libgeos-dev \
    libproj-dev \
    libspatialindex-dev \
    gdal-bin \
    && rm -rf /var/lib/apt/lists/*

# Set GDAL environment variables
ENV GDAL_CONFIG=/usr/bin/gdal-config
ENV CPLUS_INCLUDE_PATH=/usr/include/gdal
ENV C_INCLUDE_PATH=/usr/include/gdal

# Create non-root user
RUN useradd --create-home --shell /bin/bash nlwm
WORKDIR /home/nlwm/app

# Install Poetry
RUN curl -sSL https://install.python-poetry.org | python3 -
ENV PATH="/root/.local/bin:$PATH"

# Copy dependency files first for caching
COPY pyproject.toml poetry.lock* ./

# Install dependencies
RUN poetry config virtualenvs.create false \
    && poetry install --no-interaction --no-ansi --no-root

# Copy source code
COPY src/ ./src/
COPY configs/ ./configs/
COPY data/registry/ ./data/registry/
COPY data/samples/ ./data/samples/
COPY pipelines/ ./pipelines/

# Install the package
RUN poetry install --no-interaction --no-ansi

# Create data directories
RUN mkdir -p data/raw data/interim data/processed outputs/runs outputs/reports

# Change ownership
RUN chown -R nlwm:nlwm /home/nlwm/app

USER nlwm

# Default command
ENTRYPOINT ["nlwm"]
CMD ["--help"]
