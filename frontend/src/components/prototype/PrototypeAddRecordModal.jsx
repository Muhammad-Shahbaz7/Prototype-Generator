import React from 'react';
import { X } from 'lucide-react';

export default function PrototypeAddRecordModal({
  isOpen,
  onClose,
  activeScreen,
  formData,
  setFormData,
  onSubmit,
}) {
  if (!isOpen || !activeScreen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-slate-900/60 backdrop-blur-sm animate-in fade-in">
      <div className="relative w-full max-w-md rounded-2xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-800 p-6 shadow-modal">
        <div className="flex items-center justify-between pb-3 border-b border-slate-100 dark:border-slate-800">
          <h4 className="text-sm font-semibold text-slate-900 dark:text-white">Create New Entry</h4>
          <button
            onClick={onClose}
            className="p-1 rounded text-slate-400 hover:text-slate-700"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
        <form onSubmit={onSubmit} className="mt-4 space-y-3">
          {activeScreen.form_fields?.map((fld, i) => (
            <div key={i}>
              <label className="block text-xs font-medium text-slate-700 dark:text-slate-300 mb-1">
                {fld.label} {fld.required && '*'}
              </label>
              {fld.type === 'select' ? (
                <select
                  onChange={(e) => setFormData({ ...formData, [fld.name]: e.target.value })}
                  className="input-enterprise cursor-pointer"
                >
                  {fld.options?.map((opt) => (
                    <option key={opt} value={opt} className="bg-white dark:bg-slate-900 text-slate-900 dark:text-white">
                      {opt}
                    </option>
                  ))}
                </select>
              ) : fld.type === 'textarea' ? (
                <textarea
                  rows={2}
                  placeholder={fld.placeholder}
                  onChange={(e) => setFormData({ ...formData, [fld.name]: e.target.value })}
                  className="input-enterprise resize-none"
                />
              ) : (
                <input
                  type={fld.type || 'text'}
                  required={fld.required}
                  placeholder={fld.placeholder}
                  onChange={(e) => setFormData({ ...formData, [fld.name]: e.target.value })}
                  className="input-enterprise"
                />
              )}
            </div>
          ))}
          <div className="pt-3 flex justify-end space-x-2 border-t border-slate-100 dark:border-slate-800">
            <button
              type="button"
              onClick={onClose}
              className="px-3 py-1.5 rounded-lg text-xs font-medium text-slate-500 hover:text-slate-800"
            >
              Cancel
            </button>
            <button type="submit" className="btn-primary px-4 py-1.5 rounded-lg text-xs font-semibold shadow-sm">
              Save Entry
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
