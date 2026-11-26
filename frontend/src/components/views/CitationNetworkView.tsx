import React, { useEffect, useRef } from 'react';
import cytoscape from 'cytoscape';
import { Paper, GraphData } from '../../types';
import { ZoomIn, ZoomOut, RotateCcw, Info } from 'lucide-react';

interface CitationNetworkViewProps {
  papers: Paper[];
  graphData: GraphData;
  onSelectPaper: (paper: Paper) => void;
}

export const CitationNetworkView: React.FC<CitationNetworkViewProps> = ({
  papers,
  graphData,
  onSelectPaper
}) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const cyRef = useRef<cytoscape.Core | null>(null);

  useEffect(() => {
    if (!containerRef.current) return;

    // Filter nodes for paper type
    const paperNodes = graphData.nodes
      .filter(n => n.type === 'paper')
      .map(n => {
        const citations = n.citations || 10;
        const size = Math.max(28, Math.min(65, 25 + Math.log(citations + 1) * 4));
        const year = n.year || 2023;
        
        // Year based editorial color palette
        let color = '#475569'; // default slate
        if (year >= 2024) color = '#1d4ed8'; // blue
        else if (year === 2023) color = '#0284c7'; // sky
        else if (year === 2022) color = '#0f766e'; // teal

        return {
          data: {
            id: n.id,
            label: n.label,
            year: year,
            citations: citations,
            size: size,
            color: color
          }
        };
      });

    const paperIds = new Set(paperNodes.map(pn => pn.data.id));

    // Filter edges between papers
    const citationEdges = graphData.edges
      .filter(e => paperIds.has(e.source) && paperIds.has(e.target))
      .map(e => ({
        data: {
          id: e.id,
          source: e.source,
          target: e.target
        }
      }));

    const cy = cytoscape({
      container: containerRef.current,
      elements: [...paperNodes, ...citationEdges],
      style: [
        {
          selector: 'node',
          style: {
            'label': 'data(label)',
            'font-size': '10px',
            'font-family': 'IBM Plex Sans, sans-serif',
            'font-weight': 500,
            'text-valign': 'bottom',
            'text-margin-y': 5,
            'text-wrap': 'ellipsis',
            'text-max-width': '120px',
            'background-color': 'data(color)',
            'color': '#0f172a',
            'width': 'data(size)',
            'height': 'data(size)',
            'border-width': 2,
            'border-color': '#ffffff'
          }
        },
        {
          selector: 'edge',
          style: {
            'width': 1.5,
            'line-color': '#cbd5e1',
            'target-arrow-color': '#94a3b8',
            'target-arrow-shape': 'triangle',
            'curve-style': 'bezier',
            'opacity': 0.7
          }
        },
        {
          selector: 'node:selected',
          style: {
            'border-width': 3,
            'border-color': '#be123c',
            'border-opacity': 1
          }
        }
      ],
      layout: {
        name: 'cose',
        animate: false,
        padding: 40,
        nodeRepulsion: () => 4500
      }
    });

    cy.on('tap', 'node', (evt) => {
      const nodeId = evt.target.id();
      const targetPaper = papers.find(p => p.id === nodeId);
      if (targetPaper) {
        onSelectPaper(targetPaper);
      }
    });

    cyRef.current = cy;

    return () => {
      cy.destroy();
    };
  }, [papers, graphData, onSelectPaper]);

  const handleZoomIn = () => cyRef.current?.zoom(cyRef.current.zoom() * 1.25);
  const handleZoomOut = () => cyRef.current?.zoom(cyRef.current.zoom() * 0.8);
  const handleReset = () => cyRef.current?.fit();

  return (
    <div className="space-y-3">
      {/* Canvas Top Bar */}
      <div className="flex items-center justify-between pb-2 border-b border-[#e2e8f0]">
        <div>
          <h2 className="text-sm font-semibold text-[#0f172a] uppercase font-mono tracking-wider">
            Citation Network Topology
          </h2>
          <p className="text-xs text-[#64748b]">
            Nodes represent retrieved papers sized by citations and colored by year. Click any node to open the verified source drawer.
          </p>
        </div>

        {/* Graph Controls & Legend */}
        <div className="flex items-center space-x-3">
          <div className="hidden sm:flex items-center space-x-2 text-[11px] font-mono text-[#64748b] bg-[#f8fafc] px-2.5 py-1 rounded border border-[#e2e8f0]">
            <span className="flex items-center space-x-1">
              <span className="w-2.5 h-2.5 rounded-full bg-[#1d4ed8]" />
              <span>2024+</span>
            </span>
            <span className="flex items-center space-x-1">
              <span className="w-2.5 h-2.5 rounded-full bg-[#0284c7]" />
              <span>2023</span>
            </span>
            <span className="flex items-center space-x-1">
              <span className="w-2.5 h-2.5 rounded-full bg-[#475569]" />
              <span>Earlier</span>
            </span>
          </div>

          <div className="flex items-center space-x-1 border border-[#e2e8f0] rounded bg-white p-0.5">
            <button
              onClick={handleZoomIn}
              className="p-1 rounded hover:bg-[#f1f5f9] text-[#475569]"
              title="Zoom In"
            >
              <ZoomIn className="w-4 h-4" />
            </button>
            <button
              onClick={handleZoomOut}
              className="p-1 rounded hover:bg-[#f1f5f9] text-[#475569]"
              title="Zoom Out"
            >
              <ZoomOut className="w-4 h-4" />
            </button>
            <button
              onClick={handleReset}
              className="p-1 rounded hover:bg-[#f1f5f9] text-[#475569]"
              title="Reset View"
            >
              <RotateCcw className="w-4 h-4" />
            </button>
          </div>
        </div>
      </div>

      {/* Cytoscape Container */}
      <div
        ref={containerRef}
        className="w-full h-[520px] bg-white rounded border border-[#e2e8f0] relative"
      />
    </div>
  );
};
