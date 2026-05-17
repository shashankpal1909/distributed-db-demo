from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "Distributed DB Demo"

    db_host: str = "localhost"
    db_port: int = 55432
    db_read_host: str = "localhost"
    db_read_port: int = 55433
    db_name: str = "mydatabase"
    db_user: str = "myuser"
    db_password: str = "mysecretpassword"
    db_min_conn: int = 1
    db_max_conn: int = 10

    model_config = SettingsConfigDict(env_file=".env")


settings = Settings()
