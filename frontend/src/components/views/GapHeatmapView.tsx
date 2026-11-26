import React, { useState } from 'react';
import { Gap, Paper, Claim } from '../../types';
import { Sparkles, BookOpen, ArrowRight } from 'lucide-react';

interface GapHeatmapViewProps {
  gaps: Gap[];
  papers: Paper[];
  claims: Claim[];
  onSelectPaper: (paper: Paper) => void;
}

export const GapHeatmapView: React.FC<GapHeatmapViewProps> = ({
  gaps,
  papers,
  claims,
  onSelectPaper
}) => {
  const [selectedGap, setSelectedGap] = useState<Gap | null>(gaps[0] || null);

  // Derive unique methods and tasks
  const methods = Array.from(new Set(claims.map(c => c.method || 'General Method'))).slice(0, 6);
  const tasks = Array.from(new Set(claims.map(c => c.task || c.dataset || 'General Task'))).slice(0, 6);

  // If sparse, ensure at least fallback methods/tasks from gaps
  if (methods.length < 3) {
    gaps.forEach(g => {
      if (!methods.includes(g.method)) methods.push(g.method);
    });
  }
  if (tasks.length < 3) {
    gaps.forEach(g => {
      if (!tasks.includes(g.untested_target)) tasks.push(g.untested_target);
    });
  }

  // Build matrix lookup
  const cellCounts: Record<string, number> = {};
  claims.forEach(c => {
    const m = c.method || 'General Method';
    const t = c.task || c.dataset || 'General Task';
    const key = `${m}:::${t}`;
    cellCounts[key] = (cellCounts[key] || 0) + 1;
  });

  return (
    <div className="space-y-5">
      {/* Overview */}
      <div className="flex items-center justify-between pb-2 border-b border-[#e2e8f0]">
        <div>
          <h2 className="text-sm font-semibold text-[#0f172a] uppercase font-mono tracking-wider flex items-center space-x-2">
            <span>Method × Task Empirical Matrix & Gap Heatmap</span>
          </h2>
          <p className="text-xs text-[#64748b]">
            Empty cells surrounded by dense experimental literature represent high-value unexploited research gaps.
          </p>
        </div>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-5">
        {/* Heatmap Matrix Table */}
        <div className="lg:col-span-2 bg-white rounded border border-[#e2e8f0] p-4 overflow-x-auto">
          <table className="w-full text-xs border-collapse">
            <thead>
              <tr>
                <th className="p-2 border-b border-r border-[#e2e8f0] bg-[#f8fafc] text-left font-mono font-medium text-[#64748b]">
                  METHOD \ TASK
                </th>
                {tasks.map(t => (
                  <th key={t} className="p-2 border-b border-[#e2e8f0] bg-[#f8fafc] text-center font-mono font-medium text-[#475569] max-w-[100px] truncate">
                    {t}
                  </th>
                ))}
              </tr>
            </thead>
            <tbody>
              {methods.map(m => (
                <tr key={m}>
                  <td className="p-2.5 border-b border-r border-[#e2e8f0] font-mono font-medium text-[#0f172a] bg-[#fcfbf9] max-w-[140px] truncate">
                    {m}
                  </td>
                  {tasks.map(t => {
                    const key = `${m}:::${t}`;
                    const count = cellCounts[key] || 0;
                    const matchingGap = gaps.find(g => g.method === m && g.untested_target === t);
                    const isSelected = selectedGap?.id === matchingGap?.id;

                    if (matchingGap) {
                      return (
                        <td
                          key={t}
                          onClick={() => setSelectedGap(matchingGap)}
                          className={`p-2.5 border-b border-[#e2e8f0] text-center cursor-pointer transition-all ${
                            isSelected
                              ? 'bg-[#fef3c7] ring-2 ring-[#b45309]'
                              : 'bg-[#fffbeb] hover:bg-[#fef3c7]'
                          }`}
                          title={`Research Gap: Score ${(matchingGap.gap_score * 100).toFixed(0)}%`}
                        >
                          <div className="flex flex-col items-center justify-center space-y-0.5">
                            <Sparkles className="w-3.5 h-3.5 text-[#b45309]" />
                            <span className="text-[10px] font-mono font-bold text-[#92400e]">
                              GAP {(matchingGap.gap_score * 100).toFixed(0)}%
                            </span>
                          </div>
                        </td>
                      );
                    }

                    return (
                      <td
                        key={t}
                        className={`p-2.5 border-b border-[#e2e8f0] text-center font-mono ${
                          count > 0 ? 'bg-[#eff6ff] text-[#1d4ed8] font-bold' : 'text-[#cbd5e1]'
                        }`}
                      >
                        {count > 0 ? count : '—'}
                      </td>
                    );
                  })}
                </tr>
              ))}
            </tbody>
          </table>
          <div className="flex items-center space-x-4 mt-3 text-[11px] font-mono text-[#64748b]">
            <span className="flex items-center space-x-1.5">
              <span className="w-3 h-3 bg-[#eff6ff] border border-[#bfdbfe] rounded-sm" />
              <span>Tested Benchmark Cell</span>
            </span>
            <span className="flex items-center space-x-1.5">
              <span className="w-3 h-3 bg-[#fffbeb] border border-[#fef3c7] rounded-sm" />
              <span className="text-[#92400e] font-semibold">Identified Research Gap</span>
            </span>
          </div>
        </div>

        {/* Selected Gap Inspector */}
        <div className="bg-white rounded border border-[#e2e8f0] p-4 flex flex-col justify-between">
          {selectedGap ? (
            <div>
              <div className="flex items-center space-x-2 text-[#b45309] font-mono text-xs font-semibold uppercase tracking-wider mb-2">
                <Sparkles className="w-4 h-4" />
                <span>Gap Dossier: {selectedGap.id}</span>
              </div>
              <h3 className="font-semibold text-sm text-[#0f172a] mb-2">
                {selectedGap.method} untested on {selectedGap.untested_target}
              </h3>
              
              <div className="p-3 bg-[#f8fafc] rounded border border-[#e2e8f0] mb-3 text-xs space-y-2">
                <div className="flex justify-between font-mono">
                  <span className="text-[#64748b]">Opportunity Score:</span>
                  <span className="font-bold text-[#b45309]">{(selectedGap.gap_score * 100).toFixed(1)} / 100</span>
                </div>
                <div className="flex justify-between font-mono">
                  <span className="text-[#64748b]">Neighbor Evidence Citations:</span>
                  <span className="font-bold text-[#0f172a]">{selectedGap.neighbor_evidence_count} papers</span>
                </div>
              </div>

              <div className="text-xs text-[#334155] leading-relaxed mb-3">
                Method <strong>{selectedGap.method}</strong> has demonstrated strong performance across parallel tasks in the literature, while target domain <strong>{selectedGap.untested_target}</strong> is well-benchmarked, creating a high-conviction opportunity.
              </div>

              {/* Supporting Neighbor Papers */}
              <div>
                <h4 className="text-[11px] font-mono uppercase text-[#64748b] mb-1.5 font-medium">
                  Supporting Neighbor Literature ({selectedGap.supporting_paper_ids.length})
                </h4>
                <div className="space-y-1.5 max-h-[200px] overflow-y-auto">
                  {selectedGap.supporting_paper_ids.map(pid => {
                    const p = papers.find(x => x.id === pid);
                    return (
                      <div
                        key={pid}
                        onClick={() => p && onSelectPaper(p)}
                        className="p-2 rounded border border-[#e2e8f0] hover:border-[#1d4ed8] text-[11px] cursor-pointer hover:bg-[#f8fafc] transition-colors truncate"
                      >
                        <span className="font-mono text-[#1d4ed8] font-medium mr-1">{pid}:</span>
                        <span className="text-[#0f172a]">{p ? p.title : 'Literature Citation'}</span>
                      </div>
                    );
                  })}
                </div>
              </div>
            </div>
          ) : (
            <div className="text-xs text-[#94a3b8] italic text-center py-10">
              Select any gap cell from the matrix to inspect opportunity metrics.
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
