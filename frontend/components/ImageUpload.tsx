/**
 * ImageUpload Component
 * 
 * Drag-and-drop image upload with clinical context form.
 */

'use client';

import { useState, useCallback } from 'react';
import { Upload, X, Image as ImageIcon } from 'lucide-react';
import type { AnalysisFormData } from '@/types/analysis';

interface ImageUploadProps {
  onSubmit: (data: AnalysisFormData) => void;
  isLoading?: boolean;
}

export function ImageUpload({ onSubmit, isLoading = false }: ImageUploadProps) {
  const [file, setFile] = useState<File | null>(null);
  const [preview, setPreview] = useState<string | null>(null);
  const [dragActive, setDragActive] = useState(false);
  
  // Clinical context form state
  const [age, setAge] = useState<string>('');
  const [sex, setSex] = useState<string>('');
  const [symptoms, setSymptoms] = useState<string>('');
  const [duration, setDuration] = useState<string>('');
  const [relevantHistory, setRelevantHistory] = useState<string>('');
  const [reasonForExam, setReasonForExam] = useState<string>('');
  
  const handleFile = useCallback((f: File) => {
    // Validate file type
    if (!f.type.startsWith('image/')) {
      alert('Please upload an image file (JPEG, PNG, etc.)');
      return;
    }
    
    // Validate file size (max 20MB)
    const maxSize = 20 * 1024 * 1024;
    if (f.size > maxSize) {
      alert(`Image too large. Maximum size is 20MB, got ${(f.size / (1024 * 1024)).toFixed(1)}MB`);
      return;
    }
    
    setFile(f);
    
    // Create preview
    const reader = new FileReader();
    reader.onload = (e) => {
      setPreview(e.target?.result as string);
    };
    reader.readAsDataURL(f);
  }, []);
  
  const handleDrop = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setDragActive(false);
    
    if (e.dataTransfer.files?.[0]) {
      handleFile(e.dataTransfer.files[0]);
    }
  }, [handleFile]);
  
  const handleDragOver = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setDragActive(true);
  }, []);
  
  const handleDragLeave = useCallback((e: React.DragEvent) => {
    e.preventDefault();
    setDragActive(false);
  }, []);
  
  const handleInputChange = useCallback((e: React.ChangeEvent<HTMLInputElement>) => {
    if (e.target.files?.[0]) {
      handleFile(e.target.files[0]);
    }
  }, [handleFile]);
  
  const clearFile = useCallback(() => {
    setFile(null);
    setPreview(null);
  }, []);
  
  const handleSubmit = useCallback((e: React.FormEvent) => {
    e.preventDefault();
    
    if (!file) return;
    
    const data: AnalysisFormData = {
      image: file,
      age: age ? parseInt(age) : undefined,
      sex: sex || undefined,
      symptoms: symptoms || undefined,
      duration: duration || undefined,
      relevant_history: relevantHistory || undefined,
      reason_for_exam: reasonForExam || undefined,
    };
    
    onSubmit(data);
  }, [file, age, sex, symptoms, duration, relevantHistory, reasonForExam, onSubmit]);
  
  return (
    <form onSubmit={handleSubmit} className="w-full max-w-2xl mx-auto">
      {/* Upload Area */}
      <div
        onDrop={handleDrop}
        onDragOver={handleDragOver}
        onDragLeave={handleDragLeave}
        className={`
          relative border-2 border-dashed rounded-xl p-8
          transition-colors duration-200 ease-in-out
          ${dragActive 
            ? 'border-blue-500 bg-blue-50' 
            : 'border-gray-300 hover:border-gray-400'
          }
          ${preview ? 'bg-gray-50' : ''}
        `}
      >
        {preview ? (
          <div className="relative">
            <img
              src={preview}
              alt="Upload preview"
              className="max-h-64 mx-auto rounded-lg shadow-sm"
            />
            <button
              type="button"
              onClick={clearFile}
              className="absolute top-2 right-2 p-1 bg-red-500 text-white rounded-full hover:bg-red-600"
            >
              <X className="w-4 h-4" />
            </button>
            <p className="mt-4 text-sm text-gray-600 text-center">{file?.name}</p>
          </div>
        ) : (
          <div className="text-center">
            <div className="mx-auto w-16 h-16 bg-gray-100 rounded-full flex items-center justify-center mb-4">
              {dragActive ? (
                <Upload className="w-8 h-8 text-blue-500" />
              ) : (
                <ImageIcon className="w-8 h-8 text-gray-400" />
              )}
            </div>
            <p className="text-lg font-medium text-gray-700">
              {dragActive ? 'Drop your image here' : 'Upload a medical image'}
            </p>
            <p className="mt-1 text-sm text-gray-500">
              Drag and drop or click to browse
            </p>
            <p className="mt-1 text-xs text-gray-400">
              Supports JPEG, PNG, DICOM preview
            </p>
            <input
              type="file"
              accept="image/*"
              onChange={handleInputChange}
              className="absolute inset-0 w-full h-full opacity-0 cursor-pointer"
            />
          </div>
        )}
      </div>
      
      {/* Clinical Context Form - Always visible after image upload */}
      {file && (
        <div className="mt-6">
          <h3 className="text-sm font-medium text-gray-700 mb-3">
            Clinical Context (optional but recommended)
          </h3>
          
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4 p-4 bg-gray-50 rounded-lg">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Age
              </label>
              <input
                type="number"
                value={age}
                onChange={(e) => setAge(e.target.value)}
                placeholder="e.g., 45"
                className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:ring-blue-500 focus:border-blue-500"
              />
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Sex
              </label>
              <select
                value={sex}
                onChange={(e) => setSex(e.target.value)}
                className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:ring-blue-500 focus:border-blue-500"
              >
                <option value="">Select...</option>
                <option value="male">Male</option>
                <option value="female">Female</option>
                <option value="other">Other</option>
              </select>
            </div>
            
            <div className="sm:col-span-2">
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Symptoms (comma-separated)
              </label>
              <input
                type="text"
                value={symptoms}
                onChange={(e) => setSymptoms(e.target.value)}
                placeholder="e.g., cough, fever, shortness of breath"
                className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:ring-blue-500 focus:border-blue-500"
              />
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Duration
              </label>
              <input
                type="text"
                value={duration}
                onChange={(e) => setDuration(e.target.value)}
                placeholder="e.g., 2 weeks"
                className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:ring-blue-500 focus:border-blue-500"
              />
            </div>
            
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Reason for Exam
              </label>
              <input
                type="text"
                value={reasonForExam}
                onChange={(e) => setReasonForExam(e.target.value)}
                placeholder="e.g., Rule out pneumonia"
                className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:ring-blue-500 focus:border-blue-500"
              />
            </div>
            
            <div className="sm:col-span-2">
              <label className="block text-sm font-medium text-gray-700 mb-1">
                Relevant History (comma-separated)
              </label>
              <input
                type="text"
                value={relevantHistory}
                onChange={(e) => setRelevantHistory(e.target.value)}
                placeholder="e.g., smoker, diabetic, previous TB"
                className="w-full px-3 py-2 border border-gray-300 rounded-md text-sm focus:ring-blue-500 focus:border-blue-500"
              />
            </div>
          </div>
        </div>
      )}
      
      {/* Submit Button */}
      {file && (
        <button
          type="submit"
          disabled={isLoading}
          className={`
            mt-6 w-full py-3 px-4 rounded-lg font-medium text-white
            transition-colors duration-200
            ${isLoading
              ? 'bg-gray-400 cursor-not-allowed'
              : 'bg-blue-600 hover:bg-blue-700'
            }
          `}
        >
          {isLoading ? 'Analyzing...' : 'Analyze Image'}
        </button>
      )}
    </form>
  );
}
