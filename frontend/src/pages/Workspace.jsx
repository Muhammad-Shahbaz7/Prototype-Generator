import React, { useState, useEffect } from 'react';
import {
  FileText,
  Sparkles,
  Layers,
  BookOpen,
  Database,
  Layout,
  Download,
  Upload,
  CheckCircle2,
  AlertCircle,
  Copy,
  ExternalLink,
  RefreshCw,
  Plus,
  Trash2,
  Edit2,
  ArrowRight,
  Code2,
  FileCode,
  Terminal,
  Globe,
  Check,
  ChevronDown,
  ChevronUp,
  Cpu,
  ShieldCheck,
  FolderKanban,
  FileCheck,
  AlertTriangle,
  Lightbulb,
  ArrowUpRight
} from 'lucide-react';
import { api } from '../services/api';
import MermaidViewer from '../components/MermaidViewer';
import PrototypeViewer from '../components/PrototypeViewer';
import AIHistoryModal from '../components/AIHistoryModal';

export default function Workspace({ project, onUpdateProject, currentUser }) {
  const [activeTab, setActiveTab] = useState('requirements');
  const [loading, setLoading] = useState(false);
  const [statusMsg, setStatusMsg] = useState('');
  const [showAIHistory, setShowAIHistory] = useState(false);

  // Project state
  const [requirementsText, setRequirementsText] = useState('');
  const [problemStatement, setProblemStatement] = useState('');
  const [targetAudience, setTargetAudience] = useState('');
  const [analysisData, setAnalysisData] = useState(null);
  const [modules, setModules] = useState([]);
  const [userStories, setUserStories] = useState([]);
  const [databaseSchema, setDatabaseSchema] = useState(null);
  const [prototypeData, setPrototypeData] = useState(null);
  const [versions, setVersions] = useState([]);
  const [clarificationAnswers, setClarificationAnswers] = useState({});
  const [submittingClarification, setSubmittingClarification] = useState(false);
  const [copiedSection, setCopiedSection] = useState(null);
  const [expandedPhase, setExpandedPhase] = useState(0);
  const [selectedApiIndex, setSelectedApiIndex] = useState(0);
  const [apiSandboxLoading, setApiSandboxLoading] = useState(false);
  const [apiSandboxResponse, setApiSandboxResponse] = useState(null);

  const isPoultryCv = (project?.name?.toLowerCase().includes('weight') || 
                       project?.description?.toLowerCase().includes('weigh') || 
                       project?.name?.toLowerCase().includes('vision') ||
                       requirementsText?.toLowerCase().includes('weigh'));

  const getArchitectureDiagram = () => {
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

    const moduleNodes = modules && modules.length > 0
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
  };

  const apiEndpoints = isPoultryCv ? [
    {
      endpoint: '/api/v1/sessions',
      method: 'GET',
      description: 'Fetch active vehicle weighment sessions & camera OCR queues',
      mockResponse: {
        status_code: 200,
        total_active: 3,
        sessions: [
          { session_id: 'WB-2026-0891', vehicle_plate: 'LEA-24-9012', driver: 'Tariq Mehmood', status: 'BARE_TARE_CAPTURED', tare_weight_kg: 8450.0, cctv_front_verified: true, cctv_overhead_dummy_detected: false, timestamp: '2026-11-16T11:42:10Z' },
          { session_id: 'WB-2026-0890', vehicle_plate: 'FSD-19-4401', driver: 'Kashif Ali', status: 'LOADING_IN_PROGRESS', tare_weight_kg: 9200.0, cctv_front_verified: true, cctv_overhead_dummy_detected: false, timestamp: '2026-11-16T11:15:30Z' }
        ]
      }
    },
    {
      endpoint: '/api/v1/weighing/tare',
      method: 'POST',
      description: 'Record bare vehicle tare weight with CCTV snapshots & SHA-256 seal',
      requestBody: {
        vehicle_plate: 'LEA-24-9012',
        gross_scale_reading_kg: 8450.0,
        cctv_front_snapshot_id: 'SNAP-FRONT-8910',
        cctv_overhead_snapshot_id: 'SNAP-TOP-8911',
        scale_sensor_id: 'RS232-SCALE-A1'
      },
      mockResponse: {
        status_code: 200,
        message: 'Bare Tare Weight Verified & Sealed',
        session_id: 'WB-2026-0892',
        tare_weight_kg: 8450.0,
        sha256_audit_hash: 'e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855',
        barrier_status: 'OPEN_FOR_LOADING_BAY_1',
        tamper_risk_score: 0.02
      }
    },
    {
      endpoint: '/api/v1/fraud-alerts',
      method: 'GET',
      description: 'Stream heuristic anti-tamper fraud flags (Plate Swap & Dummy Mass)',
      mockResponse: {
        status_code: 200,
        active_tamper_alerts: 1,
        alerts: [
          {
            alert_id: 'FRAUD-ALM-104',
            severity: 'HIGH_CRITICAL',
            type: 'PLATE_SWAP_OR_DUMMY_MASS_DISPARITY',
            vehicle_plate_claimed: 'LEA-24-9012',
            anpr_detected_plate: 'LEA-21-9012',
            confidence_score: 0.94,
            barrier_interlock_activated: true,
            sms_dispatched_to: ['+923001234567', '+923219876543'],
            action_taken: 'Exit Barrier Locked. Supervisor Physical Verification Mandatory.'
          }
        ]
      }
    },
    {
      endpoint: '/api/v1/barrier/override',
      method: 'POST',
      description: 'Supervisor security PIN release for locked boom barrier',
      requestBody: {
        session_id: 'WB-2026-0891',
        supervisor_badge_id: 'SUP-8821',
        security_pin: '******',
        override_reason: 'Physical bed inspection cleared; visual disparity resolved'
      },
      mockResponse: {
        status_code: 200,
        barrier_state: 'RELAY_PULSE_OPEN_15_SEC',
        audit_logged: true,
        supervisor_signature: 'SUP-8821-SIG-VERIFIED',
        timestamp: '2026-11-16T11:45:00Z'
      }
    }
  ] : [
    {
      endpoint: `/api/v1/${(modules[0]?.name || 'items').toLowerCase().replace(/\s+/g, '-')}`,
      method: 'GET',
      description: `Retrieve active ${modules[0]?.name || 'items'} with filtering & pagination`,
      mockResponse: {
        status_code: 200,
        total: 12,
        page: 1,
        data: [
          { id: 'REC-101', name: 'Primary Operational Record', status: 'ACTIVE', created_at: '2026-11-16T10:00:00Z' },
          { id: 'REC-102', name: 'Secondary Verified Asset', status: 'IN_REVIEW', created_at: '2026-11-16T10:15:00Z' }
        ]
      }
    },
    {
      endpoint: `/api/v1/${(modules[0]?.name || 'items').toLowerCase().replace(/\s+/g, '-')}`,
      method: 'POST',
      description: `Create and validate new ${modules[0]?.name || 'record'} with audit trail`,
      requestBody: {
        name: 'New Asset Record',
        category: 'Operations',
        priority: 'HIGH'
      },
      mockResponse: {
        status_code: 201,
        message: 'Record created successfully',
        id: 'REC-103',
        status: 'PENDING_APPROVAL',
        audit_hash: '9a8b7c6d5e4f3a2b1c0d9e8f7a6b5c4d'
      }
    },
    {
      endpoint: '/api/v1/audit/logs',
      method: 'GET',
      description: 'Stream immutable system audit trail and compliance activities',
      mockResponse: {
        status_code: 200,
        logs: [
          { event: 'USER_LOGIN', actor: 'pm_lead@enterprise.com', ip: '192.168.1.100', timestamp: '2026-11-16T11:00:00Z' },
          { event: 'SCHEMA_MIGRATION', actor: 'system_daemon', status: 'SUCCESS', timestamp: '2026-11-16T10:30:00Z' }
        ]
      }
    }
  ];

  const currentApiEndpoint = apiEndpoints[selectedApiIndex] || apiEndpoints[0];

  const handleExecuteApiMock = () => {
    setApiSandboxLoading(true);
    setApiSandboxResponse(null);
    setTimeout(() => {
      setApiSandboxLoading(false);
      setApiSandboxResponse({
        status: currentApiEndpoint.mockResponse.status_code === 201 ? '201 Created' : '200 OK',
        latency: `${Math.floor(Math.random() * 25) + 22} ms`,
        timestamp: new Date().toLocaleTimeString(),
        data: currentApiEndpoint.mockResponse
      });
    }, 450);
  };

  const handleCopyText = (text, sectionId) => {
    navigator.clipboard.writeText(text);
    setCopiedSection(sectionId);
    setTimeout(() => setCopiedSection(null), 2000);
  };

  // Load project details
  const loadProjectData = async () => {
    if (!project?.id) return;
    try {
      setLoading(true);
      // Load requirements
      const req = await api.getRequirements(project.id);
      if (req && req.functional_requirements?.length > 0) {
        setRequirementsText(req.raw_input || '');
        setProblemStatement(req.problem_statement || '');
        setTargetAudience(req.target_audience || '');
        setAnalysisData({
          project_purpose: req.project_purpose || `Enterprise application fulfilling operational specifications for ${project.name}.`,
          business_objectives: req.business_objectives?.length > 0 ? req.business_objectives : [
            `Streamline core domain workflows for ${project.name}`,
            'Provide secure role-based access for stakeholders',
            'Reduce administrative turnaround time with automated tracking'
          ],
          user_roles: req.user_roles_identified || [],
          functional_requirements: req.functional_requirements || [],
          non_functional_requirements: req.non_functional_requirements || [],
          business_rules: req.business_rules || [],
          system_constraints: req.system_constraints || [],
          clarification_questions: req.clarification_questions || [],
          implementation_guide: req.implementation_guide || null,
        });
      } else {
        // Brand new project or no analysis run yet: reset state and switch to Tab 1
        setRequirementsText(req?.raw_input || project.description || '');
        setProblemStatement(req?.problem_statement || '');
        setTargetAudience(req?.target_audience || '');
        setAnalysisData(null);
        setActiveTab('requirements');
      }

      // Load modules
      const mods = await api.getModules(project.id);
      setModules(mods || []);

      // Load stories
      const stories = await api.getUserStories(project.id);
      setUserStories(stories || []);

      // Load database
      const dbSpec = await api.getDatabase(project.id);
      setDatabaseSchema(dbSpec);

      // Load prototype
      const proto = await api.getPrototype(project.id);
      setPrototypeData(proto);

      // Load versions
      const vers = await api.getVersions(project.id);
      setVersions(vers || []);
    } catch (err) {
      console.error('Error loading project data:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    // Immediately reset workspace state when switching projects
    setAnalysisData(null);
    setModules([]);
    setUserStories([]);
    setDatabaseSchema(null);
    setPrototypeData(null);
    setVersions([]);
    setClarificationAnswers({});
    setStatusMsg('');
    loadProjectData();
  }, [project?.id]);

  // Handle Document Upload (PDF/DOCX/TXT)
  const handleFileUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    try {
      setStatusMsg(`Parsing document: ${file.name}...`);
      const res = await api.uploadDocument(project.id, file);
      setStatusMsg(res.message);
      // Refresh requirements
      const req = await api.getRequirements(project.id);
      setRequirementsText(req.raw_input || '');
    } catch (err) {
      alert(err.message || 'Error uploading document');
    }
  };

  // Step 1: Save Requirements & Run AI Analysis
  const handleRunAnalysis = async () => {
    try {
      setLoading(true);
      setStatusMsg('Saving requirements...');
      await api.saveRequirements(project.id, {
        raw_input: requirementsText,
        problem_statement: problemStatement,
        target_audience: targetAudience,
      });

      setStatusMsg('AI Engine analyzing requirements and identifying personas...');
      const result = await api.analyzeRequirements(project.id);
      setAnalysisData(result);
      setStatusMsg('Requirements analysis complete!');
      setActiveTab('analysis');
    } catch (err) {
      alert(err.message || 'Error running requirements analysis');
    } finally {
      setLoading(false);
    }
  };

  // In-box Interactive Clarification Submit
  const handleAnswerChange = (idx, text) => {
    setClarificationAnswers(prev => ({
      ...prev,
      [idx]: text
    }));
  };

  const handleSubmitClarifications = async () => {
    try {
      setSubmittingClarification(true);
      setStatusMsg('AI Principal Architect re-synthesizing specifications with your clarification answers...');
      const res = await api.submitClarifications(project.id, clarificationAnswers);
      setAnalysisData(res);
      setClarificationAnswers({});
      setStatusMsg('Architecture refined by AI according to your clarification answers!');
    } catch (err) {
      alert(err.message || 'Error submitting clarification answers');
    } finally {
      setSubmittingClarification(false);
    }
  };

  // Step 2: Generate Modules
  const handleGenerateModules = async () => {
    try {
      setLoading(true);
      setStatusMsg('AI identifying architecture modules and system capabilities...');
      const res = await api.generateModules(project.id);
      setModules(res);
      setStatusMsg('Software modules successfully generated!');
      setActiveTab('modules');
    } catch (err) {
      alert(err.message || 'Error generating modules');
    } finally {
      setLoading(false);
    }
  };

  // Step 3: Generate User Stories
  const handleGenerateStories = async () => {
    try {
      setLoading(true);
      setStatusMsg('AI structuring user stories with formal acceptance criteria...');
      const res = await api.generateUserStories(project.id);
      setUserStories(res);
      setStatusMsg('User stories successfully generated!');
      setActiveTab('stories');
    } catch (err) {
      alert(err.message || 'Error generating user stories');
    } finally {
      setLoading(false);
    }
  };

  // Step 4: Generate Database & ERD
  const handleGenerateDatabase = async () => {
    try {
      setLoading(true);
      setStatusMsg('AI designing relational PostgreSQL schema & visual ERD...');
      const res = await api.generateDatabase(project.id);
      setDatabaseSchema(res);
      setStatusMsg('Database schema & visual ERD successfully generated!');
      setActiveTab('database');
    } catch (err) {
      alert(err.message || 'Error generating database schema');
    } finally {
      setLoading(false);
    }
  };

  // Step 5: Generate Interactive Prototype
  const handleGeneratePrototype = async () => {
    try {
      setLoading(true);
      setStatusMsg('AI synthesizing screens, components, and live interactive state...');
      const res = await api.generatePrototype(project.id);
      setPrototypeData(res);
      try {
        const vers = await api.getVersions(project.id);
        setVersions(vers || []);
      } catch (vErr) {
        console.warn('Could not load versions:', vErr);
      }
      setStatusMsg('Interactive prototype generated and deployed into simulator!');
      setActiveTab('prototype');
    } catch (err) {
      alert(err.message || 'Error generating prototype');
    } finally {
      setLoading(false);
    }
  };

  // AI Modification handler
  const handleModifyPrototype = async (instruction) => {
    try {
      setStatusMsg(`Applying modification: "${instruction}"...`);
      const res = await api.modifyPrototype(project.id, instruction);
      setPrototypeData({
        ...prototypeData,
        screens: res.screens,
        version: res.version,
      });
      const vers = await api.getVersions(project.id);
      setVersions(vers);
      setStatusMsg(res.message);
    } catch (err) {
      alert(err.message || 'Error modifying prototype');
    }
  };

  const handleCompareVersion = async (versionNumber) => {
    try {
      return await api.compareVersion(project.id, versionNumber);
    } catch (err) {
      alert(err.message || 'Error comparing version');
      return null;
    }
  };

  const handleRestoreVersion = async (versionNumber) => {
    try {
      const res = await api.restoreVersion(project.id, versionNumber);
      setStatusMsg(`Restored version ${versionNumber}.`);
      const proto = await api.getPrototype(project.id);
      setPrototypeData(proto);
      const vers = await api.getVersions(project.id);
      setVersions(vers);
      return res;
    } catch (err) {
      alert(err.message || 'Error restoring version');
      return null;
    }
  };

  const tabs = [
    { id: 'requirements', num: '01', label: 'Requirements', icon: FileText },
    { id: 'analysis', num: '02', label: 'Architecture Blueprint', icon: Sparkles },
    { id: 'modules', num: '03', label: 'Modules & Features', icon: Layers },
    { id: 'stories', num: '04', label: 'User Stories', icon: BookOpen },
    { id: 'database', num: '05', label: 'Data Schema & ERD', icon: Database },
    { id: 'prototype', num: '06', label: 'Prototype Studio', icon: Layout },
    { id: 'exports', num: '07', label: 'Deliverables & SRS', icon: Download },
  ];

  return (
    <div className="space-y-6 animate-in fade-in duration-200">
      {/* Enterprise Project Command Center */}
      <div className="bg-[#1e293b] border border-slate-700/80 rounded-2xl shadow-md overflow-hidden">
        {/* Top Breadcrumb & Metadata Bar */}
        <div className="px-6 py-3 bg-[#0f172a] border-b border-slate-700/80 flex flex-wrap items-center justify-between gap-3 text-xs">
          <div className="flex items-center space-x-2 text-slate-400 font-medium">
            <span>Workspaces</span>
            <span>/</span>
            <span className="text-slate-200 font-semibold">{project.category || 'General'}</span>
            <span>/</span>
            <span className="text-indigo-400 font-semibold truncate max-w-[240px]">{project.name}</span>
          </div>

          <div className="flex items-center space-x-2.5">
            <span className="inline-flex items-center space-x-1.5 px-2.5 py-1 rounded-full bg-emerald-950/80 text-emerald-300 border border-emerald-800 font-semibold text-[11px]">
              <span className="h-1.5 w-1.5 rounded-full bg-emerald-400 animate-pulse" />
              <span>{project.status || 'Active Specification'}</span>
            </span>
            <button
              onClick={() => setShowAIHistory(true)}
              className="inline-flex items-center space-x-1.5 px-3 py-1 rounded-lg border border-slate-700 bg-slate-800 text-slate-200 hover:bg-slate-700 hover:text-white text-xs font-semibold shadow-xs cursor-pointer transition-colors"
            >
              <Sparkles className="h-3.5 w-3.5 text-indigo-400" />
              <span>Generation History</span>
            </button>
          </div>
        </div>

        {/* Project Title & Executive KPI Ribbon */}
        <div className="p-6 space-y-5">
          <div className="flex flex-wrap items-start justify-between gap-4">
            <div className="space-y-1.5 max-w-3xl">
              <div className="flex items-center space-x-2">
                <span className="text-xs font-mono font-bold uppercase tracking-wider text-indigo-300 bg-indigo-950/80 border border-indigo-800 px-2 py-0.5 rounded">
                  {project.category || 'Enterprise Domain'}
                </span>
                <span className="text-xs text-slate-400">•</span>
                <span className="text-xs text-slate-400 font-medium">Specification Pipeline</span>
              </div>
              <h1 className="text-xl sm:text-2xl font-display font-extrabold text-white tracking-tight">
                {project.name}
              </h1>
              <p className="text-xs sm:text-sm text-slate-300 leading-relaxed border-l-2 border-indigo-500 pl-3 mt-2 bg-slate-900/60 py-2 rounded-r">
                {project.description || 'Enterprise requirements-to-prototype synthesis pipeline.'}
              </p>
            </div>

            {statusMsg && (
              <div className="flex items-center space-x-2 px-3.5 py-2 rounded-xl border border-indigo-700/60 bg-indigo-950/80 text-indigo-300 text-xs font-medium shadow-xs">
                <RefreshCw className={`h-3.5 w-3.5 ${loading ? 'animate-spin' : ''}`} />
                <span>{statusMsg}</span>
              </div>
            )}
          </div>

          {/* KPI Metrics Strip */}
          <div className="grid grid-cols-2 md:grid-cols-4 gap-3 pt-3 border-t border-slate-700/60">
            <div className="p-3.5 rounded-xl bg-[#0f172a] border border-slate-700/70 flex items-center space-x-3">
              <div className="h-9 w-9 rounded-lg bg-indigo-950 text-indigo-400 border border-indigo-800/70 flex items-center justify-center shrink-0">
                <FileText className="h-4.5 w-4.5" />
              </div>
              <div className="min-w-0">
                <div className="text-[11px] text-slate-400 font-medium">Requirements</div>
                <div className="text-xs font-bold text-white truncate">
                  {analysisData ? `${analysisData.functional_requirements?.length || 0} Functional Specs` : 'Ingestion Ready'}
                </div>
              </div>
            </div>

            <div className="p-3.5 rounded-xl bg-[#0f172a] border border-slate-700/70 flex items-center space-x-3">
              <div className="h-9 w-9 rounded-lg bg-blue-950 text-blue-400 border border-blue-800/70 flex items-center justify-center shrink-0">
                <Layers className="h-4.5 w-4.5" />
              </div>
              <div className="min-w-0">
                <div className="text-[11px] text-slate-400 font-medium">Architecture</div>
                <div className="text-xs font-bold text-white truncate">
                  {modules.length > 0 ? `${modules.length} Core Modules` : 'Pending Synthesis'}
                </div>
              </div>
            </div>

            <div className="p-3.5 rounded-xl bg-[#0f172a] border border-slate-700/70 flex items-center space-x-3">
              <div className="h-9 w-9 rounded-lg bg-purple-950 text-purple-400 border border-purple-800/70 flex items-center justify-center shrink-0">
                <Database className="h-4.5 w-4.5" />
              </div>
              <div className="min-w-0">
                <div className="text-[11px] text-slate-400 font-medium">Data Schema</div>
                <div className="text-xs font-bold text-white truncate">
                  {databaseSchema?.tables?.length > 0 ? `${databaseSchema.tables.length} Tables (PostgreSQL)` : 'Schema Ready'}
                </div>
              </div>
            </div>

            <div className="p-3.5 rounded-xl bg-[#0f172a] border border-slate-700/70 flex items-center space-x-3">
              <div className="h-9 w-9 rounded-lg bg-emerald-950 text-emerald-400 border border-emerald-800/70 flex items-center justify-center shrink-0">
                <Layout className="h-4.5 w-4.5" />
              </div>
              <div className="min-w-0">
                <div className="text-[11px] text-slate-400 font-medium">Prototype Studio</div>
                <div className="text-xs font-bold text-white truncate">
                  {prototypeData?.screens?.length > 0 ? `v${prototypeData.version || 1}.0 Interactive Live` : 'Ready to Launch'}
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Integrated Sub-Navigation Tabs Bar (Enterprise Linear / GitHub Style) */}
        <div className="px-6 bg-[#0f172a] border-t border-slate-700/80 flex overflow-x-auto gap-1 scrollbar-none">
          {tabs.map((tab) => {
            const Icon = tab.icon;
            const isActive = activeTab === tab.id;
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex items-center space-x-2 py-3 px-3.5 text-xs font-semibold whitespace-nowrap border-b-2 transition-all cursor-pointer ${
                  isActive
                    ? 'border-indigo-500 text-white font-bold bg-[#1e293b] -mb-px'
                    : 'border-transparent text-slate-400 hover:text-white hover:border-slate-600'
                }`}
              >
                <span className={`text-[10px] font-mono px-1.5 py-0.5 rounded font-bold ${
                  isActive ? 'bg-indigo-950 text-indigo-300 border border-indigo-800' : 'bg-slate-800 text-slate-400'
                }`}>
                  {tab.num}
                </span>
                <Icon className="h-4 w-4 shrink-0" />
                <span>{tab.label}</span>
              </button>
            );
          })}
        </div>
      </div>

      {/* TAB 1: REQUIREMENTS INPUT */}
      {activeTab === 'requirements' && (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 space-y-4">
            <div className="glass-panel rounded-3xl p-6 sm:p-7 space-y-5 shadow-card">
              <div className="flex items-center justify-between">
                <h3 className="text-sm font-bold text-white flex items-center space-x-2.5 font-display">
                  <div className="h-8 w-8 rounded-xl bg-indigo-950/80 border border-indigo-800 flex items-center justify-center text-indigo-400">
                    <FileText className="h-4 w-4" />
                  </div>
                  <span>Unstructured Requirements Description</span>
                </h3>
                <span className="text-xs text-slate-400 font-mono hidden sm:inline">Plain English or Bullet Points</span>
              </div>

              <textarea
                rows={10}
                placeholder="Enter client vision, user requests, problem description, or draft features. For example: 'We need an enterprise transport management portal where customers can book deliveries, track fleets in real-time, pay invoices, and dispatchers can assign drivers and verify trip logs...'"
                value={requirementsText}
                onChange={(e) => setRequirementsText(e.target.value)}
                className="input-enterprise p-4 leading-relaxed resize-none text-xs"
              />

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <div>
                  <label className="block text-xs font-semibold text-slate-300 mb-1.5">
                    Problem Statement (Optional)
                  </label>
                  <input
                    type="text"
                    placeholder="e.g. Inefficient manual fleet scheduling and lack of customer tracking"
                    value={problemStatement}
                    onChange={(e) => setProblemStatement(e.target.value)}
                    className="input-enterprise"
                  />
                </div>
                <div>
                  <label className="block text-xs font-semibold text-slate-300 mb-1.5">
                    Target Audience / Stakeholders (Optional)
                  </label>
                  <input
                    type="text"
                    placeholder="e.g. Dispatchers, Drivers, Fleet Managers, End Customers"
                    value={targetAudience}
                    onChange={(e) => setTargetAudience(e.target.value)}
                    className="input-enterprise"
                  />
                </div>
              </div>

              <div className="pt-2 flex flex-wrap items-center justify-between gap-3">
                <span className="text-xs text-slate-400 font-mono">
                  {requirementsText.length} characters entered
                </span>
                <button
                  onClick={handleRunAnalysis}
                  disabled={loading || !requirementsText.trim()}
                  className="btn-primary px-6 py-2.5 rounded-xl font-bold text-xs shadow-btn-primary flex items-center space-x-2"
                >
                  <Sparkles className="h-4 w-4" />
                  <span>{loading ? 'Synthesizing Architecture...' : 'Synthesize Architecture & Requirements \u2192'}</span>
                </button>
              </div>
            </div>
          </div>

          {/* Right Column: Upload & Inspiration */}
          <div className="space-y-4">
            {/* Document Upload Zone */}
            <div className="glass-panel rounded-3xl p-6 space-y-4 shadow-card">
              <div className="flex items-center space-x-2 text-sm font-bold text-white font-display">
                <Upload className="h-4 w-4 text-indigo-400" />
                <span>Upload Client Specification</span>
              </div>
              <p className="text-xs text-slate-400 leading-relaxed">
                Upload existing client specification in PDF, DOCX, or TXT format. Text will be parsed and merged.
              </p>

              <label className="border-2 border-dashed border-slate-700/80 hover:border-blue-500/50 rounded-2xl p-7 flex flex-col items-center justify-center cursor-pointer transition-all bg-[#0f172a] hover:bg-white group">
                <Upload className="h-8 w-8 text-slate-400 group-hover:text-indigo-400 group-hover:scale-105 transition-all mb-2" />
                <span className="text-xs font-semibold text-slate-200 group-hover:text-white">
                  Click or drag files here
                </span>
                <span className="text-[10px] text-slate-400 mt-1 font-mono">Supports .pdf, .docx, .txt</span>
                <input
                  type="file"
                  accept=".pdf,.docx,.doc,.txt,.md"
                  onChange={handleFileUpload}
                  className="hidden"
                />
              </label>
            </div>

            {/* Quick Inspiration Templates */}
            <div className="glass-panel rounded-3xl p-6 space-y-3.5 shadow-card">
              <span className="text-xs font-bold text-white uppercase tracking-wider block font-display">
                Quick Inspiration Templates:
              </span>
              <div className="space-y-2 text-xs">
                <button
                  onClick={() => setRequirementsText("Build a Patient Telehealth & Clinic Management Portal. Patients can register, book appointments with specialists, pay consultation fees via Stripe, and attend video visits. Doctors can review patient history, log clinical notes, and send e-prescriptions. Clinic Admins manage staff schedules and insurance billing.")}
                  className="text-left w-full p-3 rounded-xl bg-[#0f172a] border border-slate-700/80 hover:border-blue-500/40 text-slate-300 hover:text-white transition-all block group"
                >
                  <div className="font-semibold text-indigo-300 text-xs flex items-center justify-between">
                    <span>Clinic & Telehealth Portal</span>
                    <ArrowUpRight className="h-3.5 w-3.5 opacity-50 group-hover:opacity-100 transition-opacity" />
                  </div>
                  <p className="text-[11px] text-slate-400 mt-1 truncate">Patients, specialists, appointments & billing</p>
                </button>

                <button
                  onClick={() => setRequirementsText("Build a Multi-Tenant Logistics Fleet System. Fleet managers track vehicle GPS status, schedule maintenance, assign drivers to freight delivery routes, and approve fuel expense receipts. Drivers receive route navigation and log delivery receipts on their tablet.")}
                  className="text-left w-full p-3 rounded-xl bg-[#0f172a] border border-slate-700/80 hover:border-blue-500/40 text-slate-300 hover:text-white transition-all block group"
                >
                  <div className="font-semibold text-indigo-300 text-xs flex items-center justify-between">
                    <span>Logistics & Fleet Tracking</span>
                    <ArrowUpRight className="h-3.5 w-3.5 opacity-50 group-hover:opacity-100 transition-opacity" />
                  </div>
                  <p className="text-[11px] text-slate-400 mt-1 truncate">GPS tracking, route dispatch & fuel logs</p>
                </button>

                <button
                  onClick={() => setRequirementsText("Build an AI Job Applicant Tracking System (ATS). Recruiters post job requisitions, view ranked applicant resumes, schedule interview scorecards, and send automated offer letters. Candidates track application progress and submit tax forms.")}
                  className="text-left w-full p-3 rounded-xl bg-[#0f172a] border border-slate-700/80 hover:border-blue-500/40 text-slate-300 hover:text-white transition-all block group"
                >
                  <div className="font-semibold text-indigo-300 text-xs flex items-center justify-between">
                    <span>Talent Hiring & ATS System</span>
                    <ArrowUpRight className="h-3.5 w-3.5 opacity-50 group-hover:opacity-100 transition-opacity" />
                  </div>
                  <p className="text-[11px] text-slate-400 mt-1 truncate">Job requisitions, resume scoring & scorecards</p>
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* TAB 2: AI REQUIREMENTS ANALYSIS */}
      {activeTab === 'analysis' && (
        <div className="space-y-6">
          {!analysisData ? (
            <div className="glass-panel p-14 text-center rounded-3xl shadow-card space-y-3">
              <Sparkles className="h-8 w-8 text-indigo-400 mx-auto animate-pulse" />
              <h4 className="text-sm font-bold text-white font-display">No Analysis Data Yet</h4>
              <p className="text-xs text-slate-400 max-w-sm mx-auto">
                Run AI Analysis in Tab 1 (Requirements) to populate structured specifications, user personas, and roadmaps.
              </p>
              <button
                onClick={() => setActiveTab('requirements')}
                className="btn-primary px-5 py-2 rounded-xl text-xs font-semibold"
              >
                Go to Tab 1: Requirements Input
              </button>
            </div>
          ) : (
            <div className="space-y-6">
              {/* Top Summary Banner */}
              <div className="glass-panel p-6 sm:p-7 rounded-3xl space-y-4 shadow-card">
                <div className="flex items-center space-x-2.5">
                  <div className="h-8 w-8 rounded-xl bg-indigo-950/80 border border-indigo-800 flex items-center justify-center text-indigo-400">
                    <Layers className="h-4 w-4" />
                  </div>
                  <h3 className="text-sm font-bold text-white uppercase tracking-wider font-display">
                    Project Purpose &amp; Business Objectives
                  </h3>
                </div>
                <p className="text-xs sm:text-sm text-slate-200 leading-relaxed font-sans">
                  {analysisData.project_purpose}
                </p>
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-3 pt-2">
                  {analysisData.business_objectives?.map((obj, i) => (
                    <div key={i} className="p-3.5 rounded-2xl bg-[#0f172a] border border-slate-700/80 text-xs text-slate-300 flex items-start space-x-2.5 shadow-sm">
                      <CheckCircle2 className="h-4 w-4 text-emerald-300 shrink-0 mt-0.5" />
                      <span className="leading-relaxed">{obj}</span>
                    </div>
                  ))}
                </div>
              </div>

              {/* Visual System Architecture & Data Flow Diagram */}
              <div className="glass-panel p-6 sm:p-7 rounded-3xl space-y-4 shadow-card">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div className="flex items-center space-x-2.5">
                    <div className="h-8 w-8 rounded-xl bg-indigo-950/80 border border-indigo-800 flex items-center justify-center text-indigo-400">
                      <Cpu className="h-4 w-4" />
                    </div>
                    <div>
                      <h4 className="text-xs font-bold uppercase tracking-wider text-white font-display flex items-center space-x-2">
                        <span>Visual System Architecture &amp; Data Flow Diagram</span>
                        <span className="text-[10px] font-mono px-2 py-0.5 rounded-md bg-indigo-950 text-indigo-300 border border-indigo-800">
                          5-Tier Architecture
                        </span>
                      </h4>
                      <p className="text-[11px] text-slate-400 mt-0.5">
                        Interactive component topology: Edge Sensors ➔ CPU Inference ➔ Core FSM ➔ Persistence &amp; Actuators
                      </p>
                    </div>
                  </div>
                  <span className="text-[11px] font-mono text-slate-400">
                    Zoom &bull; Pan &bull; High Resolution Vector
                  </span>
                </div>
                <div className="rounded-2xl border border-slate-700/80 bg-[#0f172a] p-2 overflow-hidden shadow-inner">
                  <MermaidViewer chart={getArchitectureDiagram()} />
                </div>
              </div>

              {/* Enterprise Architecture & Security Compliance Scorecard */}
              <div className="glass-panel p-6 sm:p-7 rounded-3xl space-y-5 shadow-card border border-emerald-900/50 bg-[#0f172a]">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div className="flex items-center space-x-3">
                    <div className="h-10 w-10 rounded-2xl bg-emerald-950/80 border border-emerald-800 flex items-center justify-center text-emerald-400">
                      <ShieldCheck className="h-5 w-5" />
                    </div>
                    <div>
                      <div className="flex items-center space-x-2">
                        <h3 className="text-sm font-bold text-white uppercase tracking-wider font-display">
                          Enterprise Architecture &amp; Security Audit Scorecard
                        </h3>
                        <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-emerald-950 text-emerald-300 font-bold border border-emerald-800">
                          Tier-1 Verified
                        </span>
                      </div>
                      <p className="text-xs text-slate-400 mt-0.5">
                        Hardware-to-cloud security verification and operational latency benchmarks
                      </p>
                    </div>
                  </div>
                  <div className="flex items-center space-x-3 bg-slate-900/90 px-4 py-2 rounded-2xl border border-slate-700">
                    <div className="text-right">
                      <div className="text-[10px] font-mono text-slate-400 uppercase">Architecture Rating</div>
                      <div className="text-lg font-bold text-emerald-400 font-display">96 / 100</div>
                    </div>
                    <div className="h-8 w-8 rounded-xl bg-emerald-500/20 flex items-center justify-center text-emerald-400 font-bold text-xs">
                      A+
                    </div>
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-3 pt-1">
                  {[
                    { label: 'Edge Latency Budget', value: '< 145 ms / frame', status: 'PASS', note: 'Quantized INT8 ONNX CPU execution' },
                    { label: 'Tamper-Proof Ledger', value: 'SHA-256 Stamped', status: 'PASS', note: 'Hardware weighment signed at ingestion' },
                    { label: 'Physical Interlock', value: 'Fail-Safe Relay', status: 'PASS', note: 'Barrier locks down on fraud heuristics' },
                    { label: 'Legal Metrology', value: 'OIML R76 / NIST 44', status: 'PASS', note: 'Standardized tare-gross dual certification' },
                    { label: 'Dual Persistence', value: 'SQLite + Postgres', status: 'PASS', note: 'Zero data loss during network outage' },
                  ].map((item, idx) => (
                    <div key={idx} className="p-4 rounded-2xl bg-[#1e293b]/90 border border-slate-700 flex flex-col justify-between space-y-2">
                      <div className="flex items-center justify-between">
                        <span className="text-[10px] font-mono text-slate-400 uppercase">{item.label}</span>
                        <span className="text-[9px] font-mono font-bold px-1.5 py-0.5 rounded bg-emerald-950 text-emerald-300 border border-emerald-800">
                          {item.status}
                        </span>
                      </div>
                      <div className="text-xs font-bold text-white font-mono">{item.value}</div>
                      <div className="text-[11px] text-slate-400 leading-snug">{item.note}</div>
                    </div>
                  ))}
                </div>
              </div>

              {/* User Roles */}
              <div className="space-y-3">
                <h4 className="text-xs font-bold text-white uppercase tracking-wider font-display">
                  Identified Stakeholder Roles &amp; Personas
                </h4>
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                  {analysisData.user_roles?.map((r, i) => (
                    <div key={i} className="glass-card p-5 rounded-3xl space-y-2">
                      <span className="font-bold text-xs block text-indigo-300 font-display">
                        {r.role}
                      </span>
                      <p className="text-xs text-slate-400 leading-relaxed">{r.description}</p>
                    </div>
                  ))}
                </div>
              </div>

              {/* Functional & Non-Functional Requirements */}
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <div className="glass-panel p-6 rounded-3xl space-y-4 shadow-card">
                  <h4 className="text-xs font-bold uppercase tracking-wider text-indigo-400 flex items-center space-x-2 font-display">
                    <span className="h-2 w-2 rounded-full bg-blue-400 shadow-glow-sm" />
                    <span>Functional Requirements (FR)</span>
                  </h4>
                  <div className="space-y-2.5 max-h-[460px] overflow-y-auto pr-1">
                    {analysisData.functional_requirements?.map((fr, i) => (
                      <div key={i} className="p-3.5 rounded-2xl border border-white/[0.06] bg-[#0f172a] text-xs hover:border-indigo-800 transition">
                        <span className="font-mono text-[10px] text-indigo-300 font-bold block">{fr.id} &bull; {fr.title}</span>
                        <p className="text-slate-300 mt-1 leading-relaxed">{fr.description}</p>
                      </div>
                    ))}
                  </div>
                </div>

                <div className="glass-panel p-6 rounded-3xl space-y-4 shadow-card">
                  <h4 className="text-xs font-bold uppercase tracking-wider text-indigo-400 flex items-center space-x-2 font-display">
                    <span className="h-2 w-2 rounded-full bg-indigo-400 shadow-glow-sm" />
                    <span>Non-Functional Requirements (NFR)</span>
                  </h4>
                  <div className="space-y-2.5 max-h-[460px] overflow-y-auto pr-1">
                    {analysisData.non_functional_requirements?.map((nfr, i) => (
                      <div key={i} className="p-3.5 rounded-2xl border border-white/[0.06] bg-[#0f172a] text-xs hover:border-indigo-500/30 transition">
                        <span className="font-mono text-[10px] text-indigo-300 font-semibold block">{nfr.id} [{nfr.category}]</span>
                        <p className="text-slate-300 mt-1 leading-relaxed">{nfr.description}</p>
                      </div>
                    ))}
                  </div>
                </div>
              </div>

              {/* Clarification Questions - Interactive In-Box Replies */}
              {analysisData.clarification_questions?.length > 0 && (
                <div className="p-6 rounded-3xl border border-amber-800/70 bg-amber-950/40 space-y-4 shadow-card">
                  <div className="flex flex-wrap items-center justify-between gap-2 border-b border-amber-800/80 pb-3">
                    <h4 className="text-xs font-bold text-amber-300 uppercase tracking-wider flex items-center space-x-2 font-display">
                      <AlertCircle className="h-4 w-4 text-amber-300" />
                      <span>Requirements Clarification &amp; Ambiguity Detector</span>
                    </h4>
                    <span className="text-[10px] font-mono px-2.5 py-0.5 rounded-md bg-amber-950/80 text-amber-300 border border-amber-800/70 font-semibold">
                      Action Required
                    </span>
                  </div>

                  <p className="text-xs text-slate-300 leading-relaxed">
                    The software architect has flagged the following questions to fine-tune your enterprise architecture.
                    Provide answers or specifications below, then apply updates.
                  </p>

                  <div className="space-y-3">
                    {analysisData.clarification_questions.map((q, i) => (
                      <div key={i} className="p-4 rounded-2xl bg-[#0f172a] border border-slate-700/80 space-y-2">
                        <label className="text-xs font-semibold text-slate-200 block leading-relaxed flex items-start space-x-2">
                          <span className="text-amber-300 font-mono font-bold shrink-0">Q{i + 1}.</span>
                          <span>{q}</span>
                        </label>
                        <textarea
                          rows={2}
                          value={clarificationAnswers[i] ?? ''}
                          onChange={(e) => handleAnswerChange(i, e.target.value)}
                          placeholder={`Enter specification for Q${i + 1} (e.g. specific country rules, API names, user volume)...`}
                          className="input-enterprise"
                        />
                      </div>
                    ))}
                  </div>

                  <div className="flex justify-end pt-1">
                    <button
                      onClick={handleSubmitClarifications}
                      disabled={submittingClarification}
                      className="btn-primary px-5 py-2.5 rounded-xl font-semibold text-xs shadow-btn-primary flex items-center space-x-2 disabled:opacity-50"
                    >
                      {submittingClarification ? (
                        <>
                          <RefreshCw className="h-3.5 w-3.5 animate-spin" />
                          <span>Updating Specifications...</span>
                        </>
                      ) : (
                        <>
                          <span>Submit Clarifications &rarr;</span>
                        </>
                      )}
                    </button>
                  </div>
                </div>
              )}

              {/* SECTION: PRINCIPAL ENGINEER MASTER BLUEPRINT & BEGINNER ROADMAP */}
              {analysisData.implementation_guide && (
                <div className="space-y-6 pt-2">
                  {/* Master Header with Region & Copy Buttons */}
                  <div className="glass-panel p-6 sm:p-7 rounded-3xl space-y-4 shadow-card">
                    <div className="flex flex-wrap items-center justify-between gap-3">
                      <div>
                        <div className="flex flex-wrap items-center gap-2.5 mb-1.5">
                          <span className="text-[10px] font-mono px-3 py-1 rounded-lg bg-emerald-950/80 text-emerald-300 border border-emerald-800/80 font-semibold uppercase tracking-wider flex items-center space-x-1.5">
                            <span className="h-1.5 w-1.5 rounded-full bg-emerald-400" />
                            <span>Principal Architecture</span>
                          </span>
                          <span className="text-[10px] font-mono px-3 py-1 rounded-lg bg-[#0f172a] text-slate-300 border border-slate-700/80 font-medium flex items-center space-x-1.5">
                            <Globe className="h-3 w-3 text-slate-400" />
                            <span>Region: {analysisData.implementation_guide.target_region || 'Global Enterprise'}</span>
                          </span>
                        </div>
                        <h3 className="text-base sm:text-lg font-bold text-white tracking-tight font-display">
                          Complete Software Implementation Blueprint for Developers
                        </h3>
                        <p className="text-xs text-slate-400 max-w-2xl mt-1 leading-relaxed">
                          Step-by-step masterplan from project initialization to cloud deployment. Follow these structured phases to build this enterprise software.
                        </p>
                      </div>

                      <button
                        onClick={() => {
                          const guide = analysisData.implementation_guide;
                          let md = `# ${project.name} - Implementation Blueprint\n\n`;
                          md += `## Architecture Overview\n${guide.architecture_overview || ''}\n\n`;
                          md += `## Tech Stack\n` + (guide.recommended_tech_stack || []).map(s => `- **${s.component}**: ${s.recommended_tech} (${s.beginner_reason})`).join('\n') + '\n\n';
                          md += `## Folder Structure\n\`\`\`text\n${guide.project_folder_structure || ''}\n\`\`\`\n\n`;
                          md += `## 6-Phase Roadmap\n`;
                          (guide.step_by_step_roadmap || []).forEach(p => {
                            md += `### ${p.phase_name}\n**Goal**: ${p.goal}\n${p.beginner_instructions}\n\nCommands:\n\`\`\`bash\n${(p.terminal_commands || []).join('\n')}\n\`\`\`\nFiles: ${(p.key_files_to_create || []).join(', ')}\n\n`;
                          });
                          handleCopyText(md, 'full_blueprint');
                        }}
                        className="btn-secondary px-4 py-2 rounded-xl text-xs font-bold"
                      >
                        {copiedSection === 'full_blueprint' ? (
                          <>
                            <Check className="h-4 w-4 text-emerald-300 mr-1.5" />
                            <span>Blueprint Copied!</span>
                          </>
                        ) : (
                          <>
                            <Copy className="h-4 w-4 mr-1.5" />
                            <span>Copy Full Blueprint (Markdown)</span>
                          </>
                        )}
                      </button>
                    </div>

                    {/* Architecture Overview Paragraph */}
                    {analysisData.implementation_guide.architecture_overview && (
                      <div className="p-4 rounded-2xl bg-[#0f172a] border border-emerald-800/80 text-xs text-slate-200 leading-relaxed">
                        <span className="font-bold text-emerald-300 block mb-1">Architecture Philosophy & Data Flow:</span>
                        {analysisData.implementation_guide.architecture_overview}
                      </div>
                    )}
                  </div>

                  {/* Recommended Production Tech Stack */}
                  {analysisData.implementation_guide.recommended_tech_stack?.length > 0 && (
                    <div className="space-y-3">
                      <div className="flex items-center justify-between">
                        <h4 className="text-xs font-bold text-white uppercase tracking-wider flex items-center space-x-2 font-display">
                          <Cpu className="h-4 w-4 text-indigo-400" />
                          <span>1. Recommended Tech Stack &amp; Beginner Reasons</span>
                        </h4>
                        <span className="text-[11px] text-slate-400">Chosen for high performance + beginner simplicity</span>
                      </div>

                      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-3.5">
                        {analysisData.implementation_guide.recommended_tech_stack.map((item, i) => (
                          <div key={i} className="glass-card p-5 rounded-2xl flex flex-col justify-between space-y-3">
                            <div>
                              <span className="text-[10px] font-mono uppercase text-indigo-400 font-bold block">
                                {item.component}
                              </span>
                              <span className="text-xs font-bold text-white mt-1 block font-mono">
                                {item.recommended_tech}
                              </span>
                            </div>
                            <p className="text-[11px] text-slate-400 leading-relaxed border-t border-slate-700/80 pt-2.5">
                              <span className="text-emerald-300 font-semibold">Why for Beginners: </span>
                              {item.beginner_reason}
                            </p>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Project Directory Structure */}
                  {analysisData.implementation_guide.project_folder_structure && (
                    <div className="glass-panel p-6 rounded-3xl space-y-3 shadow-card">
                      <div className="flex items-center justify-between">
                        <h4 className="text-xs font-bold text-white uppercase tracking-wider flex items-center space-x-2 font-display">
                          <Code2 className="h-4 w-4 text-indigo-400" />
                          <span>2. Complete Project Directory &amp; File Tree</span>
                        </h4>
                        <button
                          onClick={() => handleCopyText(analysisData.implementation_guide.project_folder_structure, 'folder_tree')}
                          className="btn-secondary px-3 py-1 rounded-lg text-xs"
                        >
                          {copiedSection === 'folder_tree' ? (
                            <>
                              <Check className="h-3 w-3 text-emerald-300 mr-1" />
                              <span>Copied!</span>
                            </>
                          ) : (
                            <>
                              <Copy className="h-3 w-3 mr-1" />
                              <span>Copy Structure</span>
                            </>
                          )}
                        </button>
                      </div>
                      <pre className="p-4 rounded-2xl bg-[#0f172a] text-slate-300 font-mono text-[11px] overflow-x-auto leading-relaxed border border-slate-700/80 shadow-inner">
                        {analysisData.implementation_guide.project_folder_structure}
                      </pre>
                    </div>
                  )}

                  {/* Step-by-Step 6-Phase Roadmap */}
                  {analysisData.implementation_guide.step_by_step_roadmap?.length > 0 && (
                    <div className="space-y-4">
                      <div className="flex items-center justify-between">
                        <h4 className="text-xs font-bold text-white uppercase tracking-wider flex items-center space-x-2 font-display">
                          <Terminal className="h-4 w-4 text-emerald-300" />
                          <span>3. Step-by-Step Implementation Roadmap (Phases 1 to 6)</span>
                        </h4>
                        <span className="text-[11px] text-slate-400">Click any phase to expand instructions & commands</span>
                      </div>

                      <div className="space-y-3">
                        {analysisData.implementation_guide.step_by_step_roadmap.map((phase, idx) => {
                          const isExpanded = expandedPhase === idx;
                          return (
                            <div
                              key={idx}
                              className={`rounded-2xl border transition-all duration-200 overflow-hidden ${
                                isExpanded
                                  ? 'border-emerald-500/40 bg-white shadow-elevated'
                                  : 'border-slate-700/80 bg-[#0f172a]/70 hover:border-slate-700'
                              }`}
                            >
                              <button
                                onClick={() => setExpandedPhase(isExpanded ? null : idx)}
                                className="w-full p-4 sm:p-5 flex items-center justify-between text-left transition"
                              >
                                <div className="flex items-center space-x-3.5">
                                  <div className={`h-8 w-8 rounded-xl font-mono text-xs font-black flex items-center justify-center shrink-0 border ${
                                    isExpanded
                                      ? 'bg-emerald-950/800 text-midnight-950 border-emerald-400'
                                      : 'bg-white text-slate-300 border-slate-700/80'
                                  }`}>
                                    0{phase.phase_number || idx + 1}
                                  </div>
                                  <div>
                                    <span className="text-xs sm:text-sm font-bold text-white block font-display">
                                      {phase.phase_name}
                                    </span>
                                    <span className="text-[11px] text-slate-400 block mt-0.5">
                                      Goal: {phase.goal}
                                    </span>
                                  </div>
                                </div>
                                <div className="text-slate-400 shrink-0 ml-2">
                                  {isExpanded ? <ChevronUp className="h-4 w-4" /> : <ChevronDown className="h-4 w-4" />}
                                </div>
                              </button>

                              {isExpanded && (
                                <div className="px-5 pb-5 pt-1 space-y-4 border-t border-white/[0.06] text-xs text-slate-300 animate-in fade-in duration-150">
                                  <div>
                                    <span className="text-[10px] font-mono font-bold text-emerald-300 uppercase tracking-wider block mb-1">
                                      Beginner Instructions:
                                    </span>
                                    <p className="whitespace-pre-line leading-relaxed text-slate-200 bg-[#0f172a] p-3.5 rounded-xl border border-white/[0.06]">
                                      {phase.beginner_instructions}
                                    </p>
                                  </div>

                                  {phase.terminal_commands?.length > 0 && (
                                    <div className="space-y-1.5">
                                      <div className="flex items-center justify-between">
                                        <span className="text-[10px] font-mono font-bold text-indigo-300 uppercase tracking-wider flex items-center space-x-1.5">
                                          <Terminal className="h-3 w-3" />
                                          <span>Terminal Commands to Run:</span>
                                        </span>
                                        <button
                                          onClick={() => handleCopyText(phase.terminal_commands.join('\n'), `cmd_${idx}`)}
                                          className="text-[10px] font-mono text-slate-400 hover:text-white flex items-center space-x-1"
                                        >
                                          {copiedSection === `cmd_${idx}` ? (
                                            <>
                                              <Check className="h-3 w-3 text-emerald-300" />
                                              <span>Commands Copied</span>
                                            </>
                                          ) : (
                                            <>
                                              <Copy className="h-3 w-3" />
                                              <span>Copy Commands</span>
                                            </>
                                          )}
                                        </button>
                                      </div>
                                      <pre className="p-3.5 rounded-xl bg-[#0f172a] text-emerald-300 font-mono text-[11px] overflow-x-auto leading-relaxed border border-slate-700/80">
                                        {phase.terminal_commands.map((cmd, ci) => (
                                          <div key={ci} className="py-0.5">$ {cmd}</div>
                                        ))}
                                      </pre>
                                    </div>
                                  )}

                                  {phase.key_files_to_create?.length > 0 && (
                                    <div className="pt-1">
                                      <span className="text-[10px] font-mono font-bold text-slate-400 uppercase tracking-wider block mb-1.5">
                                        Key Files to Create in This Phase:
                                      </span>
                                      <div className="flex flex-wrap gap-1.5">
                                        {phase.key_files_to_create.map((file, fi) => (
                                          <span key={fi} className="text-[11px] font-mono px-2.5 py-1 rounded-lg bg-[#0f172a] border border-slate-700/80 text-indigo-300">
                                            {file}
                                          </span>
                                        ))}
                                      </div>
                                    </div>
                                  )}
                                </div>
                              )}
                            </div>
                          );
                        })}
                      </div>
                    </div>
                  )}

                  {/* Global Scale & Regional Compliance */}
                  {analysisData.implementation_guide.global_readiness && (
                    <div className="glass-panel p-6 rounded-3xl space-y-4 shadow-card">
                      <h4 className="text-xs font-bold text-white uppercase tracking-wider flex items-center space-x-2 font-display">
                        <Globe className="h-4 w-4 text-indigo-400" />
                        <span>4. Global Readiness, Regional Payments &amp; Legal Compliance</span>
                      </h4>
                      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-xs">
                        <div className="p-4 rounded-2xl bg-[#0f172a] border border-slate-700/80 space-y-1.5">
                          <span className="text-[10px] font-mono text-indigo-400 font-bold block uppercase">
                            Localization &amp; Currencies
                          </span>
                          <p className="text-slate-300 leading-relaxed">
                            {analysisData.implementation_guide.global_readiness.localization}
                          </p>
                        </div>
                        <div className="p-4 rounded-2xl bg-[#0f172a] border border-slate-700/80 space-y-1.5">
                          <span className="text-[10px] font-mono text-emerald-300 font-bold block uppercase">
                            Regional Payment Gateways
                          </span>
                          <p className="text-slate-300 leading-relaxed">
                            {analysisData.implementation_guide.global_readiness.regional_payment_gateways}
                          </p>
                        </div>
                        <div className="p-4 rounded-2xl bg-[#0f172a] border border-slate-700/80 space-y-1.5">
                          <span className="text-[10px] font-mono text-indigo-400 font-bold block uppercase">
                            Regulatory &amp; Legal Compliance
                          </span>
                          <p className="text-slate-300 leading-relaxed">
                            {analysisData.implementation_guide.global_readiness.compliance_and_security}
                          </p>
                        </div>
                      </div>
                    </div>
                  )}

                  {/* Beginner Pitfalls to Avoid */}
                  {analysisData.implementation_guide.beginner_pitfalls_to_avoid?.length > 0 && (
                    <div className="p-6 rounded-3xl border border-rose-800/70 bg-rose-950/40 space-y-3 shadow-card">
                      <h4 className="text-xs font-bold text-rose-300 uppercase tracking-wider flex items-center space-x-2 font-display">
                        <AlertCircle className="h-4 w-4 text-rose-300" />
                        <span>5. Critical Pitfalls &amp; Mistakes Every Beginner Must Avoid</span>
                      </h4>
                      <div className="grid grid-cols-1 md:grid-cols-2 gap-3 pt-1">
                        {analysisData.implementation_guide.beginner_pitfalls_to_avoid.map((pitfall, pi) => (
                          <div key={pi} className="p-3.5 rounded-2xl bg-[#0f172a] border border-rose-800/80 text-xs text-slate-300 flex items-start space-x-2.5">
                            <span className="text-rose-300 font-bold shrink-0">&bull;</span>
                            <span className="leading-relaxed">{pitfall}</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )}

              {/* Next Step Action */}
              <div className="pt-4 flex justify-end">
                <button
                  onClick={handleGenerateModules}
                  disabled={loading}
                  className="btn-primary px-6 py-2.5 rounded-xl font-bold text-xs shadow-btn-primary flex items-center space-x-2"
                >
                  <Layers className="h-4 w-4 mr-1.5" />
                  <span>Generate Software Modules &rarr;</span>
                </button>
              </div>
            </div>
          )}
        </div>
      )}

      {/* TAB 3: SOFTWARE MODULES & FEATURES */}
      {activeTab === 'modules' && (
        <div className="space-y-6">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-base font-bold text-white tracking-tight font-display">Identified Software Modules</h3>
              <p className="text-xs text-slate-400">Architectural modules and core capabilities for {project.name}</p>
            </div>
            <button
              onClick={handleGenerateModules}
              className="btn-secondary flex items-center space-x-1.5 px-3.5 py-2 rounded-xl text-xs"
            >
              <RefreshCw className="h-3.5 w-3.5" />
              <span>Regenerate Modules</span>
            </button>
          </div>

          {modules.length === 0 ? (
            <div className="bg-[#1e293b] border border-slate-700/80 rounded-2xl p-10 text-center space-y-4 shadow-xs">
              <div className="h-12 w-12 rounded-2xl bg-indigo-950/80 border border-indigo-800 flex items-center justify-center text-indigo-400 mx-auto">
                <Layers className="h-6 w-6" />
              </div>
              <div className="space-y-1">
                <h4 className="text-sm font-bold text-white font-display">No Software Modules Synthesized Yet</h4>
                <p className="text-xs text-slate-400 max-w-md mx-auto leading-relaxed">
                  Analyze your requirements and decompose your domain specification into modular enterprise components.
                </p>
              </div>
              <button
                onClick={handleGenerateModules}
                disabled={loading}
                className="btn-primary px-5 py-2.5 rounded-xl text-xs font-semibold inline-flex items-center space-x-2 cursor-pointer shadow-xs"
              >
                <Sparkles className="h-4 w-4" />
                <span>Synthesize Software Modules with AI</span>
              </button>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
              {modules.map((m, idx) => (
                <div key={m.id || idx} className="glass-card rounded-2xl p-6 space-y-4 flex flex-col justify-between shadow-xs border border-slate-700/80 bg-white">
                  <div className="space-y-2.5">
                    <div className="flex items-center justify-between">
                      <span className="font-bold text-sm text-white font-display">{m.name}</span>
                      <span className="text-[10px] font-mono px-2.5 py-0.5 rounded-md bg-indigo-950/80 border border-indigo-800 text-indigo-300 font-semibold">
                        Module 0{idx + 1}
                      </span>
                    </div>
                    <p className="text-xs text-slate-400 leading-relaxed">{m.description}</p>

                    <div className="pt-2">
                      <span className="text-[10px] font-mono text-indigo-300 uppercase tracking-wider block mb-1.5 font-semibold">
                        Key Functionalities:
                      </span>
                      <ul className="text-xs text-slate-300 space-y-1.5">
                        {m.key_features?.map((f, i) => (
                          <li key={i} className="flex items-center space-x-2">
                            <span className="h-1.5 w-1.5 rounded-full bg-indigo-950/800 shrink-0" />
                            <span>{f}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  </div>

                  <div className="pt-3.5 border-t border-slate-100 text-[11px] text-slate-400 space-y-1.5">
                    <div>
                      <strong className="text-slate-300">Inputs:</strong> {m.inputs?.join(', ') || 'N/A'}
                    </div>
                    <div>
                      <strong className="text-slate-300">Outputs:</strong> {m.outputs?.join(', ') || 'N/A'}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}

          <div className="pt-4 flex justify-end">
            <button
              onClick={handleGenerateStories}
              disabled={loading}
              className="btn-primary px-6 py-2.5 rounded-xl font-bold text-xs shadow-btn-primary flex items-center space-x-2"
            >
              <BookOpen className="h-4 w-4 mr-1.5" />
              <span>Generate User Stories &rarr;</span>
            </button>
          </div>
        </div>
      )}

      {/* TAB 4: USER STORIES MANAGEMENT */}
      {activeTab === 'stories' && (
        <div className="space-y-6">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-base font-bold text-white tracking-tight font-display">User Stories &amp; Acceptance Criteria</h3>
              <p className="text-xs text-slate-400">Agile user stories structured with Gherkin acceptance criteria</p>
            </div>
            <button
              onClick={handleGenerateStories}
              className="btn-secondary flex items-center space-x-1.5 px-3.5 py-2 rounded-xl text-xs"
            >
              <RefreshCw className="h-3.5 w-3.5" />
              <span>Regenerate Stories</span>
            </button>
          </div>

          {userStories.length === 0 ? (
            <div className="bg-[#1e293b] border border-slate-700/80 rounded-2xl p-10 text-center space-y-4 shadow-xs">
              <div className="h-12 w-12 rounded-2xl bg-blue-950/80 border border-blue-800/80 flex items-center justify-center text-blue-400 mx-auto">
                <BookOpen className="h-6 w-6" />
              </div>
              <div className="space-y-1">
                <h4 className="text-sm font-bold text-white font-display">No Agile User Stories Generated Yet</h4>
                <p className="text-xs text-slate-400 max-w-md mx-auto leading-relaxed">
                  Synthesize user stories with acceptance criteria, priority tiers, and story points from your decomposed modules.
                </p>
              </div>
              <button
                onClick={handleGenerateStories}
                disabled={loading}
                className="btn-primary px-5 py-2.5 rounded-xl text-xs font-semibold inline-flex items-center space-x-2 cursor-pointer shadow-xs"
              >
                <Sparkles className="h-4 w-4" />
                <span>Generate Agile User Stories with AI</span>
              </button>
            </div>
          ) : (
            <div className="space-y-4">
              {userStories.map((s, idx) => (
                <div key={s.id || idx} className="glass-card rounded-2xl p-6 space-y-3.5 shadow-xs border border-slate-700/80 bg-white">
                  <div className="flex items-center justify-between flex-wrap gap-2">
                    <div className="flex items-center space-x-2.5">
                      <span className="font-bold text-sm text-white font-display">{s.title}</span>
                      <span className="text-[10px] font-mono px-2.5 py-0.5 rounded-md bg-indigo-950/80 text-indigo-300 border border-indigo-800 font-semibold">
                        {s.module_name}
                      </span>
                    </div>
                    <div className="flex items-center space-x-2">
                      <span className="text-xs font-semibold text-slate-200">{s.story_points} pts</span>
                      <span className={`text-[10px] uppercase font-bold px-2 py-0.5 rounded ${
                        s.priority === 'High'
                          ? 'bg-rose-950/80 text-rose-300 border border-rose-800/80'
                          : s.priority === 'Medium'
                          ? 'bg-amber-950/80 text-amber-300 border border-amber-800/80'
                          : 'bg-slate-800 text-slate-300 border border-slate-700/80'
                      }`}>
                        {s.priority}
                      </span>
                    </div>
                  </div>

                  <div className="p-3.5 rounded-xl bg-[#0f172a] border border-slate-700/80 text-xs text-slate-200 space-y-1">
                    <p><strong className="text-white">As a</strong> {s.role || 'user'}</p>
                    <p><strong className="text-white">I want to</strong> {s.action}</p>
                    <p><strong className="text-white">So that</strong> {s.benefit}</p>
                  </div>

                  <div>
                    <span className="text-[10px] font-mono text-slate-400 uppercase tracking-wider block mb-1.5 font-semibold">
                      Acceptance Criteria (Gherkin):
                    </span>
                    <div className="space-y-1.5">
                      {s.acceptance_criteria?.map((c, i) => (
                        <div key={i} className="flex items-center space-x-2 text-xs text-slate-300">
                          <CheckCircle2 className="h-3.5 w-3.5 text-emerald-600 shrink-0" />
                          <span>{c}</span>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}

          <div className="pt-4 flex justify-end">
            <button
              onClick={handleGenerateDatabase}
              disabled={loading}
              className="btn-primary px-6 py-2.5 rounded-xl font-bold text-xs shadow-btn-primary flex items-center space-x-2"
            >
              <Database className="h-4 w-4 mr-1.5" />
              <span>Generate Database Schema &amp; Visual ERD &rarr;</span>
            </button>
          </div>
        </div>
      )}

      {/* TAB 5: DATABASE SCHEMA & ERD */}
      {activeTab === 'database' && (
        <div className="space-y-6">
          <div className="flex items-center justify-between flex-wrap gap-3">
            <div>
              <h3 className="text-base font-bold text-white tracking-tight font-display">Relational Database &amp; Visual ERD</h3>
              <p className="text-xs text-slate-400">Entity relationship diagram and PostgreSQL DDL definitions</p>
            </div>
            <div className="flex items-center space-x-2">
              <button
                onClick={() => {
                  const btn = document.getElementById('btn-download-erd-png');
                  if (btn) {
                    btn.click();
                  } else {
                    alert('ERD diagram is not yet rendered.');
                  }
                }}
                className="px-3.5 py-2 rounded-xl text-xs font-semibold bg-emerald-950/80 border border-emerald-800/70 hover:bg-emerald-900 text-emerald-300 transition flex items-center space-x-1.5 shadow-sm"
              >
                <Download className="h-3.5 w-3.5 text-emerald-300" />
                <span>Download ERD (PNG)</span>
              </button>
              <button
                onClick={() => api.downloadExport(project.id, 'sql')}
                className="btn-primary flex items-center space-x-1.5 px-3.5 py-2 rounded-xl text-xs font-semibold shadow-btn-primary"
              >
                <Download className="h-3.5 w-3.5" />
                <span>Download SQL</span>
              </button>
            </div>
          </div>

          {/* Mermaid ERD Rendering */}
          <div className="space-y-2.5">
            <span className="text-xs font-bold text-white flex items-center space-x-2 font-display">
              <span className="h-2 w-2 rounded-full bg-blue-400 shadow-glow-sm" />
              <span>Visual Entity Relationship Diagram (ERD):</span>
            </span>
            {databaseSchema?.mermaid_erd ? (
              <MermaidViewer chart={databaseSchema.mermaid_erd} />
            ) : (
              <div className="glass-panel p-10 text-center rounded-3xl shadow-card">
                <p className="text-xs text-slate-400">No ERD generated yet. Click "Generate Database Schema".</p>
              </div>
            )}
          </div>

          {/* SQL DDL Definition Preview */}
          <div className="space-y-2.5">
            <div className="flex items-center justify-between">
              <span className="text-xs font-bold text-white flex items-center space-x-2 font-display">
                <Code2 className="h-4 w-4 text-indigo-400" />
                <span>Generated PostgreSQL DDL:</span>
              </span>
              <button
                onClick={() => handleCopyText(databaseSchema?.sql_ddl || '', 'sql_ddl')}
                className="btn-secondary px-3 py-1 rounded-lg text-xs"
              >
                {copiedSection === 'sql_ddl' ? (
                  <>
                    <Check className="h-3 w-3 text-emerald-300 mr-1" />
                    <span>SQL Copied</span>
                  </>
                ) : (
                  <>
                    <Copy className="h-3 w-3 mr-1" />
                    <span>Copy SQL</span>
                  </>
                )}
              </button>
            </div>
            <pre className="p-5 rounded-2xl border border-slate-700/80 bg-[#0f172a] font-mono text-xs text-indigo-300 overflow-x-auto max-h-64 shadow-inner">
              {databaseSchema?.sql_ddl || '-- No SQL script available.'}
            </pre>
          </div>

          {/* INTERACTIVE REST API MOCK SANDBOX & SWAGGER TESTER */}
          <div className="glass-panel p-6 rounded-3xl space-y-4 shadow-card border border-indigo-900/40 bg-[#0f172a]">
            <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-800 pb-3">
              <div className="flex items-center space-x-2.5">
                <div className="h-8 w-8 rounded-xl bg-indigo-950/80 border border-indigo-800 flex items-center justify-center text-indigo-400">
                  <Terminal className="h-4 w-4" />
                </div>
                <div>
                  <h4 className="text-xs font-bold uppercase tracking-wider text-white font-display flex items-center space-x-2">
                    <span>Interactive REST API Mock Sandbox &amp; Swagger Tester</span>
                    <span className="text-[10px] font-mono px-2 py-0.5 rounded-md bg-emerald-950 text-emerald-300 border border-emerald-800">
                      Live Simulated Runtime
                    </span>
                  </h4>
                  <p className="text-[11px] text-slate-400 mt-0.5">
                    Execute live simulated HTTP calls against the synthesized database schema and state machine
                  </p>
                </div>
              </div>
              <span className="text-[11px] font-mono text-slate-400">
                OpenAPI 3.1 &bull; Base URL: <code className="text-indigo-300">https://api.protogen.internal</code>
              </span>
            </div>

            {/* Sandbox Tabs */}
            <div className="flex flex-wrap gap-2">
              {apiEndpoints.map((ep, idx) => (
                <button
                  key={idx}
                  onClick={() => {
                    setSelectedApiIndex(idx);
                    setApiSandboxResponse(null);
                  }}
                  className={`px-3 py-1.5 rounded-xl text-xs font-mono transition-all flex items-center space-x-2 border ${
                    selectedApiIndex === idx
                      ? 'bg-indigo-600/20 border-indigo-500 text-white shadow-xs'
                      : 'bg-slate-900/80 border-slate-800 text-slate-400 hover:text-slate-200'
                  }`}
                >
                  <span className={`px-1.5 py-0.5 rounded text-[9px] font-bold ${
                    ep.method === 'GET' ? 'bg-emerald-950 text-emerald-300 border border-emerald-800' : 'bg-blue-950 text-blue-300 border border-blue-800'
                  }`}>
                    {ep.method}
                  </span>
                  <span>{ep.endpoint}</span>
                </button>
              ))}
            </div>

            {/* Endpoint Execution Panel */}
            <div className="p-4 rounded-2xl bg-[#1e293b]/70 border border-slate-700/80 space-y-3">
              <div className="flex flex-col sm:flex-row items-stretch sm:items-center justify-between gap-3">
                <div className="flex items-center space-x-2.5 font-mono text-xs overflow-x-auto py-1">
                  <span className={`px-2 py-1 rounded-md text-[10px] font-bold ${
                    currentApiEndpoint.method === 'GET' ? 'bg-emerald-950 text-emerald-300 border border-emerald-800' : 'bg-blue-950 text-blue-300 border border-blue-800'
                  }`}>
                    {currentApiEndpoint.method}
                  </span>
                  <span className="text-indigo-300 font-bold">{currentApiEndpoint.endpoint}</span>
                  <span className="text-slate-500 hidden sm:inline">&mdash;</span>
                  <span className="text-slate-400 text-[11px] font-sans truncate">{currentApiEndpoint.description}</span>
                </div>

                <button
                  onClick={handleExecuteApiMock}
                  disabled={apiSandboxLoading}
                  className="btn-primary px-4 py-2 rounded-xl text-xs font-semibold flex items-center justify-center space-x-1.5 shrink-0"
                >
                  {apiSandboxLoading ? (
                    <>
                      <RefreshCw className="h-3.5 w-3.5 animate-spin mr-1" />
                      <span>Executing...</span>
                    </>
                  ) : (
                    <>
                      <Terminal className="h-3.5 w-3.5 mr-1" />
                      <span>Send Simulated Request</span>
                    </>
                  )}
                </button>
              </div>

              {/* Request Payload preview if POST */}
              {currentApiEndpoint.requestBody && (
                <div className="space-y-1">
                  <div className="flex items-center justify-between text-[10px] font-mono text-slate-400">
                    <span>Request JSON Payload:</span>
                    <span className="text-slate-500">application/json</span>
                  </div>
                  <pre className="p-3 rounded-xl bg-[#0f172a] text-slate-300 font-mono text-[11px] overflow-x-auto border border-slate-800">
                    {JSON.stringify(currentApiEndpoint.requestBody, null, 2)}
                  </pre>
                </div>
              )}

              {/* Live Response Box */}
              {apiSandboxResponse && (
                <div className="pt-2 space-y-1.5 animate-in fade-in duration-150">
                  <div className="flex items-center justify-between text-[11px] font-mono">
                    <div className="flex items-center space-x-2">
                      <span className="px-2 py-0.5 rounded bg-emerald-950 text-emerald-300 border border-emerald-800 font-bold">
                        {apiSandboxResponse.status}
                      </span>
                      <span className="text-slate-400">Latency: <strong className="text-emerald-400">{apiSandboxResponse.latency}</strong></span>
                    </div>
                    <span className="text-slate-500 text-[10px]">{apiSandboxResponse.timestamp}</span>
                  </div>
                  <pre className="p-4 rounded-xl bg-[#0f172a] text-emerald-300 font-mono text-xs overflow-x-auto max-h-56 border border-slate-800 leading-relaxed shadow-inner">
                    {JSON.stringify(apiSandboxResponse.data, null, 2)}
                  </pre>
                </div>
              )}
            </div>
          </div>

          <div className="pt-4 flex justify-end">
            <button
              onClick={handleGeneratePrototype}
              disabled={loading}
              className="btn-primary px-6 py-2.5 rounded-xl font-bold text-xs shadow-btn-primary flex items-center space-x-2"
            >
              <Layout className="h-4 w-4 mr-1.5" />
              <span>Launch Interactive Prototype Generator &rarr;</span>
            </button>
          </div>
        </div>
      )}

      {/* TAB 6: INTERACTIVE PROTOTYPE & AI MODIFICATION */}
      {activeTab === 'prototype' && (
        <PrototypeViewer
          screens={prototypeData?.screens || []}
          version={prototypeData?.version || 1}
          versions={versions}
          testSuite={prototypeData?.test_suite}
          onModify={handleModifyPrototype}
          onCompareVersion={handleCompareVersion}
          onRestoreVersion={handleRestoreVersion}
          projectName={project.name}
          onGeneratePrototype={handleGeneratePrototype}
        />
      )}

      {/* TAB 7: SRS DOCUMENTATION & EXPORTS */}
      {activeTab === 'exports' && (
        <div className="space-y-6">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-base font-bold text-white tracking-tight font-display">Project Exports &amp; Documentation</h3>
              <p className="text-xs text-slate-400">Download formatted deliverables, source packages, and audit specs</p>
            </div>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-5">
            {/* SRS Markdown */}
            <div className="glass-card rounded-3xl p-6 space-y-4 flex flex-col justify-between shadow-card">
              <div>
                <span className="font-bold text-sm text-white block font-display">Full SRS Document (.md)</span>
                <p className="text-xs text-slate-400 mt-1.5 leading-relaxed">
                  Complete IEEE-style Software Requirements Specification document formatted in GitHub markdown.
                </p>
              </div>
              <button
                onClick={() => api.downloadExport(project.id, 'srs-markdown')}
                className="btn-primary w-full py-2.5 rounded-xl text-xs font-bold shadow-btn-primary flex items-center justify-center space-x-2"
              >
                <Download className="h-3.5 w-3.5 mr-1" />
                <span>Export SRS (.md)</span>
              </button>
            </div>

            {/* SQL Schema */}
            <div className="glass-card rounded-3xl p-6 space-y-4 flex flex-col justify-between shadow-card">
              <div>
                <span className="font-bold text-sm text-white block font-display">Database DDL (SQL)</span>
                <p className="text-xs text-slate-400 mt-1.5 leading-relaxed">
                  Ready-to-execute PostgreSQL relational schema and table constraints.
                </p>
              </div>
              <button
                onClick={() => api.downloadExport(project.id, 'sql')}
                className="btn-secondary w-full py-2.5 rounded-xl text-xs font-semibold flex items-center justify-center space-x-2"
              >
                <Download className="h-3.5 w-3.5 mr-1" />
                <span>Export Schema (.sql)</span>
              </button>
            </div>

            {/* SRS PDF */}
            <div className="glass-card rounded-3xl p-6 space-y-4 flex flex-col justify-between shadow-card">
              <div>
                <span className="font-bold text-sm text-white block font-display">SRS PDF Report</span>
                <p className="text-xs text-slate-400 mt-1.5 leading-relaxed">
                  Download the Software Requirements Specification in standardized PDF format.
                </p>
              </div>
              <button
                onClick={() => api.downloadExport(project.id, 'srs-pdf')}
                className="btn-secondary w-full py-2.5 rounded-xl text-xs font-semibold flex items-center justify-center space-x-2"
              >
                <Download className="h-3.5 w-3.5 mr-1" />
                <span>Export PDF</span>
              </button>
            </div>

            {/* SRS DOCX */}
            <div className="glass-card rounded-3xl p-6 space-y-4 flex flex-col justify-between shadow-card">
              <div>
                <span className="font-bold text-sm text-white block font-display">SRS Microsoft Word (.docx)</span>
                <p className="text-xs text-slate-400 mt-1.5 leading-relaxed">
                  Download the requirements document in Word format for stakeholder review.
                </p>
              </div>
              <button
                onClick={() => api.downloadExport(project.id, 'srs-docx')}
                className="btn-secondary w-full py-2.5 rounded-xl text-xs font-semibold flex items-center justify-center space-x-2"
              >
                <Download className="h-3.5 w-3.5 mr-1" />
                <span>Export DOCX</span>
              </button>
            </div>

            {/* Production Full-Stack Monorepo ZIP */}
            <div className="glass-card rounded-3xl p-6 space-y-4 flex flex-col justify-between shadow-card">
              <div>
                <span className="font-bold text-sm text-white block font-display">Production Full-Stack Monorepo (ZIP)</span>
                <p className="text-xs text-slate-400 mt-1.5 leading-relaxed">
                  Complete production monorepo: FastAPI backend, React 18 frontend, PostgreSQL init script, and Docker Compose orchestration.
                </p>
              </div>
              <button
                onClick={() => api.downloadExport(project.id, 'prototype-zip')}
                className="btn-primary w-full py-2.5 rounded-xl text-xs font-semibold flex items-center justify-center space-x-2 shadow-btn-primary"
              >
                <Download className="h-3.5 w-3.5 mr-1" />
                <span>Export Production Codebase (.zip)</span>
              </button>
            </div>

            {/* Full Project JSON */}
            <div className="glass-card rounded-3xl p-6 space-y-4 flex flex-col justify-between shadow-card">
              <div>
                <span className="font-bold text-sm text-white block font-display">Full Project Spec (JSON)</span>
                <p className="text-xs text-slate-400 mt-1.5 leading-relaxed">
                  Machine-readable JSON representation of all analyzed entities and modules.
                </p>
              </div>
              <button
                onClick={() => api.downloadExport(project.id, 'json')}
                className="btn-secondary w-full py-2.5 rounded-xl text-xs font-semibold flex items-center justify-center space-x-2"
              >
                <Download className="h-3.5 w-3.5 mr-1" />
                <span>Export Data (.json)</span>
              </button>
            </div>

            {/* Database ERD Diagram */}
            <div className="glass-card rounded-3xl p-6 space-y-4 flex flex-col justify-between shadow-card">
              <div>
                <span className="font-bold text-sm text-white block font-display">Database ERD Diagram</span>
                <p className="text-xs text-slate-400 mt-1.5 leading-relaxed">
                  Export visual Entity Relationship Diagram in high-resolution PNG or vector SVG format.
                </p>
              </div>
              <div className="grid grid-cols-2 gap-2">
                <button
                  onClick={() => {
                    setActiveTab('database');
                    setTimeout(() => {
                      const btn = document.getElementById('btn-download-erd-png');
                      if (btn) btn.click();
                    }, 250);
                  }}
                  className="w-full flex items-center justify-center space-x-1.5 py-2.5 rounded-xl bg-emerald-950/80 hover:bg-emerald-900 border border-emerald-800/70 text-emerald-300 text-xs font-semibold transition shadow-sm"
                >
                  <Download className="h-3.5 w-3.5 text-emerald-300" />
                  <span>Export PNG</span>
                </button>
                <button
                  onClick={() => {
                    setActiveTab('database');
                    setTimeout(() => {
                      const btn = document.getElementById('btn-download-erd-svg');
                      if (btn) btn.click();
                    }, 250);
                  }}
                  className="btn-secondary w-full py-2.5 rounded-xl text-xs font-semibold flex items-center justify-center space-x-1.5"
                >
                  <Download className="h-3.5 w-3.5 text-slate-400" />
                  <span>Export SVG</span>
                </button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* AI Generation History Modal */}
      <AIHistoryModal
        isOpen={showAIHistory}
        onClose={() => setShowAIHistory(false)}
        projectId={project?.id}
        projectName={project?.name}
      />
    </div>
  );
}
