/**
 * Analysis Results Page
 * 
 * Displays analysis results for a given analysis ID.
 */

'use client';

import { useEffect, useCallback } from 'react';
import { useParams, useRouter } from 'next/navigation';
import { Activity, ArrowLeft, Loader2 } from 'lucide-react';
import { AnalysisResult, ProgressTracker, Disclaimer } from '@/components';
import { useAnalysisStream } from '@/hooks/useAnalysisStream';

export default function AnalysisPage() {
  const params = useParams();
  const router = useRouter();
  const analysisId = params.id as string;
  
  const { state, loadAnalysis } = useAnalysisStream();
  
  useEffect(() => {
    if (analysisId) {
      loadAnalysis(analysisId);
    }
  }, [analysisId, loadAnalysis]);
  
  const handleBack = useCallback(() => {
    router.push('/');
  }, [router]);
  
  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 print:hidden">
        <div className="max-w-4xl mx-auto px-4 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <button
                onClick={handleBack}
                className="p-2 text-gray-500 hover:text-gray-700 hover:bg-gray-100 rounded-lg"
              >
                <ArrowLeft className="w-5 h-5" />
              </button>
              <div className="p-2 bg-blue-100 rounded-lg">
                <Activity className="w-6 h-6 text-blue-600" />
              </div>
              <div>
                <h1 className="text-xl font-bold text-gray-900">
                  Analysis Results
                </h1>
                <p className="text-sm text-gray-500 font-mono">
                  ID: {analysisId?.slice(0, 8)}...
                </p>
              </div>
            </div>
            
            <button
              onClick={handleBack}
              className="px-4 py-2 text-sm font-medium text-blue-600 hover:text-blue-700 hover:bg-blue-50 rounded-lg"
            >
              New Analysis
            </button>
          </div>
        </div>
      </header>
      
      {/* Disclaimer Banner */}
      <Disclaimer variant="banner" />
      
      {/* Main Content */}
      <main className="max-w-4xl mx-auto px-4 py-8">
        {state.status === 'analyzing' && !state.result && (
          <div className="space-y-8">
            <div className="text-center">
              <h2 className="text-2xl font-bold text-gray-900 mb-2">
                Analysis in Progress
              </h2>
              <p className="text-gray-600">
                Please wait while we complete the analysis...
              </p>
            </div>
            
            <ProgressTracker
              progress={state.progress}
              currentStatus="analyzing"
            />
          </div>
        )}
        
        {state.status === 'completed' && state.result && (
          <AnalysisResult
            result={state.result}
            analysisId={analysisId}
          />
        )}
        
        {state.status === 'error' && (
          <div className="space-y-6">
            <div className="bg-red-50 border border-red-200 rounded-lg p-6 text-center">
              <h2 className="text-lg font-semibold text-red-700 mb-2">
                Analysis Failed
              </h2>
              <p className="text-red-600">{state.error || 'An error occurred'}</p>
            </div>
            
            <div className="text-center">
              <button
                onClick={handleBack}
                className="px-6 py-3 bg-blue-600 text-white font-medium rounded-lg hover:bg-blue-700"
              >
                Try Again
              </button>
            </div>
          </div>
        )}
        
        {state.status === 'idle' && (
          <div className="flex items-center justify-center py-12">
            <Loader2 className="w-8 h-8 text-gray-400 animate-spin" />
          </div>
        )}
      </main>
      
      {/* Print styles */}
      <style jsx global>{`
        @media print {
          body {
            background: white !important;
          }
          .print\\:hidden {
            display: none !important;
          }
        }
      `}</style>
    </div>
  );
}
