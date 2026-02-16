/**
 * Medical Imaging Analysis Agent - API Client
 * 
 * Functions to interact with the FastAPI backend.
 */

import type {
  AnalysisStartResponse,
  AnalysisStatusResponse,
  AnalysisResultResponse,
  AnalysisFormData,
} from '@/types/analysis';

// =============================================================================
// CONFIGURATION
// =============================================================================

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

// =============================================================================
// API FUNCTIONS
// =============================================================================

/**
 * Start a new analysis by uploading an image.
 */
export async function startAnalysis(data: AnalysisFormData): Promise<AnalysisStartResponse> {
  const formData = new FormData();
  
  // Required: image file
  formData.append('image', data.image);
  
  // Optional: clinical context
  if (data.age !== undefined) {
    formData.append('age', data.age.toString());
  }
  if (data.sex) {
    formData.append('sex', data.sex);
  }
  if (data.symptoms) {
    formData.append('symptoms', data.symptoms);
  }
  if (data.duration) {
    formData.append('duration', data.duration);
  }
  if (data.relevant_history) {
    formData.append('relevant_history', data.relevant_history);
  }
  if (data.reason_for_exam) {
    formData.append('reason_for_exam', data.reason_for_exam);
  }
  
  try {
    const response = await fetch(`${API_BASE_URL}/api/analyze`, {
      method: 'POST',
      body: formData,
    });
    
    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Upload failed' }));
      throw new Error(error.detail || 'Failed to start analysis');
    }
    
    return response.json();
  } catch (error) {
    if (error instanceof TypeError && error.message.includes('fetch')) {
      throw new Error('Cannot connect to server. Please ensure the backend is running on ' + API_BASE_URL);
    }
    throw error;
  }
}

/**
 * Get the current status of an analysis.
 */
export async function getAnalysisStatus(analysisId: string): Promise<AnalysisStatusResponse> {
  const response = await fetch(`${API_BASE_URL}/api/analyze/${analysisId}/status`);
  
  if (!response.ok) {
    if (response.status === 404) {
      throw new Error('Analysis not found');
    }
    throw new Error('Failed to get analysis status');
  }
  
  return response.json();
}

/**
 * Get the final result of an analysis.
 */
export async function getAnalysisResult(analysisId: string): Promise<AnalysisResultResponse> {
  const response = await fetch(`${API_BASE_URL}/api/analyze/${analysisId}`);
  
  if (!response.ok) {
    if (response.status === 404) {
      throw new Error('Analysis not found');
    }
    throw new Error('Failed to get analysis result');
  }
  
  return response.json();
}

/**
 * Create an EventSource for streaming progress updates.
 */
export function createProgressStream(analysisId: string): EventSource {
  return new EventSource(`${API_BASE_URL}/api/analyze/${analysisId}/stream`);
}

/**
 * Poll for analysis completion (fallback if SSE doesn't work).
 */
export async function pollForCompletion(
  analysisId: string,
  onProgress?: (status: AnalysisStatusResponse) => void,
  intervalMs: number = 1000,
  maxAttempts: number = 120
): Promise<AnalysisResultResponse> {
  let attempts = 0;
  
  while (attempts < maxAttempts) {
    const status = await getAnalysisStatus(analysisId);
    
    if (onProgress) {
      onProgress(status);
    }
    
    if (status.status === 'completed' || status.status === 'failed') {
      return getAnalysisResult(analysisId);
    }
    
    await new Promise(resolve => setTimeout(resolve, intervalMs));
    attempts++;
  }
  
  throw new Error('Analysis timed out');
}
