export interface YearCitationCount {
  year: number;
  cited_by_count: number;
}

export interface Paper {
  id: string;
  doi?: string | null;
  arxiv_id?: string | null;
  openalex_id?: string | null;
  title: string;
  authors: string[];
  year?: number | null;
  venue?: string | null;
  abstract?: string | null;
  cited_by_count: number;
  referenced_works: string[];
  concepts: string[];
  topics: string[];
  counts_by_year: YearCitationCount[];
  url?: string | null;
  source_apis: string[];
}

export interface Claim {
  id: string;
  text: string;
  paper_id: string;
  evidence_snippet?: string | null;
  task?: string | null;
  method?: string | null;
  dataset?: string | null;
  metric?: string | null;
  value?: number | null;
  direction: 'improves' | 'degrades' | 'no_effect';
  conditions?: string | null;
  origin: 'literature' | 'user_pdf' | 'user_note' | 'user_chart';
  confidence: number;
}

export interface Contradiction {
  id: string;
  claim_a_id: string;
  claim_b_id: string;
  shared_task?: string | null;
  shared_dataset?: string | null;
  shared_metric?: string | null;
  conflict_type: 'direction' | 'magnitude';
  nli_label: 'contradiction' | 'neutral' | 'entailment';
  rationale: string;
  supporting_paper_ids: string[];
  supporting_claim_ids: string[];
}

export interface Gap {
  id: string;
  method: string;
  untested_target: string;
  neighbor_evidence_count: number;
  supporting_paper_ids: string[];
  supporting_claim_ids: string[];
  gap_score: number;
}

export interface Trend {
  id: string;
  topic: string;
  yearly_counts: Record<string, number>;
  velocity: number;
  supporting_paper_ids: string[];
}

export interface Direction {
  id: string;
  title: string;
  score_breakdown: Record<string, number>;
  rationale: string;
  supporting_paper_ids: string[];
  supporting_claim_ids: string[];
}

export interface ReviewSection {
  id?: string | null;
  heading?: string | null;
  text: string;
  claim_ids: string[];
  paper_ids: string[];
}

export interface LiteratureReview {
  title: string;
  summary?: string | null;
  sections: ReviewSection[];
}

export interface GraphNode {
  id: string;
  label: string;
  type: 'paper' | 'claim' | 'topic' | 'method' | 'dataset' | 'finding';
  year?: number | null;
  citations?: number | null;
  paper_id?: string | null;
  data: Record<string, any>;
}

export interface GraphEdge {
  id: string;
  source: string;
  target: string;
  relation: string;
  weight?: number;
  data: Record<string, any>;
}

export interface GraphData {
  nodes: GraphNode[];
  edges: GraphEdge[];
}

export interface FirewallReport {
  blocked_count: number;
  blocked_samples: Array<{
    entity_type: string;
    entity_id: string;
    reason: string;
    details: Record<string, any>;
    timestamp: string;
  }>;
}

export interface DashboardPayload {
  session_id: string;
  query?: string | null;
  papers: Paper[];
  claims: Claim[];
  contradictions: Contradiction[];
  gaps: Gap[];
  trends: Trend[];
  directions: Direction[];
  review: LiteratureReview;
  graph: GraphData;
  firewall: FirewallReport;
}

export interface DemoTopic {
  id: string;
  title: string;
  query: string;
  conflict_summary: string;
}
