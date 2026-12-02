import React from 'react';
import { Layers, RefreshCw, Sparkles, BookOpen } from 'lucide-react';

export default function ModulesTab({
  projectName,
  modules,
  loading,
  onGenerateModules,
  onGenerateStories,
}) {
  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h3 className="text-base font-bold text-white tracking-tight font-display">Identified Software Modules</h3>
          <p className="text-xs text-slate-400">Architectural modules and core capabilities for {projectName}</p>
        </div>
        <button
          onClick={onGenerateModules}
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
            onClick={onGenerateModules}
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
            <div key={m.id || idx} className="glass-card rounded-2xl p-6 space-y-4 flex flex-col justify-between shadow-xs border border-slate-700/80 bg-[#1e293b]">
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
                        <span className="h-1.5 w-1.5 rounded-full bg-indigo-400 shrink-0" />
                        <span>{f}</span>
                      </li>
                    ))}
                  </ul>
                </div>
              </div>

              <div className="pt-3.5 border-t border-slate-700/70 text-[11px] text-slate-400 space-y-1.5">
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
          onClick={onGenerateStories}
          disabled={loading}
          className="btn-primary px-6 py-2.5 rounded-xl font-bold text-xs shadow-btn-primary flex items-center space-x-2"
        >
          <BookOpen className="h-4 w-4 mr-1.5" />
          <span>Generate User Stories &rarr;</span>
        </button>
      </div>
    </div>
  );
}
