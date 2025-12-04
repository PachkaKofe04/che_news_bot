from datetime import time

from aiogram import Bot
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from pytz import timezone

from config import settings
from services import storage, news_client


async def send_daily_news(bot: Bot) -> None:
    subscribers = storage.get_all_subscribers()
    if not subscribers:
        return

    news = await news_client.fetch_news(limit=5)
    if not news:
        # если RSS пустой/сломался — молча выходим
        return

    lines = ["📰 Утренний дайджест новостей:"]
    for item in news:
        lines.append(f"• {item['title']}\n{item['link']}")

    text = "\n\n".join(lines)

    for chat_id in subscribers:
        try:
            await bot.send_message(chat_id=chat_id, text=text)
        except Exception:
            # можно залогировать, тут просто пропускаем
            continue


def _parse_daily_time(daily_time: str) -> time:
    try:
        hh, mm = daily_time.split(":")
        return time(hour=int(hh), minute=int(mm))
    except Exception:
        return time(hour=7, minute=30)


def setup_scheduler(bot: Bot) -> AsyncIOScheduler:
    sched = AsyncIOScheduler(timezone=timezone(settings.timezone))
    t = _parse_daily_time(settings.daily_time)

    trigger = CronTrigger(hour=t.hour, minute=t.minute)
    sched.add_job(send_daily_news, trigger=trigger, kwargs={"bot": bot}, id="daily_news")

    return sched
