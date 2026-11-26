import React from 'react';
import { X, ExternalLink, BookOpen, AlertTriangle, GitCommit, CheckCircle2 } from 'lucide-react';
import { Paper, Claim, Contradiction, Gap } from '../types';

interface SourceDrawerProps {
  paper: Paper | null;
  claims: Claim[];
  contradictions: Contradiction[];
  gaps: Gap[];
  onClose: () => void;
  onSelectClaim?: (claim: Claim) => void;
}

export const SourceDrawer: React.FC<SourceDrawerProps> = ({
  paper,
  claims,
  contradictions,
  gaps,
  onClose,
  onSelectClaim
}) => {
  if (!paper) return null;

  const paperClaims = claims.filter(c => c.paper_id === paper.id);
  const paperContradictions = contradictions.filter(c => c.supporting_paper_ids.includes(paper.id));
  const paperGaps = gaps.filter(g => g.supporting_paper_ids.includes(paper.id));

  return (
    <div className="fixed inset-y-0 right-0 w-full sm:w-[480px] bg-white border-l border-[#e2e8f0] shadow-xl z-50 flex flex-col h-full animate-in slide-in-from-right duration-200">
      {/* Drawer Header */}
      <div className="p-4 border-b border-[#e2e8f0] flex items-start justify-between bg-[#f8fafc]">
        <div>
          <span className="text-[11px] font-mono px-2 py-0.5 rounded bg-white border border-[#cbd5e1] text-[#475569] font-medium">
            {paper.id}
          </span>
          <h2 className="text-sm font-semibold text-[#0f172a] mt-2 leading-snug">
            {paper.title}
          </h2>
        </div>
        <button
          onClick={onClose}
          className="p-1 rounded hover:bg-[#e2e8f0] text-[#64748b] transition-colors"
        >
          <X className="w-5 h-5" />
        </button>
      </div>

      {/* Drawer Body */}
      <div className="flex-1 overflow-y-auto p-4 space-y-5 text-xs">
        {/* Metadata Grid */}
        <div className="grid grid-cols-2 gap-3 p-3 bg-[#f8fafc] rounded border border-[#e2e8f0]">
          <div>
            <div className="text-[#64748b] text-[11px] font-mono">AUTHORS</div>
            <div className="font-medium text-[#0f172a] line-clamp-2">
              {paper.authors.length > 0 ? paper.authors.join(', ') : 'Unknown'}
            </div>
          </div>
          <div>
            <div className="text-[#64748b] text-[11px] font-mono">PUBLISHED / VENUE</div>
            <div className="font-medium text-[#0f172a]">
              {paper.year || 'N/A'} • {paper.venue || 'arXiv'}
            </div>
          </div>
          <div>
            <div className="text-[#64748b] text-[11px] font-mono">CITATIONS</div>
            <div className="font-medium font-mono text-[#0f172a]">
              {paper.cited_by_count.toLocaleString()}
            </div>
          </div>
          <div>
            <div className="text-[#64748b] text-[11px] font-mono">PROVENANCE SOURCES</div>
            <div className="flex items-center space-x-1.5 mt-0.5">
              {paper.source_apis.map((src) => (
                <span key={src} className="px-1.5 py-0.5 rounded text-[10px] font-mono bg-white border border-[#cbd5e1]">
                  {src}
                </span>
              ))}
            </div>
          </div>
        </div>

        {/* Primary External Links */}
        <div className="flex flex-wrap gap-2">
          {paper.doi && (
            <a
              href={`https://doi.org/${paper.doi}`}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center space-x-1 px-2.5 py-1 rounded bg-[#f1f5f9] hover:bg-[#e2e8f0] text-[#1d4ed8] font-mono text-xs border border-[#cbd5e1]"
            >
              <span>DOI: {paper.doi}</span>
              <ExternalLink className="w-3 h-3" />
            </a>
          )}
          {paper.arxiv_id && (
            <a
              href={`https://arxiv.org/abs/${paper.arxiv_id}`}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center space-x-1 px-2.5 py-1 rounded bg-[#f1f5f9] hover:bg-[#e2e8f0] text-[#1d4ed8] font-mono text-xs border border-[#cbd5e1]"
            >
              <span>arXiv:{paper.arxiv_id}</span>
              <ExternalLink className="w-3 h-3" />
            </a>
          )}
          {paper.url && !paper.doi && !paper.arxiv_id && (
            <a
              href={paper.url}
              target="_blank"
              rel="noopener noreferrer"
              className="inline-flex items-center space-x-1 px-2.5 py-1 rounded bg-[#f1f5f9] hover:bg-[#e2e8f0] text-[#1d4ed8] font-mono text-xs border border-[#cbd5e1]"
            >
              <span>Landing Page</span>
              <ExternalLink className="w-3 h-3" />
            </a>
          )}
        </div>

        {/* Abstract */}
        <div>
          <h3 className="text-xs font-semibold uppercase tracking-wider text-[#0f172a] font-mono mb-1.5">
            Abstract
          </h3>
          <p className="text-[#334155] leading-relaxed bg-[#fcfbf9] p-3 rounded border border-[#e2e8f0] text-justify">
            {paper.abstract || 'Abstract not available in primary feed index.'}
          </p>
        </div>

        {/* Extracted Empirical Claims */}
        <div>
          <div className="flex items-center justify-between mb-2">
            <h3 className="text-xs font-semibold uppercase tracking-wider text-[#0f172a] font-mono">
              Extracted Claims ({paperClaims.length})
            </h3>
            <span className="text-[11px] font-mono text-[#64748b]">Provenance Verified</span>
          </div>
          {paperClaims.length === 0 ? (
            <div className="text-xs text-[#94a3b8] italic">No atomic claims extracted.</div>
          ) : (
            <div className="space-y-2">
              {paperClaims.map((claim) => (
                <div
                  key={claim.id}
                  onClick={() => onSelectClaim && onSelectClaim(claim)}
                  className="p-2.5 rounded border border-[#e2e8f0] bg-white hover:border-[#1d4ed8] cursor-pointer transition-colors"
                >
                  <div className="flex items-center justify-between mb-1">
                    <span className="font-mono text-[11px] font-medium text-[#1d4ed8]">
                      {claim.method || 'Method'} • {claim.dataset || 'Benchmark'}
                    </span>
                    <span
                      className={`text-[10px] font-mono uppercase px-1.5 py-0.5 rounded font-semibold ${
                        claim.direction === 'improves'
                          ? 'bg-[#dcfce7] text-[#15803d]'
                          : claim.direction === 'degrades'
                          ? 'bg-[#ffe4e6] text-[#be123c]'
                          : 'bg-[#f1f5f9] text-[#475569]'
                      }`}
                    >
                      {claim.direction}
                    </span>
                  </div>
                  <p className="text-[#334155] text-xs leading-normal">
                    {claim.text}
                  </p>
                  {claim.value !== null && claim.value !== undefined && (
                    <div className="mt-1 text-[11px] font-mono text-[#64748b]">
                      Metric: <span className="font-semibold text-[#0f172a]">{claim.metric} = {claim.value}%</span>
                    </div>
                  )}
                </div>
              ))}
            </div>
          )}
        </div>

        {/* Associated Empirical Contradictions */}
        {paperContradictions.length > 0 && (
          <div>
            <h3 className="text-xs font-semibold uppercase tracking-wider text-[#be123c] font-mono mb-2 flex items-center space-x-1">
              <AlertTriangle className="w-3.5 h-3.5" />
              <span>Contradictions Involving This Paper ({paperContradictions.length})</span>
            </h3>
            <div className="space-y-2">
              {paperContradictions.map((c) => (
                <div key={c.id} className="p-2.5 rounded border border-[#fecdd3] bg-[#fff1f2] text-xs">
                  <div className="font-semibold text-[#9f1239] mb-1">
                    Conflict on {c.shared_dataset} ({c.shared_metric})
                  </div>
                  <p className="text-[#881337] leading-relaxed">
                    {c.rationale}
                  </p>
                </div>
              ))}
            </div>
          </div>
        )}
      </div>
    </div>
  );
};
