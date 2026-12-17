"""数据层：只负责读写 data/workouts.json。第 12 课会换成 MySQL"""
import json
from pathlib import Path

# 这个文件在 app/ 里，.parent.parent 是项目根目录
DATA_FILE = Path(__file__).parent.parent / "data" / "workouts.json"


def load_workouts() -> list[dict]:
    """读取全部记录；文件不存在返回空列表；文件损坏就备份后返回空列表"""
    if not DATA_FILE.exists():
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except json.JSONDecodeError:
        backup = DATA_FILE.with_name("workouts.broken.json")
        DATA_FILE.replace(backup)
        return []


def save_workouts(workouts: list[dict]) -> None:
    """把全部记录写回文件（覆盖旧内容）；data 文件夹不存在就先创建"""
    DATA_FILE.parent.mkdir(exist_ok=True)
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(workouts, f, ensure_ascii=False, indent=2)