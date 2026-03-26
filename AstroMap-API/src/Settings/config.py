from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # Database settings
    db_port: int
    db_host: str
    db_user: str
    db_password: str
    db_name: str

    # Cloudflare upload image settings
    endpoint_cloudflare: str
    aws_access_key: str
    aws_secret_key: str

    # Access to the bucket of cloudflare
    bucket_name: str
    bucket_region: str
    url_bucket: str

    # Url for tinyGS
    url_api_tinygs: str
    url_tle_tinygs: str

    class Config:
        env_file = ".env"


settings = Settings()
