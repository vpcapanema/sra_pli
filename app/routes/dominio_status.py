from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from typing import Optional

from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import DominioStatus, RegraTransicaoStatus

router = APIRouter(prefix="/dominio", tags=["dominio-status"])


class ValidarTransicaoRequest(BaseModel):
    entidade: str
    status_origem: str
    status_destino: str


@router.get("/status")
def listar_dominio_status(
    entidade: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """Lista status de domínio, opcionalmente filtrado por entidade."""
    query = db.query(DominioStatus).filter(DominioStatus.ativo == True)
    if entidade:
        query = query.filter(DominioStatus.entidade == entidade)
    status_list = query.order_by(DominioStatus.ordem).all()

    return JSONResponse({
        "status": [
            {
                "id": s.id,
                "entidade": s.entidade,
                "codigo": s.codigo,
                "descricao": s.descricao,
                "ordem": s.ordem,
                "cor": s.cor,
                "ativo": s.ativo
            }
            for s in status_list
        ]
    })


@router.get("/regras-transicao")
def listar_regras_transicao(
    entidade: Optional[str] = Query(None),
    db: Session = Depends(get_db),
):
    """Lista regras de transição de status, opcionalmente filtrado por entidade."""
    query = db.query(RegraTransicaoStatus).filter(RegraTransicaoStatus.ativo == True)
    if entidade:
        query = query.filter(RegraTransicaoStatus.entidade == entidade)
    regras = query.order_by(RegraTransicaoStatus.entidade, RegraTransicaoStatus.status_origem, RegraTransicaoStatus.status_destino).all()

    return JSONResponse({
        "regras": [
            {
                "id": r.id,
                "entidade": r.entidade,
                "status_origem": r.status_origem,
                "status_destino": r.status_destino,
                "descricao": r.descricao
            }
            for r in regras
        ]
    })


@router.post("/validar-transicao")
def validar_transicao(
    dados: ValidarTransicaoRequest,
    db: Session = Depends(get_db),
):
    """Valida se uma transição de status é permitida."""
    regra = db.query(RegraTransicaoStatus).filter(
        RegraTransicaoStatus.entidade == dados.entidade,
        RegraTransicaoStatus.status_origem == dados.status_origem,
        RegraTransicaoStatus.status_destino == dados.status_destino,
        RegraTransicaoStatus.ativo == True
    ).first()

    if regra:
        return JSONResponse({
            "permitido": True,
            "descricao": regra.descricao
        })
    else:
        return JSONResponse({
            "permitido": False,
            "descricao": None
        })
