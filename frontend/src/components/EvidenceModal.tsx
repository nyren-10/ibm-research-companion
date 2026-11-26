import React from 'react';
import { X, AlertTriangle, ArrowRight, ExternalLink } from 'lucide-react';
import { Contradiction, Paper, Claim } from '../types';

interface EvidenceModalProps {
  contradiction: Contradiction | null;
  papers: Paper[];
  claims: Claim[];
  onClose: () => void;
  onOpenPaper: (paper: Paper) => void;
}

export const EvidenceModal: React.FC<EvidenceModalProps> = ({
  contradiction,
  papers,
  claims,
  onClose,
  onOpenPaper
}) => {
  if (!contradiction) return null;

  const claimA = claims.find(c => c.id === contradiction.claim_a_id);
  const claimB = claims.find(c => c.id === contradiction.claim_b_id);

  const paperA = papers.find(p => p.id === (claimA?.paper_id || contradiction.supporting_paper_ids[0]));
  const paperB = papers.find(p => p.id === (claimB?.paper_id || contradiction.supporting_paper_ids[1]));

  return (
    <div className="fixed inset-0 z-50 bg-black/40 backdrop-blur-sm flex items-center justify-center p-4 animate-in fade-in duration-150">
      <div className="bg-white rounded-lg shadow-2xl max-w-3xl w-full border border-[#cbd5e1] overflow-hidden flex flex-col max-h-[90vh]">
        {/* Header */}
        <div className="px-5 py-3.5 bg-[#fff1f2] border-b border-[#fecdd3] flex items-center justify-between">
          <div className="flex items-center space-x-2 text-[#be123c]">
            <AlertTriangle className="w-5 h-5 shrink-0" />
            <div>
              <h3 className="font-semibold text-sm">
                Empirical Contradiction Analysis: {contradiction.shared_dataset} ({contradiction.shared_metric})
              </h3>
              <div className="text-[11px] font-mono text-[#9f1239]">
                Conflict Type: <strong className="uppercase">{contradiction.conflict_type}</strong> • NLI Label: <strong className="uppercase">{contradiction.nli_label}</strong>
              </div>
            </div>
          </div>
          <button
            onClick={onClose}
            className="p-1 rounded hover:bg-[#ffe4e6] text-[#be123c] transition-colors"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Modal Body: Side-by-Side Studies */}
        <div className="p-5 overflow-y-auto space-y-4">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {/* Study A */}
            <div className="p-3.5 rounded border border-[#e2e8f0] bg-[#f8fafc] flex flex-col justify-between">
              <div>
                <div className="flex items-center justify-between mb-1.5">
                  <span className="font-mono text-[11px] text-[#64748b]">STUDY A</span>
                  <span className={`text-[10px] font-mono font-semibold px-2 py-0.5 rounded uppercase ${
                    claimA?.direction === 'improves'
                      ? 'bg-[#dcfce7] text-[#15803d]'
                      : 'bg-[#ffe4e6] text-[#be123c]'
                  }`}>
                    {claimA?.direction || 'Reported Result'}
                  </span>
                </div>
                <h4 className="font-semibold text-xs text-[#0f172a] mb-2 leading-snug">
                  {paperA?.title || 'Primary Study'}
                </h4>
                <div className="text-[11px] text-[#64748b] mb-2">
                  {paperA?.authors?.slice(0, 3).join(', ')} ({paperA?.year || 'Recent'})
                </div>
                <div className="p-2.5 bg-white rounded border border-[#e2e8f0] text-xs text-[#334155] italic mb-2">
                  "{claimA?.evidence_snippet || claimA?.text || 'Evidence snippet'}"
                </div>
                {claimA?.value !== null && claimA?.value !== undefined && (
                  <div className="text-xs font-mono font-medium text-[#0f172a]">
                    Reported {claimA.metric}: <span className="font-bold text-[#1d4ed8]">{claimA.value}%</span>
                  </div>
                )}
              </div>
              {paperA && (
                <button
                  onClick={() => onOpenPaper(paperA)}
                  className="mt-3 text-[11px] font-mono text-[#1d4ed8] hover:underline flex items-center space-x-1"
                >
                  <span>Inspect Full Source Paper</span>
                  <ArrowRight className="w-3 h-3" />
                </button>
              )}
            </div>

            {/* Study B */}
            <div className="p-3.5 rounded border border-[#e2e8f0] bg-[#f8fafc] flex flex-col justify-between">
              <div>
                <div className="flex items-center justify-between mb-1.5">
                  <span className="font-mono text-[11px] text-[#64748b]">STUDY B</span>
                  <span className={`text-[10px] font-mono font-semibold px-2 py-0.5 rounded uppercase ${
                    claimB?.direction === 'improves'
                      ? 'bg-[#dcfce7] text-[#15803d]'
                      : 'bg-[#ffe4e6] text-[#be123c]'
                  }`}>
                    {claimB?.direction || 'Comparative Result'}
                  </span>
                </div>
                <h4 className="font-semibold text-xs text-[#0f172a] mb-2 leading-snug">
                  {paperB?.title || 'Contrasting Study'}
                </h4>
                <div className="text-[11px] text-[#64748b] mb-2">
                  {paperB?.authors?.slice(0, 3).join(', ')} ({paperB?.year || 'Recent'})
                </div>
                <div className="p-2.5 bg-white rounded border border-[#e2e8f0] text-xs text-[#334155] italic mb-2">
                  "{claimB?.evidence_snippet || claimB?.text || 'Evidence snippet'}"
                </div>
                {claimB?.value !== null && claimB?.value !== undefined && (
                  <div className="text-xs font-mono font-medium text-[#0f172a]">
                    Reported {claimB.metric}: <span className="font-bold text-[#be123c]">{claimB.value}%</span>
                  </div>
                )}
              </div>
              {paperB && (
                <button
                  onClick={() => onOpenPaper(paperB)}
                  className="mt-3 text-[11px] font-mono text-[#1d4ed8] hover:underline flex items-center space-x-1"
                >
                  <span>Inspect Full Source Paper</span>
                  <ArrowRight className="w-3 h-3" />
                </button>
              )}
            </div>
          </div>

          {/* Synthesis / Rationale */}
          <div className="p-3.5 bg-[#fffbeb] border border-[#fef3c7] rounded text-xs text-[#92400e]">
            <div className="font-semibold uppercase tracking-wider font-mono text-[11px] mb-1">
              Empirical Divergence Rationale
            </div>
            <p className="leading-relaxed">
              {contradiction.rationale}
            </p>
          </div>
        </div>

        {/* Footer */}
        <div className="px-5 py-3 bg-[#f8fafc] border-t border-[#e2e8f0] flex justify-end">
          <button
            onClick={onClose}
            className="px-4 py-1.5 bg-[#0f172a] text-white rounded text-xs font-medium hover:bg-[#334155] transition-colors"
          >
            Dismiss Analysis
          </button>
        </div>
      </div>
    </div>
  );
};
