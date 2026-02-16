/**
 * Root Layout
 * 
 * App-wide layout with metadata and global styles.
 */

import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import './globals.css';

const inter = Inter({ subsets: ['latin'] });

export const metadata: Metadata = {
  title: 'Medical Imaging Analysis Agent',
  description: 'AI-powered radiological image analysis with multi-agent review',
  keywords: ['medical imaging', 'radiology', 'AI', 'X-ray', 'CT', 'MRI', 'analysis'],
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en">
      <body className={inter.className}>{children}</body>
    </html>
  );
}
