// API Response types
export interface ApiResponse<T = any> {
  code: number
  message: string
  data: T
  request_id?: string
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
  page: number
  page_size: number
  pages: number
}

export interface PaginationParams {
  page?: number
  page_size?: number
  sort_by?: string
  sort_order?: 'asc' | 'desc'
}

// Translation types
export type TranslationStatus = 'pending' | 'processing' | 'completed' | 'failed' | 'queued'
export type SegmentStatus = 'pending' | 'translated' | 'reviewed' | 'approved'
export type EngineType = 'llm' | 'tm' | 'hybrid'

export interface TranslationTask {
  id: string
  project_id?: string
  name: string
  source_lang: string
  target_lang: string
  source_file_id: string
  source_format: string
  status: TranslationStatus
  word_count: number
  segment_count: number
  translated_count: number
  engine_type: EngineType
  use_tm: boolean
  translator_id?: string
  reviewer_id?: string
  progress?: number
  error_message?: string
  created_by: string
  created_at: string
  updated_at: string
}

export interface TranslationSegment {
  id: string
  task_id: string
  segment_index: number
  source_text: string
  translated_text?: string
  status: SegmentStatus
  confidence_score?: number
  term_matches: TermMatch[]
  reviewer_notes?: string
  updated_at: string
}

export interface TermMatch {
  term: string
  translation: string
  position: [number, number]
}

export interface TranslationOptions {
  preserve_formatting?: boolean
  formal_style?: boolean
  glossary_priority?: 'high' | 'medium' | 'low'
}

export interface CreateTranslationTask {
  project_id?: string
  name: string
  source_lang: string
  target_lang: string
  source_file_id: string
  terminology_base_id?: string
  use_tm?: boolean
  engine_type?: EngineType
  options?: TranslationOptions
}

// Compare types
export type CompareStatus = 'pending' | 'aligning' | 'comparing' | 'completed' | 'failed'
export type IssueType = 'semantic_deviation' | 'term_inconsistency' | 'omission' | 'addition'
  | 'liability_change' | 'amount_change' | 'date_change' | 'legal_effect_change'
export type IssueSeverity = 'critical' | 'high' | 'medium' | 'low'
export type IssueStatus = 'open' | 'acknowledged' | 'resolved' | 'dismissed'

export interface CompareTask {
  id: string
  project_id?: string
  name: string
  source_file_id: string
  target_file_id: string
  source_lang: string
  target_lang: string
  status: CompareStatus
  check_items: IssueType[]
  similarity_threshold: number
  total_pairs: number
  matched_pairs: number
  issues_found: number
  issues_resolved: number
  created_by: string
  created_at: string
  updated_at: string
}

export interface AlignmentPair {
  id: string
  task_id: string
  pair_index: number
  source_segment: string
  target_segment: string
  similarity_score: number
  alignment_type: string
  is_reviewed: boolean
}

export interface CompareIssue {
  id: string
  task_id: string
  pair_id?: string
  issue_type: IssueType
  severity: IssueSeverity
  source_text: string
  target_text: string
  description: string
  suggestion?: string
  position?: any
  status: IssueStatus
}

export interface CompareSummary {
  total_issues: number
  critical: number
  high: number
  medium: number
  low: number
  by_type: Record<string, number>
}

// Risk types
export interface RiskAnalysis {
  id: string
  project_id?: string
  compare_task_id?: string
  name: string
  status: string
  risk_score: number
  risk_level: string
  findings_count: number
  created_by: string
  created_at: string
}

export interface RiskFinding {
  id: string
  analysis_id: string
  rule_id?: string
  category: string
  severity: IssueSeverity
  source_text: string
  target_text: string
  description: string
  legal_impact?: string
  suggestion?: string
  confidence: number
  status: IssueStatus
}

// Terminology types
export interface TerminologyBase {
  id: string
  name: string
  description?: string
  source_lang: string
  target_langs: string[]
  owner_id: string
  is_public: boolean
  entry_count: number
  created_at: string
}

export interface TermEntry {
  id: string
  base_id: string
  category_id?: string
  source_term: string
  target_terms: Record<string, string>
  definition?: string
  domain?: string
  status: string
  created_at: string
}

// Project types
export type ProjectStatus = 'draft' | 'active' | 'paused' | 'completed' | 'archived'

export interface Project {
  id: string
  name: string
  description?: string
  owner_id: string
  source_lang: string
  target_lang: string
  status: ProjectStatus
  deadline?: string
  progress_percentage?: number
  member_count?: number
  created_at: string
  updated_at: string
}

export interface ProjectMember {
  id: string
  user_id: string
  username: string
  full_name: string
  role: string
  joined_at: string
}

// Workflow types
export interface WorkflowDefinition {
  id: string
  name: string
  description?: string
  steps: WorkflowStep[]
  is_active: boolean
}

export interface WorkflowStep {
  order: number
  name: string
  assignee_role: string
  action: string
  timeout_hours: number
}

export interface WorkflowInstance {
  id: string
  workflow_id: string
  target_type: string
  target_id: string
  current_step: number
  total_steps: number
  status: string
  assigned_to?: string
  created_at: string
}

// Auth types
export interface User {
  id: string
  username: string
  email: string
  full_name: string
  avatar_url?: string
  roles: string[]
  permissions: string[]
}

export interface LoginRequest {
  username: string
  password: string
  remember_me?: boolean
}

export interface LoginResponse {
  access_token: string
  refresh_token: string
  token_type: string
  expires_in: number
  user: User
}

// Stats types
export interface DashboardStats {
  projects: { total: number; active: number; completed_this_month: number }
  translations: { total_words: number; this_month_words: number; avg_quality_score: number }
  users: { total: number; active: number; new_today: number }
  system_health: { cpu_usage: number; memory_usage: number; disk_usage: number; api_latency_p99: number }
}
