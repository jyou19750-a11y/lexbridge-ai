from fastapi import APIRouter
from app.api.v1 import auth, translation, compare, risk, terminology, projects, workflow, admin, upload

api_router = APIRouter()

api_router.include_router(auth.router, prefix="/auth", tags=["认证"])
api_router.include_router(translation.router, prefix="/translation", tags=["翻译"])
api_router.include_router(compare.router, prefix="/compare", tags=["比对"])
api_router.include_router(risk.router, prefix="/risk", tags=["风险分析"])
api_router.include_router(terminology.router, prefix="/terminology", tags=["术语库"])
api_router.include_router(projects.router, prefix="/projects", tags=["项目"])
api_router.include_router(workflow.router, prefix="/workflow", tags=["工作流"])
api_router.include_router(admin.router, prefix="/admin", tags=["管理"])
api_router.include_router(upload.router, prefix="/upload", tags=["文件上传"])
