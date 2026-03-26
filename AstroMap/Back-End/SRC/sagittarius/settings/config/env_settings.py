from pydantic_settings import BaseSettings


class EnvSettings(BaseSettings):
    IP_SERVER: str

    DB_PORT: str
    DB_HOST: str
    DB_USER: str
    DB_PASSWORD: str
    DB_NAME: str

    NASA_API_KEY: str

    EMAIL_USER: str
    EMAIL_PASSWORD: str

settings = EnvSettings()
