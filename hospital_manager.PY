import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
import uuid

#1DATA MODELS 
class Patient:
    """Represents a single patient."""
    def __init__(self, name, age, gender, contact, patient_id=None):
        self.patient_id = patient_id if patient_id else str(uuid.uuid4())
        self.name = name
        self.age = age
        self.gender = gender
        self.contact = contact

    def to_dict(self):
        return {
            "patient_id": self.patient_id, "name": self.name, "age": self.age,
            "gender": self.gender, "contact": self.contact
        }

    @staticmethod
    def from_dict(data):
        return Patient(data["name"], data["age"], data["gender"], data["contact"], data["patient_id"])

class Doctor:
    """Represents a single doctor."""
    def __init__(self, name, specialty, doctor_id=None):
        self.doctor_id = doctor_id if doctor_id else str(uuid.uuid4())
        self.name = name
        self.specialty = specialty

    def to_dict(self):
        return {"doctor_id": self.doctor_id, "name": self.name, "specialty": self.specialty}

    @staticmethod
    def from_dict(data):
        return Doctor(data["name"], data["specialty"], data["doctor_id"])

class Appointment:
    """Represents a single appointment."""
    def __init__(self, patient_id, doctor_id, date, time, reason, appointment_id=None):
        self.appointment_id = appointment_id if appointment_id else str(uuid.uuid4())
        self.patient_id = patient_id
        self.doctor_id = doctor_id
        self.date = date
        self.time = time
        self.reason = reason

    def to_dict(self):
        return {
            "appointment_id": self.appointment_id, "patient_id": self.patient_id,
            "doctor_id": self.doctor_id, "date": self.date, "time": self.time, "reason": self.reason
        }

    @staticmethod
    def from_dict(data):
        return Appointment(
            data["patient_id"], data["doctor_id"], data["date"],
            data["time"], data["reason"], data["appointment_id"]
        )

#2DATA MANAGER 
class HospitalManager:
    """Manages all data operations for the application."""
    def __init__(self, filename="hospital_data.json"):
        self.filename = filename
        self.patients = []
        self.doctors = []
        self.appointments = []
        self.load_data()

    def load_data(self):
        if os.path.exists(self.filename):
            try:
                with open(self.filename, 'r') as f:
                    data = json.load(f)
                    self.patients = [Patient.from_dict(p) for p in data.get("patients", [])]
                    self.doctors = [Doctor.from_dict(d) for d in data.get("doctors", [])]
                    self.appointments = [Appointment.from_dict(a) for a in data.get("appointments", [])]
            except (json.JSONDecodeError, IOError) as e:
                messagebox.showerror("Error", f"Failed to load data file: {e}")
                self.patients, self.doctors, self.appointments = [], [], []
        else:
            self.doctors = [Doctor("Dr. Smith", "Cardiology"), Doctor("Dr. Jones", "Neurology")]
            self.save_data()

    def save_data(self):
        try:
            with open(self.filename, 'w') as f:
                data = {
                    "patients": [p.to_dict() for p in self.patients],
                    "doctors": [d.to_dict() for d in self.doctors],
                    "appointments": [a.to_dict() for a in self.appointments]
                }
                json.dump(data, f, indent=4)
        except IOError as e:
            messagebox.showerror("Error", f"Could not save data: {e}")

    #Patient Management
    def add_patient(self, name, age, gender, contact):
        patient = Patient(name, age, gender, contact)
        self.patients.append(patient)
        self.save_data()

    def get_patient_by_id(self, patient_id):
        return next((p for p in self.patients if p.patient_id == patient_id), None)

    def update_patient(self, patient_id, name, age, gender, contact):
        patient = self.get_patient_by_id(patient_id)
        if patient:
            patient.name, patient.age, patient.gender, patient.contact = name, age, gender, contact
            self.save_data()
            return True
        return False

    def delete_patient(self, patient_id):
        # This robust method ensures the correct patient is targeted and removed.
        patient_found = any(p.patient_id == patient_id for p in self.patients)
        if patient_found:
            self.patients = [p for p in self.patients if p.patient_id != patient_id]
            self.appointments = [a for a in self.appointments if a.patient_id != patient_id]
            self.save_data()
            return True
        return False

    #Doctor Management
    def add_doctor(self, name, specialty):
        doctor = Doctor(name, specialty)
        self.doctors.append(doctor)
        self.save_data()

    def get_doctor_by_id(self, doctor_id):
        return next((d for d in self.doctors if d.doctor_id == doctor_id), None)

    def delete_doctor(self, doctor_id):
        doctor_found = any(d.doctor_id == doctor_id for d in self.doctors)
        if doctor_found:
            self.doctors = [d for d in self.doctors if d.doctor_id != doctor_id]
            self.appointments = [a for a in self.appointments if a.doctor_id != doctor_id]
            self.save_data()
            return True
        return False

    #Appointment Management
    def add_appointment(self, patient_id, doctor_id, date, time, reason):
        appointment = Appointment(patient_id, doctor_id, date, time, reason)
        self.appointments.append(appointment)
        self.save_data()

    def delete_appointment(self, appointment_id):
        if any(a.appointment_id == appointment_id for a in self.appointments):
            self.appointments = [a for a in self.appointments if a.appointment_id != appointment_id]
            self.save_data()
            return True
        return False

#3. GUI 
class Application(tk.Tk):
    """The main GUI application class."""
    def __init__(self, manager):
        super().__init__()
        self.manager = manager
        self.title("Hospital Patient Manager")
        self.geometry("1000x600")

        self.style = ttk.Style(self)
        self.style.theme_use("clam")
        self.style.configure("TNotebook.Tab", padding=[10, 5], font=('Helvetica', 11))
        self.style.configure("Treeview.Heading", font=('Helvetica', 10, 'bold'))

        self.notebook = ttk.Notebook(self)
        self.notebook.pack(expand=True, fill='both', padx=10, pady=10)

        self.create_patients_tab()
        self.create_doctors_tab()
        self.create_appointments_tab()

        self.notebook.bind("<<TNotebookTabChanged>>", self.on_tab_change)

    def create_patients_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text='Patients')

        form_frame = ttk.LabelFrame(tab, text="Patient Details", padding=15)
        form_frame.pack(side="left", fill="y", padx=10, pady=10)
        list_frame = ttk.LabelFrame(tab, text="Patient List", padding=15)
        list_frame.pack(side="right", expand=True, fill="both", padx=10, pady=10)

        ttk.Label(form_frame, text="Name:").grid(row=0, column=0, sticky="w", pady=5)
        self.patient_name_entry = ttk.Entry(form_frame, width=30)
        self.patient_name_entry.grid(row=0, column=1, sticky="ew", pady=5)
        ttk.Label(form_frame, text="Age:").grid(row=1, column=0, sticky="w", pady=5)
        self.patient_age_entry = ttk.Entry(form_frame, width=30)
        self.patient_age_entry.grid(row=1, column=1, sticky="ew", pady=5)
        ttk.Label(form_frame, text="Gender:").grid(row=2, column=0, sticky="w", pady=5)
        self.patient_gender_entry = ttk.Combobox(form_frame, values=["Male", "Female", "Other"])
        self.patient_gender_entry.grid(row=2, column=1, sticky="ew", pady=5)
        ttk.Label(form_frame, text="Contact:").grid(row=3, column=0, sticky="w", pady=5)
        self.patient_contact_entry = ttk.Entry(form_frame, width=30)
        self.patient_contact_entry.grid(row=3, column=1, sticky="ew", pady=5)
        
        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=4, column=0, columnspan=2, pady=15)
        ttk.Button(btn_frame, text="Add", command=self.add_patient).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Update", command=self.update_patient).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Delete", command=self.delete_patient).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Clear", command=self.clear_patient_form).pack(side="left", padx=5)

        cols = ("id", "name", "age", "gender", "contact")
        self.patient_tree = ttk.Treeview(list_frame, columns=cols, show='headings')
        for col in cols: self.patient_tree.heading(col, text=col.capitalize())
        self.patient_tree.column("id", width=50)
        self.patient_tree.pack(expand=True, fill='both')
        self.patient_tree.bind('<<TreeviewSelect>>', self.on_patient_select)
        self.refresh_patient_list()

    def create_doctors_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text='Doctors')
        
        form_frame = ttk.LabelFrame(tab, text="Doctor Details", padding=15)
        form_frame.pack(side="left", fill="y", padx=10, pady=10)
        list_frame = ttk.LabelFrame(tab, text="Doctor List", padding=15)
        list_frame.pack(side="right", expand=True, fill="both", padx=10, pady=10)

        ttk.Label(form_frame, text="Name:").grid(row=0, column=0, sticky="w", pady=5)
        self.doctor_name_entry = ttk.Entry(form_frame, width=30)
        self.doctor_name_entry.grid(row=0, column=1, sticky="ew", pady=5)
        ttk.Label(form_frame, text="Specialty:").grid(row=1, column=0, sticky="w", pady=5)
        self.doctor_specialty_entry = ttk.Entry(form_frame, width=30)
        self.doctor_specialty_entry.grid(row=1, column=1, sticky="ew", pady=5)

        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=2, column=0, columnspan=2, pady=15)
        ttk.Button(btn_frame, text="Add", command=self.add_doctor).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Delete", command=self.delete_doctor).pack(side="left", padx=5)
        
        cols = ("id", "name", "specialty")
        self.doctor_tree = ttk.Treeview(list_frame, columns=cols, show='headings')
        for col in cols: self.doctor_tree.heading(col, text=col.capitalize())
        self.doctor_tree.column("id", width=50)
        self.doctor_tree.pack(expand=True, fill='both')
        self.refresh_doctor_list()

    def create_appointments_tab(self):
        tab = ttk.Frame(self.notebook)
        self.notebook.add(tab, text='Appointments')

        form_frame = ttk.LabelFrame(tab, text="Appointment Details", padding=15)
        form_frame.pack(side="left", fill="y", padx=10, pady=10)
        list_frame = ttk.LabelFrame(tab, text="Scheduled Appointments", padding=15)
        list_frame.pack(side="right", expand=True, fill="both", padx=10, pady=10)
        
        ttk.Label(form_frame, text="Patient:").grid(row=0, column=0, sticky="w", pady=5)
        self.appt_patient_combo = ttk.Combobox(form_frame, state="readonly", width=28)
        self.appt_patient_combo.grid(row=0, column=1, sticky="ew", pady=5)
        ttk.Label(form_frame, text="Doctor:").grid(row=1, column=0, sticky="w", pady=5)
        self.appt_doctor_combo = ttk.Combobox(form_frame, state="readonly")
        self.appt_doctor_combo.grid(row=1, column=1, sticky="ew", pady=5)
        ttk.Label(form_frame, text="Date (YYYY-MM-DD):").grid(row=2, column=0, sticky="w", pady=5)
        self.appt_date_entry = ttk.Entry(form_frame)
        self.appt_date_entry.grid(row=2, column=1, sticky="ew", pady=5)
        ttk.Label(form_frame, text="Time (HH:MM):").grid(row=3, column=0, sticky="w", pady=5)
        self.appt_time_entry = ttk.Entry(form_frame)
        self.appt_time_entry.grid(row=3, column=1, sticky="ew", pady=5)
        ttk.Label(form_frame, text="Reason:").grid(row=4, column=0, sticky="w", pady=5)
        self.appt_reason_entry = ttk.Entry(form_frame)
        self.appt_reason_entry.grid(row=4, column=1, sticky="ew", pady=5)

        btn_frame = ttk.Frame(form_frame)
        btn_frame.grid(row=5, column=0, columnspan=2, pady=15)
        ttk.Button(btn_frame, text="Schedule", command=self.add_appointment).pack(side="left", padx=5)
        ttk.Button(btn_frame, text="Cancel", command=self.delete_appointment).pack(side="left", padx=5)

        cols = ("id", "patient", "doctor", "date", "time", "reason")
        self.appointment_tree = ttk.Treeview(list_frame, columns=cols, show='headings')
        for col in cols: self.appointment_tree.heading(col, text=col.capitalize())
        self.appointment_tree.column("id", width=50)
        self.appointment_tree.pack(expand=True, fill='both')
        self.refresh_appointment_data()

    #LOGIC METHODS
    def refresh_patient_list(self):
        for i in self.patient_tree.get_children(): self.patient_tree.delete(i)
        for p in self.manager.patients:
            self.patient_tree.insert("", "end", values=(p.patient_id[:8], p.name, p.age, p.gender, p.contact), iid=p.patient_id)

    def add_patient(self):
        name, age = self.patient_name_entry.get(), self.patient_age_entry.get()
        gender, contact = self.patient_gender_entry.get(), self.patient_contact_entry.get()
        if name and age and gender and contact:
            self.manager.add_patient(name, age, gender, contact)
            self.refresh_patient_list()
            self.refresh_appointment_data()
            self.clear_patient_form()
            messagebox.showinfo("Success", "Patient added successfully.")
        else:
            messagebox.showwarning("Input Error", "All fields are required.")

    def update_patient(self):
        selected_items = self.patient_tree.selection()
        if not selected_items:
            messagebox.showwarning("Selection Error", "Please select a patient to update.")
            return
        patient_id = selected_items[0]
        name, age = self.patient_name_entry.get(), self.patient_age_entry.get()
        gender, contact = self.patient_gender_entry.get(), self.patient_contact_entry.get()
        if name and age and gender and contact:
            if self.manager.update_patient(patient_id, name, age, gender, contact):
                self.refresh_patient_list()
                self.refresh_appointment_data()
                self.clear_patient_form()
                messagebox.showinfo("Success", "Patient updated successfully.")
        else:
            messagebox.showwarning("Input Error", "All fields must be filled for an update.")

    def delete_patient(self):
        selected_items = self.patient_tree.selection()
        if not selected_items:
            messagebox.showwarning("Selection Error", "Please select a patient to delete.")
            return
        patient_id = selected_items[0]
        if messagebox.askyesno("Confirm Delete", "Delete this patient and all their appointments?"):
            if self.manager.delete_patient(patient_id):
                self.refresh_patient_list()
                self.refresh_appointment_data()
                self.clear_patient_form()
                messagebox.showinfo("Success", "Patient deleted successfully.")
            else:
                messagebox.showerror("Error", "Could not delete patient.")

    def clear_patient_form(self):
        self.patient_name_entry.delete(0, tk.END)
        self.patient_age_entry.delete(0, tk.END)
        self.patient_gender_entry.set('')
        self.patient_contact_entry.delete(0, tk.END)
        if self.patient_tree.selection():
            self.patient_tree.selection_remove(self.patient_tree.selection())

    def on_patient_select(self, event):
        selected_items = self.patient_tree.selection()
        if not selected_items: return
        patient = self.manager.get_patient_by_id(selected_items[0])
        if patient:
            self.clear_patient_form()
            self.patient_name_entry.insert(0, patient.name)
            self.patient_age_entry.insert(0, patient.age)
            self.patient_gender_entry.set(patient.gender)
            self.patient_contact_entry.insert(0, patient.contact)

    def refresh_doctor_list(self):
        for i in self.doctor_tree.get_children(): self.doctor_tree.delete(i)
        for d in self.manager.doctors:
            self.doctor_tree.insert("", "end", values=(d.doctor_id[:8], d.name, d.specialty), iid=d.doctor_id)

    def add_doctor(self):
        name, specialty = self.doctor_name_entry.get(), self.doctor_specialty_entry.get()
        if name and specialty:
            self.manager.add_doctor(name, specialty)
            self.refresh_doctor_list()
            self.refresh_appointment_data()
            self.doctor_name_entry.delete(0, tk.END)
            self.doctor_specialty_entry.delete(0, tk.END)
            messagebox.showinfo("Success", "Doctor added successfully.")
        else:
            messagebox.showwarning("Input Error", "All fields are required.")

    def delete_doctor(self):
        selected_items = self.doctor_tree.selection()
        if not selected_items:
            messagebox.showwarning("Selection Error", "Please select a doctor to delete.")
            return
        doctor_id = selected_items[0]
        if messagebox.askyesno("Confirm Delete", "Delete this doctor and all their appointments?"):
            if self.manager.delete_doctor(doctor_id):
                self.refresh_doctor_list()
                self.refresh_appointment_data()
                messagebox.showinfo("Success", "Doctor deleted successfully.")

    def on_tab_change(self, event):
        if self.notebook.index(self.notebook.select()) == 2:
            self.refresh_appointment_data()

    def refresh_appointment_data(self):
        self.patient_map = {p.name: p.patient_id for p in self.manager.patients}
        self.doctor_map = {f"{d.name} ({d.specialty})": d.doctor_id for d in self.manager.doctors}
        self.appt_patient_combo['values'] = list(self.patient_map.keys())
        self.appt_doctor_combo['values'] = list(self.doctor_map.keys())
        
        for i in self.appointment_tree.get_children(): self.appointment_tree.delete(i)
        for a in self.manager.appointments:
            patient = self.manager.get_patient_by_id(a.patient_id)
            doctor = self.manager.get_doctor_by_id(a.doctor_id)
            if patient and doctor:
                self.appointment_tree.insert("", "end", values=(a.appointment_id[:8], patient.name, doctor.name, a.date, a.time, a.reason), iid=a.appointment_id)

    def add_appointment(self):
        patient_name, doc_info = self.appt_patient_combo.get(), self.appt_doctor_combo.get()
        date, time, reason = self.appt_date_entry.get(), self.appt_time_entry.get(), self.appt_reason_entry.get()
        if patient_name and doc_info and date and time:
            patient_id, doctor_id = self.patient_map.get(patient_name), self.doctor_map.get(doc_info)
            self.manager.add_appointment(patient_id, doctor_id, date, time, reason)
            self.refresh_appointment_data()
            self.appt_patient_combo.set(''), self.appt_doctor_combo.set('')
            self.appt_date_entry.delete(0, tk.END), self.appt_time_entry.delete(0, tk.END), self.appt_reason_entry.delete(0, tk.END)
            messagebox.showinfo("Success", "Appointment scheduled successfully.")
        else:
            messagebox.showwarning("Input Error", "Patient, Doctor, Date, and Time are required.")
    
    def delete_appointment(self):
        selected_items = self.appointment_tree.selection()
        if not selected_items:
            messagebox.showwarning("Selection Error", "Please select an appointment to cancel.")
            return
        appointment_id = selected_items[0]
        if messagebox.askyesno("Confirm Cancel", "Are you sure you want to cancel this appointment?"):
            if self.manager.delete_appointment(appointment_id):
                self.refresh_appointment_data()
                messagebox.showinfo("Success", "Appointment canceled.")

#4 Main Execution 
if __name__ == "__main__":
    hospital_manager = HospitalManager()
    app = Application(hospital_manager)
    app.mainloop()