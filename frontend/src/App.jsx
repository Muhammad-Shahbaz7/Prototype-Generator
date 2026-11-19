import React, { useState, useEffect } from 'react';
import Navbar from './components/Navbar';
import AuthModal from './components/AuthModal';
import ProjectModal from './components/ProjectModal';
import AdminModal from './components/AdminModal';
import ProfileModal from './components/ProfileModal';
import Workspace from './pages/Workspace';
import { api } from './services/api';
import {
  Layers,
  CheckCircle2,
  Lock,
  Mail,
  User,
  Plus,
  Code2,
  FolderOpen,
  Sparkles,
  ArrowRight,
  ShieldCheck
} from 'lucide-react';

export default function App() {
  const [currentUser, setCurrentUser] = useState(null);
  const [projects, setProjects] = useState([]);
  const [currentProject, setCurrentProject] = useState(null);
  const [isAuthOpen, setIsAuthOpen] = useState(false);
  const [isProjectOpen, setIsProjectOpen] = useState(false);
  const [isAdminOpen, setIsAdminOpen] = useState(false);
  const [isProfileOpen, setIsProfileOpen] = useState(false);
  const [adminExists, setAdminExists] = useState(false);
  const [authMode, setAuthMode] = useState('login');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [fullName, setFullName] = useState('');
  const [role, setRole] = useState('project_manager');
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState('');

  // Initial token verification & admin check
  useEffect(() => {
    document.documentElement.classList.add('dark');

    const verifyUser = async () => {
      if (api.token) {
        try {
          const user = await api.getMe();
          setCurrentUser(user);
          loadUserProjects();
        } catch (err) {
          api.setToken(null);
          setCurrentUser(null);
        }
      }
    };
    verifyUser();
    api.checkAdminExists()
      .then(res => {
        if (res && res.admin_exists) {
          setAdminExists(true);
          setRole('project_manager');
        }
      })
      .catch(() => {});
  }, []);

  const loadUserProjects = async () => {
    try {
      const projs = await api.getProjects('mine');
      setProjects(projs || []);
      if (projs && projs.length > 0) {
        setCurrentProject(projs[0]);
      } else {
        setCurrentProject(null);
      }
    } catch (err) {
      console.warn('Error loading user projects:', err);
    }
  };

  const handleLogin = async (e) => {
    if (e) e.preventDefault();
    setErrorMsg('');
    setLoading(true);
    try {
      const res = await api.login(email, password);
      setCurrentUser(res.user);
      await loadUserProjects();
    } catch (err) {
      setErrorMsg(err.message || 'Login failed. Please check your credentials.');
    } finally {
      setLoading(false);
    }
  };

  const handleRegister = async (e) => {
    if (e) e.preventDefault();
    setErrorMsg('');
    setLoading(true);
    try {
      const res = await api.register({
        email,
        password,
        full_name: fullName,
        role: role
      });
      setCurrentUser(res.user);
      await loadUserProjects();
    } catch (err) {
      setErrorMsg(err.message || 'Registration failed.');
    } finally {
      setLoading(false);
    }
  };

  const handleLogout = () => {
    api.logout();
    setCurrentUser(null);
    setCurrentProject(null);
    setProjects([]);
  };

  const handleCreateProject = async (projData) => {
    try {
      const newProj = await api.createProject(projData);
      setProjects([newProj, ...projects]);
      setCurrentProject(newProj);
      setIsProjectOpen(false);
    } catch (err) {
      alert(err.message || 'Error creating project');
    }
  };

  return (
    <div className="min-h-screen bg-[#0b0f19] text-slate-100 flex flex-col selection:bg-indigo-600/30 selection:text-white">
      <Navbar
        currentUser={currentUser}
        currentProject={currentProject}
        projects={projects}
        onSelectProject={(p) => setCurrentProject(p)}
        onNewProject={() => setIsProjectOpen(true)}
        onOpenAuth={() => setIsAuthOpen(true)}
        onLogout={handleLogout}
        onOpenAdmin={() => setIsAdminOpen(true)}
        onOpenProfile={() => setIsProfileOpen(true)}
      />

      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 py-6 sm:py-8">
        {currentUser ? (
          currentProject ? (
            <Workspace
              project={currentProject}
              currentUser={currentUser}
              onUpdateProject={(updated) => {
                setCurrentProject(updated);
                setProjects(projects.map(p => p.id === updated.id ? updated : p));
              }}
            />
          ) : (
            /* Logged in state with no projects */
            <div className="max-w-3xl mx-auto py-12 space-y-8 animate-in fade-in duration-200">
              <div className="text-center space-y-3">
                <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full border border-indigo-200 dark:border-indigo-800 bg-white dark:bg-slate-900 text-xs text-indigo-700 dark:text-indigo-300 font-semibold shadow-xs">
                  <User className="h-3.5 w-3.5 text-indigo-500" />
                  <span>
                    Signed in as <strong className="text-slate-900 dark:text-white">{currentUser.full_name || currentUser.email}</strong>
                  </span>
                </div>
                <h2 className="text-2xl sm:text-3xl font-display font-bold text-slate-900 dark:text-white tracking-tight">
                  Select or Initialize a Project
                </h2>
                <p className="text-xs sm:text-sm text-slate-500 dark:text-slate-400 max-w-md mx-auto leading-relaxed">
                  {currentUser.role === 'developer'
                    ? 'Inspect data schemas, visual ERDs, user stories, and interactive prototype previews.'
                    : 'Transform unstructured product requirements into architecture specs, user stories, and interactive prototypes.'}
                </p>
              </div>

              {currentUser.role === 'developer' ? (
                /* DEVELOPER ROLE DASHBOARD */
                <div className="glass-panel rounded-3xl p-6 sm:p-8 space-y-6">
                  <div className="flex items-start space-x-4">
                    <div className="h-12 w-12 rounded-2xl bg-gradient-to-br from-indigo-500 to-blue-600 flex items-center justify-center text-white shadow-md shadow-indigo-500/20 shrink-0">
                      <Code2 className="h-6 w-6" />
                    </div>
                    <div>
                      <h3 className="text-base font-bold text-slate-900 dark:text-white">Technical Review Workspace</h3>
                      <p className="text-xs text-slate-500 dark:text-slate-400 mt-1 leading-relaxed">
                        As a Technical Reviewer, you can inspect relational database schemas, review Agile user stories with acceptance criteria, and interact with the deployed prototype.
                      </p>
                    </div>
                  </div>

                  <div className="p-4 rounded-2xl bg-slate-50 dark:bg-slate-800/60 border border-slate-200 dark:border-slate-700 text-xs text-slate-600 dark:text-slate-300">
                    No active projects assigned yet. Initialize a sandbox project below to explore the data models, ERD diagram, and interactive prototype.
                  </div>

                  <button
                    onClick={() => handleCreateProject({
                      name: 'Fleet & Logistics Management',
                      category: 'Logistics & Fleet Operations',
                      description: 'Developer sandbox workspace with relational database schema and interactive prototype.'
                    })}
                    className="btn-primary px-6 py-2.5 rounded-xl text-xs font-semibold"
                  >
                    Initialize Sandbox Demo Project
                  </button>
                </div>
              ) : (
                /* PM / ADMIN PROJECT CREATION GRID */
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  <div 
                    onClick={() => setIsProjectOpen(true)}
                    className="glass-card-interactive rounded-3xl p-6 space-y-3.5 group"
                  >
                    <div className="h-12 w-12 rounded-2xl bg-indigo-50 dark:bg-indigo-950/40 border border-indigo-200 dark:border-indigo-800 flex items-center justify-center text-indigo-600 dark:text-indigo-400 group-hover:scale-105 group-hover:bg-indigo-600 group-hover:text-white transition shadow-xs">
                      <Plus className="h-6 w-6" />
                    </div>
                    <div>
                      <h3 className="text-sm font-bold text-slate-900 dark:text-white group-hover:text-indigo-600 transition-colors">
                        Create New Project
                      </h3>
                      <p className="text-xs text-slate-500 dark:text-slate-400 mt-1 leading-relaxed">
                        Start fresh with your own client specification and requirements.
                      </p>
                    </div>
                    <span className="text-xs font-semibold text-indigo-600 dark:text-indigo-400 inline-flex items-center space-x-1">
                      <span>Open Setup Form</span>
                      <span>&rarr;</span>
                    </span>
                  </div>

                  <div 
                    onClick={() => handleCreateProject({
                      name: 'Fleet Logistics & Freight Portal',
                      category: 'Logistics & Supply Chain',
                      description: 'Multi-tenant logistics management with vehicle GPS tracking and fleet dispatch.'
                    })}
                    className="glass-card-interactive rounded-3xl p-6 space-y-3.5 group"
                  >
                    <div className="h-12 w-12 rounded-2xl bg-blue-50 dark:bg-blue-950/40 border border-blue-200 dark:border-blue-800 flex items-center justify-center text-blue-600 dark:text-blue-400 group-hover:scale-105 group-hover:bg-blue-600 group-hover:text-white transition shadow-xs">
                      <FolderOpen className="h-6 w-6" />
                    </div>
                    <div>
                      <h3 className="text-sm font-bold text-slate-900 dark:text-white group-hover:text-blue-600 transition-colors">
                        Load Logistics Template
                      </h3>
                      <p className="text-xs text-slate-500 dark:text-slate-400 mt-1 leading-relaxed">
                        Quickly explore an enterprise freight logistics workspace.
                      </p>
                    </div>
                    <span className="text-xs font-semibold text-blue-600 dark:text-blue-400 inline-flex items-center space-x-1">
                      <span>Quick Initialize</span>
                      <span>&rarr;</span>
                    </span>
                  </div>
                </div>
              )}
            </div>
          )
        ) : (
          /* AUTH PORTAL */
          <div className="max-w-md mx-auto py-16 space-y-6 animate-in fade-in duration-200">
            <div className="text-center space-y-2">
              <div className="h-14 w-14 rounded-3xl bg-gradient-to-tr from-indigo-600 via-blue-600 to-cyan-400 flex items-center justify-center text-white mx-auto shadow-lg shadow-indigo-500/30">
                <Layers className="h-7 w-7" />
              </div>
              <h1 className="text-2xl font-display font-extrabold text-slate-900 dark:text-white tracking-tight">
                ProtoGen Platform
              </h1>
              <p className="text-xs text-slate-500 dark:text-slate-400">
                Enterprise Requirements-to-Prototype Engine
              </p>
            </div>

            <div className="glass-panel rounded-3xl p-6 sm:p-8 shadow-card space-y-5">
              {/* Tab Switcher */}
              <div className="grid grid-cols-2 p-1 rounded-xl bg-slate-100 dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-xs">
                <button
                  type="button"
                  onClick={() => { setAuthMode('login'); setErrorMsg(''); }}
                  className={`py-2 font-bold rounded-lg transition-all ${authMode === 'login' ? 'bg-white dark:bg-slate-700 text-slate-900 dark:text-white shadow-xs' : 'text-slate-500 hover:text-slate-900 dark:hover:text-white'}`}
                >
                  Sign In
                </button>
                <button
                  type="button"
                  onClick={() => { setAuthMode('register'); setErrorMsg(''); }}
                  className={`py-2 font-bold rounded-lg transition-all ${authMode === 'register' ? 'bg-white dark:bg-slate-700 text-slate-900 dark:text-white shadow-xs' : 'text-slate-500 hover:text-slate-900 dark:hover:text-white'}`}
                >
                  Create Account
                </button>
              </div>

              {errorMsg && (
                <div className="p-3 rounded-xl bg-rose-50 border border-rose-200 text-xs text-rose-700 font-medium">
                  {errorMsg}
                </div>
              )}

              <form onSubmit={authMode === 'login' ? handleLogin : handleRegister} className="space-y-4">
                {authMode === 'register' && (
                  <div>
                    <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1.5">Full Name</label>
                    <div className="relative">
                      <User className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
                      <input
                        type="text"
                        required
                        placeholder="Sarah Connor"
                        value={fullName}
                        onChange={(e) => setFullName(e.target.value)}
                        className="input-enterprise pl-9"
                      />
                    </div>
                  </div>
                )}

                <div>
                  <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1.5">Email Address</label>
                  <div className="relative">
                    <Mail className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
                    <input
                      type="email"
                      required
                      placeholder="name@company.com"
                      value={email}
                      onChange={(e) => setEmail(e.target.value)}
                      className="input-enterprise pl-9"
                    />
                  </div>
                </div>

                <div>
                  <label className="block text-xs font-semibold text-slate-700 dark:text-slate-300 mb-1.5">Password</label>
                  <div className="relative">
                    <Lock className="absolute left-3 top-2.5 h-4 w-4 text-slate-400" />
                    <input
                      type="password"
                      required
                      placeholder="••••••••"
                      value={password}
                      onChange={(e) => setPassword(e.target.value)}
                      className="input-enterprise pl-9"
                    />
                  </div>
                </div>

                {authMode === 'register' && (
                  <div>
                    <div className="flex items-center justify-between mb-1.5">
                      <label className="text-xs font-semibold text-slate-700 dark:text-slate-300">Account Role</label>
                      {adminExists && (
                        <span className="text-[10px] text-slate-500 font-mono">1 Admin Active</span>
                      )}
                    </div>
                    <div className="grid grid-cols-3 gap-2">
                      {[
                        { id: 'project_manager', label: 'PM' },
                        { id: 'developer', label: 'Developer' },
                        { id: 'admin', label: 'Admin', disabled: adminExists }
                      ].map((r) => (
                        <button
                          key={r.id}
                          type="button"
                          disabled={r.disabled}
                          onClick={() => {
                            if (!r.disabled) setRole(r.id);
                          }}
                          className={`p-2 rounded-xl text-xs font-semibold border text-center transition-all ${
                            r.disabled
                              ? 'border-slate-200 dark:border-slate-800 bg-slate-100 dark:bg-slate-900 text-slate-400 cursor-not-allowed'
                              : role === r.id
                              ? 'border-indigo-600 bg-indigo-50 dark:bg-indigo-900/40 text-indigo-700 dark:text-indigo-300 shadow-xs'
                              : 'border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 text-slate-600 dark:text-slate-300 hover:border-slate-300'
                          }`}
                        >
                          {r.label}
                        </button>
                      ))}
                    </div>
                  </div>
                )}

                <button
                  type="submit"
                  disabled={loading}
                  className="btn-primary w-full py-2.5 rounded-xl text-xs font-semibold shadow-md"
                >
                  {loading ? 'Authenticating...' : authMode === 'login' ? 'Sign In to Studio' : 'Create Account'}
                </button>
              </form>
            </div>
          </div>
        )}
      </main>

      <footer className="border-t border-slate-800 bg-[#0f172a] py-4 text-center text-xs text-slate-400 font-medium">
        <div className="max-w-7xl mx-auto px-4 flex flex-col sm:flex-row items-center justify-between gap-3">
          <div className="flex items-center space-x-2">
            <span className="h-2 w-2 rounded-full bg-emerald-500 animate-pulse" />
            <span className="text-slate-200 font-semibold">ProtoGen Cloud Enterprise</span>
          </div>
          <div>
            &copy; 2026 ProtoGen. Enterprise Requirements-to-Prototype Engine.
          </div>
        </div>
      </footer>

      {/* Modals */}
      <AdminModal
        isOpen={isAdminOpen}
        onClose={() => setIsAdminOpen(false)}
        onRefreshProjects={loadUserProjects}
      />

      <ProfileModal
        isOpen={isProfileOpen}
        onClose={() => setIsProfileOpen(false)}
        currentUser={currentUser}
        onLogout={() => {
          setIsProfileOpen(false);
          handleLogout();
        }}
        onProfileUpdated={(updated) => {
          setCurrentUser(updated);
        }}
      />

      <ProjectModal
        isOpen={isProjectOpen}
        onClose={() => setIsProjectOpen(false)}
        onCreate={handleCreateProject}
      />

      <AuthModal
        isOpen={isAuthOpen}
        onClose={() => setIsAuthOpen(false)}
        adminExists={adminExists}
        onAuthSuccess={(user) => {
          setCurrentUser(user);
          loadUserProjects();
        }}
      />
    </div>
  );
}
