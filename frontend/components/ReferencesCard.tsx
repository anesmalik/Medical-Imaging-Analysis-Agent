/**
 * ReferencesCard Component
 * 
 * Display PubMed literature references.
 */

'use client';

import { useState } from 'react';
import { BookOpen, ExternalLink, ChevronDown, ChevronUp } from 'lucide-react';
import type { Reference } from '@/types/analysis';

interface ReferencesCardProps {
  references: Reference[];
}

function ReferenceItem({ reference }: { reference: Reference }) {
  const [expanded, setExpanded] = useState(false);
  
  // Format authors - show first 3, then "et al."
  const formatAuthors = () => {
    if (reference.authors.length === 0) return 'Unknown authors';
    if (reference.authors.length <= 3) return reference.authors.join(', ');
    return `${reference.authors.slice(0, 3).join(', ')} et al.`;
  };
  
  return (
    <div className="border border-gray-200 rounded-lg p-4 hover:border-gray-300 transition-colors">
      <div className="flex items-start justify-between gap-4">
        <div className="flex-1 min-w-0">
          <a
            href={reference.url}
            target="_blank"
            rel="noopener noreferrer"
            className="font-medium text-blue-600 hover:text-blue-800 hover:underline line-clamp-2"
          >
            {reference.title}
          </a>
          
          <p className="text-sm text-gray-500 mt-1">
            {formatAuthors()} • {reference.publication_date}
          </p>
          
          <p className="text-xs text-gray-400 mt-1">
            PMID: {reference.pmid}
          </p>
        </div>
        
        <a
          href={reference.url}
          target="_blank"
          rel="noopener noreferrer"
          className="flex-shrink-0 p-2 text-gray-400 hover:text-blue-600"
        >
          <ExternalLink className="w-4 h-4" />
        </a>
      </div>
      
      {/* Expandable abstract */}
      {reference.abstract && (
        <div className="mt-3">
          <button
            onClick={() => setExpanded(!expanded)}
            className="flex items-center gap-1 text-sm text-gray-500 hover:text-gray-700"
          >
            {expanded ? (
              <>
                <ChevronUp className="w-4 h-4" />
                Hide abstract
              </>
            ) : (
              <>
                <ChevronDown className="w-4 h-4" />
                Show abstract
              </>
            )}
          </button>
          
          {expanded && (
            <p className="mt-2 text-sm text-gray-600 bg-gray-50 p-3 rounded">
              {reference.abstract}
            </p>
          )}
        </div>
      )}
    </div>
  );
}

export function ReferencesCard({ references }: ReferencesCardProps) {
  if (references.length === 0) {
    return (
      <div className="bg-gray-50 border border-gray-200 rounded-lg p-6 text-center">
        <BookOpen className="w-8 h-8 text-gray-300 mx-auto mb-2" />
        <p className="text-gray-500">No references found.</p>
      </div>
    );
  }
  
  return (
    <div className="space-y-4">
      <h3 className="font-semibold text-gray-900 flex items-center gap-2">
        <BookOpen className="w-5 h-5 text-purple-500" />
        Literature References ({references.length})
      </h3>
      
      <div className="space-y-3">
        {references.map((reference) => (
          <ReferenceItem key={reference.pmid} reference={reference} />
        ))}
      </div>
    </div>
  );
}
