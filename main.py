from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime
from typing import Optional, List
import uuid

from database import engine, get_db
import models
from models import CommunityModel, PriceRecordModel

# 自动创建数据库表
models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="金湾航空新城小区研究 API", version="1.0.0")

# 配置 CORS 跨域中间件
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def read_root():
    return {"message": "欢迎来到金湾小区研究系统后端！", "status": "running"}


# Pydantic Schema: 状态更新
class StatusUpdateSchema(BaseModel):
    boundary_status: models.BoundaryStatus


# Pydantic Schema: 价格新增
class PriceCreateSchema(BaseModel):
    source_name: str
    price_value: float
    price_unit: str = "元/㎡"
    price_type: str = "挂牌均价"
    source_url: Optional[str] = None
    price_date: Optional[str] = None
    notes: Optional[str] = None


# 获取所有小区（包含价格记录）
@app.get("/communities")
def get_communities(db: Session = Depends(get_db)):
    communities = db.query(CommunityModel).all()

    result = []
    for c in communities:
        # 按采集时间倒序排，最新的价格在前
        prices = db.query(PriceRecordModel).filter(
            PriceRecordModel.community_id == c.community_id
        ).order_by(PriceRecordModel.collected_at.desc()).all()

        c_dict = {
            "community_id": c.community_id,
            "community_name": c.community_name,
            "property_type": c.property_type,
            "boundary_status": c.boundary_status,
            "last_verified_at": c.last_verified_at,
            "notes": c.notes,
            "prices": prices
        }
        result.append(c_dict)

    return {
        "code": 200,
        "message": "获取成功",
        "total": len(result),
        "data": result
    }


# 更新小区白名单状态
@app.put("/communities/{community_id}/status")
def update_community_status(
        community_id: str,
        payload: StatusUpdateSchema,
        db: Session = Depends(get_db)
):
    community = db.query(CommunityModel).filter(CommunityModel.community_id == community_id).first()
    if not community:
        raise HTTPException(status_code=404, detail="未找到对应小区")

    community.boundary_status = payload.boundary_status
    community.last_verified_at = datetime.now()

    db.commit()
    db.refresh(community)

    return {"code": 200, "message": "状态更新成功", "data": community}


# 新增：给特定小区添加一条价格记录
@app.post("/communities/{community_id}/prices")
def create_price_record(
        community_id: str,
        payload: PriceCreateSchema,
        db: Session = Depends(get_db)
):
    community = db.query(CommunityModel).filter(CommunityModel.community_id == community_id).first()
    if not community:
        raise HTTPException(status_code=404, detail="未找到对应小区")

    price_record = PriceRecordModel(
        id=str(uuid.uuid4()),
        community_id=community_id,
        source_name=payload.source_name,
        source_url=payload.source_url,
        price_value=payload.price_value,
        price_unit=payload.price_unit,
        price_type=payload.price_type,
        price_date=payload.price_date,
        notes=payload.notes,
        collected_at=datetime.now()
    )

    db.add(price_record)
    db.commit()
    db.refresh(price_record)

    return {"code": 200, "message": "价格记录新增成功", "data": price_record}