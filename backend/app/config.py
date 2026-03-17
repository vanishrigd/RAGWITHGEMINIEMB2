import os
from dotenv import load_dotenv
from pydantic import field_validator
from pydantic_settings import BaseSettings

load_dotenv()


class Settings(BaseSettings):
    euri_api_key: str
    euri_base_url: str = "https://api.euron.one/api/v1/euri"
    euri_embedding_model: str = "gemini-embedding-2-preview"
    euri_llm_model: str = "gpt-4o-mini"
    pinecone_api_key: str
    pinecone_index_name: str = "rag-multimodal"
    embedding_dimensions: int = 768
    top_k: int = 5
    llm_max_tokens: int = 2048
    llm_temperature: float = 0.3
    chunk_size: int = 1024
    chunk_overlap: int = 256

    model_config = {"env_file": ".env", "case_sensitive": False}


settings = Settings()
