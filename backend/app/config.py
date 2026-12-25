from pathlib import Path
from pydantic_settings import BaseSettings, SettingsConfigDict

_BACKEND_DIR = Path(__file__).resolve().parents[1]

class Settings(BaseSettings):
    database_url: str = "sqlite:///./tongluren.db"
    # LLM：OpenAI 兼容协议，智谱/DeepSeek/通义均可通过 env 切换
    llm_api_key: str = ""
    llm_base_url: str = "https://open.bigmodel.cn/api/paas/v4"
    llm_model: str = "glm-4-flash"
    llm_models: str = ""  # 备选模型池（逗号分隔）；留空则仅用 llm_model
        # 免费池参考: glm-4.7-flash,glm-5.3-flash,glm-5.3,glm-4.5-flash,glm-4.5
    llm_timeout: int = 60
    # Embedding：默认跟随 LLM 提供商（同一个 key），可单独覆盖
    embedding_api_key: str = ""
    embedding_base_url: str = ""
    embedding_model: str = "embedding-3"
    embedding_dim: int = 2048
    jwt_secret: str = "dev-secret-change-me"
    # ===== 成本红线（勿随意上调）=====
    free_rounds_per_day: int = 10
    context_window: int = 20
    memory_summary_interval: int = 20
    style_extract_interval: int = 15  # [TEMP] 测试期15，验证风格链后改回50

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
