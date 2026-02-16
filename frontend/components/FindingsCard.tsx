/**
 * FindingsCard Component
 * 
 * Display individual findings with severity badges.
 */

'use client';

import { AlertTriangle, AlertCircle, Info } from 'lucide-react';
import type { Finding } from '@/types/analysis';

interface FindingsCardProps {
  findings: Finding[];
}

interface FindingItemProps {
  finding: Finding;
  index: number;
}

function FindingItem({ finding, index }: FindingItemProps) {
  const getSeverityConfig = () => {
    switch (finding.severity) {
      case 'severe':
        return {
          icon: AlertTriangle,
          bg: 'bg-red-50',
          border: 'border-red-200',
          badge: 'bg-red-100 text-red-700',
          iconColor: 'text-red-500',
        };
      case 'moderate':
        return {
          icon: AlertCircle,
          bg: 'bg-yellow-50',
          border: 'border-yellow-200',
          badge: 'bg-yellow-100 text-yellow-700',
          iconColor: 'text-yellow-500',
        };
      case 'mild':
      default:
        return {
          icon: Info,
          bg: 'bg-blue-50',
          border: 'border-blue-200',
          badge: 'bg-blue-100 text-blue-700',
          iconColor: 'text-blue-500',
        };
    }
  };
  
  const config = getSeverityConfig();
  const Icon = config.icon;
  
  return (
    <div className={`${config.bg} ${config.border} border rounded-lg p-4`}>
      <div className="flex items-start gap-3">
        <div className={`flex-shrink-0 mt-0.5 ${config.iconColor}`}>
          <Icon className="w-5 h-5" />
        </div>
        
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap mb-2">
            <h4 className="font-medium text-gray-900">
              Finding {index + 1}
            </h4>
            <span className={`px-2 py-0.5 rounded-full text-xs font-medium ${config.badge}`}>
              {finding.severity.toUpperCase()}
            </span>
          </div>
          
          <p className="text-gray-800 mb-2">{finding.description}</p>
          
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 text-sm">
            <div>
              <span className="text-gray-500">Location: </span>
              <span className="text-gray-700">{finding.location}</span>
            </div>
          </div>
          
          <div className="mt-2 p-2 bg-white bg-opacity-50 rounded">
            <p className="text-xs text-gray-500 mb-1">Evidence:</p>
            <p className="text-sm text-gray-700">{finding.evidence}</p>
          </div>
        </div>
      </div>
    </div>
  );
}

export function FindingsCard({ findings }: FindingsCardProps) {
  if (findings.length === 0) {
    return (
      <div className="bg-gray-50 border border-gray-200 rounded-lg p-6 text-center">
        <p className="text-gray-500">No findings reported.</p>
      </div>
    );
  }
  
  return (
    <div className="space-y-4">
      <h3 className="font-semibold text-gray-900">
        Findings ({findings.length})
      </h3>
      
      <div className="space-y-3">
        {findings.map((finding, index) => (
          <FindingItem key={index} finding={finding} index={index} />
        ))}
      </div>
    </div>
  );
}
