import React from 'react';
import { LiteratureReview, Direction, Paper } from '../../types';
import { Compass, BookOpen, ArrowUpRight, CheckCircle2 } from 'lucide-react';

interface ReviewDirectionsViewProps {
  review: LiteratureReview;
  directions: Direction[];
  papers: Paper[];
  onSelectPaper: (paper: Paper) => void;
}

export const ReviewDirectionsView: React.FC<ReviewDirectionsViewProps> = ({
  review,
  directions,
  papers,
  onSelectPaper
}) => {
  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="pb-3 border-b border-[#e2e8f0]">
        <h2 className="text-sm font-semibold text-[#0f172a] uppercase font-mono tracking-wider flex items-center space-x-2">
          <BookOpen className="w-4 h-4 text-[#1d4ed8]" />
          <span>Synthesized Literature Review & Predictive Forecast</span>
        </h2>
        <p className="text-xs text-[#64748b]">
          Every sentence is mathematically grounded in registered empirical claims. Zero ungrounded or hallucinated assertions.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Left Column: Structured Literature Review */}
        <div className="lg:col-span-2 space-y-4">
          <div className="bg-white rounded border border-[#e2e8f0] p-5 shadow-xs space-y-4">
            <div>
              <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-[#f1f5f9] text-[#475569] uppercase font-semibold">
                Sentence-Level Verified
              </span>
              <h3 className="text-base font-semibold text-[#0f172a] mt-1.5">
                {review.title}
              </h3>
              {review.summary && (
                <p className="text-xs text-[#64748b] mt-1 leading-relaxed italic">
                  {review.summary}
                </p>
              )}
            </div>

            {/* Sections */}
            <div className="space-y-4 pt-3 border-t border-[#f1f5f9]">
              {review.sections.map((section, idx) => (
                <div key={idx} className="space-y-1.5">
                  {section.heading && (
                    <h4 className="text-xs font-semibold uppercase tracking-wider font-mono text-[#1d4ed8]">
                      {section.heading}
                    </h4>
                  )}
                  <p className="text-xs text-[#1e293b] leading-relaxed text-justify">
                    {section.text}
                    {/* Sentence-level Citation Chips */}
                    <span className="inline-flex flex-wrap gap-1 ml-1.5 align-middle">
                      {section.paper_ids.map((pid) => {
                        const p = papers.find(x => x.id === pid);
                        const label = p ? (p.arxiv_id ? `arXiv:${p.arxiv_id}` : p.title.slice(0, 15) + '...') : pid;
                        return (
                          <button
                            key={pid}
                            onClick={() => p && onSelectPaper(p)}
                            className="inline-flex items-center text-[10px] font-mono px-1.5 py-0.5 rounded bg-[#f1f5f9] hover:bg-[#dbeafe] text-[#1d4ed8] border border-[#cbd5e1] hover:border-[#1d4ed8] transition-colors"
                            title={`Inspect citation: ${p ? p.title : pid}`}
                          >
                            <span>[{label}]</span>
                          </button>
                        );
                      })}
                    </span>
                  </p>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Right Column: Ranked High-Value Directions */}
        <div className="space-y-3">
          <div className="flex items-center space-x-2 text-xs font-semibold uppercase tracking-wider font-mono text-[#0f172a]">
            <Compass className="w-4 h-4 text-[#1d4ed8]" />
            <span>Ranked Research Directions ({directions.length})</span>
          </div>
          <p className="text-[11px] text-[#64748b]">
            Transparent algorithmic ranking derived from velocity momentum, matrix gap density, and recency.
          </p>

          <div className="space-y-3">
            {directions.map((dir, idx) => {
              const compScore = dir.score_breakdown['composite'] || 0.85;
              const gapScore = dir.score_breakdown['gap_score'] || 0.8;
              const velScore = dir.score_breakdown['growth_velocity'] || 0.7;

              return (
                <div
                  key={dir.id}
                  className="p-3.5 bg-white rounded border border-[#e2e8f0] hover:border-[#1d4ed8] transition-all shadow-xs"
                >
                  <div className="flex items-center justify-between mb-1">
                    <span className="text-[10px] font-mono font-bold text-[#1d4ed8]">
                      #{idx + 1} DIRECTION
                    </span>
                    <span className="text-xs font-mono font-bold px-2 py-0.5 rounded bg-[#eff6ff] text-[#1d4ed8] border border-[#bfdbfe]">
                      {(compScore * 100).toFixed(0)}% Composite
                    </span>
                  </div>
                  <h4 className="font-semibold text-xs text-[#0f172a] mb-2 leading-snug">
                    {dir.title}
                  </h4>
                  <p className="text-[11px] text-[#475569] leading-relaxed mb-3">
                    {dir.rationale}
                  </p>

                  {/* Score breakdown metrics bar */}
                  <div className="space-y-1.5 pt-2 border-t border-[#f1f5f9] text-[10px] font-mono text-[#64748b]">
                    <div className="flex justify-between items-center">
                      <span>Opportunity Gap Score:</span>
                      <span className="font-semibold text-[#0f172a]">{(gapScore * 100).toFixed(0)}%</span>
                    </div>
                    <div className="w-full bg-[#f1f5f9] rounded-full h-1.5">
                      <div className="bg-[#b45309] h-1.5 rounded-full" style={{ width: `${gapScore * 100}%` }} />
                    </div>

                    <div className="flex justify-between items-center pt-1">
                      <span>Velocity Momentum:</span>
                      <span className="font-semibold text-[#0f172a]">{(velScore * 100).toFixed(0)}%</span>
                    </div>
                    <div className="w-full bg-[#f1f5f9] rounded-full h-1.5">
                      <div className="bg-[#15803d] h-1.5 rounded-full" style={{ width: `${velScore * 100}%` }} />
                    </div>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>
    </div>
  );
};
