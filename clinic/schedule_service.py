from datetime import date, datetime, time, timedelta
from .models import Appointment

class ScheduleService:
    def __init__(self):
        self.appointments = []
        # Оқу мысалы үшін бірнеше мереке күні.
        self.holidays = {date(2026, 1, 1), date(2026, 3, 8),
                         date(2026, 3, 22), date(2026, 12, 16)}

    def add(self, appointment: Appointment):
        self.appointments.append(appointment)
# Пациент жазылуын болдырмау әдісі.
    def cancel(self, appointment_id: int):
        for a in self.appointments:
            if a.id == appointment_id and a.status == "Белсенді":
                a.status = "Болдырылмады"
                return True
        return False

    def is_available(self, start_at: datetime, doctor_id: int):
        # Демалыс күндері + мерекелер тексерісі.
        if start_at.weekday() >= 5 or start_at.date() in self.holidays:
            return False
        if start_at.time() < time(9, 0) or start_at.time() >= time(18, 0):
            return False
        return not any(
            a.doctor_id == doctor_id and a.start_at == start_at and a.status == "Белсенді"
            for a in self.appointments
        )
# Дәрігердің бос уақыттарын іздеу әдісі.
    def find_free_slots(self, day: date, doctor_id: int):
        if day.weekday() >= 5 or day in self.holidays:
            return []
        slots = []
        current = datetime.combine(day, time(9, 0))
        while current < datetime.combine(day, time(18, 0)):
            if self.is_available(current, doctor_id):
                slots.append(current)
            current += timedelta(minutes=30)
        return slots
