/**
 * Medical Imaging Analysis Agent - TypeScript Types
 * 
 * These types mirror the Pydantic schemas in backend/schemas/models.py
 * Keep in sync manually when backend changes.
 */

// =============================================================================
// ENUMS
// =============================================================================

export type Severity = 'mild' | 'moderate' | 'severe';

export type ConfidenceLevel = 'low' | 'medium' | 'high';

export type AnalysisStep = 
  | 'analyzing' 
  | 'searching' 
  | 'reviewing' 
  | 'reanalyzing' 
  | 'finalizing' 
  | 'completed' 
  | 'failed';

// =============================================================================
// INPUT TYPES
// =============================================================================

export interface ClinicalContext {
  age?: number | null;
  sex?: string | null;
  symptoms: string[];
  duration?: string | null;
  relevant_history: string[];
  reason_for_exam?: string | null;
}

// =============================================================================
// CORE ANALYSIS TYPES
// =============================================================================

export interface Finding {
  description: string;
  location: string;
  severity: Severity;
  evidence: string;
}

export interface Diagnosis {
  condition: string;
  icd_code: string;
  reasoning: string;
}

export interface ConfidenceAssessment {
  score: number;
  level: ConfidenceLevel;
  reasoning: string;
  limitations: string[];
}

export interface MedicalAnalysis {
  clinical_context?: ClinicalContext | null;
  findings: Finding[];
  primary_diagnosis: Diagnosis;
  differential_diagnoses: Diagnosis[];
  confidence: ConfidenceAssessment;
  recommendations: string[];
  summary: string;
}

// =============================================================================
// REVIEW TYPES
// =============================================================================

export interface ReviewFeedback {
  score: number;
  approved: boolean;
  issues: string[];
  suggestions: string[];
  missed_findings: string[];
  confidence_appropriate: boolean;
  reasoning: string;
}

// =============================================================================
// REFERENCE TYPES
// =============================================================================

export interface Reference {
  pmid: string;
  title: string;
  authors: string[];
  abstract: string;
  url: string;
  publication_date: string;
}

// =============================================================================
// PROGRESS TYPES
// =============================================================================

export interface AnalysisProgress {
  step: AnalysisStep;
  status: 'started' | 'completed' | 'failed';
  message: string;
  timestamp?: string;
  data?: Record<string, unknown>;
}

// =============================================================================
// API RESPONSE TYPES
// =============================================================================

export interface AnalysisStartResponse {
  analysis_id: string;
  message: string;
}

export interface AnalysisStatusResponse {
  analysis_id: string;
  status: 'pending' | 'running' | 'completed' | 'failed';
  progress: AnalysisProgress[];
  result?: MedicalAnalysis | null;
  error?: string | null;
}

export interface AnalysisResultResponse {
  analysis_id: string;
  status: 'pending' | 'running' | 'completed' | 'failed';
  analysis?: MedicalAnalysis | null;
  references: Reference[];
  review_feedback?: ReviewFeedback | null;
  error?: string | null;
}

// =============================================================================
// FORM TYPES
// =============================================================================

export interface AnalysisFormData {
  image: File;
  age?: number;
  sex?: string;
  symptoms?: string;
  duration?: string;
  relevant_history?: string;
  reason_for_exam?: string;
}

// =============================================================================
// UI STATE TYPES
// =============================================================================

export interface AnalysisState {
  status: 'idle' | 'uploading' | 'analyzing' | 'completed' | 'error';
  analysisId?: string;
  progress: AnalysisProgress[];
  result?: AnalysisResultResponse;
  error?: string;
}
