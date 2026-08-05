import datetime

SWITCH_OVER_RATE  = datetime.timedelta(minutes=5)
SHIFT_START = datetime.datetime.strptime("7:00", "%H:%M")
SHIFT_END = datetime.datetime.strptime("19:00", "%H:%M")
BREAK_TIME = datetime.datetime.strptime("14:00", "%H:%M")
BATCH_SIZE_ORS_KG = 523.95
BATCH_SIZE_ORS_BOTTLES = 25080
