import { clsx, type ClassValue } from 'clsx'
import { twMerge } from 'tailwind-merge'

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

export const APP_NAME = 'JobTinder'

export const SENIORITY_LEVELS = [
  { value: 'junior', label: 'Junior' },
  { value: 'mid', label: 'Mid-Level' },
  { value: 'senior', label: 'Senior' },
  { value: 'lead', label: 'Lead' },
  { value: 'executive', label: 'Executive' },
]

export const COMMON_SKILLS = [
  'Python',
  'JavaScript',
  'TypeScript',
  'React',
  'Node.js',
  'Java',
  'C++',
  'C#',
  'Go',
  'Rust',
  'SQL',
  'PostgreSQL',
  'MongoDB',
  'Redis',
  'Docker',
  'Kubernetes',
  'AWS',
  'GCP',
  'Azure',
  'Git',
  'REST APIs',
  'GraphQL',
  'Machine Learning',
  'Data Science',
  'DevOps',
  'CI/CD',
  'Agile',
  'Scrum',
]

export const MATCH_STATUS = {
  pending: { label: 'Pending', color: 'bg-gray-100 text-gray-800' },
  viewed: { label: 'Viewed', color: 'bg-blue-100 text-blue-800' },
  shortlisted: { label: 'Shortlisted', color: 'bg-green-100 text-green-800' },
  rejected: { label: 'Rejected', color: 'bg-red-100 text-red-800' },
  hired: { label: 'Hired', color: 'bg-purple-100 text-purple-800' },
}

export const SCORE_COLORS = {
  excellent: { min: 80, color: 'text-green-600', bg: 'bg-green-100' },
  good: { min: 60, color: 'text-blue-600', bg: 'bg-blue-100' },
  average: { min: 40, color: 'text-yellow-600', bg: 'bg-yellow-100' },
  poor: { min: 0, color: 'text-red-600', bg: 'bg-red-100' },
}

export function getScoreColor(score: number): { color: string; bg: string } {
  if (score >= SCORE_COLORS.excellent.min) return SCORE_COLORS.excellent
  if (score >= SCORE_COLORS.good.min) return SCORE_COLORS.good
  if (score >= SCORE_COLORS.average.min) return SCORE_COLORS.average
  return SCORE_COLORS.poor
}

export function formatSalary(min?: number, max?: number, currency = 'USD'): string {
  if (!min && !max) return 'Not specified'
  
  const formatter = new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency,
    maximumFractionDigits: 0,
  })
  
  if (min && max) {
    return `${formatter.format(min)} - ${formatter.format(max)}`
  }
  if (min) return `${formatter.format(min)}+`
  if (max) return `Up to ${formatter.format(max)}`
  return 'Not specified'
}
