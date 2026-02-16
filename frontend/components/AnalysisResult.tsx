/**
 * AnalysisResult Component
 * 
 * Full analysis result display with tabs.
 */

'use client';

import { useState, useRef, useCallback } from 'react';
import { FileText, Stethoscope, BookOpen, ClipboardList, Download, Loader2 } from 'lucide-react';
import type { AnalysisResultResponse } from '@/types/analysis';
import { ConfidenceGauge } from './ConfidenceGauge';
import { FindingsCard } from './FindingsCard';
import { DiagnosisCard } from './DiagnosisCard';
import { ReferencesCard } from './ReferencesCard';
import { ReviewTrace } from './ReviewTrace';
import { Disclaimer } from './Disclaimer';
import { PDFReport } from './PDFReport';

interface AnalysisResultProps {
  result: AnalysisResultResponse;
  analysisId?: string;
}

type Tab = 'summary' | 'findings' | 'diagnosis' | 'references';

export function AnalysisResult({ result, analysisId }: AnalysisResultProps) {
  const [activeTab, setActiveTab] = useState<Tab>('summary');
  const [isExporting, setIsExporting] = useState(false);
  const pdfRef = useRef<HTMLDivElement>(null);
  
  const analysis = result.analysis;
  
  const handleExportPDF = useCallback(async () => {
    if (!pdfRef.current || isExporting) return;
    
    setIsExporting(true);
    
    try {
      // Dynamically import html2pdf to avoid SSR issues
      const html2pdf = (await import('html2pdf.js')).default;
      
      const element = pdfRef.current;
      const opt = {
        margin: [10, 10, 10, 10],
        filename: `medical-analysis-${analysisId?.slice(0, 8) || 'report'}.pdf`,
        image: { type: 'jpeg', quality: 0.98 },
        html2canvas: { 
          scale: 2,
          useCORS: true,
          letterRendering: true,
        },
        jsPDF: { 
          unit: 'mm', 
          format: 'a4', 
          orientation: 'portrait' 
        },
        pagebreak: { mode: ['avoid-all', 'css', 'legacy'] },
      };
      
      await html2pdf().set(opt).from(element).save();
    } catch (error) {
      console.error('PDF export failed:', error);
      alert('Failed to export PDF. Please try again.');
    } finally {
      setIsExporting(false);
    }
  }, [analysisId, isExporting]);
  
  if (!analysis) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-6 text-center">
        <p className="text-red-600">No analysis data available.</p>
        {result.error && (
          <p className="text-sm text-red-500 mt-2">{result.error}</p>
        )}
      </div>
    );
  }
  
  const tabs: { key: Tab; label: string; icon: React.ComponentType<{ className?: string }> }[] = [
    { key: 'summary', label: 'Summary', icon: FileText },
    { key: 'findings', label: 'Findings', icon: ClipboardList },
    { key: 'diagnosis', label: 'Diagnosis', icon: Stethoscope },
    { key: 'references', label: 'References', icon: BookOpen },
  ];
  
  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <h2 className="text-xl font-bold text-gray-900">Analysis Results</h2>
        <button
          onClick={handleExportPDF}
          disabled={isExporting}
          className="flex items-center gap-2 px-4 py-2 text-sm font-medium text-gray-700 bg-white border border-gray-300 rounded-lg hover:bg-gray-50 disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {isExporting ? (
            <>
              <Loader2 className="w-4 h-4 animate-spin" />
              Exporting...
            </>
          ) : (
            <>
              <Download className="w-4 h-4" />
              Export PDF
            </>
          )}
        </button>
      </div>
      
      {/* Disclaimer */}
      <Disclaimer />
      
      {/* Confidence Gauge */}
      <ConfidenceGauge confidence={analysis.confidence} />
      
      {/* Tabs */}
      <div className="border-b border-gray-200">
        <nav className="flex space-x-4 overflow-x-auto" aria-label="Tabs">
          {tabs.map((tab) => {
            const Icon = tab.icon;
            const isActive = activeTab === tab.key;
            
            return (
              <button
                key={tab.key}
                onClick={() => setActiveTab(tab.key)}
                className={`
                  flex items-center gap-2 px-3 py-2 text-sm font-medium border-b-2 whitespace-nowrap
                  transition-colors duration-200
                  ${isActive
                    ? 'border-blue-500 text-blue-600'
                    : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
                  }
                `}
              >
                <Icon className="w-4 h-4" />
                {tab.label}
                {tab.key === 'findings' && (
                  <span className="ml-1 px-1.5 py-0.5 text-xs rounded-full bg-gray-100">
                    {analysis.findings.length}
                  </span>
                )}
                {tab.key === 'references' && (
                  <span className="ml-1 px-1.5 py-0.5 text-xs rounded-full bg-gray-100">
                    {result.references.length}
                  </span>
                )}
              </button>
            );
          })}
        </nav>
      </div>
      
      {/* Tab Content */}
      <div className="min-h-[300px]">
        {activeTab === 'summary' && (
          <div className="space-y-6">
            {/* Summary text */}
            <div className="bg-white border border-gray-200 rounded-lg p-4">
              <h3 className="font-semibold text-gray-900 mb-2">Summary</h3>
              <p className="text-gray-700">{analysis.summary}</p>
            </div>
            
            {/* Recommendations */}
            {analysis.recommendations.length > 0 && (
              <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                <h3 className="font-semibold text-blue-900 mb-2">Recommendations</h3>
                <ul className="space-y-2">
                  {analysis.recommendations.map((rec, index) => (
                    <li key={index} className="flex items-start gap-2 text-blue-800">
                      <span className="text-blue-500 mt-1">•</span>
                      {rec}
                    </li>
                  ))}
                </ul>
              </div>
            )}
            
            {/* Clinical Context (if provided) */}
            {analysis.clinical_context && (
              <div className="bg-gray-50 border border-gray-200 rounded-lg p-4">
                <h3 className="font-semibold text-gray-700 mb-2">Clinical Context Provided</h3>
                <div className="grid grid-cols-2 sm:grid-cols-3 gap-2 text-sm">
                  {analysis.clinical_context.age && (
                    <div>
                      <span className="text-gray-500">Age: </span>
                      <span className="text-gray-700">{analysis.clinical_context.age}</span>
                    </div>
                  )}
                  {analysis.clinical_context.sex && (
                    <div>
                      <span className="text-gray-500">Sex: </span>
                      <span className="text-gray-700">{analysis.clinical_context.sex}</span>
                    </div>
                  )}
                  {analysis.clinical_context.symptoms.length > 0 && (
                    <div className="col-span-2 sm:col-span-3">
                      <span className="text-gray-500">Symptoms: </span>
                      <span className="text-gray-700">{analysis.clinical_context.symptoms.join(', ')}</span>
                    </div>
                  )}
                  {analysis.clinical_context.reason_for_exam && (
                    <div className="col-span-2 sm:col-span-3">
                      <span className="text-gray-500">Reason: </span>
                      <span className="text-gray-700">{analysis.clinical_context.reason_for_exam}</span>
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>
        )}
        
        {activeTab === 'findings' && (
          <FindingsCard findings={analysis.findings} />
        )}
        
        {activeTab === 'diagnosis' && (
          <DiagnosisCard
            primaryDiagnosis={analysis.primary_diagnosis}
            differentialDiagnoses={analysis.differential_diagnoses}
          />
        )}
        
        {activeTab === 'references' && (
          <ReferencesCard references={result.references} />
        )}
      </div>
      
      {/* Review Trace */}
      {result.review_feedback && (
        <div className="mt-6">
          <ReviewTrace review={result.review_feedback} />
        </div>
      )}
      
      {/* Hidden PDF Report for export */}
      <div className="fixed left-[-9999px] top-0">
        <PDFReport 
          ref={pdfRef} 
          result={result} 
          analysisId={analysisId || 'unknown'} 
        />
      </div>
    </div>
  );
}
