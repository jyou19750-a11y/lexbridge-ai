import { createRouter, createWebHistory, type RouteRecordRaw } from 'vue-router'

// Layouts
const DefaultLayout = () => import('@/layouts/DefaultLayout.vue')
const AuthLayout = () => import('@/layouts/AuthLayout.vue')
const AdminLayout = () => import('@/layouts/AdminLayout.vue')

const routes: RouteRecordRaw[] = [
  {
    path: '/',
    redirect: '/dashboard'
  },
  // Auth routes
  {
    path: '/login',
    component: AuthLayout,
    children: [
      { path: '', name: 'Login', component: () => import('@/views/auth/Login.vue'), meta: { title: '登录' } }
    ]
  },
  {
    path: '/register',
    component: AuthLayout,
    children: [
      { path: '', name: 'Register', component: () => import('@/views/auth/Register.vue'), meta: { title: '注册' } }
    ]
  },
  {
    path: '/forgot-password',
    component: AuthLayout,
    children: [
      { path: '', name: 'ForgotPassword', component: () => import('@/views/auth/ForgotPassword.vue'), meta: { title: '忘记密码' } }
    ]
  },
  // Main routes (requires auth)
  {
    path: '/',
    component: DefaultLayout,
    meta: { requiresAuth: true },
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/dashboard/Dashboard.vue'),
        meta: { title: '工作台', icon: 'Monitor' }
      },
      {
        path: 'translation',
        name: 'TranslationCenter',
        component: () => import('@/views/translation/TranslationCenter.vue'),
        meta: { title: '翻译中心', icon: 'Document', permission: 'translation:read' }
      },
      {
        path: 'translation/create',
        name: 'TranslationCreate',
        component: () => import('@/views/translation/TranslationCreate.vue'),
        meta: { title: '创建翻译任务', hidden: true, permission: 'translation:create' }
      },
      {
        path: 'translation/:id',
        name: 'TranslationDetail',
        component: () => import('@/views/translation/TranslationDetail.vue'),
        meta: { title: '翻译详情', hidden: true, permission: 'translation:read' }
      },
      {
        path: 'compare',
        name: 'CompareCenter',
        component: () => import('@/views/compare/CompareCenter.vue'),
        meta: { title: '文档比对中心', icon: 'Switch', permission: 'compare:read' }
      },
      {
        path: 'compare/create',
        name: 'CompareCreate',
        component: () => import('@/views/compare/CompareCreate.vue'),
        meta: { title: '创建比对任务', hidden: true, permission: 'compare:create' }
      },
      {
        path: 'compare/:id',
        name: 'CompareDetail',
        component: () => import('@/views/compare/CompareDetail.vue'),
        meta: { title: '比对详情', hidden: true, permission: 'compare:read' }
      },
      {
        path: 'terminology',
        name: 'TerminologyCenter',
        component: () => import('@/views/terminology/TerminologyCenter.vue'),
        meta: { title: '术语库中心', icon: 'Collection', permission: 'terminology:read' }
      },
      {
        path: 'terminology/:baseId',
        name: 'TerminologyDetail',
        component: () => import('@/views/terminology/TerminologyDetail.vue'),
        meta: { title: '术语库详情', hidden: true, permission: 'terminology:read' }
      },
      {
        path: 'risk',
        name: 'RiskCenter',
        component: () => import('@/views/risk/RiskCenter.vue'),
        meta: { title: '风险分析中心', icon: 'Warning', permission: 'risk:read' }
      },
      {
        path: 'risk/:id',
        name: 'RiskDetail',
        component: () => import('@/views/risk/RiskDetail.vue'),
        meta: { title: '风险分析详情', hidden: true, permission: 'risk:read' }
      },
      {
        path: 'projects',
        name: 'ProjectCenter',
        component: () => import('@/views/project/ProjectCenter.vue'),
        meta: { title: '项目管理中心', icon: 'FolderOpened', permission: 'project:read' }
      },
      {
        path: 'projects/create',
        name: 'ProjectCreate',
        component: () => import('@/views/project/ProjectCreate.vue'),
        meta: { title: '创建项目', hidden: true, permission: 'project:create' }
      },
      {
        path: 'projects/:id',
        name: 'ProjectDetail',
        component: () => import('@/views/project/ProjectDetail.vue'),
        meta: { title: '项目详情', hidden: true, permission: 'project:read' }
      },
      {
        path: 'workflow',
        name: 'WorkflowCenter',
        component: () => import('@/views/workflow/WorkflowCenter.vue'),
        meta: { title: '工作流中心', icon: 'Connection', permission: 'workflow:read' }
      },
      {
        path: 'workflow/:id',
        name: 'WorkflowDetail',
        component: () => import('@/views/workflow/WorkflowDetail.vue'),
        meta: { title: '工作流详情', hidden: true, permission: 'workflow:read' }
      },
      {
        path: 'profile',
        name: 'UserProfile',
        component: () => import('@/views/profile/UserProfile.vue'),
        meta: { title: '个人中心', hidden: true }
      }
    ]
  },
  // Admin routes
  {
    path: '/admin',
    component: AdminLayout,
    meta: { requiresAuth: true, requiresAdmin: true },
    children: [
      {
        path: '',
        name: 'AdminDashboard',
        component: () => import('@/views/admin/AdminDashboard.vue'),
        meta: { title: '管理仪表盘', icon: 'DataAnalysis' }
      },
      {
        path: 'users',
        name: 'UserManagement',
        component: () => import('@/views/admin/UserManagement.vue'),
        meta: { title: '用户管理', icon: 'User' }
      },
      {
        path: 'roles',
        name: 'RoleManagement',
        component: () => import('@/views/admin/RoleManagement.vue'),
        meta: { title: '角色管理', icon: 'Avatar' }
      },
      {
        path: 'settings',
        name: 'SystemSettings',
        component: () => import('@/views/admin/SystemSettings.vue'),
        meta: { title: '系统设置', icon: 'Setting' }
      },
      {
        path: 'audit-logs',
        name: 'AuditLogs',
        component: () => import('@/views/admin/AuditLog.vue'),
        meta: { title: '审计日志', icon: 'DocumentChecked' }
      }
    ]
  },
  // Error routes
  {
    path: '/403',
    name: 'Forbidden',
    component: () => import('@/views/error/403.vue'),
    meta: { title: '403 权限不足' }
  },
  {
    path: '/404',
    name: 'NotFound',
    component: () => import('@/views/error/404.vue'),
    meta: { title: '404 页面不存在' }
  },
  {
    path: '/:pathMatch(.*)*',
    redirect: '/404'
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes,
  scrollBehavior: () => ({ top: 0 })
})

export default router
