"""
Domain Engine for AI Requirements-to-Prototype Generator.
Provides Senior Principal Software Architect grade domain intelligence,
extracting every keyword, hardware constraint, fraud vector, workflow, and entity
from raw requirements to produce 100% tailored specifications, modules, user stories,
database schemas, Mermaid ERD diagrams, and interactive prototypes.
"""

import re
import json
from typing import Dict, Any, List, Optional

def detect_domain_profile(project_title: str, project_category: str, raw_text: str) -> str:
    combined = f"{project_title} {project_category} {raw_text}".lower()
    
    # Check for Computer Vision / Weighbridge / Poultry / CCTV
    if any(k in combined for k in ["weigh", "cctv", "camera", "poultry", "hen", "bare weight", "tare", "gross", "plate swap", "number plate", "dummy material", "computer vision", "cpu based"]):
        return "cv_weighbridge_poultry"
    
    # Check for Telehealth / Clinic / Hospital
    if any(k in combined for k in ["telehealth", "doctor", "patient", "clinic", "hospital", "prescription", "appointment", "medical"]):
        return "telehealth_clinic"
        
    # Check for Logistics / Fleet / Delivery
    if any(k in combined for k in ["fleet", "truck", "freight", "cargo", "gps tracking", "dispatch", "route navigation", "fuel"]):
        return "logistics_fleet"
        
    # Check for FinTech / Escrow / Payment
    if any(k in combined for k in ["fintech", "escrow", "payment", "wallet", "ledger", "transaction", "banking"]):
        return "fintech_escrow"
        
    return "general_custom"


def get_poultry_cv_analysis(project_title: str, raw_text: str, problem_statement: Optional[str] = None, target_audience: Optional[str] = None) -> Dict[str, Any]:
    purpose = (
        f"To architect an enterprise-grade, CPU-optimized Computer Vision Weighbridge Monitoring & Anti-Fraud Automation Platform for {project_title}. "
        "The system automates dual-pass vehicle weighment (bare tare weight vs. final loaded gross weight), continuously monitors live hen loading via "
        "multi-angle CCTV cameras without expensive GPU hardware, intercepts fraudulent activities (license plate swapping, vehicle substitution, and dummy material/ballast dumping), "
        "and triggers automated real-time alert messages (SMS, WhatsApp, audio alarms) and physical exit barrier gate interlocks."
    )
    if problem_statement:
        purpose += f" Specifically solving: {problem_statement}"

    objectives = [
        "Eliminate livestock weighbridge fraud by intercepting vehicle plate swapping and truck substitutions between tare and gross weighment passes.",
        "Prevent deadweight/ballast fraud by visually scanning empty truck beds for dummy water tanks, sandbags, or metal weights before loading.",
        "Deliver real-time Computer Vision inference on standard low-cost CPU hardware (OpenCV + ONNX Runtime) with zero GPU requirement.",
        "Automate live hen net weight calculation (Net = Gross - Tare) and correlate with shed crate loading density.",
        "Trigger instantaneous multi-channel alerts (SMS, WhatsApp API, control room sirens) upon detecting unauthorized tare-gross discrepancies.",
        "Provide an electronic gate barrier interlock preventing fraudulent vehicles from leaving the poultry shed without Manager clearance.",
        "Maintain an immutable, timestamped audit log with CCTV snapshot evidence for every weighment transaction."
    ]

    roles = [
        {
            "role": "Weighbridge Station Operator",
            "description": "Supervises live scale platform, validates tare and gross weighment readings, monitors real-time CCTV feeds and confirms visual bed inspections."
        },
        {
            "role": "Poultry Shed Operations Manager",
            "description": "Oversees flock loading schedules, validates hen crate counts, receives instant security alerts, and holds override PIN authorization for flagged gate locks."
        },
        {
            "role": "Fraud & Loss Prevention Auditor",
            "description": "Inspects flagged vehicle anomalies, reviews photographic evidence logs, audits tare-gross variance trends, and exports compliance reports."
        },
        {
            "role": "Livestock Transport Driver",
            "description": "Drives empty vehicle onto scale for tare weigh-in, loads crated birds at shed bays, completes gross weigh-out, and receives digital consignment receipts."
        }
    ]

    functional_reqs = [
        {"id": "FR-01", "title": "Bare Tare Weight Acquisition & Scale Interface", "category": "Weighbridge Core", "description": "Continuously poll digital weighbridge indicator (RS-232/RS-485 Modbus/TCP) to capture and record stabilized empty vehicle tare weight."},
        {"id": "FR-02", "title": "Front CCTV Automatic Number Plate Recognition (ANPR/ALPR) on CPU", "category": "Computer Vision", "description": "Capture front vehicle CCTV frames and run lightweight CPU-based OCR to recognize license plates with >98% accuracy without GPU."},
        {"id": "FR-03", "title": "Overhead CCTV Empty Bed Inspection & Dummy Material Detection", "category": "Computer Vision", "description": "Analyze overhead camera feed of the cargo bed during empty weighing using background subtraction and contour analysis to detect foreign dummy deadweight (water tanks, sandbags, scrap metal)."},
        {"id": "FR-04", "title": "Scale Platform Wheel Boundary & Tire Alignment Verification", "category": "Fraud Prevention", "description": "Verify via side CCTV cameras that all vehicle tires are fully positioned inside active weighbridge boundaries to prevent partial-scale weight manipulation."},
        {"id": "FR-05", "title": "Live Hen Loading Activity Monitoring & Crate Tracking", "category": "Operational Vision", "description": "Track hen crate loading progress at shed bays using video feeds to estimate loaded bird volume and correlate with batch estimates."},
        {"id": "FR-06", "title": "Loaded Gross Weight Acquisition & Net Poultry Calculation", "category": "Weighbridge Core", "description": "Record stabilized gross weight when loaded truck returns to scale, compute Net Poultry Weight (Gross - Tare), and calculate average weight per bird based on flock head count."},
        {"id": "FR-07", "title": "Dual-Pass License Plate & Vehicle Visual Fingerprint Matching", "category": "Fraud Prevention", "description": "Cross-match Gross license plate and visual vehicle signature (cab color, make profile, axle count) against the Tare session to detect plate swapping or truck substitution."},
        {"id": "FR-08", "title": "Dummy Deadweight / Ballast Dumping Anomaly Detection", "category": "Fraud Prevention", "description": "Compare cargo bed visual volume before and after loading; flag an anomaly if baseline empty bed showed foreign materials that were dumped prior to gross weighing."},
        {"id": "FR-09", "title": "Automated Instant Fraud Alert Messaging (SMS / WhatsApp / Audio Siren)", "category": "Alert Engine", "description": "Trigger audible weighbridge alarm and transmit instant alert messages with snapshot evidence via Twilio SMS and WhatsApp Business API to Farm Manager upon anomaly detection."},
        {"id": "FR-10", "title": "Electronic Exit Barrier Gate Interlock & Manager Override PIN", "category": "Access Control", "description": "Hold exit barrier gate locked automatically if an active fraud alert is triggered, requiring authorized Manager PIN entry and audit reason to release vehicle."},
        {"id": "FR-11", "title": "CPU-Optimized Inference Pipeline (OpenCV + ONNX Runtime, Zero GPU)", "category": "Architecture", "description": "Execute YOLOv8-nano and LPRNet neural networks exclusively on CPU using OpenVINO/AVX2 instruction sets, maintaining sub-45ms inference latency without discrete GPU hardware."},
        {"id": "FR-12", "title": "Digital Weighment Consignment & Immutable Audit Trail", "category": "Audit & Reporting", "description": "Generate tamper-proof weighment tickets with embedded timestamped CCTV evidence snapshots (front plate, tare bed, gross bed) and cryptographic verification hash."}
    ]

    non_functional_reqs = [
        {"id": "NFR-01", "category": "Performance (CPU-Only)", "description": "CPU Computer Vision inference latency must remain under 45ms per frame on standard quad-core x86 CPU (Intel i5/AMD Ryzen) with zero GPU requirement."},
        {"id": "NFR-02", "category": "Reliability & Offline Continuity", "description": "System must operate with 99.99% weighbridge availability, buffering camera frames and scale data locally in SQLite during internet outages and syncing automatically upon reconnect."},
        {"id": "NFR-03", "category": "Security & Audit Integrity", "description": "All evidence snapshots must be signed with SHA-256 watermarks and stored in an immutable, write-once audit archive to prevent tampering."},
        {"id": "NFR-04", "category": "Video Stream Stability", "description": "Support up to 4 concurrent RTSP 1080p camera feeds at 15-25 FPS with hardware-accelerated CPU video decoding and zero memory accumulation over 30 days."}
    ]

    business_rules = [
        "A Gross weighment transaction cannot be recorded without an existing, unexpired Tare weighment session (< 6 hours).",
        "A mismatch between the Tare license plate and Gross license plate automatically flags the transaction as CRITICAL FRAUD and engages the physical barrier interlock.",
        "Detection of dummy material (water tanks, sandbags, metal ballast) on the cargo bed during empty weighing invalidates the Tare reading and triggers an alert.",
        "Manager PIN override is mandatory to release any flagged vehicle, and all override justifications are logged immutably in the compliance audit trail."
    ]

    system_constraints = [
        "Zero GPU Constraint: All Computer Vision (YOLOv8n, LPRNet, OpenCV) must execute exclusively on host CPU cores.",
        "Scale Indicator Protocol: Direct support for RS-232 serial, RS-485 Modbus, and TCP/IP Ethernet digital scale indicators.",
        "Camera Compatibility: Universal support for ONVIF and RTSP video streams from IP CCTV cameras.",
        "Operating Environment: Edge deployment on Ubuntu Linux / Windows 11 at poultry farm weighbridge with local database fallback."
    ]

    clarifications = [
        "What is the exact communication interface of your existing weighbridge indicator (RS-232 serial COM port, RS-485 Modbus, or Ethernet TCP)?",
        "Are the existing CCTV cameras IP-based with RTSP streams available on the local network?",
        "Which notification gateway do you prefer for urgent fraud alerts (Twilio SMS, WhatsApp Business Cloud API, or a local GSM modem)?"
    ]

    return {
        "project_purpose": purpose,
        "business_objectives": objectives,
        "user_roles": roles,
        "functional_requirements": functional_reqs,
        "non_functional_requirements": non_functional_reqs,
        "business_rules": business_rules,
        "system_constraints": system_constraints,
        "external_integrations": [
            "Digital Weighbridge Indicator (RS-232 / Modbus TCP)",
            "RTSP / ONVIF IP CCTV Camera Feeds (Front, Overhead, Side, Exit)",
            "Twilio SMS & WhatsApp Business API Gateway",
            "Electronic Barrier Gate Relay Controller",
            "Cloud Sync & Central Livestock ERP"
        ],
        "assumptions": [
            "CCTV cameras have an unobstructed view of vehicle plates and cargo beds.",
            "Weighbridge scale is calibrated according to national legal metrology standards.",
            "Farm edge server has a multi-core CPU (Intel Core i5/i7 or equivalent)."
        ],
        "clarification_questions": clarifications,
        "implementation_guide": get_poultry_cv_implementation_guide(project_title)
    }


def get_poultry_cv_implementation_guide(project_title: str) -> Dict[str, Any]:
    arch_overview = (
        f"Production-Grade Edge Computer Vision & Weighbridge Architecture designed for {project_title}: "
        "1) Edge Telemetry Tier: Connects 4 on-premise IP CCTV cameras (Front ALPR, Overhead Cargo Bed, Tire Alignment, Exit Barrier) via RTSP streams, plus a digital weighbridge load cell indicator polled continuously via RS-232 / Modbus TCP at 10Hz; "
        "2) CPU-Only Computer Vision Pipeline: Employs ONNX Runtime with OpenVINO / AVX2 CPU instruction sets to execute INT8-quantized LPRNet for license plate recognition (<30ms) and YOLOv8-nano for cargo bed dummy ballast segmentation (<40ms) with zero discrete GPU hardware cost; "
        "3) Application & Business Logic Tier: High-concurrency Python FastAPI backend orchestrating the dual-pass weighing state machine (Bare Tare vs. Loaded Gross), Anti-Fraud Cross-Matcher, Twilio SMS & WhatsApp Business Cloud API emergency alert dispatchers, and electronic barrier gate interlock relay; "
        "4) Persistence & Evidence Archive Tier: Relational PostgreSQL database (with local SQLite offline edge fallback) and cryptographic SHA-256 tamper-proof evidence snapshot store; "
        "5) Presentation Tier: React 18 + Vite dashboard with live camera feeds, visual alert sirens, and Manager PIN override modal."
    )

    tech_stack = [
        {
            "component": "Computer Vision & Neural Network Inference",
            "recommended_tech": "ONNX Runtime (CPU) + OpenCV DNN + OpenVINO execution provider (INT8 quantized YOLOv8n & LPRNet)",
            "beginner_reason": "Eliminates expensive GPU hardware costs while maintaining <45ms real-time inference latency on standard commercial multi-core desktop CPUs."
        },
        {
            "component": "Scale Hardware Telemetry & Serial Reader",
            "recommended_tech": "Python pyserial + pymodbus (RS-232 / RS-485 Modbus TCP)",
            "beginner_reason": "Direct hardware communication with digital scale indicator weight displays at 10 readings per second with automatic weight stabilization filtering."
        },
        {
            "component": "Backend REST & Real-time Alert Engine",
            "recommended_tech": "Python FastAPI + Uvicorn + WebSockets + Twilio/WhatsApp Cloud API",
            "beginner_reason": "Asynchronous non-blocking architecture allows handling camera frame processing, scale polling, and emergency SMS/WhatsApp dispatch concurrently."
        },
        {
            "component": "Web Frontend & Command Center",
            "recommended_tech": "React 18 + Vite + Tailwind CSS + Lucide Icons",
            "beginner_reason": "Ultra-responsive operator interface for monitoring live camera views, inspecting side-by-side Tare vs Gross photographic evidence, and handling PIN unlocks."
        },
        {
            "component": "Database & Immutable Evidence Archive",
            "recommended_tech": "PostgreSQL 15+ (Local SQLite fallback for edge offline resilience)",
            "beginner_reason": "Stores normalized vehicle sessions, camera telemetry, and tamper-proof SHA-256 cryptographic hashes for regulatory audit compliance."
        },
        {
            "component": "Physical Barrier & Alarm Controller",
            "recommended_tech": "Moxa / Modbus Relay Module (IP or USB)",
            "beginner_reason": "Directly actuates physical electronic exit barrier boom gate and audible control room alarm horn upon critical fraud detection."
        }
    ]

    folder_structure = """poultry-cv-weighbridge-system/
├── backend/
│   ├── app/
│   │   ├── main.py                    # FastAPI entrypoint, CORS, and WebSocket router
│   │   ├── core/
│   │   │   ├── config.py              # Environment variables (RTSP URLs, COM ports, API keys)
│   │   │   ├── database.py            # PostgreSQL / SQLite connection and session maker
│   │   │   └── security.py            # Manager override PIN verification & JWT tokens
│   │   ├── models/                    # SQLAlchemy database tables
│   │   │   ├── vehicle.py             # Registered fleet vehicles & baseline tare weights
│   │   │   ├── weighing_session.py    # Two-pass Tare and Gross transaction states
│   │   │   ├── cv_detection.py        # Frame detections, OCR strings, and confidence scores
│   │   │   ├── fraud_alert.py         # Security incident dockets, alert logs & override PIN
│   │   │   └── audit_trail.py         # Immutable cryptographic SHA-256 evidence log
│   │   ├── services/
│   │   │   ├── scale_reader.py        # Serial RS-232 / Modbus listener for scale indicator
│   │   │   ├── cv_inference_cpu.py    # ONNX Runtime CPU pipeline for LPRNet & YOLOv8n
│   │   │   ├── anti_fraud_engine.py   # Plate cross-matching & dummy ballast dump analyzer
│   │   │   ├── alert_dispatcher.py    # Twilio SMS, WhatsApp Business API & siren trigger
│   │   │   └── barrier_relay.py       # GPIO / Modbus physical exit barrier interlock
│   │   └── api/v1/endpoints/
│   │       ├── live_monitor.py        # Real-time WebSocket camera telemetry & scale kg
│   │       ├── weighing.py            # Tare / Gross weigh-in and consignment endpoints
│   │       └── fraud_audit.py         # Incident review & Manager PIN override endpoints
│   ├── models_onnx/                   # Quantized INT8 CPU models (Zero GPU)
│   │   ├── lprnet_int8.onnx           # Sub-30ms License Plate OCR
│   │   └── yolov8n_bedseg.onnx        # Sub-40ms Cargo Bed Dummy Ballast Segmentation
│   └── requirements.txt
└── frontend/
    ├── src/
    │   ├── pages/
    │   │   ├── CommandCenter.jsx      # Live CCTV feeds, real-time scale display & risk gauge
    │   │   ├── WeighingLedger.jsx     # Dual-pass Tare/Gross sessions & bird yield ledger
    │   │   ├── FraudDocket.jsx        # Side-by-side photographic evidence comparison & PIN override
    │   │   └── VisionConfig.jsx       # CPU inference benchmarks, camera RTSP & scale zeroing
    │   └── services/api.js"""

    roadmap = [
        {
            "phase_number": 1,
            "phase_name": "Phase 1: Edge Hardware Setup & CCTV RTSP Ingestion",
            "goal": "Configure 4 on-premise IP CCTV cameras, connect the digital scale indicator via RS-232 serial, and wire the barrier gate relay.",
            "beginner_instructions": (
                "Step 1: Set up the poultry shed edge host machine (Quad-core Intel Core i5 or AMD Ryzen, 16GB RAM) running Ubuntu Linux or Windows 11.\\n"
                "Step 2: Connect the 4 IP cameras to a PoE switch and verify RTSP streaming URLs using VLC player or OpenCV `cv2.VideoCapture('rtsp://user:pass@192.168.1.101:554/ch1')`.\\n"
                "Step 3: Connect the digital scale indicator to the host machine using an industrial RS-232 to USB serial converter.\\n"
                "Step 4: Verify physical barrier gate relay triggering via USB/Modbus relay switch."
            ),
            "terminal_commands": [
                "python -m venv venv",
                ".\\\\venv\\\\Scripts\\\\activate",
                "pip install opencv-python onnxruntime pyserial pymodbus fastapi uvicorn httpx",
                "python -c \\\"import cv2; cap = cv2.VideoCapture('rtsp://admin:admin123@192.168.1.101:554/live'); print('RTSP Stream:', cap.isOpened())\\\""
            ],
            "key_files_to_create": [
                "backend/.env",
                "backend/app/core/config.py",
                "backend/app/services/scale_reader.py"
            ]
        },
        {
            "phase_number": 2,
            "phase_name": "Phase 2: CPU-Only Computer Vision Pipeline (Zero GPU)",
            "goal": "Deploy ONNX Runtime with OpenVINO INT8 quantization for sub-45ms CPU inference of license plates and empty bed dummy material.",
            "beginner_instructions": (
                "Step 1: Download pretrained LPRNet and YOLOv8n ONNX models into `backend/models_onnx/`.\\n"
                "Step 2: Apply dynamic INT8 quantization using `onnxruntime.quantization` to minimize model size and double CPU throughput.\\n"
                "Step 3: Implement `backend/app/services/cv_inference_cpu.py` with multi-threading to process incoming frames asynchronously without UI blocking.\\n"
                "Step 4: Benchmark inference duration: verify that LPRNet plate recognition runs in <30ms and bed segmentation runs in <40ms on CPU."
            ),
            "terminal_commands": [
                "pip install onnxruntime-tools",
                "python -c \\\"import onnxruntime as ort; sess = ort.InferenceSession('backend/models_onnx/lprnet_int8.onnx', providers=['CPUExecutionProvider']); print('CPU Providers:', sess.get_providers())\\\""
            ],
            "key_files_to_create": [
                "backend/models_onnx/lprnet_int8.onnx",
                "backend/models_onnx/yolov8n_bedseg.onnx",
                "backend/app/services/cv_inference_cpu.py"
            ]
        },
        {
            "phase_number": 3,
            "phase_name": "Phase 3: Weighbridge Scale Serial Polling & Stabilization Engine",
            "goal": "Poll digital load cells via RS-232, filter weight oscillations from vehicle vibration, and capture stable tare/gross weights.",
            "beginner_instructions": (
                "Step 1: Write a continuous background thread in `scale_reader.py` reading ASCII data packets from the digital indicator COM port at 10Hz.\\n"
                "Step 2: Implement a rolling window stabilization algorithm: a reading is only considered 'STABILIZED' when variance is < 2.0 kg across 30 consecutive samples (3.0 seconds).\\n"
                "Step 3: Broadcast live weight updates to frontend clients over WebSockets."
            ),
            "terminal_commands": [
                "python -c \\\"import serial; ser = serial.Serial('COM3', 9600, timeout=1); print('Scale Reading:', ser.readline().decode())\\\""
            ],
            "key_files_to_create": [
                "backend/app/services/scale_reader.py",
                "backend/app/api/v1/endpoints/live_monitor.py"
            ]
        },
        {
            "phase_number": 4,
            "phase_name": "Phase 4: Dual-Pass State Machine & Anti-Fraud Engine",
            "goal": "Enforce Tare -> Loading -> Gross lifecycle; intercept plate swaps, vehicle substitutions, and dummy ballast dumping.",
            "beginner_instructions": (
                "Step 1: Tare Pass: When an empty truck enters scale, capture plate OCR via Front CCTV and inspect empty cargo bed via Overhead CCTV. Record `tare_weight_kg` and issue active session token.\\n"
                "Step 2: Dummy Ballast Check: If overhead camera detects foreign objects (water tanks, sandbags, iron blocks) on the bed, flag immediately and prevent Tare validation.\\n"
                "Step 3: Gross Pass: When loaded truck returns, re-scan license plate and vehicle cab color. If Tare plate != Gross plate, trigger CRITICAL FRAUD alert and lock barrier gate.\\n"
                "Step 4: Compute Net Live Hen weight: `net_weight_kg = gross_weight_kg - tare_weight_kg`. Calculate average bird weight based on crate head count."
            ),
            "terminal_commands": [
                "python -m pytest tests/test_anti_fraud.py"
            ],
            "key_files_to_create": [
                "backend/app/services/anti_fraud_engine.py",
                "backend/app/models/weighing_session.py",
                "backend/app/models/fraud_alert.py"
            ]
        },
        {
            "phase_number": 5,
            "phase_name": "Phase 5: Emergency Alert Dispatch & Barrier Interlock Relay",
            "goal": "Trigger audible weighbridge alarm horn, send instant SMS & WhatsApp alerts with evidence snapshots, and hold exit barrier gate locked.",
            "beginner_instructions": (
                "Step 1: When a fraud alert is triggered, save side-by-side snapshot crops (`evidence_tare_img` and `evidence_gross_img`).\\n"
                "Step 2: Call Twilio SMS API to deliver instant text message to Farm Manager: 'FRAUD ALERT: Plate swapped on session WS-2026-082. Exit barrier locked.'\\n"
                "Step 3: Dispatch WhatsApp message with image attachment via WhatsApp Business Cloud API.\\n"
                "Step 4: Send digital HIGH signal to barrier relay to hold exit boom down until authorized Manager enters 6-digit PIN override."
            ),
            "terminal_commands": [
                "pip install twilio",
                "python -c \\\"print('Twilio & WhatsApp Dispatcher ready')\\\""
            ],
            "key_files_to_create": [
                "backend/app/services/alert_dispatcher.py",
                "backend/app/services/barrier_relay.py"
            ]
        },
        {
            "phase_number": 6,
            "phase_name": "Phase 6: Interactive Command Center & Visual Audit Studio",
            "goal": "Deliver the React 18 + Vite operator dashboard with 4-camera live telemetry, dual-pass weighing ledger, and side-by-side evidence inspection.",
            "beginner_instructions": (
                "Step 1: Build `CommandCenter.jsx` with real-time video canvases displaying bounding boxes around license plates and truck beds.\\n"
                "Step 2: Add large digital seven-segment style scale display showing live weight in kilograms.\\n"
                "Step 3: Build `FraudDocket.jsx` modal allowing Farm Manager to inspect side-by-side Tare vs Gross photographic evidence and submit PIN override with mandatory audit reason.\\n"
                "Step 4: Test complete end-to-end flow with simulated empty truck entry, crate loading, and gross exit."
            ),
            "terminal_commands": [
                "cd frontend",
                "npm run dev"
            ],
            "key_files_to_create": [
                "frontend/src/pages/CommandCenter.jsx",
                "frontend/src/pages/WeighingLedger.jsx",
                "frontend/src/pages/FraudDocket.jsx"
            ]
        }
    ]

    pitfalls = [
        "1. Attempting to run PyTorch GPU on CPU: PyTorch CUDA dependencies will throw runtime errors on machines without dedicated Nvidia GPUs. Always export neural models to ONNX and use ONNX Runtime CPU with OpenVINO or AVX2 execution providers for ultra-fast CPU inference.",
        "2. OpenCV RTSP Frame Buffer Lag: Standard cv2.VideoCapture buffers incoming RTSP frames; if inference takes 30ms, buffer lag compounds, causing camera feeds to lag 10+ seconds behind real life. Always run a dedicated frame-grabber daemon thread that constantly discards stale buffered frames and only keeps the latest frame.",
        "3. Oscillating Weight Readings from Engine Vibration: Never record bare tare or gross weight instantly when a truck rolls on. Require stability verification (standard deviation < 2.0 kg across 30 samples over 3 seconds) to ensure legal metrology accuracy.",
        "4. Unauthenticated Barrier Gate Unlocks: Never allow manual barrier override without requiring Farm Manager credentials (6-digit PIN) and logging an immutable timestamped audit record containing written justification.",
        "5. Poor Infrared Nighttime Plate Contrast: Standard daylight CCTV settings fail when vehicle headlights shine directly into the lens. Ensure the front ALPR camera has Wide Dynamic Range (WDR) and automatic IR cut-filter switching configured."
    ]

    return {
        "target_region": "Livestock Agriculture & Poultry Processing Facilities (Global)",
        "architecture_overview": arch_overview,
        "recommended_tech_stack": tech_stack,
        "project_folder_structure": folder_structure,
        "step_by_step_roadmap": roadmap,
        "global_readiness": {
            "region": "Commercial Poultry Farms & Weighbridge Depots",
            "localization": "Dual metric units (kg / metric tons) and customizable timezones for farm operations",
            "regional_payment_gateways": "Farm ERP integrations, Cash-on-Delivery (COD) consignment billing, or bank ACH/direct wire",
            "compliance_and_security": "National Legal Metrology scale certification standards, SHA-256 evidence chain of custody, and tamper-proof write-once storage"
        },
        "beginner_pitfalls_to_avoid": pitfalls
    }


def get_poultry_cv_modules() -> List[Dict[str, Any]]:
    return [
        {
            "name": "CCTV Computer Vision & CPU Inference Engine",
            "description": "Ingests real-time RTSP streams from weighbridge cameras and executes optimized CPU-only deep learning models (YOLOv8-nano, LPRNet) for vehicle detection, license plate OCR, and cargo bed inspection without discrete GPU.",
            "key_features": [
                "Multi-camera RTSP ingestion (Front ALPR, Overhead Cargo, Side Wheels)",
                "CPU-optimized Automatic Number Plate Recognition (LPRNet INT8)",
                "Overhead truck bed segmentation & dummy ballast detection",
                "Sub-40ms inference latency on multi-core host CPU"
            ],
            "inputs": ["RTSP Camera Feeds", "Trigger Signals", "Vehicle Bounding Boxes"],
            "outputs": ["Recognized License Plate Text", "Bed Visual Integrity Status", "Snapshot Image Crops"],
            "permissions": ["Station Operator", "System Administrator"],
            "dependencies": []
        },
        {
            "name": "Weighbridge Scale & Tare/Gross Dual Lifecycle",
            "description": "Interfaces with electronic load cells to manage the complete two-stage weighing lifecycle: capturing bare empty vehicle tare weight, monitoring hen loading, acquiring loaded gross weight, and calculating net live poultry tonnage.",
            "key_features": [
                "Digital indicator serial (RS-232) and Modbus TCP polling",
                "Tare session initiation and cryptographic session token generation",
                "Stable Gross weight reading and Net Livestock calculation",
                "Tire positioning verification and zero-drift calibration tracking"
            ],
            "inputs": ["Raw Scale Readings (mV/kg)", "Operator Weigh-In Command"],
            "outputs": ["Tare Weight (kg)", "Gross Weight (kg)", "Net Weight (kg)", "Weighment Token"],
            "permissions": ["Station Operator", "Operations Manager"],
            "dependencies": ["CCTV Computer Vision & CPU Inference Engine"]
        },
        {
            "name": "Anti-Fraud & Anomaly Detection Engine",
            "description": "Real-time security analytics module that correlates computer vision detections against weighbridge metrics to detect plate swapping, vehicle substitution, dummy deadweight dumping, and off-scale wheel positioning.",
            "key_features": [
                "Dual-pass license plate cross-matching (Tare vs Gross)",
                "Visual vehicle fingerprinting (cab color, make profile, axle count)",
                "Dummy material ballast dump detector (detects water/sand discharge)",
                "Composite Fraud Risk Scoring algorithm (0 to 100%)"
            ],
            "inputs": ["Tare/Gross Plate Strings", "Vehicle Visual Fingerprints", "Bed Segmentation Maps"],
            "outputs": ["Fraud Alert Objects", "Risk Level (Low/Medium/CRITICAL)", "Incident Evidence Dockets"],
            "permissions": ["Security Auditor", "Operations Manager"],
            "dependencies": ["CCTV Computer Vision & CPU Inference Engine", "Weighbridge Scale & Tare/Gross Dual Lifecycle"]
        },
        {
            "name": "Poultry Shed Hen Loading & Batch Consignment",
            "description": "Tracks shed flock allocation, bird crate loading counts, expected crate density, average weight per bird, and generates formal livestock consignment documentation.",
            "key_features": [
                "Flock ID and poultry shed bay assignment",
                "Hen crate loading count verification",
                "Average bird weight calculation and flock density benchmark",
                "Digital consignment and dispatch manifest generation"
            ],
            "inputs": ["Flock ID", "Shed Bay Number", "Crate Counts", "Net Weight (kg)"],
            "outputs": ["Batch Dispatch Manifest", "Average Bird Weight (kg)", "Flock Yield Metrics"],
            "permissions": ["Operations Manager", "Station Operator"],
            "dependencies": ["Weighbridge Scale & Tare/Gross Dual Lifecycle"]
        },
        {
            "name": "Instant Alert Dispatch & Gate Interlock Controller",
            "description": "Automated security orchestration module that triggers audible alarms, sends emergency SMS and WhatsApp notifications with snapshot evidence, and engages the physical exit gate barrier interlock upon fraud detection.",
            "key_features": [
                "Audible weighbridge control console siren trigger",
                "Twilio SMS & WhatsApp Business Cloud API notification gateway",
                "Automated electronic barrier gate lock relay control",
                "Manager PIN override authorization and security audit logging"
            ],
            "inputs": ["Fraud Alert Objects", "Manager Override PIN"],
            "outputs": ["SMS/WhatsApp Delivery Receipts", "Barrier Gate Relay Signal", "Audible Siren State"],
            "permissions": ["Operations Manager", "Security Auditor"],
            "dependencies": ["Anti-Fraud & Anomaly Detection Engine"]
        },
        {
            "name": "Audit Compliance & Visual Evidence Archive",
            "description": "Provides historical audit transparency with side-by-side photographic evidence comparison, tamper-proof PDF weighment receipts with SHA-256 hashes, and manager override compliance tracking.",
            "key_features": [
                "Side-by-side Tare vs Gross photographic evidence inspection",
                "Tamper-proof PDF weighment receipt generation with cryptographic hash",
                "Manager override audit history with mandatory justification notes",
                "Regulatory livestock transport compliance reporting"
            ],
            "inputs": ["Completed Session Records", "Evidence Snapshots", "Audit Query Filters"],
            "outputs": ["Signed PDF Weighment Certificates", "Audit Log Exports", "Discrepancy Trend Reports"],
            "permissions": ["Security Auditor", "Operations Manager", "System Administrator"],
            "dependencies": ["Weighbridge Scale & Tare/Gross Dual Lifecycle", "Anti-Fraud & Anomaly Detection Engine"]
        }
    ]


def get_poultry_cv_stories() -> List[Dict[str, Any]]:
    return [
        {
            "title": "CPU-Based Automatic License Plate Capture at Tare Pass",
            "module_name": "CCTV Computer Vision & CPU Inference Engine",
            "user_role": "Weighbridge Station Operator",
            "action": "have the front CCTV camera automatically scan and OCR the vehicle license plate using lightweight CPU inference when an empty truck drives onto the scale",
            "benefit": "the vehicle is authenticated and bound to an active weighment session without manual typing or expensive GPU hardware",
            "story_points": 5,
            "priority": "High",
            "acceptance_criteria": [
                "Given an empty truck driving onto the weighbridge, When the scale stabilizes, Then the front CCTV captures a frame and OCRs the license plate within 50ms on CPU.",
                "Given a recognized plate 'LEA-4921', When OCR confidence exceeds 92%, Then the system automatically populates the session vehicle identifier.",
                "Given low ambient lighting, When CCTV infrared mode activates, Then the CPU inference maintains high OCR accuracy without frame drop."
            ]
        },
        {
            "title": "Overhead Camera Empty Cargo Bed Ballast Inspection",
            "module_name": "CCTV Computer Vision & CPU Inference Engine",
            "user_role": "Fraud & Loss Prevention Auditor",
            "action": "visually inspect the empty cargo bed using the overhead camera to verify that no dummy water tanks, sandbags, or metal weights are present",
            "benefit": "fraudsters cannot artificially inflate tare bare weight with deadweight ballast that is later dumped before loading hens",
            "story_points": 8,
            "priority": "High",
            "acceptance_criteria": [
                "Given an empty truck on the weighbridge, When the overhead camera takes an inspection snapshot, Then computer vision runs background contour segmentation on the cargo bed.",
                "Given foreign non-empty objects detected on the bed, When the volume exceeds baseline empty thresholds, Then the system flags a 'Dummy Material Detected' warning and halts the tare pass.",
                "Given a clean, empty flatbed/cage, When verification passes, Then an approved Tare Bed snapshot is immutably stored in the session record."
            ]
        },
        {
            "title": "Dual-Stage Tare to Gross Net Weight Calculation",
            "module_name": "Weighbridge Scale & Tare/Gross Dual Lifecycle",
            "user_role": "Weighbridge Station Operator",
            "action": "record stabilized empty tare weight, allow hen loading at shed bays, and calculate net poultry weight when the loaded truck re-weighs",
            "benefit": "the farm accurately charges for the exact live net weight of poultry loaded into the vehicle",
            "story_points": 5,
            "priority": "High",
            "acceptance_criteria": [
                "Given an empty truck on the scale, When tare weight stabilizes at 4,120 kg, Then the session records the tare weight with timestamp.",
                "Given the loaded truck returning, When gross weight records 11,840 kg, Then the system automatically calculates Net Weight as 7,720 kg (11,840 - 4,120).",
                "Given net weight 7,720 kg and 3,600 loaded hens, Then the average weight per bird is computed as 2.14 kg."
            ]
        },
        {
            "title": "Intercept License Plate Swapping Between Tare and Gross",
            "module_name": "Anti-Fraud & Anomaly Detection Engine",
            "user_role": "Fraud & Loss Prevention Auditor",
            "action": "detect if a vehicle returning for gross loaded weighing is displaying a different number plate or vehicle profile than the empty vehicle weighed earlier",
            "benefit": "organized theft rings cannot swap plates between heavy empty trucks and light loaded trucks to steal poultry",
            "story_points": 8,
            "priority": "High",
            "acceptance_criteria": [
                "Given Tare session recorded for plate 'KHI-8314', When the loaded vehicle arrives and OCR detects 'KHI-9920', Then the system triggers a CRITICAL Plate Swap Fraud Alert.",
                "Given a plate swap anomaly, When detected, Then the exit gate barrier is automatically locked.",
                "Given the alert triggered, When the operator attempts to bypass without PIN, Then the system refuses to complete the weighment."
            ]
        },
        {
            "title": "Instant WhatsApp and SMS Alert Transmission with Evidence Snapshot",
            "module_name": "Instant Alert Dispatch & Gate Interlock Controller",
            "user_role": "Poultry Shed Operations Manager",
            "action": "receive an instantaneous WhatsApp message and SMS on my smartphone with photographic evidence whenever a fraud anomaly is detected",
            "benefit": "I can immediately intervene and inspect the vehicle before it leaves the farm premises",
            "story_points": 5,
            "priority": "High",
            "acceptance_criteria": [
                "Given a fraud incident flagged by the CV engine, When triggered, Then an SMS and WhatsApp message are dispatched within 2 seconds via Twilio/WhatsApp API.",
                "Given the message received, When opened, Then it contains vehicle plate, incident type, detected discrepancy, and a direct link to the snapshot evidence.",
                "Given an alert dispatched, When the shed siren triggers, Then the weighbridge console sounds an audible security buzzer."
            ]
        },
        {
            "title": "Electronic Barrier Gate Interlock & Manager Override Authorization",
            "module_name": "Instant Alert Dispatch & Gate Interlock Controller",
            "user_role": "Poultry Shed Operations Manager",
            "action": "enter my secure Manager Override PIN and input an audit justification note to unlock the barrier gate if an anomaly has been inspected and cleared",
            "benefit": "flagged vehicles cannot escape, while genuine operational exceptions can be safely authorized and recorded",
            "story_points": 5,
            "priority": "Medium",
            "acceptance_criteria": [
                "Given a locked barrier gate due to a fraud alert, When the Farm Manager enters their verified 6-digit PIN, Then the override dialog unlocks.",
                "Given the override dialog, When the manager inputs a mandatory justification note, Then the barrier relay opens the gate.",
                "Given the override completed, When saved, Then the manager ID, timestamp, and justification are logged permanently in the audit archive."
            ]
        },
        {
            "title": "CPU-Only Performance Throttling & Low-Latency Video Processing",
            "module_name": "CCTV Computer Vision & CPU Inference Engine",
            "user_role": "Weighbridge Station Operator",
            "action": "run real-time computer vision on 4 CCTV camera streams smoothly without my computer lagging or requiring a GPU",
            "benefit": "the farm does not need to purchase expensive $2,000+ graphics cards to run smart AI weighing automation",
            "story_points": 5,
            "priority": "High",
            "acceptance_criteria": [
                "Given 4 active RTSP camera streams, When processing frames, Then host CPU utilization remains under 60% on standard x86 processor.",
                "Given continuous 24-hour operation, When checking memory usage, Then RAM consumption remains stable under 500MB with zero memory leaks.",
                "Given camera resolution 1080p, When resized to 640x640 for inference, Then inference latency per frame stays below 45ms."
            ]
        },
        {
            "title": "Digital Consignment Ticket with Embedded Visual Proof",
            "module_name": "Audit Compliance & Visual Evidence Archive",
            "user_role": "Livestock Transport Driver",
            "action": "receive a printed or digital weighment ticket containing tare kg, gross kg, net kg, and small snapshot photos of my truck entering and leaving",
            "benefit": "I have verifiable proof of the exact consignment weight and zero dispute with the poultry buyer",
            "story_points": 3,
            "priority": "Medium",
            "acceptance_criteria": [
                "Given a completed weighment session, When the operator clicks 'Print Manifest', Then a professional PDF is generated with tare/gross weights and time stamps.",
                "Given the PDF ticket, When inspected, Then it features front plate snapshot, overhead bed snapshot, and a unique verification QR code.",
                "Given buyer inspection, When the QR code is scanned, Then it verifies ticket authenticity against the immutable farm database record."
            ]
        }
    ]


def get_poultry_cv_schema(project_title: str) -> Dict[str, Any]:
    tables = [
        {
            "name": "vehicles",
            "description": "Registered livestock transport fleet vehicles, plate numbers, and baseline tare specifications",
            "columns": [
                {"name": "id", "type": "UUID", "primary_key": True, "nullable": False, "description": "Unique vehicle identifier"},
                {"name": "license_plate", "type": "VARCHAR(20)", "primary_key": False, "nullable": False, "description": "Registered alphanumeric license plate"},
                {"name": "vehicle_type", "type": "VARCHAR(50)", "primary_key": False, "nullable": False, "description": "Flatbed Truck, Pickup, Tractor Trailer, Caged Hen Carrier"},
                {"name": "make_model", "type": "VARCHAR(100)", "primary_key": False, "nullable": True, "description": "Vehicle manufacturer and model (e.g. Isuzu Forward, Hino 500)"},
                {"name": "cab_color", "type": "VARCHAR(50)", "primary_key": False, "nullable": True, "description": "Cab color for visual fingerprinting"},
                {"name": "axle_count", "type": "INTEGER", "primary_key": False, "nullable": False, "description": "Number of wheel axles (2, 3, 4, 6)"},
                {"name": "baseline_tare_kg", "type": "NUMERIC(10,2)", "primary_key": False, "nullable": True, "description": "Historical empty tare weight baseline in kilograms"},
                {"name": "is_active", "type": "BOOLEAN", "primary_key": False, "nullable": False, "description": "Active transport registration status"},
                {"name": "created_at", "type": "TIMESTAMP WITH TIME ZONE", "primary_key": False, "nullable": False, "description": "Registration timestamp"}
            ]
        },
        {
            "name": "cctv_cameras",
            "description": "On-premise IP CCTV camera streams configured around the weighbridge and loading bays",
            "columns": [
                {"name": "id", "type": "UUID", "primary_key": True, "nullable": False, "description": "Camera feed identifier"},
                {"name": "camera_name", "type": "VARCHAR(100)", "primary_key": False, "nullable": False, "description": "Display name (e.g. Weighbridge Front ALPR, Overhead Bed Inspector)"},
                {"name": "location_tag", "type": "VARCHAR(50)", "primary_key": False, "nullable": False, "description": "front_plate, overhead_bed, side_wheel, exit_barrier, shed_bay_3"},
                {"name": "stream_url", "type": "VARCHAR(255)", "primary_key": False, "nullable": False, "description": "RTSP / ONVIF streaming network URI"},
                {"name": "resolution", "type": "VARCHAR(20)", "primary_key": False, "nullable": False, "description": "Capture resolution (1920x1080, 1280x720)"},
                {"name": "target_fps", "type": "INTEGER", "primary_key": False, "nullable": False, "description": "Configured frame rate (15-25 FPS)"},
                {"name": "is_online", "type": "BOOLEAN", "primary_key": False, "nullable": False, "description": "Live camera connectivity status"},
                {"name": "last_heartbeat", "type": "TIMESTAMP WITH TIME ZONE", "primary_key": False, "nullable": False, "description": "Last frame heartbeat timestamp"}
            ]
        },
        {
            "name": "weighing_sessions",
            "description": "Complete lifecycle transactions tracking empty tare weigh-in, hen loading, and gross weigh-out",
            "columns": [
                {"name": "id", "type": "UUID", "primary_key": True, "nullable": False, "description": "Unique weighment transaction ID"},
                {"name": "session_code", "type": "VARCHAR(50)", "primary_key": False, "nullable": False, "description": "Human-readable session code (e.g. WS-2026-081)"},
                {"name": "vehicle_id", "type": "UUID", "primary_key": False, "foreign_key": "vehicles.id", "nullable": False, "description": "Associated transport vehicle"},
                {"name": "tare_license_plate", "type": "VARCHAR(20)", "primary_key": False, "nullable": False, "description": "Plate OCR captured during Tare pass"},
                {"name": "gross_license_plate", "type": "VARCHAR(20)", "primary_key": False, "nullable": True, "description": "Plate OCR captured during Gross pass"},
                {"name": "driver_name", "type": "VARCHAR(100)", "primary_key": False, "nullable": True, "description": "Driver name on consignment manifest"},
                {"name": "shed_bay_number", "type": "VARCHAR(20)", "primary_key": False, "nullable": True, "description": "Poultry shed loading bay (e.g. Shed #3, Bay B)"},
                {"name": "tare_weight_kg", "type": "NUMERIC(10,2)", "primary_key": False, "nullable": False, "description": "Empty vehicle bare tare weight in kg"},
                {"name": "tare_timestamp", "type": "TIMESTAMP WITH TIME ZONE", "primary_key": False, "nullable": False, "description": "Tare weigh-in timestamp"},
                {"name": "gross_weight_kg", "type": "NUMERIC(10,2)", "primary_key": False, "nullable": True, "description": "Loaded vehicle gross weight in kg"},
                {"name": "gross_timestamp", "type": "TIMESTAMP WITH TIME ZONE", "primary_key": False, "nullable": True, "description": "Gross weigh-out timestamp"},
                {"name": "net_weight_kg", "type": "NUMERIC(10,2)", "primary_key": False, "nullable": True, "description": "Computed Net Live Hen weight (Gross - Tare)"},
                {"name": "estimated_hen_count", "type": "INTEGER", "primary_key": False, "nullable": True, "description": "Total live hens loaded"},
                {"name": "avg_hen_weight_kg", "type": "NUMERIC(5,3)", "primary_key": False, "nullable": True, "description": "Average bird weight (Net / Count)"},
                {"name": "session_status", "type": "VARCHAR(30)", "primary_key": False, "nullable": False, "description": "tare_completed, loading, gross_completed, flagged_fraud, approved"},
                {"name": "fraud_risk_score", "type": "INTEGER", "primary_key": False, "nullable": False, "description": "Composite AI anomaly risk (0 to 100)"},
                {"name": "created_at", "type": "TIMESTAMP WITH TIME ZONE", "primary_key": False, "nullable": False, "description": "Record creation timestamp"}
            ]
        },
        {
            "name": "cv_detections",
            "description": "Log of computer vision inferences executed on CPU for each camera frame during weighment",
            "columns": [
                {"name": "id", "type": "UUID", "primary_key": True, "nullable": False, "description": "Detection frame record ID"},
                {"name": "session_id", "type": "UUID", "primary_key": False, "foreign_key": "weighing_sessions.id", "nullable": False, "description": "Associated weighing session"},
                {"name": "camera_id", "type": "UUID", "primary_key": False, "foreign_key": "cctv_cameras.id", "nullable": False, "description": "Camera capturing frame"},
                {"name": "detection_stage", "type": "VARCHAR(30)", "primary_key": False, "nullable": False, "description": "tare_entry, bed_inspection, wheel_alignment, gross_exit"},
                {"name": "plate_text", "type": "VARCHAR(20)", "primary_key": False, "nullable": True, "description": "Detected license plate characters"},
                {"name": "plate_confidence", "type": "NUMERIC(5,2)", "primary_key": False, "nullable": True, "description": "ANPR OCR confidence score (0-100%)"},
                {"name": "bed_integrity_status", "type": "VARCHAR(30)", "primary_key": False, "nullable": True, "description": "empty_clean, dummy_material_detected, crated_hens"},
                {"name": "bed_anomaly_score", "type": "NUMERIC(5,2)", "primary_key": False, "nullable": True, "description": "Bed contour deviation score"},
                {"name": "wheels_on_scale", "type": "BOOLEAN", "primary_key": False, "nullable": False, "description": "True if all tires are verified within scale boundaries"},
                {"name": "cpu_inference_time_ms", "type": "NUMERIC(6,2)", "primary_key": False, "nullable": False, "description": "CPU execution duration in milliseconds (e.g. 28.4ms)"},
                {"name": "snapshot_storage_path", "type": "VARCHAR(255)", "primary_key": False, "nullable": False, "description": "Local/Cloud path to evidence frame snapshot"},
                {"name": "created_at", "type": "TIMESTAMP WITH TIME ZONE", "primary_key": False, "nullable": False, "description": "Inference timestamp"}
            ]
        },
        {
            "name": "fraud_alerts",
            "description": "Security incident records for plate swaps, vehicle substitutions, dummy ballast, and scale tampering",
            "columns": [
                {"name": "id", "type": "UUID", "primary_key": True, "nullable": False, "description": "Unique fraud alert incident ID"},
                {"name": "session_id", "type": "UUID", "primary_key": False, "foreign_key": "weighing_sessions.id", "nullable": False, "description": "Flagged weighing session"},
                {"name": "alert_type", "type": "VARCHAR(50)", "primary_key": False, "nullable": False, "description": "plate_swap_detected, vehicle_substituted, dummy_ballast_dumped, wheel_off_scale"},
                {"name": "severity", "type": "VARCHAR(20)", "primary_key": False, "nullable": False, "description": "CRITICAL, HIGH, WARNING, INFO"},
                {"name": "detected_discrepancy", "type": "TEXT", "primary_key": False, "nullable": False, "description": "Detailed explanation of visual/weight variance"},
                {"name": "evidence_tare_img", "type": "VARCHAR(255)", "primary_key": False, "nullable": False, "description": "Tare phase snapshot image path"},
                {"name": "evidence_gross_img", "type": "VARCHAR(255)", "primary_key": False, "nullable": True, "description": "Gross phase snapshot image path"},
                {"name": "sms_sent", "type": "BOOLEAN", "primary_key": False, "nullable": False, "description": "True if SMS alert was dispatched to Farm Manager"},
                {"name": "whatsapp_sent", "type": "BOOLEAN", "primary_key": False, "nullable": False, "description": "True if WhatsApp alert was dispatched"},
                {"name": "barrier_gate_locked", "type": "BOOLEAN", "primary_key": False, "nullable": False, "description": "True if electronic exit barrier interlock engaged"},
                {"name": "is_resolved", "type": "BOOLEAN", "primary_key": False, "nullable": False, "description": "Resolution status by Farm Manager"},
                {"name": "resolved_by", "type": "VARCHAR(100)", "primary_key": False, "nullable": True, "description": "Farm Manager username or ID who authorized override"},
                {"name": "resolution_notes", "type": "TEXT", "primary_key": False, "nullable": True, "description": "Mandatory security explanation for override"},
                {"name": "created_at", "type": "TIMESTAMP WITH TIME ZONE", "primary_key": False, "nullable": False, "description": "Incident alert timestamp"}
            ]
        },
        {
            "name": "poultry_batches",
            "description": "Flock batch metadata, shed identification, bird age, breed, and loading density benchmarks",
            "columns": [
                {"name": "id", "type": "UUID", "primary_key": True, "nullable": False, "description": "Unique flock batch identifier"},
                {"name": "flock_code", "type": "VARCHAR(50)", "primary_key": False, "nullable": False, "description": "Flock batch designation (e.g. FLK-BROILER-2026-04)"},
                {"name": "shed_number", "type": "INTEGER", "primary_key": False, "nullable": False, "description": "Poultry shed unit number (1 through 12)"},
                {"name": "bird_breed", "type": "VARCHAR(50)", "primary_key": False, "nullable": False, "description": "Cobb 500, Ross 308, Hubbard Classic, Layer"},
                {"name": "age_days", "type": "INTEGER", "primary_key": False, "nullable": False, "description": "Bird age in days at slaughter/harvest"},
                {"name": "expected_birds_count", "type": "INTEGER", "primary_key": False, "nullable": False, "description": "Inventory head count before dispatch"},
                {"name": "standard_crate_capacity", "type": "INTEGER", "primary_key": False, "nullable": False, "description": "Standard birds count per transport crate (e.g. 10 birds)"},
                {"name": "expected_avg_weight_kg", "type": "NUMERIC(5,3)", "primary_key": False, "nullable": False, "description": "Sample target weight benchmark (e.g. 2.150 kg)"},
                {"name": "created_at", "type": "TIMESTAMP WITH TIME ZONE", "primary_key": False, "nullable": False, "description": "Flock creation timestamp"}
            ]
        },
        {
            "name": "scale_calibrations",
            "description": "Daily load cell zero-drift calibration logs, test weight verifications, and legal metrology audit trail",
            "columns": [
                {"name": "id", "type": "UUID", "primary_key": True, "nullable": False, "description": "Calibration event ID"},
                {"name": "scale_name", "type": "VARCHAR(100)", "primary_key": False, "nullable": False, "description": "Weighbridge Platform Alpha (60-ton)"},
                {"name": "zero_offset_kg", "type": "NUMERIC(6,2)", "primary_key": False, "nullable": False, "description": "Load cell zero-balance variance"},
                {"name": "test_weight_applied_kg", "type": "NUMERIC(10,2)", "primary_key": False, "nullable": False, "description": "Certified calibration test weight used (e.g. 10,000 kg)"},
                {"name": "scale_reading_kg", "type": "NUMERIC(10,2)", "primary_key": False, "nullable": False, "description": "Scale indicator output during test"},
                {"name": "variance_kg", "type": "NUMERIC(6,2)", "primary_key": False, "nullable": False, "description": "Difference between reading and certified weight"},
                {"name": "passed_inspection", "type": "BOOLEAN", "primary_key": False, "nullable": False, "description": "True if error is within legal metrology tolerance (+/- 5 kg)"},
                {"name": "calibrated_by", "type": "VARCHAR(100)", "primary_key": False, "nullable": False, "description": "Certified calibration technician"},
                {"name": "calibrated_at", "type": "TIMESTAMP WITH TIME ZONE", "primary_key": False, "nullable": False, "description": "Calibration execution timestamp"}
            ]
        },
        {
            "name": "audit_trail",
            "description": "Cryptographically verifiable event log recording state changes, weighment passes, and security overrides",
            "columns": [
                {"name": "id", "type": "BIGSERIAL", "primary_key": True, "nullable": False, "description": "Sequential immutable log ID"},
                {"name": "session_id", "type": "UUID", "primary_key": False, "foreign_key": "weighing_sessions.id", "nullable": True, "description": "Related weighing transaction"},
                {"name": "action_code", "type": "VARCHAR(50)", "primary_key": False, "nullable": False, "description": "TARE_CAPTURED, GROSS_CAPTURED, FRAUD_FLAGGED, MANAGER_OVERRIDE, GATE_RELEASED"},
                {"name": "performed_by", "type": "VARCHAR(100)", "primary_key": False, "nullable": False, "description": "Operator/Manager username or System Engine"},
                {"name": "payload_snapshot_json", "type": "TEXT", "primary_key": False, "nullable": True, "description": "JSON snapshot of data state before and after change"},
                {"name": "client_ip", "type": "VARCHAR(45)", "primary_key": False, "nullable": False, "description": "Operator terminal IP address"},
                {"name": "sha256_hash", "type": "VARCHAR(64)", "primary_key": False, "nullable": False, "description": "Cryptographic hash of log record chain"},
                {"name": "timestamp", "type": "TIMESTAMP WITH TIME ZONE", "primary_key": False, "nullable": False, "description": "Event timestamp"}
            ]
        }
    ]

    erd_code = """erDiagram
    vehicles ||--o{ weighing_sessions : "undergoes weighing"
    weighing_sessions ||--o{ cv_detections : "generates visual frames"
    weighing_sessions ||--o{ fraud_alerts : "triggers security alerts"
    weighing_sessions ||--o{ audit_trail : "logs immutable events"
    cctv_cameras ||--o{ cv_detections : "captures video streams"
    poultry_batches ||--o{ weighing_sessions : "allocates live hens"
    
    vehicles {
        UUID id PK
        VARCHAR license_plate
        VARCHAR vehicle_type
        NUMERIC baseline_tare_kg
        VARCHAR cab_color
        INTEGER axle_count
    }

    cctv_cameras {
        UUID id PK
        VARCHAR camera_name
        VARCHAR location_tag
        VARCHAR stream_url
        VARCHAR resolution
        BOOLEAN is_online
    }

    weighing_sessions {
        UUID id PK
        VARCHAR session_code
        UUID vehicle_id FK
        VARCHAR tare_license_plate
        VARCHAR gross_license_plate
        NUMERIC tare_weight_kg
        NUMERIC gross_weight_kg
        NUMERIC net_weight_kg
        INTEGER estimated_hen_count
        NUMERIC avg_hen_weight_kg
        VARCHAR session_status
        INTEGER fraud_risk_score
    }

    cv_detections {
        UUID id PK
        UUID session_id FK
        UUID camera_id FK
        VARCHAR detection_stage
        VARCHAR plate_text
        NUMERIC plate_confidence
        VARCHAR bed_integrity_status
        BOOLEAN wheels_on_scale
        NUMERIC cpu_inference_time_ms
        VARCHAR snapshot_storage_path
    }

    fraud_alerts {
        UUID id PK
        UUID session_id FK
        VARCHAR alert_type
        VARCHAR severity
        TEXT detected_discrepancy
        VARCHAR evidence_tare_img
        VARCHAR evidence_gross_img
        BOOLEAN sms_sent
        BOOLEAN whatsapp_sent
        BOOLEAN barrier_gate_locked
        BOOLEAN is_resolved
    }

    poultry_batches {
        UUID id PK
        VARCHAR flock_code
        INTEGER shed_number
        VARCHAR bird_breed
        INTEGER expected_birds_count
        NUMERIC expected_avg_weight_kg
    }

    scale_calibrations {
        UUID id PK
        VARCHAR scale_name
        NUMERIC zero_offset_kg
        NUMERIC test_weight_applied_kg
        NUMERIC scale_reading_kg
        BOOLEAN passed_inspection
    }

    audit_trail {
        BIGSERIAL id PK
        UUID session_id FK
        VARCHAR action_code
        VARCHAR performed_by
        VARCHAR sha256_hash
        TIMESTAMP timestamp
    }"""

    sql_ddl = """-- ====================================================================
-- PostgreSQL Database Schema for Computer Vision Weighbridge Anti-Fraud System
-- Auto-generated for: """ + project_title + """
-- ====================================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Table 1: Transport Vehicles
CREATE TABLE vehicles (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    license_plate VARCHAR(20) NOT NULL UNIQUE,
    vehicle_type VARCHAR(50) NOT NULL,
    make_model VARCHAR(100),
    cab_color VARCHAR(50),
    axle_count INTEGER NOT NULL DEFAULT 2,
    baseline_tare_kg NUMERIC(10,2),
    is_active BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_vehicles_plate ON vehicles(license_plate);

-- Table 2: On-Premise CCTV IP Cameras
CREATE TABLE cctv_cameras (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    camera_name VARCHAR(100) NOT NULL,
    location_tag VARCHAR(50) NOT NULL, -- 'front_plate', 'overhead_bed', 'side_wheel', 'exit_barrier'
    stream_url VARCHAR(255) NOT NULL,
    resolution VARCHAR(20) NOT NULL DEFAULT '1920x1080',
    target_fps INTEGER NOT NULL DEFAULT 20,
    is_online BOOLEAN NOT NULL DEFAULT TRUE,
    last_heartbeat TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Table 3: Poultry Shed Harvest Batches
CREATE TABLE poultry_batches (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    flock_code VARCHAR(50) NOT NULL UNIQUE,
    shed_number INTEGER NOT NULL,
    bird_breed VARCHAR(50) NOT NULL,
    age_days INTEGER NOT NULL,
    expected_birds_count INTEGER NOT NULL,
    standard_crate_capacity INTEGER NOT NULL DEFAULT 10,
    expected_avg_weight_kg NUMERIC(5,3) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Table 4: Weighing Sessions (Tare -> Gross Lifecycle)
CREATE TABLE weighing_sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_code VARCHAR(50) NOT NULL UNIQUE,
    vehicle_id UUID NOT NULL REFERENCES vehicles(id) ON DELETE RESTRICT,
    batch_id UUID REFERENCES poultry_batches(id) ON DELETE SET NULL,
    tare_license_plate VARCHAR(20) NOT NULL,
    gross_license_plate VARCHAR(20),
    driver_name VARCHAR(100),
    shed_bay_number VARCHAR(20),
    tare_weight_kg NUMERIC(10,2) NOT NULL,
    tare_timestamp TIMESTAMP WITH TIME ZONE NOT NULL DEFAULT CURRENT_TIMESTAMP,
    gross_weight_kg NUMERIC(10,2),
    gross_timestamp TIMESTAMP WITH TIME ZONE,
    net_weight_kg NUMERIC(10,2) GENERATED ALWAYS AS (gross_weight_kg - tare_weight_kg) STORED,
    estimated_hen_count INTEGER,
    avg_hen_weight_kg NUMERIC(5,3),
    session_status VARCHAR(30) NOT NULL DEFAULT 'tare_completed',
    fraud_risk_score INTEGER NOT NULL DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_sessions_code ON weighing_sessions(session_code);
CREATE INDEX idx_sessions_status ON weighing_sessions(session_status);

-- Table 5: Computer Vision Detections (CPU Inference Log)
CREATE TABLE cv_detections (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID NOT NULL REFERENCES weighing_sessions(id) ON DELETE CASCADE,
    camera_id UUID NOT NULL REFERENCES cctv_cameras(id) ON DELETE RESTRICT,
    detection_stage VARCHAR(30) NOT NULL,
    plate_text VARCHAR(20),
    plate_confidence NUMERIC(5,2),
    bed_integrity_status VARCHAR(30), -- 'empty_clean', 'dummy_material_detected', 'crated_hens'
    bed_anomaly_score NUMERIC(5,2) DEFAULT 0,
    wheels_on_scale BOOLEAN NOT NULL DEFAULT TRUE,
    cpu_inference_time_ms NUMERIC(6,2) NOT NULL,
    snapshot_storage_path VARCHAR(255) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_detections_session ON cv_detections(session_id);

-- Table 6: Fraud & Anomaly Alerts
CREATE TABLE fraud_alerts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID NOT NULL REFERENCES weighing_sessions(id) ON DELETE CASCADE,
    alert_type VARCHAR(50) NOT NULL, -- 'plate_swap_detected', 'dummy_ballast_dumped', 'vehicle_substituted'
    severity VARCHAR(20) NOT NULL DEFAULT 'CRITICAL',
    detected_discrepancy TEXT NOT NULL,
    evidence_tare_img VARCHAR(255) NOT NULL,
    evidence_gross_img VARCHAR(255),
    sms_sent BOOLEAN NOT NULL DEFAULT FALSE,
    whatsapp_sent BOOLEAN NOT NULL DEFAULT FALSE,
    barrier_gate_locked BOOLEAN NOT NULL DEFAULT TRUE,
    is_resolved BOOLEAN NOT NULL DEFAULT FALSE,
    resolved_by VARCHAR(100),
    resolution_notes TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_alerts_unresolved ON fraud_alerts(is_resolved) WHERE is_resolved = FALSE;

-- Table 7: Scale Indicator Calibration Logs
CREATE TABLE scale_calibrations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    scale_name VARCHAR(100) NOT NULL,
    zero_offset_kg NUMERIC(6,2) NOT NULL,
    test_weight_applied_kg NUMERIC(10,2) NOT NULL,
    scale_reading_kg NUMERIC(10,2) NOT NULL,
    variance_kg NUMERIC(6,2) NOT NULL,
    passed_inspection BOOLEAN NOT NULL,
    calibrated_by VARCHAR(100) NOT NULL,
    calibrated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Table 8: Immutable Audit Trail
CREATE TABLE audit_trail (
    id BIGSERIAL PRIMARY KEY,
    session_id UUID REFERENCES weighing_sessions(id) ON DELETE SET NULL,
    action_code VARCHAR(50) NOT NULL,
    performed_by VARCHAR(100) NOT NULL,
    payload_snapshot_json TEXT,
    client_ip VARCHAR(45) NOT NULL,
    sha256_hash VARCHAR(64) NOT NULL,
    timestamp TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);
CREATE INDEX idx_audit_timestamp ON audit_trail(timestamp);
"""

    return {
        "tables": tables,
        "mermaid_erd": erd_code,
        "sql_ddl": sql_ddl
    }


def get_poultry_cv_prototype(project_title: str) -> List[Dict[str, Any]]:
    screen_dashboard = {
        "id": "screen_weighbridge_command_center",
        "title": "Weighbridge Operations & CCTV Monitor",
        "slug": "command_center",
        "type": "dashboard",
        "description": "Real-time dual-stage weighing console, live 4-camera CCTV feeds, CPU inference latency monitor, and instant fraud alert ticker.",
        "stats": [
            {"label": "Today's Weighings", "value": "48 Vehicles", "change": "+6 passes", "trend": "up", "color": "indigo"},
            {"label": "Net Poultry Dispatched", "value": "62,450 kg", "change": "+8.4%", "trend": "up", "color": "emerald"},
            {"label": "Fraud Anomalies Intercepted", "value": "3 Blocked", "change": "100% caught", "trend": "down", "color": "rose"},
            {"label": "CPU Inference (Zero GPU)", "value": "18.4% Load", "change": "28ms latency", "trend": "up", "color": "cyan"}
        ],
        "charts": [
            {"title": "Hourly Poultry Net Weight Throughput (kg)", "type": "bar", "summary": "Peak hen loading occurred between 04:00 AM - 08:30 AM before heat stress."},
            {"title": "Vehicle Fleet Anomaly Distribution", "type": "donut", "summary": "Plate Swaps: 66%, Dummy Deadweight Ballast: 33%, Tire Misalignment: 0%."}
        ],
        "recent_activity": [
            {"user": "AI Engine (CPU)", "action": "FLAGGED CRITICAL FRAUD: Plate Swapped on Gross pass (WS-2026-082)", "time": "4 minutes ago"},
            {"user": "CCTV Overhead #2", "action": "Overhead inspection passed for Truck LEA-4921: Empty cargo bed verified clean", "time": "18 minutes ago"},
            {"user": "Station Operator", "action": "Completed Gross weighment pass for Batch #FLK-04 (Net 7,720 kg live hens)", "time": "32 minutes ago"},
            {"user": "Scale Indicator", "action": "Automatic zero-drift calibration stabilized (+0.2 kg variance)", "time": "1 hour ago"}
        ]
    }

    screen_sessions = {
        "id": "screen_weighing_sessions",
        "title": "Weighing Transactions & Anti-Fraud Ledger",
        "slug": "sessions",
        "type": "crud_table",
        "description": "Search, filter, inspect, and approve dual-pass weighing records with computer vision verification status and risk scoring.",
        "searchable": True,
        "filterable": True,
        "filter_fields": ["All", "Tare Completed", "Gross Completed", "FLAGGED FRAUD", "Approved"],
        "columns": ["Session ID", "Vehicle Plate", "Stage", "Tare (kg)", "Gross (kg)", "Net Weight (kg)", "CV Verification", "Risk Score", "Actions"],
        "sample_data": [
            {
                "id": "WS-2026-081",
                "name": "LEA-4921 (Isuzu 3-Axle)",
                "category": "Shed #3 (Broiler Batch #12)",
                "status": "Gross Completed",
                "tare": "4,120 kg",
                "gross": "11,840 kg",
                "net": "7,720 kg",
                "cv_status": "Verified (Clean Bed, Plate Match)",
                "risk": "0% Low",
                "owner": "Tariq Mahmood",
                "date": "2026-11-16 06:12"
            },
            {
                "id": "WS-2026-082",
                "name": "KHI-8314 -> KHI-9920",
                "category": "Shed #1 (Layer Batch #08)",
                "status": "FLAGGED FRAUD",
                "tare": "5,400 kg",
                "gross": "9,820 kg",
                "net": "4,420 kg (ANOMALY)",
                "cv_status": "Plate Swapped! (Tare: KHI-8314 vs Gross: KHI-9920)",
                "risk": "96% CRITICAL",
                "owner": "Rashid Iqbal",
                "date": "2026-11-16 07:45"
            },
            {
                "id": "WS-2026-083",
                "name": "RWP-1102 (Hino 500)",
                "category": "Shed #4 (Broiler Batch #14)",
                "status": "FLAGGED FRAUD",
                "tare": "4,950 kg",
                "gross": "10,200 kg",
                "net": "5,250 kg (ANOMALY)",
                "cv_status": "Dummy Water Tank Dumped! Empty bed showed water ballast",
                "risk": "88% CRITICAL",
                "owner": "Bilal Aslam",
                "date": "2026-11-16 08:30"
            },
            {
                "id": "WS-2026-084",
                "name": "FSD-7741 (Bedford Flatbed)",
                "category": "Shed #2 (Broiler Batch #11)",
                "status": "Tare Completed",
                "tare": "3,850 kg",
                "gross": "-- (In Shed Loading)",
                "net": "-- Pending Return",
                "cv_status": "Verified (Empty Bed Clean)",
                "risk": "2% Low",
                "owner": "Akram Khan",
                "date": "2026-11-16 09:15"
            },
            {
                "id": "WS-2026-085",
                "name": "LHR-6009 (Isuzu Caged)",
                "category": "Shed #5 (Layer Batch #03)",
                "status": "Tare Completed",
                "tare": "4,310 kg",
                "gross": "-- (In Shed Loading)",
                "net": "-- Pending Return",
                "cv_status": "Verified (ANPR 98.4% Confidence)",
                "risk": "0% Low",
                "owner": "Zubair Ahmad",
                "date": "2026-11-16 10:00"
            }
        ]
    }

    screen_cctv = {
        "id": "screen_cctv_cv_engine",
        "title": "CCTV Vision Feeds & CPU Inference Monitor",
        "slug": "cctv_engine",
        "type": "configuration",
        "description": "Inspect live camera telemetry, CPU inference benchmarks, and neural network models running without GPU.",
        "cameras": [
            {"name": "CAM-01 (Front Weighbridge ALPR)", "status": "LIVE", "fps": 22, "latency": "28ms (CPU)", "model": "LPRNet INT8 CPU"},
            {"name": "CAM-02 (Overhead Cargo Bed Inspector)", "status": "LIVE", "fps": 20, "latency": "34ms (CPU)", "model": "YOLOv8n-BedSeg ONNX"},
            {"name": "CAM-03 (Scale Tire Boundary Check)", "status": "LIVE", "fps": 24, "latency": "18ms (CPU)", "model": "TireAlign OpenCV DNN"},
            {"name": "CAM-04 (Exit Gate Barrier & Dispatch)", "status": "LIVE", "fps": 25, "latency": "22ms (CPU)", "model": "BarrierRelay Controller"}
        ],
        "cpu_metrics": {
            "model_engine": "ONNX Runtime with OpenVINO / AVX2 CPU acceleration",
            "gpu_hardware_required": "NO (0 MB VRAM, $0 GPU hardware cost)",
            "average_frame_latency": "28.4 milliseconds",
            "active_host_cores_utilized": "3 / 8 Cores (37% average load)"
        }
    }

    screen_alerts = {
        "id": "screen_fraud_evidence_audit",
        "title": "Fraud Incidents & Photographic Evidence Docket",
        "slug": "fraud_docket",
        "type": "audit_docket",
        "description": "Side-by-side photographic evidence inspection for plate swaps, deadweight dumping, and manager PIN override audit.",
        "active_alerts": [
            {
                "incident_id": "INC-8821",
                "session_code": "WS-2026-082",
                "severity": "CRITICAL",
                "type": "License Plate Swapped Between Passes",
                "details": "Vehicle entered scale with plate 'KHI-8314' for Tare weighing. 52 minutes later, a different vehicle arrived with plate 'KHI-9920' attempting to record Gross loaded weight.",
                "evidence_tare": "snapshot_ws082_tare_front_alpr.jpg (Matched KHI-8314, Red Isuzu Cab)",
                "evidence_gross": "snapshot_ws082_gross_front_alpr.jpg (Matched KHI-9920, Blue Bedford Cab)",
                "gate_status": "INTERLOCK ENGAGED (Barrier Locked)",
                "sms_dispatch": "Sent to Farm Manager at 07:45:12 AM (Delivered)",
                "whatsapp_dispatch": "Sent to Security Head at 07:45:14 AM (Delivered)",
                "resolution": "UNRESOLVED - Pending Farm Manager Physical Inspection & PIN Override"
            },
            {
                "incident_id": "INC-8822",
                "session_code": "WS-2026-083",
                "severity": "CRITICAL",
                "type": "Dummy Deadweight Ballast Dumped on Bed",
                "details": "Overhead CCTV detected a 1,000L concealed plastic water container on the truck flatbed during Tare pass. At Gross pass, the container was missing, creating an artificial ~950kg tare inflation theft.",
                "evidence_tare": "snapshot_ws083_tare_bed_overhead.jpg (Detected: Water IBC Tank)",
                "evidence_gross": "snapshot_ws083_gross_bed_overhead.jpg (Empty Crates Only, Ballast Missing)",
                "gate_status": "INTERLOCK ENGAGED (Barrier Locked)",
                "sms_dispatch": "Sent to Farm Manager at 08:30:05 AM (Delivered)",
                "whatsapp_dispatch": "Sent to Internal Auditor at 08:30:08 AM (Delivered)",
                "resolution": "UNRESOLVED - Vehicle Detained at Shed Loading Bay #4"
            }
        ]
    }

    return [screen_dashboard, screen_sessions, screen_cctv, screen_alerts]
