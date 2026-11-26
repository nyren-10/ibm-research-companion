import React from 'react';
import { Paper, Trend } from '../../types';
import { Tag, ArrowUpRight, BookOpen } from 'lucide-react';

interface TopicClustersViewProps {
  papers: Paper[];
  trends: Trend[];
  selectedTopic: string | null;
  onSelectTopic: (topic: string | null) => void;
  onSelectPaper: (paper: Paper) => void;
}

export const TopicClustersView: React.FC<TopicClustersViewProps> = ({
  papers,
  trends,
  selectedTopic,
  onSelectTopic,
  onSelectPaper
}) => {
  // Aggregate topic counts from papers
  const topicCounts: Record<string, { count: number; papers: Paper[] }> = {};
  
  papers.forEach(p => {
    p.topics.forEach(t => {
      if (!topicCounts[t]) {
        topicCounts[t] = { count: 0, papers: [] };
      }
      topicCounts[t].count += 1;
      topicCounts[t].papers.push(p);
    });
  });

  const sortedTopics = Object.entries(topicCounts).sort((a, b) => b[1].count - a[1].count);

  return (
    <div className="space-y-5">
      {/* Overview & Filter Bar */}
      <div className="flex items-center justify-between pb-3 border-b border-[#e2e8f0]">
        <div>
          <h2 className="text-sm font-semibold text-[#0f172a] uppercase font-mono tracking-wider">
            Topic Cluster Map
          </h2>
          <p className="text-xs text-[#64748b]">
            Click any cluster below to isolate supporting literature, citation networks, and matrix gaps.
          </p>
        </div>
        {selectedTopic && (
          <button
            onClick={() => onSelectTopic(null)}
            className="text-xs font-mono text-[#be123c] hover:underline"
          >
            Clear Filter: <strong>{selectedTopic}</strong>
          </button>
        )}
      </div>

      {/* Cluster Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-3.5">
        {sortedTopics.map(([topic, data]) => {
          const isSelected = selectedTopic === topic;
          const matchingTrend = trends.find(t => t.topic.toLowerCase() === topic.toLowerCase());

          return (
            <div
              key={topic}
              onClick={() => onSelectTopic(isSelected ? null : topic)}
              className={`p-4 rounded border cursor-pointer transition-all ${
                isSelected
                  ? 'border-[#1d4ed8] bg-[#eff6ff] ring-2 ring-[#1d4ed8]/20 shadow-sm'
                  : 'border-[#e2e8f0] bg-white hover:border-[#94a3b8] hover:shadow-sm'
              }`}
            >
              <div className="flex items-start justify-between mb-2">
                <span className="font-semibold text-xs text-[#0f172a] flex items-center space-x-1.5">
                  <Tag className="w-3.5 h-3.5 text-[#1d4ed8]" />
                  <span>{topic}</span>
                </span>
                <span className="text-[11px] font-mono font-medium px-2 py-0.5 rounded bg-[#f1f5f9] text-[#334155]">
                  {data.count} {data.count === 1 ? 'paper' : 'papers'}
                </span>
              </div>

              {matchingTrend && (
                <div className="text-[11px] font-mono text-[#15803d] flex items-center space-x-1 mb-2.5">
                  <ArrowUpRight className="w-3 h-3" />
                  <span>Growth Velocity: +{(matchingTrend.velocity * 100).toFixed(0)}%</span>
                </div>
              )}

              {/* Sample Papers in this cluster */}
              <div className="space-y-1.5 mt-2 pt-2 border-t border-[#f1f5f9]">
                {data.papers.slice(0, 2).map(p => (
                  <div
                    key={p.id}
                    onClick={(e) => {
                      e.stopPropagation();
                      onSelectPaper(p);
                    }}
                    className="text-[11px] text-[#475569] hover:text-[#1d4ed8] truncate flex items-center space-x-1 hover:underline"
                  >
                    <BookOpen className="w-3 h-3 shrink-0 text-[#94a3b8]" />
                    <span className="truncate">{p.title}</span>
                  </div>
                ))}
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};
