class DoctorController:
    def __init__(self, doctors):
        self.doctors = doctors
# Дәрігерлердің толық тізімін көрсету.
    # Дәрігерлер тізімі маршрутының қарапайым контроллері.
    def list_doctors(self):
        return list(self.doctors)
# Мамандығы бойынша дәрігерлерді сүзу.
    # Мамандығы бойынша сүзу маршруты.
    def filter_by_specialty(self, specialty=None):
        if not specialty:
            return self.list_doctors()
        return [d for d in self.doctors if d["specialty"].lower() == specialty.lower()]
