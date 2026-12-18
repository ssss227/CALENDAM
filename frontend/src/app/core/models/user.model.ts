export const USER_ROLES = [
  'STUDENT',
  'PROMOTER',
  'REVIEWER',
  'HEAD_OF_EXAM_TEAM',
  'ADMIN',
] as const;

export type UserRole = (typeof USER_ROLES)[number];

export const ROLE_LABELS: Record<UserRole, string> = {
  STUDENT: 'Student',
  PROMOTER: 'Promotor',
  REVIEWER: 'Recenzent',
  HEAD_OF_EXAM_TEAM: 'Przewodniczący komisji',
  ADMIN: 'Administrator',
};

export interface User {
  id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  role: UserRole;
  is_active?: boolean;
}
