import React from 'react';
import { AlertTriangle, RotateCcw } from 'lucide-react';

export default class ErrorBoundary extends React.Component {
  constructor(props) {
    super(props);
    this.state = { hasError: false, errorMessage: '' };
  }

  static getDerivedStateFromError(error) {
    return { hasError: true, errorMessage: error?.message || 'Unexpected rendering error' };
  }

  componentDidCatch(error, info) {
    console.error('Workspace ErrorBoundary caught error:', error, info);
  }

  render() {
    if (this.state.hasError) {
      return (
        <div className="min-h-[320px] flex items-center justify-center p-6">
          <div className="max-w-md w-full rounded-2xl bg-[#1e293b] border border-rose-800/70 p-6 text-center space-y-4 shadow-xl">
            <div className="h-12 w-12 rounded-2xl bg-rose-950 border border-rose-800 flex items-center justify-center text-rose-400 mx-auto">
              <AlertTriangle className="h-6 w-6" />
            </div>
            <div className="space-y-1">
              <h3 className="text-sm font-bold text-white">Workspace View Interrupted</h3>
              <p className="text-xs text-slate-400 leading-relaxed">
                {this.state.errorMessage}
              </p>
            </div>
            <button
              type="button"
              onClick={() => {
                this.setState({ hasError: false, errorMessage: '' });
                if (this.props.onReset) this.props.onReset();
              }}
              className="btn-primary inline-flex items-center space-x-1.5 px-4 py-2 rounded-xl text-xs font-semibold"
            >
              <RotateCcw className="h-3.5 w-3.5" />
              <span>Recover Workspace</span>
            </button>
          </div>
        </div>
      );
    }

    return this.props.children;
  }
}
