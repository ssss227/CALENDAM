import { HttpClient } from '@angular/common/http';
import { inject, Injectable } from '@angular/core';
import { Observable } from 'rxjs';

import { Exam, ExamProposal } from '@core/models';
import { API_URL } from './api-config';

/** Egzaminy i propozycje terminów (/api/scheduling/). */
@Injectable({ providedIn: 'root' })
export class SchedulingApi {
  private readonly http = inject(HttpClient);
  private readonly baseUrl = `${API_URL}/scheduling`;

  /** Wszystkie egzaminy – tylko administrator. */
  getExams(): Observable<Exam[]> {
    return this.http.get<Exam[]>(`${this.baseUrl}/exams/`);
  }

  getExam(id: number): Observable<Exam> {
    return this.http.get<Exam>(`${this.baseUrl}/exams/${id}/`);
  }

  getProposals(examId: number): Observable<ExamProposal[]> {
    return this.http.get<ExamProposal[]>(`${this.baseUrl}/exams/${examId}/proposals/`);
  }
  /** Backend sam wyszukuje wspólne wolne terminy komisji – tylko administrator. */
  generateProposals(examId: number): Observable<ExamProposal[]> {
    return this.http.post<ExamProposal[]>(
      `${this.baseUrl}/exams/${examId}/proposals/generate/`,
      {},
    );
  }

  /** Zatwierdza termin: egzamin dostaje datę, pozostałe propozycje są odrzucane. */
  approveProposal(proposalId: number): Observable<ExamProposal> {
    return this.http.post<ExamProposal>(`${this.baseUrl}/proposals/${proposalId}/approve/`, {});
  }

  rejectProposal(proposalId: number): Observable<void> {
    return this.http.post<void>(`${this.baseUrl}/proposals/${proposalId}/reject/`, {});
  }
}
