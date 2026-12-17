"""数据模型：规定接口收到的数据必须长什么样，不符合就自动拒绝"""
from pydantic import BaseModel, ConfigDict, Field


class TrainingSet(BaseModel):
    """一组训练"""

    # 字符串自动去掉首尾空格，所以只输入空格也会被当成空
    model_config = ConfigDict(str_strip_whitespace=True)

    exercise: str = Field(min_length=1, max_length=50)
    weight: float = Field(ge=0, le=500)
    reps: int = Field(ge=1, le=100)
    is_warmup: bool = False