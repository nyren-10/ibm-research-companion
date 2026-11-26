import React, { useEffect, useRef } from 'react';
import cytoscape from 'cytoscape';
import { Paper, Claim, Contradiction, GraphData } from '../../types';
import { AlertTriangle, ZoomIn, ZoomOut, RotateCcw } from 'lucide-react';

interface ClaimGraphViewProps {
  papers: Paper[];
  claims: Claim[];
  contradictions: Contradiction[];
  graphData: GraphData;
  onSelectPaper: (paper: Paper) => void;
  onSelectContradiction: (contra: Contradiction) => void;
}

export const ClaimGraphView: React.FC<ClaimGraphViewProps> = ({
  papers,
  claims,
  contradictions,
  graphData,
  onSelectPaper,
  onSelectContradiction
}) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const cyRef = useRef<cytoscape.Core | null>(null);

  useEffect(() => {
    if (!containerRef.current) return;

    const elements: cytoscape.ElementDefinition[] = [];

    // Nodes (papers and claims)
    graphData.nodes.forEach(n => {
      const isPaper = n.type === 'paper';
      elements.push({
        data: {
          id: n.id,
          label: n.label,
          type: n.type,
          color: isPaper ? '#1d4ed8' : '#64748b',
          size: isPaper ? 36 : 22,
          shape: isPaper ? 'ellipse' : 'round-rectangle'
        }
      });
    });

    // Edges
    graphData.edges.forEach(e => {
      const isContra = e.relation === 'contradicts';
      elements.push({
        data: {
          id: e.id,
          source: e.source,
          target: e.target,
          relation: e.relation,
          color: isContra ? '#be123c' : '#cbd5e1',
          width: isContra ? 3.5 : 1.2,
          lineStyle: isContra ? 'solid' : 'dashed'
        }
      });
    });

    const cy = cytoscape({
      container: containerRef.current,
      elements: elements,
      style: [
        {
          selector: 'node',
          style: {
            'label': 'data(label)',
            'font-size': '10px',
            'font-family': 'IBM Plex Sans, sans-serif',
            'text-valign': 'bottom',
            'text-margin-y': 4,
            'text-wrap': 'ellipsis',
            'text-max-width': '110px',
            'background-color': 'data(color)',
            'color': '#0f172a',
            'width': 'data(size)',
            'height': 'data(size)',
            'shape': 'data(shape)' as any,
            'border-width': 1.5,
            'border-color': '#ffffff'
          }
        },
        {
          selector: 'edge',
          style: {
            'width': 'data(width)',
            'line-color': 'data(color)',
            'line-style': 'data(lineStyle)' as any,
            'target-arrow-color': 'data(color)',
            'target-arrow-shape': 'triangle',
            'curve-style': 'bezier',
            'opacity': 0.85
          }
        },
        {
          selector: 'edge[relation = "contradicts"]',
          style: {
            'line-color': '#be123c',
            'target-arrow-color': '#be123c',
            'opacity': 1.0,
            'z-index': 10
          }
        }
      ],
      layout: {
        name: 'cose',
        animate: false,
        padding: 40,
        nodeRepulsion: () => 6000
      }
    });

    cy.on('tap', 'node', (evt) => {
      const nodeId = evt.target.id();
      const targetPaper = papers.find(p => p.id === nodeId);
      if (targetPaper) {
        onSelectPaper(targetPaper);
      }
    });

    cy.on('tap', 'edge', (evt) => {
      const edgeData = evt.target.data();
      if (edgeData.relation === 'contradicts') {
        const contra = contradictions.find(
          c => (c.claim_a_id === edgeData.source && c.claim_b_id === edgeData.target) ||
               (c.claim_a_id === edgeData.target && c.claim_b_id === edgeData.source)
        );
        if (contra) {
          onSelectContradiction(contra);
        }
      }
    });

    cyRef.current = cy;

    return () => {
      cy.destroy();
    };
  }, [papers, claims, contradictions, graphData, onSelectPaper, onSelectContradiction]);

  const handleZoomIn = () => cyRef.current?.zoom(cyRef.current.zoom() * 1.25);
  const handleZoomOut = () => cyRef.current?.zoom(cyRef.current.zoom() * 0.8);
  const handleReset = () => cyRef.current?.fit();

  return (
    <div className="space-y-4">
      {/* Canvas Top Bar */}
      <div className="flex items-center justify-between pb-2 border-b border-[#e2e8f0]">
        <div>
          <h2 className="text-sm font-semibold text-[#0f172a] uppercase font-mono tracking-wider flex items-center space-x-2">
            <span>Claim Knowledge & Contradiction Graph</span>
          </h2>
          <p className="text-xs text-[#64748b]">
            Empirical claims mapped to source papers. Highlighted red edges denote detected empirical contradictions. Click an edge to inspect evidence.
          </p>
        </div>

        <div className="flex items-center space-x-3">
          <div className="flex items-center space-x-2 text-[11px] font-mono text-[#64748b] bg-[#fff1f2] px-2.5 py-1 rounded border border-[#fecdd3]">
            <span className="w-2.5 h-2.5 rounded-full bg-[#be123c]" />
            <span className="text-[#be123c] font-semibold">{contradictions.length} Contradictions Detected</span>
          </div>

          <div className="flex items-center space-x-1 border border-[#e2e8f0] rounded bg-white p-0.5">
            <button onClick={handleZoomIn} className="p-1 rounded hover:bg-[#f1f5f9] text-[#475569]">
              <ZoomIn className="w-4 h-4" />
            </button>
            <button onClick={handleZoomOut} className="p-1 rounded hover:bg-[#f1f5f9] text-[#475569]">
              <ZoomOut className="w-4 h-4" />
            </button>
            <button onClick={handleReset} className="p-1 rounded hover:bg-[#f1f5f9] text-[#475569]">
              <RotateCcw className="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>

      {/* Cytoscape Graph Canvas */}
      <div
        ref={containerRef}
        className="w-full h-[480px] bg-white rounded border border-[#e2e8f0] relative"
      />

      {/* Contradiction Cards Bar */}
      {contradictions.length > 0 && (
        <div className="space-y-2">
          <h3 className="text-xs font-semibold uppercase tracking-wider font-mono text-[#0f172a]">
            Detected Contradictions Ledger ({contradictions.length})
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            {contradictions.map((contra) => (
              <div
                key={contra.id}
                onClick={() => onSelectContradiction(contra)}
                className="p-3 bg-[#fff1f2] border border-[#fecdd3] hover:border-[#be123c] rounded cursor-pointer transition-all"
              >
                <div className="flex items-center justify-between mb-1">
                  <span className="text-xs font-bold text-[#be123c] flex items-center space-x-1">
                    <AlertTriangle className="w-3.5 h-3.5" />
                    <span>Conflict: {contra.shared_dataset} ({contra.shared_metric})</span>
                  </span>
                  <span className="text-[10px] font-mono uppercase bg-white px-1.5 py-0.5 rounded text-[#be123c] font-semibold border border-[#fecdd3]">
                    {contra.conflict_type}
                  </span>
                </div>
                <p className="text-xs text-[#881337] line-clamp-2 leading-relaxed">
                  {contra.rationale}
                </p>
                <div className="mt-2 text-[11px] font-mono text-[#be123c] font-medium flex items-center space-x-1">
                  <span>Click to compare side-by-side evidence</span>
                  <span>→</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};
