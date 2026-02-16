/**
 * DiagnosisCard Component
 * 
 * Display primary diagnosis and differentials.
 */

'use client';

import { Stethoscope, GitBranch } from 'lucide-react';
import type { Diagnosis } from '@/types/analysis';

interface DiagnosisCardProps {
  primaryDiagnosis: Diagnosis;
  differentialDiagnoses: Diagnosis[];
}

function DiagnosisItem({ diagnosis, isPrimary = false }: { diagnosis: Diagnosis; isPrimary?: boolean }) {
  return (
    <div className={`p-4 rounded-lg ${isPrimary ? 'bg-blue-50 border border-blue-200' : 'bg-gray-50 border border-gray-200'}`}>
      <div className="flex items-start gap-3">
        <div className={`flex-shrink-0 mt-0.5 ${isPrimary ? 'text-blue-500' : 'text-gray-400'}`}>
          {isPrimary ? <Stethoscope className="w-5 h-5" /> : <GitBranch className="w-5 h-5" />}
        </div>
        
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2 flex-wrap mb-1">
            <h4 className={`font-medium ${isPrimary ? 'text-blue-900' : 'text-gray-900'}`}>
              {diagnosis.condition}
            </h4>
            {diagnosis.icd_code && (
              <span className="px-2 py-0.5 rounded text-xs font-mono bg-gray-200 text-gray-600">
                {diagnosis.icd_code}
              </span>
            )}
          </div>
          
          <p className="text-sm text-gray-600">{diagnosis.reasoning}</p>
        </div>
      </div>
    </div>
  );
}

export function DiagnosisCard({ primaryDiagnosis, differentialDiagnoses }: DiagnosisCardProps) {
  return (
    <div className="space-y-4">
      {/* Primary Diagnosis */}
      <div>
        <h3 className="font-semibold text-gray-900 mb-3 flex items-center gap-2">
          <Stethoscope className="w-5 h-5 text-blue-500" />
          Primary Diagnosis
        </h3>
        <DiagnosisItem diagnosis={primaryDiagnosis} isPrimary />
      </div>
      
      {/* Differential Diagnoses */}
      {differentialDiagnoses.length > 0 && (
        <div>
          <h3 className="font-semibold text-gray-900 mb-3 flex items-center gap-2">
            <GitBranch className="w-5 h-5 text-gray-400" />
            Differential Diagnoses
          </h3>
          <div className="space-y-2">
            {differentialDiagnoses.map((diagnosis, index) => (
              <DiagnosisItem key={index} diagnosis={diagnosis} />
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
