
from datetime import date, datetime, time, timedelta
from .models import Appointment


class ScheduleService:

    def __init__(self):
        self.appointments = []

        # Мереке күндерінің тізімі
        self.holidays = {
            date(2026, 1, 1),
            date(2026, 3, 8),
            date(2026, 3, 22),
            date(2026, 12, 16)
        }

    # Қабылдауға жаңа жазылу қосу
    def add(self, appointment: Appointment):
        self.appointments.append(appointment)

    # Жазылуды болдырмау
    def cancel(self, appointment_id: int):
        for appointment in self.appointments:
            if (
                appointment.id == appointment_id
                and appointment.status == "Белсенді"
            ):
                appointment.status = "Болдырылмады"
                return True

        return False

    # Демалыс және мереке күндерін тексеру
    def is_available(self, start_at: datetime, doctor_id: int):

        # Демалыс күндерін тексеру
        if start_at.weekday() >= 5:
            return False

        # Мереке күндерін тексеру
        if start_at.date() in self.holidays:
            return False

        # Жұмыс уақытын тексеру (09:00 - 18:00)
        if start_at.time() < time(9, 0):
            return False

        if start_at.time() >= time(18, 0):
            return False

        # Дәрігердің осы уақытта басқа қабылдауы бар-жоғын тексеру
        for appointment in self.appointments:

            if (
                appointment.doctor_id == doctor_id
                and appointment.start_at == start_at
                and appointment.status == "Белсенді"
            ):
                return False

        return True

    # Дәрігердің бос уақыттарын іздеу
    def find_free_slots(self, day: date, doctor_id: int):

        # Демалыс және мереке күндері бос уақыт берілмейді
        if day.weekday() >= 5 or day in self.holidays:
            return []

        slots = []

        current = datetime.combine(day, time(9, 0))
        end_time = datetime.combine(day, time(18, 0))

        # Әр 30 минут сайын бос уақытты тексеру
        while current < end_time:

            if self.is_available(current, doctor_id):
                slots.append(current)

            current += timedelta(minutes=30)

        return slots
