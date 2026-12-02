const PERSONA_COLORS = [
  'bg-emerald-400',
  'bg-blue-400',
  'bg-amber-400',
  'bg-rose-400',
  'bg-purple-400',
];

const PERSONA_CLEARANCES = [
  'L1 Operational Access',
  'L2 Management Access',
  'L3 Audit & Review',
  'L4 External / Client',
];

export function buildProjectPersonas(userRoles = [], projectName = 'Application') {
  const basePersona = {
    id: 'all',
    name: 'All Personas (Full Executive View)',
    badge: 'Executive',
    color: 'bg-indigo-400',
    clearance: 'Unrestricted Access',
    desc: `Unrestricted overview across all workflows and modules for ${projectName}`,
    bannerText: `Executive mode: Full visibility across all screens, KPIs, and operational workflows for ${projectName}.`,
  };

  if (Array.isArray(userRoles) && userRoles.length > 0) {
    const mapped = userRoles.map((r, idx) => {
      const roleName = typeof r === 'string' ? r : r.role || r.name || `Role ${idx + 1}`;
      const roleDesc =
        typeof r === 'string'
          ? `Focused operational view for ${roleName}`
          : r.description || `Focused operational view for ${roleName}`;
      return {
        id: `role_${idx}_${roleName.toLowerCase().replace(/[^a-z0-9]+/g, '_')}`,
        name: roleName,
        badge: `Role ${idx + 1}`,
        color: PERSONA_COLORS[idx % PERSONA_COLORS.length],
        clearance: PERSONA_CLEARANCES[idx % PERSONA_CLEARANCES.length],
        desc: roleDesc,
        bannerText: `${roleName} mode: ${roleDesc}`,
      };
    });
    return [basePersona, ...mapped];
  }

  return [
    basePersona,
    {
      id: 'operator',
      name: 'Operations Specialist',
      badge: 'L1 Operations',
      color: 'bg-emerald-400',
      clearance: 'L1 Operational Access',
      desc: 'Day-to-day record management, workflow execution, and status tracking',
      bannerText: 'Operations mode: Prioritized for daily task execution, search, and record creation.',
    },
    {
      id: 'manager',
      name: 'Project / Domain Manager',
      badge: 'L2 Management',
      color: 'bg-blue-400',
      clearance: 'L2 Management Access',
      desc: 'Approvals, KPI monitoring, resource allocation, and reporting',
      bannerText: 'Manager mode: Prioritized for analytics, KPI trends, and operational approvals.',
    },
    {
      id: 'auditor',
      name: 'Compliance & Security Auditor',
      badge: 'L3 Audit',
      color: 'bg-rose-400',
      clearance: 'L3 Audit & Review',
      desc: 'Read-only verification of audit trails, access logs, and anomaly alerts',
      bannerText: 'Auditor mode: Prioritized for compliance records, activity trails, and system integrity checks.',
    },
  ];
}

export function buildArchitectureMermaid(project, modules = [], requirementsText = '') {
  const isPoultryCv =
    project?.name?.toLowerCase().includes('weight') ||
    project?.description?.toLowerCase().includes('weigh') ||
    project?.name?.toLowerCase().includes('vision') ||
    requirementsText?.toLowerCase().includes('weigh');

  if (isPoultryCv) {
    return `graph TD
    subgraph SENSORS ["Tier 1: Edge Sensory & Computer Vision"]
        CAM1["CCTV Front: ANPR Plate OCR"]
        CAM2["CCTV Overhead: Bed Load Inspection"]
        SCALE["Weighbridge Indicator: RS-232/485"]
        RFID["RFID Tag Antenna: Authorized Fleet"]
    end

    subgraph CPU_INFER ["Tier 2: Edge CPU Inference (ONNX Quantized)"]
        PRE["Stream Ingestion & Frame Normalization"]
        YOLO["YOLOv8 CPU-ONNX (Vehicle Bed Segmentation)"]
        OCR["Plate Extraction & Levenshtein Verifier"]
        FRAUD["Anti-Tamper Heuristic (Swap & Dummy Mass Rules)"]
    end

    subgraph CORE_SRV ["Tier 3: Core Application & State Machine (FastAPI)"]
        API["FastAPI REST & WebSocket Gateway"]
        STATE["Weighing Workflow FSM (Bare Tare -> Loaded Gross)"]
        CALC["Legal Metrology Net Weight Calculator"]
        HASH["Cryptographic SHA-256 Transaction Stamping"]
    end

    subgraph DB_VAULT ["Tier 4: Enterprise Dual Persistence & Audit"]
        SQLITE["Local Edge SQLite Buffer (Offline Fallback)"]
        PG["PostgreSQL 15 Central Store"]
        MINIO["Evidence Vault (Pre/Post Weighment Frames)"]
        WORM["Immutable Append-Only Audit Ledger"]
    end

    subgraph ACTUATION ["Tier 5: Interlock, Telemetry & Gateways"]
        BARRIER["Boom Barrier Relay (GPIO / Fail-Safe Locked)"]
        TWILIO["SMS & WhatsApp Security Dispatcher"]
        DISP["LED Driver Matrix (Driver Weight Readout)"]
        PORTAL["Enterprise React 18 Studio Dashboard"]
    end

    CAM1 --> PRE
    CAM2 --> PRE
    SCALE --> STATE
    RFID --> STATE
    PRE --> YOLO
    PRE --> OCR
    YOLO --> FRAUD
    OCR --> FRAUD
    FRAUD --> API
    API --> STATE
    STATE --> CALC
    STATE --> HASH
    HASH --> PG
    HASH --> SQLITE
    HASH --> MINIO
    HASH --> WORM
    STATE --> BARRIER
    FRAUD -.->|Fraud Alarm: Instant Lockdown| BARRIER
    FRAUD -.->|High Severity Alert| TWILIO
    STATE --> DISP
    PG --> PORTAL`;
  }

  const moduleNodes =
    modules && modules.length > 0
      ? modules.map((m, i) => `MOD_${i}["${m.name.replace(/"/g, "'")}"]`).join('\n        ')
      : `MOD_CORE["Core Business Logic Engine"]\n        MOD_AUTH["Auth & RBAC Service"]\n        MOD_AUDIT["Audit & Reporting Engine"]`;

  return `graph TD
    subgraph CLIENT_TIER ["Tier 1: Presentation & Client Interfaces"]
        WEB["React 18 Single Page Application"]
        MOBILE["Mobile Responsive Field Web Client"]
        OPS_DASH["Executive Monitoring Dashboard"]
    end

    subgraph API_GATEWAY ["Tier 2: API Gateway & Security Perimeter"]
        GATEWAY["Nginx Reverse Proxy & SSL Termination"]
        AUTH_MW["JWT Token Verification & RBAC Enforcer"]
        RATE_LIMIT["Rate Limiter & Input Validation Filter"]
    end

    subgraph APPLICATION_TIER ["Tier 3: Domain Microservices & Business Logic"]
        ${moduleNodes}
    end

    subgraph PERSISTENCE_TIER ["Tier 4: Enterprise Persistence & Cache"]
        PRIMARY_DB["PostgreSQL 15 Relational Store"]
        CACHE_LAYER["Redis Memory Cache & Session Store"]
        EVENT_LOG["Audit Trail & Transaction Vault"]
    end

    WEB --> GATEWAY
    MOBILE --> GATEWAY
    OPS_DASH --> GATEWAY
    GATEWAY --> AUTH_MW
    AUTH_MW --> RATE_LIMIT
    RATE_LIMIT --> APPLICATION_TIER
    APPLICATION_TIER --> PRIMARY_DB
    APPLICATION_TIER --> CACHE_LAYER
    APPLICATION_TIER --> EVENT_LOG`;
}

export function buildApiSandboxEndpoints(project, modules = [], databaseSchema = null) {
  const tables = databaseSchema?.tables || [];
  const primarySlug = (
    tables[0]?.name ||
    modules[0]?.name ||
    project?.name ||
    'records'
  )
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-|-$/g, '') || 'records';

  const secondarySlug = (
    tables[1]?.name ||
    modules[1]?.name ||
    'workflows'
  )
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-|-$/g, '') || 'workflows';

  const primaryLabel = tables[0]?.name || modules[0]?.name || 'records';
  const secondaryLabel = tables[1]?.name || modules[1]?.name || 'workflows';

  return [
    {
      endpoint: `/api/v1/${primarySlug}`,
      method: 'GET',
      description: `Retrieve paginated ${primaryLabel} with filtering & role-based scoping`,
      mockResponse: {
        status_code: 200,
        project: project?.name || 'Workspace',
        total: 12,
        page: 1,
        data: [
          { id: 'REC-101', name: `${primaryLabel} Entry #1`, status: 'ACTIVE', updated_at: '2026-12-01T10:00:00Z' },
          { id: 'REC-102', name: `${primaryLabel} Entry #2`, status: 'IN_REVIEW', updated_at: '2026-12-01T10:15:00Z' },
        ],
      },
    },
    {
      endpoint: `/api/v1/${primarySlug}`,
      method: 'POST',
      description: `Create and validate a new ${primaryLabel} record with audit metadata`,
      requestBody: {
        name: `New ${primaryLabel} Record`,
        category: project?.category || 'Operations',
        priority: 'HIGH',
      },
      mockResponse: {
        status_code: 201,
        message: 'Record created successfully',
        id: 'REC-103',
        status: 'PENDING_APPROVAL',
        audit_hash: '9a8b7c6d5e4f3a2b1c0d9e8f7a6b5c4d',
      },
    },
    {
      endpoint: `/api/v1/${secondarySlug}/summary`,
      method: 'GET',
      description: `Aggregate operational KPIs for ${secondaryLabel}`,
      mockResponse: {
        status_code: 200,
        active_count: 28,
        completion_rate: '94.2%',
        avg_latency_ms: 42,
      },
    },
    {
      endpoint: '/api/v1/audit/logs',
      method: 'GET',
      description: 'Stream immutable system audit trail and compliance activities',
      mockResponse: {
        status_code: 200,
        logs: [
          { event: 'RECORD_CREATED', actor: 'pm_lead@enterprise.com', timestamp: '2026-12-01T11:00:00Z' },
          { event: 'SCHEMA_VERIFIED', actor: 'system_worker', status: 'SUCCESS', timestamp: '2026-12-01T10:30:00Z' },
        ],
      },
    },
  ];
}
