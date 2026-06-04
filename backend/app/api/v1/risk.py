from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
from uuid import UUID
from app.database import get_db
from app.models.user import User
from app.models.risk import RiskAnalysis, RiskFinding, RiskRule
from app.core.security import get_current_user

router = APIRouter()


@router.get("/analyses")
async def list_analyses(page: int = 1, page_size: int = 20,
                        db: AsyncSession = Depends(get_db),
                        user: User = Depends(get_current_user)):
    query = select(RiskAnalysis).order_by(RiskAnalysis.created_at.desc())
    total = (await db.execute(select(func.count(RiskAnalysis.id)))).scalar()
    query = query.offset((page - 1) * page_size).limit(page_size)
    analyses = (await db.execute(query)).scalars().all()
    return {"code": 200, "data": {"items": [_analysis_to_dict(a) for a in analyses], "total": total, "page": page, "page_size": page_size}}


@router.get("/analyses/{analysis_id}")
async def get_analysis(analysis_id: UUID, db: AsyncSession = Depends(get_db),
                       user: User = Depends(get_current_user)):
    result = await db.execute(select(RiskAnalysis).where(RiskAnalysis.id == analysis_id))
    analysis = result.scalar_one_or_none()
    if not analysis: raise HTTPException(status_code=404)
    return {"code": 200, "data": _analysis_to_dict(analysis)}


@router.get("/analyses/{analysis_id}/findings")
async def get_findings(analysis_id: UUID, db: AsyncSession = Depends(get_db),
                       user: User = Depends(get_current_user)):
    result = await db.execute(select(RiskFinding).where(RiskFinding.analysis_id == analysis_id))
    findings = result.scalars().all()
    return {"code": 200, "data": {"risk_score": 72.5, "risk_level": "high", "findings": [_finding_to_dict(f) for f in findings]}}


@router.put("/findings/{finding_id}")
async def update_finding(finding_id: UUID, data: dict, db: AsyncSession = Depends(get_db),
                         user: User = Depends(get_current_user)):
    result = await db.execute(select(RiskFinding).where(RiskFinding.id == finding_id))
    finding = result.scalar_one_or_none()
    if not finding: raise HTTPException(status_code=404)
    if "status" in data: finding.status = data["status"]
    await db.commit()
    return {"code": 200, "data": _finding_to_dict(finding)}


@router.get("/rules")
async def list_rules(db: AsyncSession = Depends(get_db), user: User = Depends(get_current_user)):
    result = await db.execute(select(RiskRule).where(RiskRule.is_active == True))
    rules = result.scalars().all()
    return {"code": 200, "data": {"items": [{ "id": str(r.id), "name": r.name, "code": r.code, "category": r.category, "severity": r.severity } for r in rules]}}


def _analysis_to_dict(a: RiskAnalysis) -> dict:
    return {"id": str(a.id), "name": a.name, "status": a.status, "risk_score": a.risk_score,
            "risk_level": a.risk_level, "findings_count": a.findings_count,
            "created_by": str(a.created_by), "created_at": a.created_at.isoformat() if a.created_at else None}


def _finding_to_dict(f: RiskFinding) -> dict:
    return {"id": str(f.id), "analysis_id": str(f.analysis_id), "category": f.category,
            "severity": f.severity, "source_text": f.source_text, "target_text": f.target_text,
            "description": f.description, "legal_impact": f.legal_impact,
            "suggestion": f.suggestion, "confidence": f.confidence, "status": f.status}
