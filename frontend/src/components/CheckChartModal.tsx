import React, { useState } from 'react';
import { X, Upload, CheckCircle2, AlertTriangle, HelpCircle, FileCheck, ArrowRight } from 'lucide-react';
import { Paper } from '../types';

interface CheckChartModalProps {
  sessionId: string;
  onClose: () => void;
  onOpenPaper: (paper: Paper) => void;
}

export const CheckChartModal: React.FC<CheckChartModalProps> = ({
  sessionId,
  onClose,
  onOpenPaper
}) => {
  const [selectedFile, setSelectedFile] = useState<File | null>(null);
  const [isLoading, setIsLoading] = useState(false);
  const [results, setResults] = useState<any[] | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files && e.target.files[0]) {
      setSelectedFile(e.target.files[0]);
    }
  };

  const handleVerify = async () => {
    if (!sessionId) {
      setError('An active research session with retrieved literature is required first.');
      return;
    }
    setIsLoading(true);
    setError(null);

    try {
      const formData = new FormData();
      formData.append('session_id', sessionId);
      if (selectedFile) {
        formData.append('file', selectedFile);
      } else {
        // Fallback test rows
        const sampleRows = [
          { method: "Granite-3.1-8B", dataset: "MMLU", metric: "Accuracy", value: 68.4 },
          { method: "Llama-3.1-8B", dataset: "GSM8K", metric: "Accuracy", value: 75.6 },
          { method: "DPO", dataset: "HumanEval", metric: "Pass@1", value: 62.8 }
        ];
        formData.append('rows_json', JSON.stringify(sampleRows));
      }

      const res = await fetch('/api/check-chart', {
        method: 'POST',
        body: formData
      });

      if (!res.ok) {
        const errData = await res.json();
        throw new Error(errData.detail || 'Chart verification failed');
      }

      const data = await res.json();
      setResults(data.verified_results);
    } catch (err: any) {
      setError(err.message || 'Verification error');
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 bg-black/40 backdrop-blur-sm flex items-center justify-center p-4 animate-in fade-in duration-150">
      <div className="bg-white rounded-lg shadow-2xl max-w-2xl w-full border border-[#cbd5e1] overflow-hidden flex flex-col max-h-[90vh]">
        {/* Header */}
        <div className="px-5 py-3.5 bg-[#f8fafc] border-b border-[#e2e8f0] flex items-center justify-between">
          <div className="flex items-center space-x-2">
            <FileCheck className="w-5 h-5 text-[#1d4ed8]" />
            <div>
              <h3 className="font-semibold text-sm text-[#0f172a]">
                Multimodal "Check My Chart" Verification
              </h3>
              <p className="text-xs text-[#64748b]">
                Extract benchmark rows and verify them against retrieved live literature
              </p>
            </div>
          </div>
          <button onClick={onClose} className="p-1 rounded hover:bg-[#e2e8f0] text-[#64748b]">
            <X className="w-5 h-5" />
          </button>
        </div>

        {/* Body */}
        <div className="p-5 overflow-y-auto space-y-4">
          {/* Upload Area */}
          <div className="border-2 border-dashed border-[#cbd5e1] hover:border-[#1d4ed8] rounded-lg p-5 text-center bg-[#fafaf9] transition-colors">
            <input
              type="file"
              id="chart-upload-input"
              accept="image/*"
              className="hidden"
              onChange={handleFileChange}
            />
            <label htmlFor="chart-upload-input" className="cursor-pointer">
              <Upload className="w-6 h-6 mx-auto text-[#64748b] mb-2" />
              <div className="text-xs font-medium text-[#0f172a]">
                {selectedFile ? selectedFile.name : 'Upload benchmark chart screenshot (.png, .jpg)'}
              </div>
              <div className="text-[11px] text-[#94a3b8] mt-1">
                Or proceed without image to test with default benchmark table rows
              </div>
            </label>
          </div>

          {error && (
            <div className="p-3 bg-[#fff1f2] border border-[#fecdd3] rounded text-xs text-[#be123c]">
              {error}
            </div>
          )}

          <div className="flex justify-center">
            <button
              onClick={handleVerify}
              disabled={isLoading}
              className="px-4 py-2 bg-[#1d4ed8] hover:bg-[#1e40af] text-white rounded text-xs font-medium transition-colors disabled:opacity-50"
            >
              {isLoading ? 'Verifying Against Literature...' : 'Verify Extracted Rows Against Literature'}
            </button>
          </div>

          {/* Results Table */}
          {results && (
            <div className="mt-4 pt-4 border-t border-[#e2e8f0]">
              <h4 className="text-xs font-semibold uppercase tracking-wider font-mono text-[#0f172a] mb-3">
                Verification Ledger ({results.length} rows cross-referenced)
              </h4>
              <div className="space-y-3">
                {results.map((res: any, idx: number) => {
                  const status = res.status;
                  const isConfirmed = status === 'confirmed';
                  const isContradicted = status === 'contradicted';

                  return (
                    <div
                      key={idx}
                      className={`p-3 rounded border text-xs ${
                        isConfirmed
                          ? 'border-[#bbf7d0] bg-[#f0fdf4]'
                          : isContradicted
                          ? 'border-[#fecdd3] bg-[#fff1f2]'
                          : 'border-[#e2e8f0] bg-[#f8fafc]'
                      }`}
                    >
                      <div className="flex items-center justify-between mb-1">
                        <div className="font-mono font-medium text-[#0f172a]">
                          {res.row.method} • {res.row.dataset} ({res.row.metric}: {res.row.value})
                        </div>
                        <span
                          className={`text-[10px] font-mono uppercase px-2 py-0.5 rounded font-bold inline-flex items-center space-x-1 ${
                            isConfirmed
                              ? 'bg-[#dcfce7] text-[#15803d]'
                              : isContradicted
                              ? 'bg-[#ffe4e6] text-[#be123c]'
                              : 'bg-[#e2e8f0] text-[#475569]'
                          }`}
                        >
                          {isConfirmed && <CheckCircle2 className="w-3 h-3" />}
                          {isContradicted && <AlertTriangle className="w-3 h-3" />}
                          {!isConfirmed && !isContradicted && <HelpCircle className="w-3 h-3" />}
                          <span>{status.replace('_', ' ')}</span>
                        </span>
                      </div>
                      <p className="text-[#334155] leading-relaxed mb-2">
                        {res.explanation}
                      </p>
                      {res.linked_papers?.length > 0 && (
                        <div className="border-t border-[#e2e8f0] pt-1.5 mt-1.5 space-y-1">
                          {res.linked_papers.map((lp: any, lpIdx: number) => (
                            <div key={lpIdx} className="text-[11px] text-[#64748b] flex items-center space-x-1">
                              <span className="font-mono text-[#1d4ed8]">{lp.paper_id}:</span>
                              <span className="truncate">{lp.title}</span>
                            </div>
                          ))}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
