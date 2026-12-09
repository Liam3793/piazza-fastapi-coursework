from datetime import datetime, timezone


# times stored in SQLite without a timezone label; times are stored in Piazza as standard_utc
# aware-times are converted to UTC
def standard_utc(value: datetime) -> datetime:
    if value.tzinfo is None:
        return value.replace(txinfo=timezone.utc)
    return value.astimezone(timezone.utc)