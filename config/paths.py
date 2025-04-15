from pathlib import Path
class PathConfig:
    def __init__(self):
        self.root = Path(__file__).resolve().parent.parent
        self.raw_data = self.root / "data/raw/ceshi-2.csv"
        self.raw_data_2 = self.root / "data/raw/ceshi-1.csv"
        self.raw_data_3 = self.root / "data/raw/ceshi-3.csv"
        self.geo_db = self.root / "data/raw/dbip-city-lite-2025-03.mmdb"

        self.processed_data = self.root / "data/processed/processed_data.parquet"

        self.model_dir = self.root / "models/"
        self.model_dir.mkdir(parents=True, exist_ok=True)

paths = PathConfig()