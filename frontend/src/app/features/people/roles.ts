import { BadgeVariant } from '@shared/ui/badge/badge';
import { UserRole } from './people-api';

export const ROLE_LABEL: Record<UserRole, string> = {
  STUDENT: 'Student',
  PROMOTER: 'Supervisor',
  REVIEWER: 'Reviewer',
  HEAD_OF_EXAM_TEAM: 'Head of Exam Team',
  ADMIN: 'Administrator',
};

export const ROLE_BADGE: Record<UserRole, BadgeVariant> = {
  STUDENT: 'missing',
  PROMOTER: 'submitted',
  REVIEWER: 'submitted',
  HEAD_OF_EXAM_TEAM: 'submitted',
  ADMIN: 'proposed',
};