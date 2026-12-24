import unittest
from datetime import date, datetime, time
from clinic.models import Appointment
from clinic.schedule_service import ScheduleService
from clinic.doctor_controller import DoctorController

class ClinicTests(unittest.TestCase):
    def test_datetime_and_timezone(self):
        a = Appointment(1, "Тест", 1, datetime(2026, 12, 25, 10, 0), "Asia/Almaty")
        self.assertEqual(a.time_zone, "Asia/Almaty")
        self.assertEqual(a.start_at.hour, 10)

    def test_cancel_appointment(self):
        s = ScheduleService()
        s.add(Appointment(1, "Тест", 1, datetime(2026, 12, 25, 10, 0)))
        self.assertTrue(s.cancel(1))
        self.assertEqual(s.appointments[0].status, "Болдырылмады")

    def test_weekend_unavailable(self):
        s = ScheduleService()
        # 2026-12-26 — сенбі
        self.assertFalse(s.is_available(datetime(2026, 12, 26, 10, 0), 1))

    def test_holiday_unavailable(self):
        s = ScheduleService()
        self.assertFalse(s.is_available(datetime(2026, 12, 16, 10, 0), 1))

    def test_doctor_filter(self):
        c = DoctorController([{"id":1,"name":"A","specialty":"Терапевт"},
                              {"id":2,"name":"B","specialty":"Кардиолог"}])
        self.assertEqual(len(c.filter_by_specialty("Терапевт")), 1)

if __name__ == "__main__":
    unittest.main()
