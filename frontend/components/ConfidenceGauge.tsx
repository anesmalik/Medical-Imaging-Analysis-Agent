/**
 * ConfidenceGauge Component
 * 
 * Visual confidence meter with score and level.
 */

'use client';

import type { ConfidenceAssessment } from '@/types/analysis';

interface ConfidenceGaugeProps {
  confidence: ConfidenceAssessment;
}

export function ConfidenceGauge({ confidence }: ConfidenceGaugeProps) {
  const percentage = Math.round(confidence.score * 100);
  
  // Color based on level
  const getColor = () => {
    switch (confidence.level) {
      case 'high':
        return { bg: 'bg-green-500', text: 'text-green-700', light: 'bg-green-100' };
      case 'medium':
        return { bg: 'bg-yellow-500', text: 'text-yellow-700', light: 'bg-yellow-100' };
      case 'low':
        return { bg: 'bg-red-500', text: 'text-red-700', light: 'bg-red-100' };
      default:
        return { bg: 'bg-gray-500', text: 'text-gray-700', light: 'bg-gray-100' };
    }
  };
  
  const colors = getColor();
  
  return (
    <div className="bg-white rounded-lg border border-gray-200 p-4">
      <div className="flex items-center justify-between mb-3">
        <h3 className="font-medium text-gray-900">Confidence</h3>
        <span className={`px-2 py-1 rounded-full text-xs font-medium ${colors.light} ${colors.text}`}>
          {confidence.level.toUpperCase()}
        </span>
      </div>
      
      {/* Progress bar */}
      <div className="relative h-4 bg-gray-200 rounded-full overflow-hidden mb-2">
        <div
          className={`absolute inset-y-0 left-0 ${colors.bg} transition-all duration-500`}
          style={{ width: `${percentage}%` }}
        />
        {/* Threshold markers */}
        <div className="absolute inset-y-0 left-1/2 w-px bg-gray-400 opacity-50" />
        <div className="absolute inset-y-0 left-[80%] w-px bg-gray-400 opacity-50" />
      </div>
      
      {/* Score */}
      <div className="flex items-center justify-between text-sm">
        <span className="text-gray-500">0%</span>
        <span className={`font-bold text-lg ${colors.text}`}>{percentage}%</span>
        <span className="text-gray-500">100%</span>
      </div>
      
      {/* Reasoning */}
      <div className="mt-4">
        <p className="text-sm text-gray-600">{confidence.reasoning}</p>
      </div>
      
      {/* Limitations */}
      {confidence.limitations.length > 0 && (
        <div className="mt-3">
          <p className="text-xs font-medium text-gray-500 mb-1">Limitations:</p>
          <ul className="text-xs text-gray-500 space-y-1">
            {confidence.limitations.map((limitation, index) => (
              <li key={index} className="flex items-start gap-1">
                <span className="text-gray-400">•</span>
                <span>{limitation}</span>
              </li>
            ))}
          </ul>
        </div>
      )}
    </div>
  );
}
