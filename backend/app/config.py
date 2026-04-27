from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Vehicle Tracking API"
    debug: bool = True
    api_prefix: str = "/api"
    database_url: str = "sqlite:///./vehicle_tracking.db"

    simulation_interval_min_seconds: int = 2
    simulation_interval_max_seconds: int = 5
    simulation_bounds_min_lat: float = 31.40
    simulation_bounds_max_lat: float = 31.66
    simulation_bounds_min_lon: float = 74.18
    simulation_bounds_max_lon: float = 74.45

    anomaly_speed_threshold: float = 150.0

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


@lru_cache
def get_settings() -> Settings:
    return Settings()
