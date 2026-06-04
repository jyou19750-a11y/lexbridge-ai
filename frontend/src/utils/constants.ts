export const APP_NAME = 'LexBridge AI'
export const APP_DESC = '多语种法律文书智能翻译与比对系统'

export const FILE_ACCEPT_TYPES = '.docx,.pdf,.txt'
export const MAX_FILE_SIZE = 50 * 1024 * 1024 // 50MB

export const DEFAULT_PAGE_SIZE = 20

export const ISSUE_TYPES = {
  semantic_deviation: '语义偏差',
  term_inconsistency: '术语不一致',
  omission: '漏译',
  addition: '增译',
  liability_change: '责任变化',
  amount_change: '金额变化',
  date_change: '日期变化',
  legal_effect_change: '效力变化'
} as const

export const SEVERITY_COLORS = {
  critical: '#dc2626',
  high: '#f59e0b',
  medium: '#6366f1',
  low: '#6b7280'
} as const

export const STATUS_MAP = {
  pending: { text: '待处理', type: 'info' },
  processing: { text: '处理中', type: 'warning' },
  completed: { text: '已完成', type: 'success' },
  failed: { text: '失败', type: 'danger' },
  queued: { text: '排队中', type: 'info' }
} as const
