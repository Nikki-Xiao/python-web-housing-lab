from sqlalchemy import Column, String, Float, DateTime, ForeignKey, Enum as SQLEnum
from sqlalchemy.orm import relationship
from database import Base
import enum
from datetime import datetime

# 白名单状态枚举
class BoundaryStatus(str, enum.Enum):
    PENDING = "待核验"
    INCLUDED = "已纳入"
    NEED_INFO = "待补资料"
    SUSPENDED = "暂缓纳入"
    EXCLUDED = "已排除"

# 小区数据库表模型
class CommunityModel(Base):
    __tablename__ = "communities"

    community_id = Column(String, primary_key=True, index=True, comment="小区唯一标识")
    community_name = Column(String, nullable=False, comment="小区名称")
    address = Column(String, nullable=True, comment="地址与范围")
    property_type = Column(String, default="住宅", comment="物业类型")
    boundary_status = Column(String, default=BoundaryStatus.PENDING, comment="白名单状态")
    identity_note = Column(String, nullable=True, comment="分期/同名等辨识说明")
    source_url = Column(String, nullable=True, comment="公开来源链接")
    last_verified_at = Column(DateTime, nullable=True, comment="最近核验日期")
    notes = Column(String, nullable=True, comment="备注")

    # 一对多关联：一个小区的多条价格记录
    prices = relationship("PriceRecordModel", back_populates="community", cascade="all, delete-orphan")

# 新增：价格记录表模型（1:N）
class PriceRecordModel(Base):
    __tablename__ = "price_records"

    id = Column(String, primary_key=True, index=True, comment="主键ID")
    community_id = Column(String, ForeignKey("communities.community_id"), nullable=False, comment="关联的小区ID")
    source_name = Column(String, nullable=False, comment="来源名称，如 房天下/乐有家")
    source_url = Column(String, nullable=True, comment="来源链接")
    price_value = Column(Float, nullable=False, comment="原始价格数值")
    price_unit = Column(String, default="元/㎡", comment="计价单位")
    price_type = Column(String, default="挂牌均价", comment="价格口径：挂牌均价/参考均价等")
    collected_at = Column(DateTime, default=datetime.now, comment="采集时间")
    price_date = Column(String, nullable=True, comment="来源标注的价格日期")
    notes = Column(String, nullable=True, comment="价格备注")

    # 反向关联
    community = relationship("CommunityModel", back_populates="prices")