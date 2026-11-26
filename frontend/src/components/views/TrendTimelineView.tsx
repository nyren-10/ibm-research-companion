import React, { useState } from 'react';
import { Trend, Paper } from '../../types';
import { TrendingUp, ArrowUpRight, Calendar } from 'lucide-react';

interface TrendTimelineViewProps {
  trends: Trend[];
  papers: Paper[];
  onSelectPaper: (paper: Paper) => void;
}

export const TrendTimelineView: React.FC<TrendTimelineViewProps> = ({
  trends,
  papers,
  onSelectPaper
}) => {
  const [activeTopic, setActiveTopic] = useState<string | null>(trends[0]?.topic || null);

  // Extract all distinct years across trends
  const yearsSet = new Set<string>();
  trends.forEach(t => {
    Object.keys(t.yearly_counts).forEach(y => yearsSet.add(y));
  });
  const sortedYears = Array.from(yearsSet).sort();

  // SVG dimensions
  const svgWidth = 720;
  const svgHeight = 280;
  const padding = { top: 20, right: 30, bottom: 40, left: 50 };
  const chartWidth = svgWidth - padding.left - padding.right;
  const chartHeight = svgHeight - padding.top - padding.bottom;

  // Max count for scaling
  let maxCount = 1;
  trends.forEach(t => {
    Object.values(t.yearly_counts).forEach(cnt => {
      if (cnt > maxCount) maxCount = cnt;
    });
  });

  const getX = (yearIdx: number) => {
    if (sortedYears.length <= 1) return padding.left + chartWidth / 2;
    return padding.left + (yearIdx / (sortedYears.length - 1)) * chartWidth;
  };

  const getY = (val: number) => {
    return padding.top + chartHeight - (val / maxCount) * chartHeight;
  };

  const colors = ['#1d4ed8', '#0284c7', '#0f766e', '#b45309', '#6d28d9', '#be123c'];

  return (
    <div className="space-y-5">
      <div className="flex items-center justify-between pb-2 border-b border-[#e2e8f0]">
        <div>
          <h2 className="text-sm font-semibold text-[#0f172a] uppercase font-mono tracking-wider flex items-center space-x-2">
            <TrendingUp className="w-4 h-4 text-[#1d4ed8]" />
            <span>Empirical Trend Timeline & Velocity</span>
          </h2>
          <p className="text-xs text-[#64748b]">
            Yearly publication trajectory and acceleration metrics computed from OpenAlex and arXiv.
          </p>
        </div>
      </div>

      {/* SVG Chart */}
      <div className="p-4 bg-white rounded border border-[#e2e8f0] overflow-x-auto">
        <svg viewBox={`0 0 ${svgWidth} ${svgHeight}`} className="w-full h-auto min-w-[500px]">
          {/* Horizontal grid lines */}
          {[0, 0.25, 0.5, 0.75, 1.0].map((ratio) => {
            const y = padding.top + chartHeight * (1 - ratio);
            const val = Math.round(maxCount * ratio);
            return (
              <g key={ratio}>
                <line
                  x1={padding.left}
                  y1={y}
                  x2={svgWidth - padding.right}
                  y2={y}
                  stroke="#f1f5f9"
                  strokeWidth="1"
                />
                <text
                  x={padding.left - 8}
                  y={y + 3}
                  textAnchor="end"
                  fontSize="10"
                  fontFamily="IBM Plex Mono, monospace"
                  fill="#94a3b8"
                >
                  {val}
                </text>
              </g>
            );
          })}

          {/* X axis labels */}
          {sortedYears.map((yr, idx) => (
            <text
              key={yr}
              x={getX(idx)}
              y={svgHeight - 12}
              textAnchor="middle"
              fontSize="10"
              fontFamily="IBM Plex Mono, monospace"
              fill="#64748b"
            >
              {yr}
            </text>
          ))}

          {/* Trend lines */}
          {trends.map((trend, tIdx) => {
            const color = colors[tIdx % colors.length];
            const isHighlight = activeTopic === trend.topic || activeTopic === null;

            const points = sortedYears.map((yr, idx) => {
              const val = trend.yearly_counts[yr] || 0;
              return `${getX(idx)},${getY(val)}`;
            }).join(' ');

            return (
              <g key={trend.id} opacity={isHighlight ? 1 : 0.2} className="transition-opacity">
                <polyline
                  fill="none"
                  stroke={color}
                  strokeWidth={activeTopic === trend.topic ? 3 : 1.8}
                  points={points}
                />
                {sortedYears.map((yr, idx) => {
                  const val = trend.yearly_counts[yr] || 0;
                  return (
                    <circle
                      key={yr}
                      cx={getX(idx)}
                      cy={getY(val)}
                      r={activeTopic === trend.topic ? 4 : 3}
                      fill="#ffffff"
                      stroke={color}
                      strokeWidth="2"
                    />
                  );
                })}
              </g>
            );
          })}
        </svg>
      </div>

      {/* Topics Velocity Table */}
      <div>
        <h3 className="text-xs font-semibold uppercase tracking-wider font-mono text-[#0f172a] mb-2.5">
          Topic Velocity Breakdown
        </h3>
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
          {trends.map((t, idx) => {
            const color = colors[idx % colors.length];
            const isActive = activeTopic === t.topic;

            return (
              <div
                key={t.id}
                onClick={() => setActiveTopic(isActive ? null : t.topic)}
                className={`p-3 rounded border cursor-pointer transition-all ${
                  isActive
                    ? 'border-[#1d4ed8] bg-[#eff6ff] shadow-sm'
                    : 'border-[#e2e8f0] bg-white hover:border-[#cbd5e1]'
                }`}
              >
                <div className="flex items-center space-x-2 mb-1.5">
                  <span className="w-2.5 h-2.5 rounded-full shrink-0" style={{ backgroundColor: color }} />
                  <span className="font-semibold text-xs text-[#0f172a] truncate">{t.topic}</span>
                </div>
                <div className="flex items-center justify-between text-[11px] font-mono">
                  <span className="text-[#64748b]">Growth Velocity:</span>
                  <span className={`font-semibold ${t.velocity >= 0 ? 'text-[#15803d]' : 'text-[#be123c]'}`}>
                    {t.velocity >= 0 ? `+${(t.velocity * 100).toFixed(0)}%` : `${(t.velocity * 100).toFixed(0)}%`}
                  </span>
                </div>
                <div className="mt-1 text-[11px] text-[#64748b] font-mono flex items-center justify-between">
                  <span>Supporting Works:</span>
                  <span>{t.supporting_paper_ids.length} papers</span>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
};
