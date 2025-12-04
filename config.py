import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass
class Settings:
    bot_token: str
    rss_url: str
    daily_time: str
    timezone: str


def get_settings() -> Settings:
    return Settings(
        bot_token=os.getenv("BOT_TOKEN", ""),
        rss_url=os.getenv("RSS_URL", ""),
        daily_time=os.getenv("DAILY_TIME", "07:30"),
        timezone=os.getenv("TIMEZONE", "Asia/Yekaterinburg"),
    )


settings = get_settings()
