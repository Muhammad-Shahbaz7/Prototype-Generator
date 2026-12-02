from typing import Any, Dict, List, Optional

from backend.app.services.ai.fallbacks import generate_implementation_guide
from backend.app.services.domain_engine import detect_domain_profile, get_poultry_cv_analysis


def build_analysis_fallback(
    project_title: str,
    project_category: str,
    raw_text: str,
    problem_statement: Optional[str] = None,
    target_audience: Optional[str] = None,
) -> Dict[str, Any]:
    """Build deterministic domain-specific SRS analysis when live LLM calls are bypassed or unavailable."""
    profile = detect_domain_profile(project_title, project_category or "", raw_text)
    if profile == "cv_weighbridge_poultry":
        return get_poultry_cv_analysis(project_title, raw_text, problem_statement, target_audience)

    keywords = (raw_text + " " + project_title + " " + (project_category or "") + " " + (target_audience or "")).lower()
    is_transport = any(k in keywords for k in ["transport", "fleet", "vehicle", "driver", "logistics", "freight", "truck", "route", "dispatch"])
    is_health = any(k in keywords for k in ["patient", "doctor", "clinic", "hospital", "telehealth", "medical", "prescription", "health"])
    is_edu = any(k in keywords for k in ["student", "school", "university", "faculty", "teacher", "course", "exam", "grade", "tuition", "academic"])
    is_commerce = any(k in keywords for k in ["shop", "store", "commerce", "cart", "product", "inventory", "order", "checkout", "retail"])

    if is_transport:
        roles = [
            {"role": "Fleet Operations Manager", "description": "Monitors fleet telematics, assigns vehicles, approves fuel expenses, and oversees compliance audits."},
            {"role": "Dispatcher", "description": "Plans freight delivery routes, assigns drivers, schedules cargo pickups, and resolves route delays."},
            {"role": "Commercial Driver", "description": "Receives dispatch orders, logs delivery statuses, uploads fuel receipts, and performs pre-trip inspections."},
            {"role": "Client / Shipper", "description": "Books transport orders, tracks real-time shipment GPS status, and downloads digital Proof of Delivery (e-POD)."},
        ]
        functional_reqs = [
            {"id": "FR-01", "title": "Vehicle Telematics & Real-Time GPS Tracking", "description": "Live GPS positioning of vehicles with geofencing alerts, speed monitoring, and engine diagnostics."},
            {"id": "FR-02", "title": "Automated Route Dispatch & Cargo Scheduling", "description": "Intelligent route allocation engine optimizing fuel usage, delivery time windows, and cargo weight limits."},
            {"id": "FR-03", "title": "Driver Mobile Manifest & Proof of Delivery (e-POD)", "description": "Mobile-ready delivery logging with recipient e-signatures, photo inspection uploads, and instant status sync."},
            {"id": "FR-04", "title": "Fleet Maintenance & Scheduled Service Inspections", "description": "Automated odometer-based maintenance scheduling, repair work orders, and parts inventory alerts."},
            {"id": "FR-05", "title": "Fuel Management & Expense Audit Ledger", "description": "Driver fuel receipt upload, IFTA mileage tracking, and anomalous fuel consumption detection."},
            {"id": "FR-06", "title": "Shipper Booking Portal & Invoice Billing", "description": "Online customer freight quotes, automated bill of lading (BOL) generation, and multi-currency invoicing."},
        ]
        clarifications = [
            "Which GPS hardware/OBD-II telematics devices (e.g. Geotab, Samsara) should connect to the platform?",
            "Do drivers require offline mobile capabilities for logging deliveries in low-cellular corridors?",
            "Are automated Electronic Logging Device (ELD) hours-of-service compliance rules required?",
        ]
    elif is_health:
        roles = [
            {"role": "Clinic Administrator", "description": "Configures provider schedules, manages insurance billing, and ensures regulatory compliance."},
            {"role": "Doctor / Clinician", "description": "Conducts telehealth visits, documents clinical encounter notes, and issues electronic prescriptions."},
            {"role": "Patient", "description": "Books specialist appointments, attends secure video consultations, and views lab results."},
            {"role": "Nurse / Medical Assistant", "description": "Records vital signs, manages triage queues, and reviews patient intake questionnaires."},
        ]
        functional_reqs = [
            {"id": "FR-01", "title": "Online Appointment Booking & Provider Scheduling", "description": "Self-service patient appointment booking with calendar synchronization and automated SMS reminders."},
            {"id": "FR-02", "title": "HIPAA-Compliant Encrypted Telehealth Video Consultations", "description": "End-to-end encrypted peer-to-peer WebRTC video rooms with integrated chat and clinical screen sharing."},
            {"id": "FR-03", "title": "Electronic Health Records (EHR) & Clinical Notes", "description": "Structured medical documentation with ICD-10 diagnostic coding, allergy alerts, and patient encounter history."},
            {"id": "FR-04", "title": "E-Prescription & Pharmacy Integration", "description": "Digital prescription authoring with dosage calculation, drug-interaction checks, and secure pharmacy dispatch."},
            {"id": "FR-05", "title": "Patient Portal & Medical Records Access", "description": "Secure patient access to lab reports, immunization history, diagnostic imaging, and physician advice."},
            {"id": "FR-06", "title": "Medical Billing, Insurance Claims & Payment Processing", "description": "Automated insurance eligibility verification, co-pay collection via Stripe, and CMS-1500 claim generation."},
        ]
        clarifications = [
            "Which EHR standards (HL7, FHIR v4) are required for interoperability with external hospital systems?",
            "Is integrated e-prescribing through Surescripts network required?",
            "What HIPAA Business Associate Agreements (BAA) and audit logging tiers are mandated?",
        ]
    elif is_edu:
        roles = [
            {"role": "Academic Administrator", "description": "Configures academic semesters, manages curriculum courses, and oversees tuition policies."},
            {"role": "Professor / Faculty", "description": "Creates syllabus modules, uploads assignments, grades submissions, and tracks lecture attendance."},
            {"role": "Student", "description": "Registers for courses, views grade point averages (GPA), submits homework, and pays fees."},
            {"role": "Finance Officer", "description": "Audits semester fee vouchers, applies scholarship exemptions, and issues payment receipts."},
        ]
        functional_reqs = [
            {"id": "FR-01", "title": "Course Catalog & Prerequisite Registration Engine", "description": "Interactive semester enrollment with automated prerequisite checks, credit-hour limits, and waitlists."},
            {"id": "FR-02", "title": "Digital Assignment Submission & Grading Rubrics", "description": "Coursework upload portal with plagiarism detection readiness, deadline locks, and weighted gradebooks."},
            {"id": "FR-03", "title": "Attendance Tracking & Absence Threshold Alerts", "description": "Session attendance logging with automated parent/student warnings when attendance falls below 75%."},
            {"id": "FR-04", "title": "Online Tuition Invoicing & Fee Installments", "description": "Multi-term tuition breakdown with digital payment gateway integration and scholarship waivers."},
            {"id": "FR-05", "title": "Academic Transcripts & GPA Calculation Engine", "description": "Automated cumulative GPA calculation, degree audit progress tracking, and official PDF transcript generation."},
            {"id": "FR-06", "title": "Faculty-Student Messaging & Campus Announcements", "description": "Targeted course announcement broadcasts, direct messaging channels, and examination schedule alerts."},
        ]
        clarifications = [
            "Does the institution require integration with existing LMS platforms (Canvas, Blackboard, Moodle)?",
            "What grading scheme (4.0 GPA, Percentage, Letter grades) is standardized across faculties?",
            "Are biometrics or RFID cards used for classroom attendance recording?",
        ]
    elif is_commerce:
        roles = [
            {"role": "Store Administrator", "description": "Oversees store performance, manages vendor relationships, and configures payment channels."},
            {"role": "Inventory & Warehouse Manager", "description": "Monitors stock levels, fulfills customer orders, and updates shipment tracking numbers."},
            {"role": "Customer", "description": "Browses product catalogs, applies discount vouchers, checks out, and tracks order delivery."},
            {"role": "Customer Support Agent", "description": "Resolves refund claims, manages live chat inquiries, and processes product returns."},
        ]
        functional_reqs = [
            {"id": "FR-01", "title": "Product Catalog with Faceted Search & Filtering", "description": "High-speed catalog browsing by category, price, attributes, stock status, and full-text keyword search."},
            {"id": "FR-02", "title": "Persistent Shopping Cart & Multi-Step Checkout", "description": "Cart state persistence with coupon redemption, tax calculation, and guest or member checkout."},
            {"id": "FR-03", "title": "Multi-Gateway Payment Processing", "description": "PCI-DSS compliant payment processing supporting credit cards, digital wallets, and Cash on Delivery."},
            {"id": "FR-04", "title": "Real-Time Inventory & Stock Depletion Tracking", "description": "Automated inventory reservation upon order placement, low-stock notifications, and backorder alerts."},
            {"id": "FR-05", "title": "Order Fulfillment & Courier Dispatch Integration", "description": "Warehouse picking list generation, shipping label printing, and carrier tracking webhook sync."},
            {"id": "FR-06", "title": "Customer Reviews, Ratings & Loyalty Rewards", "description": "Verified buyer reviews, star ratings, and points-based loyalty reward redemption engine."},
        ]
        clarifications = [
            "Which shipping carriers (DHL, FedEx, local couriers) need automated API label generation?",
            "Is multi-currency pricing and international sales tax (VAT / GST) calculation required?",
            "Will the platform operate as a single store or a multi-vendor marketplace?",
        ]
    else:
        user_sentences = [s.strip() for s in raw_text.replace("\n", ". ").split(".") if len(s.strip()) > 15]
        extracted_reqs: List[Dict[str, Any]] = []
        for idx, s in enumerate(user_sentences[:6]):
            clean_s = s.capitalize()
            words = clean_s.split()
            title = " ".join(words[:5]) if len(words) >= 5 else clean_s
            extracted_reqs.append({"id": f"FR-0{idx + 1}", "title": f"{title} Capability", "description": clean_s})

        if len(extracted_reqs) < 3:
            extracted_reqs = [
                {"id": "FR-01", "title": f"{project_title} Core Operations Engine", "description": f"Comprehensive management of primary records and operational flows for {project_title}."},
                {"id": "FR-02", "title": "Role-Based Access Control & User Management", "description": "Secure authentication, session token control, and custom operational permission levels."},
                {"id": "FR-03", "title": "Interactive Operational Dashboard & KPIs", "description": "Real-time metrics, throughput counters, status badges, and actionable task summaries."},
                {"id": "FR-04", "title": "Automated State Transition & Approval Workflow", "description": "Multi-stage lifecycle management with validation checks and automatic audit log generation."},
                {"id": "FR-05", "title": "Historical Search, Filtering & Data Auditing", "description": "Full-text search, multi-field filtering, and complete traceability of all data modifications."},
                {"id": "FR-06", "title": "Analytical Reporting & Multi-Format Data Export", "description": "Downloadable summary reports formatted in standard PDF, CSV, and JSON structures."},
            ]

        roles = [
            {"role": "System Administrator", "description": "System-wide configuration, access control, audit inspection, and integration setup."},
            {"role": "Operational Manager", "description": "Supervises team performance, approves state transitions, and reviews analytical summaries."},
            {"role": "Staff Operator / End-User", "description": "Performs primary operational entries, updates task statuses, and executes daily workflows."},
        ]
        functional_reqs = extracted_reqs
        clarifications = [
            f"What external legacy databases or third-party APIs need two-way sync with {project_title}?",
            "What specific user authentication method is preferred (Email/Password, SSO OAuth2, or Active Directory)?",
            "What is the expected monthly data growth rate and document storage requirement?",
        ]

    non_functional_reqs = [
        {"id": "NFR-01", "category": "Performance", "description": f"API 95th percentile response time must be under 300ms under standard operational workloads for {project_title}."},
        {"id": "NFR-02", "category": "Security", "description": "Sensitive customer and operational data must be encrypted with AES-256 at rest and TLS 1.3 in transit."},
        {"id": "NFR-03", "category": "Availability", "description": "99.9% high availability SLA with automated hourly incremental database snapshots."},
        {"id": "NFR-04", "category": "Usability", "description": "Cross-device responsive layout compliant with WCAG 2.1 AA accessibility guidelines."},
    ]
    business_rules = [
        f"All operational modifications in {project_title} must record immutable timestamped audit logs.",
        "Deletions must execute as soft-deletes to protect historical legal compliance records.",
        "State transitions must enforce role-based permission verification before committing.",
    ]
    system_constraints = [
        "Must operate smoothly across modern evergreen browsers (Chrome, Edge, Safari, Firefox).",
        "Relational database compatibility with PostgreSQL 15+ and SQLite fallback.",
        "Container-ready architecture supporting Docker deployment.",
    ]
    purpose_text = f"To modernize, automate, and centralize operations for {project_title}"
    if problem_statement:
        purpose_text += f", directly solving: {problem_statement}"
    else:
        purpose_text += "."

    return {
        "project_purpose": purpose_text,
        "business_objectives": [
            f"Eliminate manual overhead and streamline day-to-day workflow for {project_title}.",
            "Improve data visibility, decision-making, and audit compliance through real-time reporting.",
            "Deliver a seamless, responsive digital experience for all involved user roles.",
        ],
        "user_roles": roles,
        "functional_requirements": functional_reqs,
        "non_functional_requirements": non_functional_reqs,
        "business_rules": business_rules,
        "system_constraints": system_constraints,
        "external_integrations": ["Email/SMS Notification Gateway", "OAuth2 Authentication Provider", "Cloud Storage"],
        "assumptions": ["Users have modern web browser access", "Administrators have basic software navigation knowledge"],
        "clarification_questions": clarifications,
        "implementation_guide": generate_implementation_guide(
            project_title, project_category, raw_text, roles, functional_reqs
        ),
    }
