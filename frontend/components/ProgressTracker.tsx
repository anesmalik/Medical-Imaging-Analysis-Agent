/**
 * ProgressTracker Component
 * 
 * Step-by-step progress display with real-time updates.
 */

'use client';

import { Check, Loader2, AlertCircle, Search, Brain, ClipboardCheck, RefreshCw, CheckCircle } from 'lucide-react';
import type { AnalysisProgress, AnalysisStep } from '@/types/analysis';

interface ProgressTrackerProps {
  progress: AnalysisProgress[];
  currentStatus: 'uploading' | 'analyzing' | 'completed' | 'error';
}

interface Step {
  key: AnalysisStep;
  label: string;
  icon: React.ComponentType<{ className?: string }>;
}

const STEPS: Step[] = [
  { key: 'analyzing', label: 'Analyzing Image', icon: Brain },
  { key: 'searching', label: 'Searching Literature', icon: Search },
  { key: 'reviewing', label: 'Quality Review', icon: ClipboardCheck },
  { key: 'finalizing', label: 'Finalizing', icon: CheckCircle },
];

export function ProgressTracker({ progress, currentStatus }: ProgressTrackerProps) {
  // Get the latest status for each step
  const stepStatus = new Map<AnalysisStep, 'pending' | 'active' | 'completed' | 'failed'>();
  
  progress.forEach(p => {
    if (p.status === 'started') {
      stepStatus.set(p.step, 'active');
    } else if (p.status === 'completed') {
      stepStatus.set(p.step, 'completed');
    } else if (p.status === 'failed') {
      stepStatus.set(p.step, 'failed');
    }
  });
  
  // Check for reanalyze step
  const hasReanalysis = progress.some(p => p.step === 'reanalyzing');
  
  return (
    <div className="w-full max-w-md mx-auto">
      <div className="space-y-4">
        {STEPS.map((step, index) => {
          const status = stepStatus.get(step.key) || 'pending';
          const Icon = step.icon;
          
          return (
            <div key={step.key} className="flex items-center gap-4">
              {/* Step indicator */}
              <div
                className={`
                  flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center
                  transition-colors duration-300
                  ${status === 'completed' ? 'bg-green-100 text-green-600' : ''}
                  ${status === 'active' ? 'bg-blue-100 text-blue-600' : ''}
                  ${status === 'pending' ? 'bg-gray-100 text-gray-400' : ''}
                  ${status === 'failed' ? 'bg-red-100 text-red-600' : ''}
                `}
              >
                {status === 'completed' && <Check className="w-5 h-5" />}
                {status === 'active' && <Loader2 className="w-5 h-5 animate-spin" />}
                {status === 'pending' && <Icon className="w-5 h-5" />}
                {status === 'failed' && <AlertCircle className="w-5 h-5" />}
              </div>
              
              {/* Step label and message */}
              <div className="flex-1 min-w-0">
                <p
                  className={`
                    font-medium
                    ${status === 'completed' ? 'text-green-700' : ''}
                    ${status === 'active' ? 'text-blue-700' : ''}
                    ${status === 'pending' ? 'text-gray-400' : ''}
                    ${status === 'failed' ? 'text-red-700' : ''}
                  `}
                >
                  {step.label}
                </p>
                {status === 'active' && (
                  <p className="text-sm text-gray-500 truncate">
                    {progress.filter(p => p.step === step.key).pop()?.message || 'Processing...'}
                  </p>
                )}
              </div>
              
              {/* Connector line */}
              {index < STEPS.length - 1 && (
                <div
                  className={`
                    absolute left-5 mt-10 w-0.5 h-4
                    ${status === 'completed' ? 'bg-green-200' : 'bg-gray-200'}
                  `}
                  style={{ marginLeft: '19px', marginTop: '44px' }}
                />
              )}
            </div>
          );
        })}
        
        {/* Reanalysis indicator */}
        {hasReanalysis && (
          <div className="flex items-center gap-4 pl-2">
            <div className="flex-shrink-0 w-6 h-6 rounded-full bg-yellow-100 text-yellow-600 flex items-center justify-center">
              <RefreshCw className="w-4 h-4" />
            </div>
            <p className="text-sm text-yellow-700">
              Reanalysis requested by reviewer
            </p>
          </div>
        )}
      </div>
      
      {/* Overall status */}
      <div className="mt-6 text-center">
        {currentStatus === 'analyzing' && (
          <p className="text-sm text-gray-500">
            Analysis in progress... This may take 30-60 seconds.
          </p>
        )}
        {currentStatus === 'completed' && (
          <p className="text-sm text-green-600 font-medium">
            ✓ Analysis complete
          </p>
        )}
        {currentStatus === 'error' && (
          <p className="text-sm text-red-600 font-medium">
            Analysis failed. Please try again.
          </p>
        )}
      </div>
    </div>
  );
}
