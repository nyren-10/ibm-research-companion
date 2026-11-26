import React, { useState } from 'react';
import { Search, Upload, FileText, Image, Sparkles, BookOpen, AlertCircle } from 'lucide-react';
import { DemoTopic } from '../types';

interface LeftRailProps {
  onSearch: (query: string) => void;
  onSelectDemoTopic: (topic: DemoTopic) => void;
  onUploadFile: (file: File, fileType: 'pdf' | 'image') => void;
  onUploadNote: (note: string) => void;
  onOpenCheckChart: () => void;
  demoTopics: DemoTopic[];
  isLoading: boolean;
}

export const LeftRail: React.FC<LeftRailProps> = ({
  onSearch,
  onSelectDemoTopic,
  onUploadFile,
  onUploadNote,
  onOpenCheckChart,
  demoTopics,
  isLoading
}) => {
  const [query, setQuery] = useState('');
  const [noteText, setNoteText] = useState('');
  const [showNoteInput, setShowNoteInput] = useState(false);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (query.trim() && !isLoading) {
      onSearch(query.trim());
    }
  };

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>, type: 'pdf' | 'image') => {
    if (e.target.files && e.target.files[0]) {
      onUploadFile(e.target.files[0], type);
    }
  };

  const handleNoteSubmit = () => {
    if (noteText.trim()) {
      onUploadNote(noteText.trim());
      setNoteText('');
      setShowNoteInput(false);
    }
  };

  return (
    <aside className="w-80 md:w-96 bg-white border-r border-[#e2e8f0] flex flex-col h-[calc(100vh-65px)] overflow-y-auto p-4 shrink-0">
      {/* Research Query Input */}
      <div className="mb-5">
        <label className="block text-xs font-semibold text-[#0f172a] uppercase tracking-wider mb-2 font-mono">
          Research Inquiry
        </label>
        <form onSubmit={handleSubmit} className="space-y-2">
          <div className="relative">
            <textarea
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="e.g. direct preference optimization vs rlhf out-of-distribution reasoning"
              rows={3}
              className="w-full text-xs font-sans text-[#0f172a] p-2.5 border border-[#cbd5e1] rounded focus:outline-none focus:border-[#1d4ed8] focus:ring-1 focus:ring-[#1d4ed8] resize-none"
              disabled={isLoading}
            />
          </div>
          <button
            type="submit"
            disabled={!query.trim() || isLoading}
            className="w-full py-2 px-3 bg-[#1d4ed8] text-white rounded text-xs font-medium hover:bg-[#1e40af] disabled:opacity-50 transition-colors flex items-center justify-center space-x-2"
          >
            <Search className="w-3.5 h-3.5" />
            <span>{isLoading ? 'Executing Multi-Agent Pipeline...' : 'Fuse Live Literature'}</span>
          </button>
        </form>
      </div>

      {/* Multimodal Input Section */}
      <div className="mb-6 pt-4 border-t border-[#f1f5f9]">
        <label className="block text-xs font-semibold text-[#0f172a] uppercase tracking-wider mb-2.5 font-mono">
          Multimodal Grounding
        </label>
        <div className="grid grid-cols-3 gap-2">
          {/* PDF Upload */}
          <label className="cursor-pointer border border-[#cbd5e1] hover:border-[#1d4ed8] rounded p-2 text-center transition-colors bg-[#f8fafc]">
            <input
              type="file"
              accept=".pdf"
              className="hidden"
              onChange={(e) => handleFileChange(e, 'pdf')}
              disabled={isLoading}
            />
            <FileText className="w-4 h-4 mx-auto text-[#475569] mb-1" />
            <span className="text-[11px] font-medium text-[#334155] block">Upload PDF</span>
          </label>

          {/* Pasted Note */}
          <button
            type="button"
            onClick={() => setShowNoteInput(!showNoteInput)}
            className="border border-[#cbd5e1] hover:border-[#1d4ed8] rounded p-2 text-center transition-colors bg-[#f8fafc]"
          >
            <BookOpen className="w-4 h-4 mx-auto text-[#475569] mb-1" />
            <span className="text-[11px] font-medium text-[#334155] block">Paste Notes</span>
          </button>

          {/* Chart / Benchmark Check */}
          <button
            type="button"
            onClick={onOpenCheckChart}
            className="border border-[#cbd5e1] hover:border-[#1d4ed8] rounded p-2 text-center transition-colors bg-[#f8fafc]"
          >
            <Image className="w-4 h-4 mx-auto text-[#1d4ed8] mb-1" />
            <span className="text-[11px] font-medium text-[#1d4ed8] block">Check Chart</span>
          </button>
        </div>

        {/* Expandable note text area */}
        {showNoteInput && (
          <div className="mt-3 p-2.5 bg-[#f8fafc] border border-[#e2e8f0] rounded">
            <textarea
              value={noteText}
              onChange={(e) => setNoteText(e.target.value)}
              placeholder="Paste empirical claim notes, benchmark notes, or hypotheses..."
              rows={3}
              className="w-full text-xs p-2 border border-[#cbd5e1] rounded mb-2 focus:outline-none focus:border-[#1d4ed8]"
            />
            <div className="flex justify-end space-x-2">
              <button
                type="button"
                onClick={() => setShowNoteInput(false)}
                className="px-2 py-1 text-xs text-[#64748b]"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={handleNoteSubmit}
                className="px-2.5 py-1 text-xs bg-[#1d4ed8] text-white rounded font-medium"
              >
                Ingest Claims
              </button>
            </div>
          </div>
        )}
      </div>

      {/* Pre-Warmed Conflicting Topics */}
      <div className="flex-1">
        <div className="flex items-center justify-between mb-2">
          <label className="text-xs font-semibold text-[#0f172a] uppercase tracking-wider font-mono">
            Documented Conflicts (Demo)
          </label>
          <Sparkles className="w-3.5 h-3.5 text-[#b45309]" />
        </div>
        <p className="text-[11px] text-[#64748b] mb-3">
          Curated topics exhibiting verified empirical divergence across studies:
        </p>
        <div className="space-y-2.5">
          {demoTopics.map((topic) => (
            <div
              key={topic.id}
              onClick={() => {
                setQuery(topic.query);
                onSelectDemoTopic(topic);
              }}
              className="p-2.5 rounded border border-[#e2e8f0] hover:border-[#1d4ed8] hover:bg-[#f8fafc] cursor-pointer transition-all text-left group"
            >
              <div className="font-medium text-xs text-[#0f172a] group-hover:text-[#1d4ed8] mb-1 leading-snug">
                {topic.title}
              </div>
              <p className="text-[11px] text-[#64748b] line-clamp-2 leading-relaxed">
                {topic.conflict_summary}
              </p>
            </div>
          ))}
        </div>
      </div>
    </aside>
  );
};
