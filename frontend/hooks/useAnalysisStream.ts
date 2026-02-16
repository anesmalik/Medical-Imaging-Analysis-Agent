/**
 * Medical Imaging Analysis Agent - Analysis Stream Hook
 * 
 * React hook for managing analysis state and SSE progress streaming.
 */

'use client';

import { useState, useCallback, useRef, useEffect } from 'react';
import type {
  AnalysisState,
  AnalysisProgress,
  AnalysisFormData,
  AnalysisResultResponse,
} from '@/types/analysis';
import {
  startAnalysis,
  getAnalysisResult,
  createProgressStream,
  pollForCompletion,
} from '@/lib/api';

// =============================================================================
// HOOK
// =============================================================================

export function useAnalysisStream() {
  const [state, setState] = useState<AnalysisState>({
    status: 'idle',
    progress: [],
  });
  
  const eventSourceRef = useRef<EventSource | null>(null);
  
  // Cleanup EventSource on unmount
  useEffect(() => {
    return () => {
      if (eventSourceRef.current) {
        eventSourceRef.current.close();
      }
    };
  }, []);
  
  /**
   * Add a progress update to the state.
   */
  const addProgress = useCallback((progress: AnalysisProgress) => {
    setState(prev => ({
      ...prev,
      progress: [...prev.progress, progress],
    }));
  }, []);
  
  /**
   * Start streaming progress updates via SSE.
   */
  const startStreaming = useCallback((analysisId: string) => {
    // Close existing connection
    if (eventSourceRef.current) {
      eventSourceRef.current.close();
    }
    
    const eventSource = createProgressStream(analysisId);
    eventSourceRef.current = eventSource;
    
    eventSource.onmessage = async (event) => {
      try {
        // Parse the data - backend sends Python dict format, need to handle it
        const dataStr = event.data.replace(/'/g, '"');
        const data = JSON.parse(dataStr);
        
        if (data.done) {
          // Analysis complete, fetch final result
          eventSource.close();
          
          const result = await getAnalysisResult(analysisId);
          
          setState(prev => ({
            ...prev,
            status: result.status === 'completed' ? 'completed' : 'error',
            result,
            error: result.error || undefined,
          }));
        } else if (data.step) {
          // Progress update
          addProgress({
            step: data.step,
            status: data.status,
            message: data.message,
            timestamp: data.timestamp,
          });
        }
      } catch (e) {
        console.error('Failed to parse SSE message:', e);
      }
    };
    
    eventSource.onerror = async () => {
      eventSource.close();
      
      // Fallback to polling
      try {
        const result = await pollForCompletion(analysisId, (status) => {
          // Update progress from polling
          status.progress.forEach((p, i) => {
            setState(prev => {
              if (prev.progress.length <= i) {
                return {
                  ...prev,
                  progress: [...prev.progress, p],
                };
              }
              return prev;
            });
          });
        });
        
        setState(prev => ({
          ...prev,
          status: result.status === 'completed' ? 'completed' : 'error',
          result,
          error: result.error || undefined,
        }));
      } catch (e) {
        setState(prev => ({
          ...prev,
          status: 'error',
          error: e instanceof Error ? e.message : 'Analysis failed',
        }));
      }
    };
  }, [addProgress]);
  
  /**
   * Submit an image for analysis.
   */
  const analyze = useCallback(async (data: AnalysisFormData) => {
    // Reset state
    setState({
      status: 'uploading',
      progress: [],
    });
    
    try {
      // Start the analysis
      const response = await startAnalysis(data);
      
      setState(prev => ({
        ...prev,
        status: 'analyzing',
        analysisId: response.analysis_id,
      }));
      
      // Start streaming progress
      startStreaming(response.analysis_id);
      
      return response.analysis_id;
    } catch (e) {
      setState(prev => ({
        ...prev,
        status: 'error',
        error: e instanceof Error ? e.message : 'Failed to start analysis',
      }));
      throw e;
    }
  }, [startStreaming]);
  
  /**
   * Reset the state to idle.
   */
  const reset = useCallback(() => {
    if (eventSourceRef.current) {
      eventSourceRef.current.close();
    }
    
    setState({
      status: 'idle',
      progress: [],
    });
  }, []);
  
  /**
   * Load an existing analysis by ID.
   */
  const loadAnalysis = useCallback(async (analysisId: string) => {
    setState({
      status: 'analyzing',
      analysisId,
      progress: [],
    });
    
    try {
      const result = await getAnalysisResult(analysisId);
      
      if (result.status === 'completed' || result.status === 'failed') {
        setState({
          status: result.status === 'completed' ? 'completed' : 'error',
          analysisId,
          progress: [],
          result,
          error: result.error || undefined,
        });
      } else {
        // Still running, start streaming
        startStreaming(analysisId);
      }
    } catch (e) {
      setState({
        status: 'error',
        analysisId,
        progress: [],
        error: e instanceof Error ? e.message : 'Failed to load analysis',
      });
    }
  }, [startStreaming]);
  
  return {
    state,
    analyze,
    reset,
    loadAnalysis,
  };
}
