from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

_BACKEND_DIR = Path(__file__).resolve().parents[1]

class Settings(BaseSettings):
    database_url: str = "sqlite:///./tongluren.db"
    llm_api_key: str = ""
    llm_base_url: str = "https://open.bigmodel.cn/api/paas/v4"
    llm_model: str = ""   # 留空=完全交给自动探测
    llm_timeout: int = 60
    # 免费模型自动探测候选（逗号分隔，按优先级排序；.env可用LLM_CANDIDATES覆盖）
    llm_candidates: str = "glm-5.3-flash,glm-4.7-flash,glm-4.7,glm-5.3,glm-4-flash,glm-4-flash-250414"
    embedding_api_key: str = ""
    embedding_base_url: str = ""
    embedding_model: str = "embedding-3"
    embedding_dim: int = 2048
    image_model: str = "cogview-3-flash"
    image_size: str = "1344x768"
    jwt_secret: str = "dev-secret-change-me"
    free_rounds_per_day: int = 10
    context_window: int = 20
    memory_summary_interval: int = 20
    style_extract_interval: int = 50

    model_config = SettingsConfigDict(
        env_file=str(_BACKEND_DIR / ".env"),
        env_file_encoding="utf-8-sig",
        extra="ignore",
    )

    @property
    def emb_key(self) -> str:
        return self.embedding_api_key or self.llm_api_key

    @property
    def emb_base_url(self) -> str:
        return self.embedding_base_url or self.llm_base_url

settings = Settings()