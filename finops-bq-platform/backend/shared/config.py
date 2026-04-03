from pydantic_settings import BaseSettings
from typing import Optional, List
from functools import lru_cache


class Settings(BaseSettings):
    gcp_org_id:             Optional[str] = None
    gcp_finops_project:     str
    gcp_region:             str = "us-central1"
    gcp_scan_projects:      Optional[str] = None

    bq_finops_dataset:      str = "finops"
    bq_location:            str = "US"

    min_duration_minutes:   int = 0
    scan_interval_seconds:  int = 30
    max_projects_parallel:  int = 10

    gemini_api_key:         Optional[str] = None
    gemini_model:           str = "gemini-1.5-pro"
    gemini_max_tokens:      int = 4096

    alert_bytes_tb:         float = 0.001
    alert_cost_usd:         float = 0.01
    alert_slot_ms:          int = 10000
    alert_duration_minutes: int = 5
    spike_multiplier:       float = 3.0
    spike_lookback_days:    int = 7

    slack_webhook_url:      Optional[str] = None
    slack_channel:          str = "#finops-alerts"
    alert_email_recipients: Optional[str] = None
    sendgrid_api_key:       Optional[str] = None

    on_demand_price_per_tb: float = 6.25
    flat_rate_slots:        Optional[int] = None
    pubsub_topic_sessions:  str = "finops-sessions"
    pubsub_topic_alerts:    str = "finops-alerts"
    use_pubsub:             bool = False

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}

    @property
    def email_list(self) -> List[str]:
        if not self.alert_email_recipients:
            return []
        return [e.strip() for e in self.alert_email_recipients.split(",")]

    @property
    def finops_table(self) -> str:
        return f"{self.gcp_finops_project}.{self.bq_finops_dataset}"

    @property
    def projects_to_scan(self) -> List[str]:
        if self.gcp_scan_projects:
            return [p.strip() for p in self.gcp_scan_projects.split(",") if p.strip()]
        return [self.gcp_finops_project]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()

settings = get_settings()
