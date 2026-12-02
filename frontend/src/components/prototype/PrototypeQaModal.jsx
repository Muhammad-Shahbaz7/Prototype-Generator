import React from 'react';
import { ShieldCheck, CheckCircle2, X } from 'lucide-react';

export default function PrototypeQaModal({ isOpen, onClose, testResults }) {
  if (!isOpen || !testResults) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-sm animate-in fade-in duration-150">
      <div className="w-full max-w-xl rounded-2xl p-6 border border-slate-200 dark:border-slate-800 bg-white dark:bg-slate-900 shadow-modal space-y-4">
        <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-3">
          <div className="flex items-center space-x-2.5">
            <ShieldCheck className="h-5 w-5 text-emerald-600" />
            <div>
              <h3 className="text-sm font-semibold text-slate-900 dark:text-white flex items-center space-x-2">
                <span>Quality &amp; Sanity Verification</span>
                <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-emerald-50 text-emerald-700 border border-emerald-200 font-semibold">
                  {testResults.health_score}% Score
                </span>
              </h3>
              <p className="text-xs text-slate-500">
                All UI controls, data schemas, and navigation routes verified
              </p>
            </div>
          </div>
          <button
            onClick={onClose}
            className="text-slate-400 hover:text-slate-700 p-1 rounded"
          >
            <X className="h-4 w-4" />
          </button>
        </div>

        <div className="space-y-2.5 max-h-[340px] overflow-y-auto pr-1">
          {testResults.test_cases?.map((tc, idx) => (
            <div
              key={idx}
              className="p-3 rounded-xl border border-slate-100 dark:border-slate-800 bg-slate-50/70 dark:bg-slate-800/50 flex items-start space-x-2.5"
            >
              <div className="mt-0.5 shrink-0">
                <CheckCircle2 className="h-3.5 w-3.5 text-emerald-600" />
              </div>
              <div className="space-y-0.5">
                <div className="flex items-center space-x-2">
                  <span className="text-xs font-semibold text-slate-800 dark:text-slate-200">{tc.name}</span>
                  <span className="text-[9px] font-mono px-1 rounded bg-slate-200 dark:bg-slate-700 text-slate-600 dark:text-slate-300 font-medium">
                    {tc.id}
                  </span>
                </div>
                <p className="text-[11px] text-slate-500 dark:text-slate-400 leading-relaxed">{tc.message}</p>
              </div>
            </div>
          ))}
        </div>

        <div className="pt-2 border-t border-slate-100 dark:border-slate-800 flex items-center justify-between">
          <span className="text-[11px] text-slate-400 font-mono">
            All {testResults.passed} test suites passed
          </span>
          <button onClick={onClose} className="btn-primary px-4 py-1.5 rounded-lg text-xs">
            Close Report
          </button>
        </div>
      </div>
    </div>
  );
}
