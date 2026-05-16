"""常量与状态映射。"""

# --- 状态流转顺序 ---
DELIVERY_STATUSES = [
    "未投递", "已投递", "测评", "笔试",
    "一面", "二面", "三面", "终面", "offer", "已终止",
]

# 旧状态 → 新状态 映射
STATUS_NORMALIZE = {
    "笔试进行中": "笔试",
    "测评中": "测评",
    "面试安排中": "一面",
    "初试通过": "二面",
    "复试通过": "三面",
    "offer 待议": "offer",
    "已发 offer": "offer",
    "已接受": "offer",
    "已拒绝": "已终止",
    "流程终止": "已终止",
}


def normalize_status(status: str) -> str:
    """将旧状态值映射到标准状态值。"""
    return STATUS_NORMALIZE.get(status, status)
