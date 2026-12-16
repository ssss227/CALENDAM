export const DOCUMENT_STATUSES = ['MISSING', 'SUBMITTED', 'APPROVED', 'REJECTED'] as const;

export type DocumentStatus = (typeof DOCUMENT_STATUSES)[number];

/** Definicja dokumentu (model Document w backendzie, /api/documents/). Inna nazwa, bo `Document` to wbudowany typ przeglądarki. */
export interface DocumentDefinition {
  id: number;
  name: string;
  description: string;
  is_required: boolean;
  created_at: string;
}

/** Dokument przypisany konkretnemu studentowi wraz ze statusem (/api/documents/assignments/). */
export interface StudentDocument {
  id: number;
  student: number;
  document: number;
  status: DocumentStatus;
  submitted_at: string | null;
  reviewed_at: string | null;
  updated_at: string;
}
