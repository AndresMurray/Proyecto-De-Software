from datetime import datetime, timezone, timedelta


def argentina_datetime() -> datetime:
    return datetime.now(timezone(timedelta(hours=-3)))
