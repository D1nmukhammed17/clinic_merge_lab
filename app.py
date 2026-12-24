import os
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime, date, time, timedelta
from zoneinfo import ZoneInfo

from clinic.models import Appointment
from clinic.schedule_service import ScheduleService
from clinic.doctor_controller import DoctorController

class ClinicApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ClinicDesk — қабылдау кестесі")
	        icon_path = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            "clinic-logo.ico"
        )
        self.iconbitmap(default=icon_path)

self.iconbitmap(default=icon_path)
        self.geometry("1080x700")
        self.minsize(900, 600)
        self.configure(bg="#f3f6fb")
        self.service = ScheduleService()
        self.controller = DoctorController([
            {"id": 1, "name": "Айдана Сәрсенова", "specialty": "Терапевт"},
            {"id": 2, "name": "Ерлан Нұрбеков", "specialty": "Кардиолог"},
            {"id": 3, "name": "Мадина Қасымова", "specialty": "Педиатр"},
            {"id": 4, "name": "Данияр Әлиев", "specialty": "Терапевт"},
        ])
        self._seed()
        self._style()
        self._build()
        self.refresh()

    def _seed(self):
        today = date.today()
        self.service.add(Appointment(1, "Алия Мұратова", 1,
            datetime.combine(today, time(10, 0)), "Asia/Almaty"))
        self.service.add(Appointment(2, "Нұрсұлтан Ермек", 2,
            datetime.combine(today, time(11, 0)), "Asia/Almaty"))
        self.service.add(Appointment(3, "Дана Ораз", 3,
            datetime.combine(today + timedelta(days=1), time(14, 0)), "Asia/Almaty"))

    def _style(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure("Treeview", rowheight=34, font=("Segoe UI", 10),
                    background="white", fieldbackground="white")
        s.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"),
                    background="#e8eef8", foreground="#20304a")
        s.configure("TButton", font=("Segoe UI", 10), padding=8)
        s.configure("TCombobox", padding=6)

    def _build(self):
        header = tk.Frame(self, bg="#172b4d", height=92)
        header.pack(fill="x")
        tk.Label(header, text="✚  ClinicDesk", bg="#172b4d", fg="white",
                 font=("Segoe UI", 23, "bold")).pack(anchor="w", padx=28, pady=(16, 0))
        tk.Label(header, text="Клиника • дәрігерлер • қабылдау кестесі",
                 bg="#172b4d", fg="#c9d7ee", font=("Segoe UI", 10)).pack(anchor="w", padx=31)

        body = tk.Frame(self, bg="#f3f6fb")
        body.pack(fill="both", expand=True, padx=22, pady=18)

        top = tk.Frame(body, bg="#f3f6fb")
        top.pack(fill="x", pady=(0, 14))
        self.total_var = tk.StringVar()
        self.free_var = tk.StringVar()
        self._stat(top, "Жазылулар", self.total_var, "#e8f1ff").pack(side="left", fill="x", expand=True, padx=(0, 8))
        self._stat(top, "Бос уақыттар (бүгін)", self.free_var, "#e8f8f0").pack(side="left", fill="x", expand=True, padx=(8, 0))

        panel = tk.Frame(body, bg="white", highlightbackground="#dce4ef", highlightthickness=1)
        panel.pack(fill="both", expand=True)
        toolbar = tk.Frame(panel, bg="white")
        toolbar.pack(fill="x", padx=16, pady=14)
        tk.Label(toolbar, text="Қабылдау тізімі", bg="white", fg="#20304a",
                 font=("Segoe UI", 15, "bold")).pack(side="left")
        ttk.Button(toolbar, text="＋ Жаңа жазылу", command=self.add_dialog).pack(side="right", padx=4)
        ttk.Button(toolbar, text="Жазылуды болдырмау", command=self.cancel_selected).pack(side="right", padx=4)

        cols = ("id", "patient", "doctor", "specialty", "when", "zone", "status")
        self.tree = ttk.Treeview(panel, columns=cols, show="headings")
        headings = {"id":"№", "patient":"Пациент", "doctor":"Дәрігер",
                    "specialty":"Мамандығы", "when":"Қабылдау уақыты",
                    "zone":"Уақыт белдеуі", "status":"Күйі"}
        widths = {"id":45, "patient":170, "doctor":170, "specialty":125,
                  "when":170, "zone":145, "status":100}
        for c in cols:
            self.tree.heading(c, text=headings[c])
            self.tree.column(c, width=widths[c], anchor="center")
        self.tree.pack(fill="both", expand=True, padx=16, pady=(0, 12))

        bottom = tk.Frame(body, bg="#f3f6fb")
        bottom.pack(fill="x", pady=(12, 0))
        tk.Label(bottom, text="Дәрігерді мамандығы бойынша сүзу:", bg="#f3f6fb",
                 fg="#35445d", font=("Segoe UI", 10, "bold")).pack(side="left")
        self.filter_var = tk.StringVar(value="Барлығы")
        options = ["Барлығы"] + sorted({d["specialty"] for d in self.controller.list_doctors()})
        cb = ttk.Combobox(bottom, textvariable=self.filter_var, values=options,
                          state="readonly", width=20)
        cb.pack(side="left", padx=10)
        cb.bind("<<ComboboxSelected>>", lambda e: self.show_doctors())
        ttk.Button(bottom, text="Дәрігерлер тізімін көрсету", command=self.show_doctors).pack(side="left")

    def _stat(self, parent, title, var, color):
        box = tk.Frame(parent, bg=color, padx=18, pady=12)
        tk.Label(box, text=title, bg=color, fg="#52627a",
                 font=("Segoe UI", 10)).pack(anchor="w")
        tk.Label(box, textvariable=var, bg=color, fg="#172b4d",
                 font=("Segoe UI", 20, "bold")).pack(anchor="w")
        return box

    def refresh(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        doctors = {d["id"]: d for d in self.controller.list_doctors()}
        for a in self.service.appointments:
            d = doctors.get(a.doctor_id, {"name":"Белгісіз", "specialty":"—"})
            self.tree.insert("", "end", values=(
                a.id, a.patient_name, d["name"], d["specialty"],
                a.start_at.strftime("%d.%m.%Y %H:%M"), a.time_zone, a.status
            ))
        self.total_var.set(str(len([a for a in self.service.appointments if a.status == "Белсенді"])))
        free = len(self.service.find_free_slots(date.today(), 1))
        self.free_var.set(str(free))

    def add_dialog(self):
        win = tk.Toplevel(self)
        win.title("Жаңа қабылдау")
        win.geometry("390x390")
        win.configure(bg="white")
        win.transient(self)
        fields = {}
        labels = [("Пациент аты","patient"), ("Дәрігер ID (1–4)","doctor"),
                  ("Күні (YYYY-MM-DD)","day"), ("Уақыты (HH:MM)","hour")]
        for i, (label, key) in enumerate(labels):
            tk.Label(win, text=label, bg="white", fg="#263752",
                     font=("Segoe UI", 10, "bold")).pack(anchor="w", padx=24, pady=(14 if i == 0 else 8, 3))
            entry = ttk.Entry(win)
            entry.pack(fill="x", padx=24)
            fields[key] = entry
        fields["day"].insert(0, date.today().isoformat())
        fields["hour"].insert(0, "09:00")
        tk.Label(win, text="Уақыт белдеуі", bg="white", fg="#263752").pack(anchor="w", padx=24, pady=(10, 3))
        zone = ttk.Combobox(win, values=["Asia/Almaty", "UTC"], state="readonly")
        zone.set("Asia/Almaty")
        zone.pack(fill="x", padx=24)

        def save():
            try:
                name = fields["patient"].get().strip()
                doctor_id = int(fields["doctor"].get())
                dt = datetime.strptime(fields["day"].get() + " " + fields["hour"].get(), "%Y-%m-%d %H:%M")
                if not name:
                    raise ValueError("Пациент атын енгізіңіз.")
                if doctor_id not in [d["id"] for d in self.controller.list_doctors()]:
                    raise ValueError("Дәрігер ID 1 мен 4 аралығында болуы керек.")
                if not self.service.is_available(dt, doctor_id):
                    raise ValueError("Бұл уақытта дәрігер бос емес немесе демалыс/мереке күні.")
                next_id = max([a.id for a in self.service.appointments], default=0) + 1
                self.service.add(Appointment(next_id, name, doctor_id, dt, zone.get()))
                self.refresh()
                win.destroy()
                messagebox.showinfo("Сәтті", "Қабылдау кестеге қосылды.")
            except Exception as ex:
                messagebox.showerror("Қате", str(ex))
        ttk.Button(win, text="Сақтау", command=save).pack(pady=20)

    def cancel_selected(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Ескерту", "Алдымен жазылуды таңдаңыз.")
            return
        appointment_id = int(self.tree.item(selected[0], "values")[0])
        self.service.cancel(appointment_id)
        self.refresh()
        messagebox.showinfo("Дайын", "Жазылу болдырылмады.")

    def show_doctors(self):
        specialty = self.filter_var.get()
        doctors = self.controller.filter_by_specialty(None if specialty == "Барлығы" else specialty)
        text = "\n".join(f'{d["id"]}. {d["name"]} — {d["specialty"]}' for d in doctors)
        messagebox.showinfo("Дәрігерлер тізімі", text or "Дәрігер табылмады.")

if __name__ == "__main__":
    ClinicApp().mainloop()
