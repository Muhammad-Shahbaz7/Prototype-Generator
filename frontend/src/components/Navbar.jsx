import React from 'react';
import { 
  Layers, 
  ShieldCheck, 
  User, 
  LogIn, 
  LogOut, 
  Plus, 
  ChevronDown, 
  Code2, 
  FolderOpen
} from 'lucide-react';

export default function Navbar({ 
  currentUser, 
  currentProject, 
  projects, 
  onSelectProject, 
  onNewProject, 
  onOpenAuth, 
  onLogout,
  onOpenAdmin,
  onOpenProfile
}) {
  const isDeveloper = currentUser?.role === 'developer';
  const isAdmin = currentUser?.role === 'admin';

  return (
    <header className="border-b border-slate-800 bg-[#0f172a] text-white sticky top-0 z-40 transition-colors shadow-md">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between">
        {/* Brand Identity */}
        <div className="flex items-center space-x-3">
          <div className="h-9 w-9 rounded-xl bg-gradient-to-tr from-indigo-500 via-blue-500 to-cyan-400 flex items-center justify-center text-white shadow-md shadow-indigo-500/30">
            <Layers className="h-5 w-5" />
          </div>

          <div className="flex items-center space-x-2">
            <span className="font-display font-extrabold text-base tracking-tight text-white">
              ProtoGen
            </span>
            <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-indigo-950 text-indigo-300 font-bold border border-indigo-800/80 shadow-xs">
              Enterprise Studio
            </span>
          </div>
        </div>

        {/* Project Selector & Header CTAs */}
        <div className="flex items-center space-x-2 sm:space-x-3">
          {currentUser && projects && projects.length > 0 && (
            <div className="relative flex items-center">
              <div className="relative flex items-center bg-slate-800/90 border border-slate-700 hover:border-slate-600 rounded-xl px-3 py-1.5 transition-all shadow-xs group">
                <FolderOpen className="h-3.5 w-3.5 text-indigo-400 mr-2 shrink-0" />
                <select
                  value={currentProject?.id || ''}
                  onChange={(e) => {
                    const p = projects.find(proj => proj.id === Number(e.target.value));
                    if (p) onSelectProject(p);
                  }}
                  className="bg-transparent text-slate-200 text-xs font-semibold focus:outline-none cursor-pointer pr-6 appearance-none max-w-[170px] sm:max-w-[260px] truncate"
                >
                  {projects.map(p => (
                    <option key={p.id} value={p.id} className="bg-slate-900 text-slate-200">
                      {p.name}
                    </option>
                  ))}
                </select>
                <ChevronDown className="h-3 w-3 text-slate-400 absolute right-2.5 pointer-events-none group-hover:text-slate-200" />
              </div>
            </div>
          )}

          {/* Admin Console Pill */}
          {isAdmin && (
            <button
              onClick={onOpenAdmin}
              className="flex items-center space-x-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold border border-purple-700/60 bg-purple-950/70 text-purple-300 hover:bg-purple-900/80 transition shadow-xs cursor-pointer"
              title="Administrator Console"
            >
              <ShieldCheck className="h-3.5 w-3.5 text-purple-400" />
              <span className="hidden sm:inline">Admin Console</span>
            </button>
          )}

          {/* New Project CTA */}
          {currentUser && !isDeveloper && (
            <button
              onClick={onNewProject}
              className="btn-primary flex items-center space-x-1.5 px-3.5 py-1.5 rounded-xl text-xs font-semibold cursor-pointer"
            >
              <Plus className="h-3.5 w-3.5" />
              <span className="hidden sm:inline">New Project</span>
            </button>
          )}

          {/* Developer Review Badge */}
          {isDeveloper && (
            <div className="hidden sm:flex items-center space-x-1.5 px-2.5 py-1 rounded-xl bg-emerald-950/60 border border-emerald-800 text-emerald-300 text-xs font-semibold shadow-xs">
              <Code2 className="h-3.5 w-3.5 text-emerald-400" />
              <span>Reviewer Mode</span>
            </div>
          )}

          {/* User Account Profile & Logout */}
          {currentUser ? (
            <div className="flex items-center space-x-2 pl-2 border-l border-slate-700">
              <button
                type="button"
                onClick={onOpenProfile}
                title="Account Settings"
                className="flex items-center space-x-2 p-1 rounded-xl hover:bg-slate-800 transition cursor-pointer text-left group"
              >
                <div className="h-8 w-8 rounded-xl bg-gradient-to-br from-indigo-500 to-blue-600 flex items-center justify-center text-xs font-bold text-white shadow-sm shadow-indigo-500/20 group-hover:scale-105 transition">
                  {currentUser.full_name ? currentUser.full_name.charAt(0).toUpperCase() : 'U'}
                </div>
                <div className="hidden md:flex flex-col text-left">
                  <span className="text-xs font-semibold text-slate-200 group-hover:text-indigo-400 transition-colors truncate max-w-[130px]">
                    {currentUser.full_name || currentUser.email}
                  </span>
                  <span className="text-[10px] text-slate-400 capitalize font-medium">
                    {currentUser.role?.replace('_', ' ')}
                  </span>
                </div>
              </button>

              <button
                type="button"
                onClick={(e) => {
                  e.preventDefault();
                  e.stopPropagation();
                  onLogout();
                }}
                title="Sign Out"
                className="flex items-center space-x-1.5 px-2.5 py-1.5 rounded-xl border border-slate-700 bg-slate-800 hover:bg-rose-950 hover:border-rose-700 text-slate-300 hover:text-rose-300 font-semibold text-xs transition shadow-xs cursor-pointer"
              >
                <LogOut className="h-3.5 w-3.5" />
                <span className="hidden lg:inline">Sign Out</span>
              </button>
            </div>
          ) : (
            <button
              type="button"
              onClick={onOpenAuth}
              className="btn-primary flex items-center space-x-1.5 px-3.5 py-1.5 rounded-xl text-xs font-semibold cursor-pointer"
            >
              <LogIn className="h-3.5 w-3.5" />
              <span>Sign In</span>
            </button>
          )}
        </div>
      </div>
    </header>
  );
}
