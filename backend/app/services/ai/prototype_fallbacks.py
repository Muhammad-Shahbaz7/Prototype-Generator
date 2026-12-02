from typing import Any, Dict

from backend.app.core.config import settings
from backend.app.services.ai.senior_engineering import synthesize_realistic_records


def create_doctors_screen(theme: str = "indigo") -> Dict[str, Any]:
    return {
        "id": "screen_doctors",
        "title": "Doctors & Specialists Directory",
        "slug": "doctors",
        "type": "crud_table",
        "description": "Certified hospital physicians, OPD specialists, duty rosters, and consultation fee structures.",
        "searchable": True,
        "filterable": True,
        "filter_fields": ["Specialization", "Department", "Availability", "Status"],
        "columns": ["Doctor ID", "Doctor Name", "Specialization", "Department", "Consultation Fee", "Availability", "Status", "Actions"],
        "sample_data": [
            {"id": "DOC-101", "name": "Dr. Ayesha Khan", "category": "Cardiology", "status": "Available", "owner": "Rs. 2,500 ($80)", "date": "Mon - Thu"},
            {"id": "DOC-102", "name": "Dr. Tariq Mahmood", "category": "Neurology", "status": "On Duty", "owner": "Rs. 3,000 ($100)", "date": "Mon - Fri"},
            {"id": "DOC-103", "name": "Dr. Fatima Ali", "category": "Pediatrics", "status": "Available", "owner": "Rs. 2,000 ($65)", "date": "Tue - Sat"},
            {"id": "DOC-104", "name": "Dr. Usman Zafar", "category": "Orthopedics", "status": "In Surgery", "owner": "Rs. 2,800 ($90)", "date": "Wed - Sun"},
            {"id": "DOC-105", "name": "Dr. Zainab Bilal", "category": "Dermatology", "status": "Available", "owner": "Rs. 2,200 ($75)", "date": "Mon - Fri"},
        ],
        "form_fields": [
            {"name": "name", "label": "Doctor Full Name", "type": "text", "placeholder": "e.g. Dr. Sarah Jenkins", "required": True},
            {"name": "category", "label": "Specialization", "type": "select", "options": ["Cardiology", "Neurology", "Pediatrics", "Orthopedics", "Dermatology", "General Medicine"]},
            {"name": "department", "label": "Hospital Department", "type": "text", "placeholder": "OPD Ward 3", "required": True},
            {"name": "owner", "label": "Consultation Fee", "type": "text", "placeholder": "Rs. 2,500", "required": True},
            {"name": "status", "label": "Availability Status", "type": "select", "options": ["Available", "On Duty", "In Surgery", "On Leave"]},
        ],
        "theme": theme,
        "theme_name": theme.capitalize(),
    }


def create_patients_screen(theme: str = "indigo") -> Dict[str, Any]:
    return {
        "id": "screen_patients",
        "title": "Patients & Clinical Admissions",
        "slug": "patients",
        "type": "crud_table",
        "description": "Patient EHR health records, in-patient admissions, emergency triage, and diagnosis tracking.",
        "searchable": True,
        "filterable": True,
        "filter_fields": ["Admission Status", "Blood Group", "Ward"],
        "columns": ["Patient ID", "Full Name", "Age / Gender", "Blood Group", "Diagnosis", "Assigned Doctor", "Status", "Actions"],
        "sample_data": [
            {"id": "PAT-201", "name": "Muhammad Bilal", "category": "34 / M (B+)", "status": "Admitted", "owner": "Dr. Usman Zafar", "date": "2026-11-10"},
            {"id": "PAT-202", "name": "Saira Bano", "category": "28 / F (O+)", "status": "In Observation", "owner": "Dr. Ayesha Khan", "date": "2026-11-11"},
            {"id": "PAT-203", "name": "Ahmed Raza", "category": "12 / M (A+)", "status": "Discharged", "owner": "Dr. Fatima Ali", "date": "2026-11-09"},
            {"id": "PAT-204", "name": "Hina Tariq", "category": "45 / F (AB+)", "status": "Outpatient", "owner": "Dr. Tariq Mahmood", "date": "2026-11-12"},
        ],
        "form_fields": [
            {"name": "name", "label": "Patient Full Name", "type": "text", "placeholder": "Enter patient name", "required": True},
            {"name": "age_gender", "label": "Age & Gender", "type": "text", "placeholder": "30 / Male", "required": True},
            {"name": "category", "label": "Blood Group", "type": "select", "options": ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-"]},
            {"name": "diagnosis", "label": "Primary Diagnosis", "type": "text", "placeholder": "e.g. Acute Gastritis", "required": True},
            {"name": "owner", "label": "Assigned Doctor", "type": "text", "placeholder": "Dr. Ayesha Khan", "required": True},
            {"name": "status", "label": "Admission Status", "type": "select", "options": ["Admitted", "In Observation", "Outpatient", "Discharged"]},
        ],
        "theme": theme,
        "theme_name": theme.capitalize(),
    }


def create_appointments_screen(theme: str = "indigo") -> Dict[str, Any]:
    return {
        "id": "screen_appointments",
        "title": "Appointments & Consultation Bookings",
        "slug": "appointments",
        "type": "crud_table",
        "description": "Patient booking queue, doctor schedule slots, token allocation, and consultation status.",
        "searchable": True,
        "filterable": True,
        "filter_fields": ["Booking Status", "Doctor", "Visit Type"],
        "columns": ["Booking ID", "Patient Name", "Doctor / Department", "Status", "Fee", "Scheduled Date", "Actions"],
        "sample_data": [
            {"id": "APT-301", "name": "Zubair Hashmi", "category": "Dr. Ayesha (Cardiology)", "status": "Confirmed", "owner": "$80.00", "date": "2026-11-14 10:30 AM"},
            {"id": "APT-302", "name": "Farhan Saeed", "category": "Dr. Tariq (Neurology)", "status": "Pending", "owner": "$100.00", "date": "2026-11-14 11:15 AM"},
            {"id": "APT-303", "name": "Maria Qasim", "category": "Dr. Fatima (Pediatrics)", "status": "Completed", "owner": "$65.00", "date": "2026-11-13 04:00 PM"},
        ],
        "form_fields": [
            {"name": "name", "label": "Patient Name", "type": "text", "required": True},
            {"name": "category", "label": "Doctor / Dept", "type": "text", "required": True},
            {"name": "date", "label": "Appointment Time", "type": "text", "placeholder": "YYYY-MM-DD HH:MM", "required": True},
            {"name": "status", "label": "Status", "type": "select", "options": ["Confirmed", "Pending", "In Progress", "Completed"]},
        ],
        "theme": theme,
        "theme_name": theme.capitalize(),
    }


def create_pharmacy_screen(theme: str = "indigo") -> Dict[str, Any]:
    return {
        "id": "screen_pharmacy",
        "title": "Pharmacy & Medication Stock",
        "slug": "pharmacy",
        "type": "crud_table",
        "description": "Prescription fulfillment, medicine inventory levels, supplier batches, and reorder alerts.",
        "searchable": True,
        "filterable": True,
        "filter_fields": ["Category", "Stock Status", "Dosage"],
        "columns": ["Item Code", "Medicine Name", "Dosage / Form", "Status", "Unit Price", "Expiry Date", "Actions"],
        "sample_data": [
            {"id": "MED-501", "name": "Augmentin 625mg", "category": "Tablets (Antibiotic)", "status": "In Stock", "owner": "$12.50", "date": "2027-05-15"},
            {"id": "MED-502", "name": "Paracetamol 500mg", "category": "Syrup / OTC", "status": "In Stock", "owner": "$3.20", "date": "2028-01-20"},
            {"id": "MED-503", "name": "Panadol CF", "category": "Tablets (Analgesic)", "status": "Low Stock", "owner": "$4.50", "date": "2026-12-10"},
        ],
        "form_fields": [
            {"name": "name", "label": "Medicine Name", "type": "text", "required": True},
            {"name": "category", "label": "Form / Category", "type": "text", "required": True},
            {"name": "owner", "label": "Unit Price ($)", "type": "text", "required": True},
            {"name": "status", "label": "Stock Status", "type": "select", "options": ["In Stock", "Low Stock", "Out of Stock"]},
        ],
        "theme": theme,
        "theme_name": theme.capitalize(),
    }


def create_laboratory_screen(theme: str = "indigo") -> Dict[str, Any]:
    return {
        "id": "screen_laboratory",
        "title": "Diagnostic & Pathology Laboratory",
        "slug": "laboratory",
        "type": "crud_table",
        "description": "Pathology tests, blood samples, specimen tracking, diagnostic imaging, and report release.",
        "searchable": True,
        "filterable": True,
        "filter_fields": ["Test Department", "Report Status", "Turnaround"],
        "columns": ["Test ID", "Test Name", "Patient Name", "Status", "Technician", "Sample Date", "Actions"],
        "sample_data": [
            {"id": "LAB-701", "name": "Complete Blood Count (CBC)", "category": "Muhammad Bilal", "status": "Completed", "owner": "Tech Raza", "date": "2026-11-12"},
            {"id": "LAB-702", "name": "MRI Brain with Contrast", "category": "Hina Tariq", "status": "Processing", "owner": "Dr. Tariq M.", "date": "2026-11-12"},
            {"id": "LAB-703", "name": "Lipid Profile & Glucose", "category": "Saira Bano", "status": "Pending", "owner": "Tech Naveed", "date": "2026-11-13"},
        ],
        "form_fields": [
            {"name": "name", "label": "Test Name", "type": "text", "required": True},
            {"name": "category", "label": "Patient Name", "type": "text", "required": True},
            {"name": "owner", "label": "Technician", "type": "text", "required": True},
            {"name": "status", "label": "Report Status", "type": "select", "options": ["Pending", "Sample Collected", "Processing", "Completed"]},
        ],
        "theme": theme,
        "theme_name": theme.capitalize(),
    }


def create_staff_screen(theme: str = "indigo") -> Dict[str, Any]:
    return {
        "id": "screen_staff",
        "title": "Clinical Staff & Nurses Roster",
        "slug": "staff",
        "type": "crud_table",
        "description": "Manage nursing supervisors, paramedic teams, shift rotations, and department ward assignments.",
        "searchable": True,
        "filterable": True,
        "filter_fields": ["Department", "Shift", "Status"],
        "columns": ["Staff ID", "Employee Name", "Role / Designation", "Status", "Shift Schedule", "Joined Date", "Actions"],
        "sample_data": [
            {"id": "STF-401", "name": "Nurse Maryam Bibi", "category": "Head Nurse - ICU", "status": "On Duty", "owner": "Morning (08:00 - 16:00)", "date": "2024-03-15"},
            {"id": "STF-402", "name": "Kashif Javed", "category": "Senior Paramedic", "status": "Available", "owner": "Evening (16:00 - 00:00)", "date": "2025-01-10"},
            {"id": "STF-403", "name": "Rabia Noor", "category": "OT Technician", "status": "On Duty", "owner": "Night (00:00 - 08:00)", "date": "2024-08-01"},
        ],
        "form_fields": [
            {"name": "name", "label": "Staff Name", "type": "text", "required": True},
            {"name": "category", "label": "Designation", "type": "text", "required": True},
            {"name": "owner", "label": "Shift Schedule", "type": "text", "required": True},
            {"name": "status", "label": "Duty Status", "type": "select", "options": ["On Duty", "Available", "On Leave"]},
        ],
        "theme": theme,
        "theme_name": theme.capitalize(),
    }


def create_payments_screen(theme: str = "indigo") -> Dict[str, Any]:
    currency = settings.DEFAULT_CURRENCY
    vat_pct = int(round(settings.DEFAULT_VAT_RATE * 100))
    return {
        "id": "screen_payments",
        "title": "Billing, Tax Invoices & Claims",
        "slug": "payments",
        "type": "crud_table",
        "description": f"Track client tax invoices (TRN + {vat_pct}% VAT), payment gateways, and reconciliations in {currency}.",
        "searchable": True,
        "filterable": True,
        "filter_fields": ["Payment Status", "Gateway", "Date Range"],
        "columns": ["Invoice #", "Customer / Entity", "Category", "Status", f"Amount ({currency} + VAT)", "Date", "Actions"],
        "sample_data": synthesize_realistic_records("Tax Invoice", prefix="INV", count=4, currency=currency, is_financial=True),
        "form_fields": [
            {"name": "name", "label": "Customer / Entity Name", "type": "text", "required": True},
            {"name": "category", "label": "Invoice Category", "type": "select", "options": ["Enterprise Subscription", "Consultation Fee", "Compliance Retainer"]},
            {"name": "owner", "label": f"Subtotal & VAT ({currency})", "type": "text", "required": True},
            {"name": "status", "label": "Status", "type": "select", "options": ["Paid", "Pending", "Refunded"]},
        ],
        "theme": theme,
        "theme_name": theme.capitalize(),
    }


def create_generic_screen(entity_name: str, theme: str = "indigo") -> Dict[str, Any]:
    clean_name = entity_name.strip().title()
    slug = clean_name.lower().replace(" ", "_").replace("-", "_")
    prefix = slug[:3].upper() if len(slug) >= 3 else "REC"
    is_fin = any(k in slug for k in ["bill", "invoice", "pay", "fee", "tuition", "finance"])
    return {
        "id": f"screen_{slug}",
        "title": f"{clean_name} Directory & Management",
        "slug": slug,
        "type": "crud_table",
        "description": f"Manage and oversee all {clean_name.lower()} entries, operational workflows, and active status records.",
        "searchable": True,
        "filterable": True,
        "filter_fields": ["Category", "Status", "Date Range"],
        "columns": [f"{clean_name} ID", "Title / Name", "Category", "Status", "Assigned Owner", "Created Date", "Actions"],
        "sample_data": synthesize_realistic_records(
            clean_name,
            prefix=prefix,
            count=4,
            currency=settings.DEFAULT_CURRENCY,
            is_financial=is_fin,
        ),
        "form_fields": [
            {"name": "name", "label": f"{clean_name} Title / Name", "type": "text", "required": True},
            {"name": "category", "label": "Category / Department", "type": "text", "required": True},
            {"name": "owner", "label": "Assigned Owner", "type": "text", "required": True},
            {"name": "status", "label": "Status", "type": "select", "options": ["Approved", "Pending", "In Review", "Draft"]},
        ],
        "theme": theme,
        "theme_name": theme.capitalize(),
    }
