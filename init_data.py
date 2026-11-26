from database import SessionLocal
from models import CommunityModel, BoundaryStatus

# 你的 12 个候选小区初始名单
INITIAL_COMMUNITIES = [
    {"id": "c01", "name": "粤海拾桂府", "note": "多个公开平台有相关小区记录"},
    {"id": "c02", "name": "九洲保利天和", "note": "公开平台有小区及价格参考信息"},
    {"id": "c03", "name": "华发天茂国际半岛", "note": "公开平台有相关小区记录"},
    {"id": "c04", "name": "金湾宝龙城", "note": "公开平台有相关小区记录"},
    {"id": "c05", "name": "中海·左岸岚庭", "note": "有小区基础资料和参考价格信息"},
    {"id": "c06", "name": "卓越旭辉江屿海", "note": "有小区基础资料和参考价格信息"},
    {"id": "c07", "name": "保利香槟国际", "note": "有小区基础资料和参考价格信息"},
    {"id": "c08", "name": "龙光玖龙府", "note": "有小区基础资料和参考价格信息"},
    {"id": "c09", "name": "中航花园", "note": "有小区基础资料和参考价格信息"},
    {"id": "c10", "name": "时代山湖海", "note": "有小区基础资料和参考价格信息"},
    {"id": "c11", "name": "怡景豪庭", "note": "有小区基础资料和参考价格信息"},
    {"id": "c12", "name": "万科海上城市", "note": "有小区基础资料和参考价格信息"},
]


def init_db():
    db = SessionLocal()
    try:
        # 检查数据库里是不是已经有数据了
        count = db.query(CommunityModel).count()
        if count > 0:
            print("数据库中已经有小区数据了，跳过初始化。")
            return

        print("正在写入 12 个首批候选小区数据...")
        for item in INITIAL_COMMUNITIES:
            community = CommunityModel(
                community_id=item["id"],
                community_name=item["name"],
                boundary_status=BoundaryStatus.PENDING,  # 初始状态：待核验
                notes=item["note"]
            )
            db.add(community)

        db.commit()
        print("12 个候选小区初始化成功！")
    except Exception as e:
        db.rollback()
        print(f"初始化失败: {e}")
    finally:
        db.close()


if __name__ == "__main__":
    init_db()