from datetime import datetime
from app.core.config import settings

def is_working_hours() -> bool:
    """
    Check if current time is within working hours
    Scenario 2: Outside Working Hours - Live chat option disabled
    """
    now = datetime.now()
    current_hour = now.hour
    current_weekday = now.weekday()  # 0=Monday, 6=Sunday
    
    # Check if current day is a working day
    if current_weekday not in settings.WORKING_DAYS:
        return False
    
    # Check if current hour is within working hours
    if settings.WORKING_HOURS_START <= current_hour < settings.WORKING_HOURS_END:
        return True
    
    return False

def get_next_working_hour() -> dict:
    """Get the next available working hour"""
    now = datetime.now()
    current_weekday = now.weekday()
    
    # If today is a working day and we haven't passed working hours
    if current_weekday in settings.WORKING_DAYS and now.hour < settings.WORKING_HOURS_START:
        next_working_time = now.replace(
            hour=settings.WORKING_HOURS_START,
            minute=0,
            second=0,
            microsecond=0
        )
        return {
            "date": next_working_time.date().isoformat(),
            "time": f"{settings.WORKING_HOURS_START:02d}:00",
            "hours_until": int((next_working_time - now).total_seconds() / 3600)
        }
    
    # Find next working day
    days_until_next_working_day = 1
    next_day = (current_weekday + 1) % 7
    
    while next_day not in settings.WORKING_DAYS and days_until_next_working_day < 7:
        days_until_next_working_day += 1
        next_day = (next_day + 1) % 7
    
    from datetime import timedelta
    next_working_date = now + timedelta(days=days_until_next_working_day)
    next_working_time = next_working_date.replace(
        hour=settings.WORKING_HOURS_START,
        minute=0,
        second=0,
        microsecond=0
    )
    
    return {
        "date": next_working_time.date().isoformat(),
        "time": f"{settings.WORKING_HOURS_START:02d}:00",
        "hours_until": int((next_working_time - now).total_seconds() / 3600)
    }

def format_working_hours() -> str:
    """Format working hours for display"""
    days_map = {
        0: "Monday", 1: "Tuesday", 2: "Wednesday", 3: "Thursday",
        4: "Friday", 5: "Saturday", 6: "Sunday"
    }
    
    working_day_names = [days_map[day] for day in settings.WORKING_DAYS]
    
    if len(working_day_names) == 5 and working_day_names == ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]:
        days_str = "Monday - Friday"
    else:
        days_str = ", ".join(working_day_names)
    
    return f"{days_str}, {settings.WORKING_HOURS_START:02d}:00 - {settings.WORKING_HOURS_END:02d}:00"