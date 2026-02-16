/**
 * ReviewTrace Component
 * 
 * Collapsible display of reviewer agent feedback.
 */

'use client';

import { useState } from 'react';
import { ClipboardCheck, ChevronDown, ChevronUp, CheckCircle, AlertCircle, Lightbulb, Eye } from 'lucide-react';
import type { ReviewFeedback } from '@/types/analysis';

interface ReviewTraceProps {
  review: ReviewFeedback;
}

export function ReviewTrace({ review }: ReviewTraceProps) {
  const [expanded, setExpanded] = useState(false);
  
  const scorePercentage = Math.round(review.score * 100);
  
  return (
    <div className="border border-gray-200 rounded-lg overflow-hidden">
      {/* Header - always visible */}
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full flex items-center justify-between p-4 bg-gray-50 hover:bg-gray-100 transition-colors"
      >
        <div className="flex items-center gap-3">
          <ClipboardCheck className="w-5 h-5 text-gray-500" />
          <span className="font-medium text-gray-700">Quality Review</span>
          
          {/* Approval badge */}
          {review.approved ? (
            <span className="flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium bg-green-100 text-green-700">
              <CheckCircle className="w-3 h-3" />
              Approved
            </span>
          ) : (
            <span className="flex items-center gap-1 px-2 py-0.5 rounded-full text-xs font-medium bg-yellow-100 text-yellow-700">
              <AlertCircle className="w-3 h-3" />
              Needs Review
            </span>
          )}
          
          {/* Score */}
          <span className="text-sm text-gray-500">
            Score: {scorePercentage}%
          </span>
        </div>
        
        {expanded ? (
          <ChevronUp className="w-5 h-5 text-gray-400" />
        ) : (
          <ChevronDown className="w-5 h-5 text-gray-400" />
        )}
      </button>
      
      {/* Expanded content */}
      {expanded && (
        <div className="p-4 space-y-4 border-t border-gray-200">
          {/* Reasoning */}
          <div>
            <p className="text-sm text-gray-600">{review.reasoning}</p>
          </div>
          
          {/* Confidence appropriate */}
          <div className="flex items-center gap-2">
            <span className="text-sm text-gray-500">Confidence appropriate:</span>
            {review.confidence_appropriate ? (
              <span className="text-sm text-green-600 font-medium">Yes</span>
            ) : (
              <span className="text-sm text-yellow-600 font-medium">Needs adjustment</span>
            )}
          </div>
          
          {/* Issues */}
          {review.issues.length > 0 && (
            <div>
              <h4 className="flex items-center gap-2 text-sm font-medium text-gray-700 mb-2">
                <AlertCircle className="w-4 h-4 text-yellow-500" />
                Issues Found
              </h4>
              <ul className="space-y-1">
                {review.issues.map((issue, index) => (
                  <li key={index} className="text-sm text-gray-600 flex items-start gap-2">
                    <span className="text-yellow-500 mt-1">•</span>
                    {issue}
                  </li>
                ))}
              </ul>
            </div>
          )}
          
          {/* Suggestions */}
          {review.suggestions.length > 0 && (
            <div>
              <h4 className="flex items-center gap-2 text-sm font-medium text-gray-700 mb-2">
                <Lightbulb className="w-4 h-4 text-blue-500" />
                Suggestions
              </h4>
              <ul className="space-y-1">
                {review.suggestions.map((suggestion, index) => (
                  <li key={index} className="text-sm text-gray-600 flex items-start gap-2">
                    <span className="text-blue-500 mt-1">•</span>
                    {suggestion}
                  </li>
                ))}
              </ul>
            </div>
          )}
          
          {/* Missed findings */}
          {review.missed_findings.length > 0 && (
            <div>
              <h4 className="flex items-center gap-2 text-sm font-medium text-gray-700 mb-2">
                <Eye className="w-4 h-4 text-purple-500" />
                Potentially Missed
              </h4>
              <ul className="space-y-1">
                {review.missed_findings.map((finding, index) => (
                  <li key={index} className="text-sm text-gray-600 flex items-start gap-2">
                    <span className="text-purple-500 mt-1">•</span>
                    {finding}
                  </li>
                ))}
              </ul>
            </div>
          )}
        </div>
      )}
    </div>
  );
}
