import React, { useState, useEffect } from 'react';
import { Header } from './components/Header';
import { LeftRail } from './components/LeftRail';
import { SourceDrawer } from './components/SourceDrawer';
import { EvidenceModal } from './components/EvidenceModal';
import { CheckChartModal } from './components/CheckChartModal';
import { FirewallAuditModal } from './components/FirewallAuditModal';

import { TopicClustersView } from './components/views/TopicClustersView';
import { CitationNetworkView } from './components/views/CitationNetworkView';
import { ClaimGraphView } from './components/views/ClaimGraphView';
import { TrendTimelineView } from './components/views/TrendTimelineView';
import { GapHeatmapView } from './components/views/GapHeatmapView';
import { ReviewDirectionsView } from './components/views/ReviewDirectionsView';

import { DashboardPayload, Paper, Claim, Contradiction, DemoTopic } from './types';
import { Layers, Network, GitFork, TrendingUp, Grid, BookOpen } from 'lucide-react';

export const App: React.FC = () => {
  const [sessionId, setSessionId] = useState<string>('sess_default');
  const [query, setQuery] = useState<string>('');
  const [payload, setPayload] = useState<DashboardPayload | null>(null);
  const [status, setStatus] = useState<string>('idle');
  const [statusMessage, setStatusMessage] = useState<string>('Ready for inquiry');
  const [backendMode, setBackendMode] = useState<string>('orchestrate');
  const [graniteModel, setGraniteModel] = useState<string>('watsonx/ibm/granite-4-h-small');
  const [demoTopics, setDemoTopics] = useState<DemoTopic[]>([]);

  // Navigation tab state
  const [activeTab, setActiveTab] = useState<'clusters' | 'network' | 'claims' | 'trends' | 'gaps' | 'review'>('review');

  // Filter state
  const [selectedTopic, setSelectedTopic] = useState<string | null>(null);

  // Modals & Drawers
  const [selectedPaper, setSelectedPaper] = useState<Paper | null>(null);
  const [selectedContradiction, setSelectedContradiction] = useState<Contradiction | null>(null);
  const [showCheckChart, setShowCheckChart] = useState<boolean>(false);
  const [showFirewallAudit, setShowFirewallAudit] = useState<boolean>(false);

  // Initial load: Fetch health and demo topics
  useEffect(() => {
    fetch('/api/health')
      .then(res => res.json())
      .then(data => {
        setBackendMode(data.mode || 'orchestrate');
        setGraniteModel(data.granite_model || 'watsonx/ibm/granite-4-h-small');
      })
      .catch(() => {});

    fetch('/api/demo-topics')
      .then(res => res.json())
      .then(data => {
        setDemoTopics(data);
      })
      .catch(() => {});
  }, []);

  // Research inquiry trigger
  const handleSearch = async (searchQuery: string) => {
    setQuery(searchQuery);
    setStatus('running');
    setStatusMessage('Initiating multi-agent research pipeline...');

    const newSessionId = `sess_${Date.now().toString(36)}`;
    setSessionId(newSessionId);

    try {
      const res = await fetch('/api/research', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ query: searchQuery, session_id: newSessionId })
      });

      if (!res.ok) {
        throw new Error('Failed to initiate research pipeline');
      }

      // Open SSE live stream
      const eventSource = new EventSource(`/api/stream/${newSessionId}`);

      eventSource.addEventListener('step', (evt) => {
        try {
          const stepData = JSON.parse(evt.data);
          setStatusMessage(`${stepData.data.label}: ${stepData.data.detail}`);
        } catch (e) {}
      });

      eventSource.addEventListener('firewall_audit', (evt) => {
        try {
          const auditData = JSON.parse(evt.data);
          setStatusMessage(`Provenance verified: ${auditData.data.blocked_count} ungrounded items blocked.`);
        } catch (e) {}
      });

      eventSource.addEventListener('complete', async () => {
        eventSource.close();
        setStatus('ready');
        setStatusMessage('Analysis complete.');

        // Fetch completed payload
        const payloadRes = await fetch(`/api/session/${newSessionId}`);
        if (payloadRes.ok) {
          const fullData = await payloadRes.json();
          setPayload(fullData);
        }
      });

      eventSource.onerror = async () => {
        eventSource.close();
        // Fallback polling if SSE disconnects
        setTimeout(async () => {
          const payloadRes = await fetch(`/api/session/${newSessionId}`);
          if (payloadRes.ok) {
            const fullData = await payloadRes.json();
            if (fullData && fullData.papers) {
              setPayload(fullData);
              setStatus('ready');
            }
          }
        }, 3000);
      };

    } catch (err: any) {
      setStatus('error');
      setStatusMessage(err.message || 'Execution error');
    }
  };

  const handleSelectDemoTopic = (topic: DemoTopic) => {
    handleSearch(topic.query);
  };

  const handleUploadFile = async (file: File, fileType: 'pdf' | 'image') => {
    const formData = new FormData();
    formData.append('session_id', sessionId);
    formData.append('file_type', fileType);
    formData.append('file', file);

    try {
      setStatusMessage(`Ingesting ${file.name}...`);
      const res = await fetch('/api/upload', {
        method: 'POST',
        body: formData
      });
      if (res.ok) {
        const data = await res.json();
        alert(`Successfully ingested ${file.name}: ${data.extracted_claims_count || 0} claims extracted.`);
      }
    } catch (e) {
      alert('Upload failed.');
    }
  };

  const handleUploadNote = async (note: string) => {
    const formData = new FormData();
    formData.append('session_id', sessionId);
    formData.append('file_type', 'note');
    formData.append('note_text', note);

    try {
      const res = await fetch('/api/upload', {
        method: 'POST',
        body: formData
      });
      if (res.ok) {
        const data = await res.json();
        alert(`Ingested research note: ${data.extracted_claims_count || 0} claims extracted.`);
      }
    } catch (e) {
      alert('Note ingestion failed.');
    }
  };

  // Filter papers by selected topic if active
  const filteredPapers = payload
    ? (selectedTopic
        ? payload.papers.filter(p => p.topics.includes(selectedTopic))
        : payload.papers)
    : [];

  return (
    <div className="min-h-screen bg-[#fafaf9] flex flex-col font-sans">
      {/* Editorial Header */}
      <Header
        sessionId={sessionId}
        query={query}
        firewall={payload?.firewall || { blocked_count: 0, blocked_samples: [] }}
        status={status}
        statusMessage={statusMessage}
        backendMode={backendMode}
        graniteModel={graniteModel}
        onOpenFirewallLog={() => setShowFirewallAudit(true)}
      />

      {/* Main Workspace Layout */}
      <div className="flex-1 flex overflow-hidden">
        {/* Left Rail */}
        <LeftRail
          onSearch={handleSearch}
          onSelectDemoTopic={handleSelectDemoTopic}
          onUploadFile={handleUploadFile}
          onUploadNote={handleUploadNote}
          onOpenCheckChart={() => setShowCheckChart(true)}
          demoTopics={demoTopics}
          isLoading={status === 'running'}
        />

        {/* Central Dashboard Canvas */}
        <main className="flex-1 overflow-y-auto p-6 bg-[#fafaf9]">
          {/* View Tabs */}
          <div className="flex items-center space-x-1 border-b border-[#e2e8f0] pb-2 mb-6 overflow-x-auto text-xs font-mono">
            <button
              onClick={() => setActiveTab('review')}
              className={`flex items-center space-x-1.5 px-3 py-1.5 rounded transition-colors ${
                activeTab === 'review'
                  ? 'bg-[#1d4ed8] text-white font-semibold'
                  : 'text-[#475569] hover:bg-[#f1f5f9]'
              }`}
            >
              <BookOpen className="w-3.5 h-3.5" />
              <span>Synthesis & Directions</span>
            </button>

            <button
              onClick={() => setActiveTab('claims')}
              className={`flex items-center space-x-1.5 px-3 py-1.5 rounded transition-colors ${
                activeTab === 'claims'
                  ? 'bg-[#1d4ed8] text-white font-semibold'
                  : 'text-[#475569] hover:bg-[#f1f5f9]'
              }`}
            >
              <GitFork className="w-3.5 h-3.5" />
              <span>Claim & Contradiction Graph ({payload?.contradictions.length || 0})</span>
            </button>

            <button
              onClick={() => setActiveTab('network')}
              className={`flex items-center space-x-1.5 px-3 py-1.5 rounded transition-colors ${
                activeTab === 'network'
                  ? 'bg-[#1d4ed8] text-white font-semibold'
                  : 'text-[#475569] hover:bg-[#f1f5f9]'
              }`}
            >
              <Network className="w-3.5 h-3.5" />
              <span>Citation Network</span>
            </button>

            <button
              onClick={() => setActiveTab('gaps')}
              className={`flex items-center space-x-1.5 px-3 py-1.5 rounded transition-colors ${
                activeTab === 'gaps'
                  ? 'bg-[#1d4ed8] text-white font-semibold'
                  : 'text-[#475569] hover:bg-[#f1f5f9]'
              }`}
            >
              <Grid className="w-3.5 h-3.5" />
              <span>Method × Task Heatmap ({payload?.gaps.length || 0})</span>
            </button>

            <button
              onClick={() => setActiveTab('trends')}
              className={`flex items-center space-x-1.5 px-3 py-1.5 rounded transition-colors ${
                activeTab === 'trends'
                  ? 'bg-[#1d4ed8] text-white font-semibold'
                  : 'text-[#475569] hover:bg-[#f1f5f9]'
              }`}
            >
              <TrendingUp className="w-3.5 h-3.5" />
              <span>Trend Timeline & Velocity</span>
            </button>

            <button
              onClick={() => setActiveTab('clusters')}
              className={`flex items-center space-x-1.5 px-3 py-1.5 rounded transition-colors ${
                activeTab === 'clusters'
                  ? 'bg-[#1d4ed8] text-white font-semibold'
                  : 'text-[#475569] hover:bg-[#f1f5f9]'
              }`}
            >
              <Layers className="w-3.5 h-3.5" />
              <span>Topic Clusters</span>
            </button>
          </div>

          {/* Active Canvas Content */}
          {payload ? (
            <div>
              {activeTab === 'review' && (
                <ReviewDirectionsView
                  review={payload.review}
                  directions={payload.directions}
                  papers={payload.papers}
                  onSelectPaper={(p) => setSelectedPaper(p)}
                />
              )}

              {activeTab === 'claims' && (
                <ClaimGraphView
                  papers={payload.papers}
                  claims={payload.claims}
                  contradictions={payload.contradictions}
                  graphData={payload.graph}
                  onSelectPaper={(p) => setSelectedPaper(p)}
                  onSelectContradiction={(c) => setSelectedContradiction(c)}
                />
              )}

              {activeTab === 'network' && (
                <CitationNetworkView
                  papers={filteredPapers}
                  graphData={payload.graph}
                  onSelectPaper={(p) => setSelectedPaper(p)}
                />
              )}

              {activeTab === 'gaps' && (
                <GapHeatmapView
                  gaps={payload.gaps}
                  papers={payload.papers}
                  claims={payload.claims}
                  onSelectPaper={(p) => setSelectedPaper(p)}
                />
              )}

              {activeTab === 'trends' && (
                <TrendTimelineView
                  trends={payload.trends}
                  papers={payload.papers}
                  onSelectPaper={(p) => setSelectedPaper(p)}
                />
              )}

              {activeTab === 'clusters' && (
                <TopicClustersView
                  papers={payload.papers}
                  trends={payload.trends}
                  selectedTopic={selectedTopic}
                  onSelectTopic={(t) => setSelectedTopic(t)}
                  onSelectPaper={(p) => setSelectedPaper(p)}
                />
              )}
            </div>
          ) : (
            /* Welcome / Empty Canvas */
            <div className="py-16 text-center max-w-xl mx-auto space-y-4">
              <div className="w-12 h-12 rounded bg-[#1d4ed8] text-white flex items-center justify-center font-bold font-mono text-xl mx-auto">
                IBM
              </div>
              <h2 className="text-lg font-semibold text-[#0f172a]">
                Agentic Literature Research Companion
              </h2>
              <p className="text-xs text-[#64748b] leading-relaxed">
                Enter an empirical inquiry on the left rail or pick one of the curated conflicting research topics to trigger live multi-source retrieval across OpenAlex and arXiv, structured claim extraction, and Citation Firewall verification.
              </p>
              <div className="pt-4 flex justify-center">
                <button
                  onClick={() => handleSearch(demoTopics[0]?.query || 'direct preference optimization vs rlhf out-of-distribution reasoning')}
                  className="px-4 py-2 bg-[#1d4ed8] text-white rounded text-xs font-mono font-medium hover:bg-[#1e40af] transition-colors"
                >
                  Run Demo: DPO vs RLHF Generalization →
                </button>
              </div>
            </div>
          )}
        </main>
      </div>

      {/* Verified Source Drawer */}
      <SourceDrawer
        paper={selectedPaper}
        claims={payload?.claims || []}
        contradictions={payload?.contradictions || []}
        gaps={payload?.gaps || []}
        onClose={() => setSelectedPaper(null)}
      />

      {/* Contradiction Side-by-Side Evidence Modal */}
      {selectedContradiction && (
        <EvidenceModal
          contradiction={selectedContradiction}
          papers={payload?.papers || []}
          claims={payload?.claims || []}
          onClose={() => setSelectedContradiction(null)}
          onOpenPaper={(p) => {
            setSelectedContradiction(null);
            setSelectedPaper(p);
          }}
        />
      )}

      {/* Check My Chart Multimodal Modal */}
      {showCheckChart && (
        <CheckChartModal
          sessionId={sessionId}
          onClose={() => setShowCheckChart(false)}
          onOpenPaper={(p) => {
            setShowCheckChart(false);
            setSelectedPaper(p);
          }}
        />
      )}

      {/* Citation Firewall Audit Modal */}
      {showFirewallAudit && (
        <FirewallAuditModal
          firewall={payload?.firewall || { blocked_count: 0, blocked_samples: [] }}
          onClose={() => setShowFirewallAudit(false)}
        />
      )}
    </div>
  );
};
export default App;
