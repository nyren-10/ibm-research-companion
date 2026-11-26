import React from 'react';
import { ShieldCheck, ShieldAlert, Cpu, Activity, RefreshCw } from 'lucide-react';
import { FirewallReport } from '../types';

interface HeaderProps {
  sessionId: string;
  query: string;
  firewall: FirewallReport;
  status: string;
  statusMessage: string;
  backendMode: string;
  graniteModel: string;
  onOpenFirewallLog: () => void;
}

export const Header: React.FC<HeaderProps> = ({
  sessionId,
  query,
  firewall,
  status,
  statusMessage,
  backendMode,
  graniteModel,
  onOpenFirewallLog
}) => {
  const isRunning = status === 'running';

  return (
    <header className="bg-white border-b border-[#e2e8f0] px-6 py-3.5 sticky top-0 z-30">
      <div className="flex items-center justify-between">
        {/* Brand & Editorial Title */}
        <div className="flex items-center space-x-3">
          <div className="w-8 h-8 rounded bg-[#1d4ed8] text-white flex items-center justify-center font-bold font-mono text-sm tracking-tighter">
            IBM
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <h1 className="font-semibold text-base text-[#0f172a] tracking-tight">
                Research Companion
              </h1>
              <span className="text-xs px-2 py-0.5 rounded bg-[#f1f5f9] text-[#475569] font-mono border border-[#e2e8f0]">
                Problem Statement #7
              </span>
            </div>
            <p className="text-xs text-[#64748b]">
              Live Literature Fusion • Zero-Hallucination Provenance Firewall
            </p>
          </div>
        </div>

        {/* Live Step Tracker & Provenance Shield */}
        <div className="flex items-center space-x-4">
          {/* Active Engine Badge */}
          <div className="hidden md:flex items-center space-x-1.5 px-2.5 py-1 rounded bg-[#f8fafc] border border-[#e2e8f0] text-xs">
            <Cpu className="w-3.5 h-3.5 text-[#1d4ed8]" />
            <span className="text-[#64748b]">Engine:</span>
            <span className="font-mono font-medium text-[#0f172a]">
              {backendMode === 'orchestrate' ? 'watsonx Orchestrate SaaS' : 'Direct Granite Fallback'}
            </span>
            <span className="text-[#94a3b8] font-mono">({graniteModel})</span>
          </div>

          {/* Citation Firewall Provenance Counter */}
          <button
            onClick={onOpenFirewallLog}
            className={`flex items-center space-x-2 px-3 py-1.5 rounded border text-xs font-mono transition-colors ${
              firewall.blocked_count > 0
                ? 'bg-[#fff1f2] border-[#fecdd3] text-[#be123c] hover:bg-[#ffe4e6]'
                : 'bg-[#f0fdf4] border-[#bbf7d0] text-[#15803d] hover:bg-[#dcfce7]'
            }`}
            title="Click to view provenance firewall audit trail"
          >
            {firewall.blocked_count > 0 ? (
              <ShieldAlert className="w-4 h-4 text-[#be123c]" />
            ) : (
              <ShieldCheck className="w-4 h-4 text-[#15803d]" />
            )}
            <span>
              <strong>{firewall.blocked_count}</strong> items blocked by provenance check
            </span>
          </button>

          {/* Current Session Indicator */}
          {sessionId && (
            <div className="text-right hidden lg:block">
              <div className="text-[11px] font-mono text-[#94a3b8]">SESSION</div>
              <div className="text-xs font-mono font-medium text-[#334155]">{sessionId}</div>
            </div>
          )}
        </div>
      </div>

      {/* Real-time Status Stream Bar */}
      {isRunning && (
        <div className="mt-2.5 pt-2 border-t border-[#f1f5f9] flex items-center space-x-2 text-xs text-[#1d4ed8] font-mono">
          <RefreshCw className="w-3.5 h-3.5 animate-spin text-[#1d4ed8]" />
          <span>{statusMessage}</span>
        </div>
      )}
    </header>
  );
};
