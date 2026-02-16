/**
 * Home Page
 * 
 * Main upload page for medical image analysis.
 */

'use client';

import { useRouter } from 'next/navigation';
import { Activity } from 'lucide-react';
import { ImageUpload, ProgressTracker, Disclaimer } from '@/components';
import { useAnalysisStream } from '@/hooks/useAnalysisStream';

export default function HomePage() {
  const router = useRouter();
  const { state, analyze } = useAnalysisStream();
  
  const handleSubmit = async (data: Parameters<typeof analyze>[0]) => {
    try {
      const analysisId = await analyze(data);
      // Navigate to results page
      router.push(`/analysis/${analysisId}`);
    } catch (error) {
      console.error('Analysis failed:', error);
    }
  };
  
  const isLoading = state.status === 'uploading' || state.status === 'analyzing';
  
  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200">
        <div className="max-w-4xl mx-auto px-4 py-4">
          <div className="flex items-center gap-3">
            <div className="p-2 bg-blue-100 rounded-lg">
              <Activity className="w-6 h-6 text-blue-600" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-gray-900">
                Medical Imaging Analysis
              </h1>
              <p className="text-sm text-gray-500">
                AI-powered radiological image analysis
              </p>
            </div>
          </div>
        </div>
      </header>
      
      {/* Disclaimer Banner */}
      <Disclaimer variant="banner" />
      
      {/* Main Content */}
      <main className="max-w-4xl mx-auto px-4 py-8">
        {state.status === 'idle' || state.status === 'error' ? (
          <div className="space-y-8">
            {/* Instructions */}
            <div className="text-center">
              <h2 className="text-2xl font-bold text-gray-900 mb-2">
                Upload a Medical Image
              </h2>
              <p className="text-gray-600 max-w-lg mx-auto">
                Upload a chest X-ray, CT scan, MRI, or other medical image for 
                AI-assisted analysis. Optionally provide clinical context for 
                more accurate results.
              </p>
            </div>
            
            {/* Error message */}
            {state.status === 'error' && state.error && (
              <div className="bg-red-50 border border-red-200 rounded-lg p-4 text-center">
                <p className="text-red-600">{state.error}</p>
              </div>
            )}
            
            {/* Upload form */}
            <ImageUpload onSubmit={handleSubmit} isLoading={isLoading} />
            
            {/* Features */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4 mt-12">
              <div className="bg-white border border-gray-200 rounded-lg p-4 text-center">
                <div className="w-10 h-10 bg-blue-100 rounded-full flex items-center justify-center mx-auto mb-3">
                  <span className="text-xl">🔬</span>
                </div>
                <h3 className="font-medium text-gray-900 mb-1">
                  Detailed Analysis
                </h3>
                <p className="text-sm text-gray-500">
                  Identifies findings with evidence and anatomical location
                </p>
              </div>
              
              <div className="bg-white border border-gray-200 rounded-lg p-4 text-center">
                <div className="w-10 h-10 bg-green-100 rounded-full flex items-center justify-center mx-auto mb-3">
                  <span className="text-xl">✓</span>
                </div>
                <h3 className="font-medium text-gray-900 mb-1">
                  Quality Review
                </h3>
                <p className="text-sm text-gray-500">
                  Multi-agent review system ensures analysis quality
                </p>
              </div>
              
              <div className="bg-white border border-gray-200 rounded-lg p-4 text-center">
                <div className="w-10 h-10 bg-purple-100 rounded-full flex items-center justify-center mx-auto mb-3">
                  <span className="text-xl">📚</span>
                </div>
                <h3 className="font-medium text-gray-900 mb-1">
                  Literature Search
                </h3>
                <p className="text-sm text-gray-500">
                  Finds relevant PubMed references to support findings
                </p>
              </div>
            </div>
          </div>
        ) : (
          /* Progress view */
          <div className="space-y-8">
            <div className="text-center">
              <h2 className="text-2xl font-bold text-gray-900 mb-2">
                Analyzing Image
              </h2>
              <p className="text-gray-600">
                Please wait while we analyze your medical image...
              </p>
            </div>
            
            <ProgressTracker
              progress={state.progress}
              currentStatus={state.status as 'uploading' | 'analyzing' | 'completed' | 'error'}
            />
          </div>
        )}
      </main>
      
      {/* Footer */}
      <footer className="mt-auto border-t border-gray-200 bg-white">
        <div className="max-w-4xl mx-auto px-4 py-4">
          <p className="text-center text-sm text-gray-500">
            Powered by GPT-4o Vision • For educational purposes only
          </p>
        </div>
      </footer>
    </div>
  );
}
