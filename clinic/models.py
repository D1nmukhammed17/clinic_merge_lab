from dataclasses import dataclass
from datetime import datetime
from zoneinfo import ZoneInfo

@dataclass
class Appointment:
    id: int
    patient_name: str
    doctor_id: int
    start_at: datetime
    time_zone: str = "Asia/Almaty"
    time_zone: str = "Asia/Almaty"
    status: str = "Белсенді"

    def __post_init__(self):
        # datetime + timeZone: уақыт белдеуі бөлек сақталады.
        ZoneInfo(self.time_zone)
        if not isinstance(self.start_at, datetime):
            raise TypeError("start_at datetime болуы керек")
