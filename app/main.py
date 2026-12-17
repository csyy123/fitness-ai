"""fitness-ai 应用入口。

启动：在项目根目录执行  uvicorn app.main:app --reload
文档：浏览器打开  http://127.0.0.1:8000/docs
"""

from datetime import date, datetime

from fastapi import FastAPI, HTTPException

from app import service, storage
from app.schemas import TrainingSet

app = FastAPI(
    title="fitness-ai",
    description="健身训练记录系统 · 逐步演进为 AI 私教 Agent",
    version="0.1.0",
)


@app.get("/", summary="服务健康检查")
def root() -> dict:
    """返回服务基本信息，用于确认服务已启动。"""
    return {
        "app": "fitness-ai",
        "version": app.version,
        "status": "ok",
        "time": datetime.now().isoformat(timespec="seconds"),
        "docs": "/docs",
    }


@app.get("/health", summary="健康检查")
def health() -> dict:
    """给部署和监控用的健康检查接口。"""
    return {"status": "healthy"}


@app.get("/workouts", summary="查看全部训练记录")
def list_workouts() -> list[dict]:
    return storage.load_workouts()


@app.get("/workouts/{workout_date}", summary="查看某一天的训练")
def get_workout(workout_date: date) -> dict:
    workouts = storage.load_workouts()
    workout = service.find_workout(workouts, workout_date.isoformat())
    if workout is None:
        raise HTTPException(status_code=404, detail=f"{workout_date} 没有训练记录")
    return {"workout": workout, "summary": service.summarize_workout(workout)}


@app.post("/workouts/{workout_date}/sets", status_code=201, summary="给某一天加一组")
def add_set(workout_date: date, training_set: TrainingSet) -> dict:
    workouts = storage.load_workouts()
    count = service.add_set(workouts, workout_date.isoformat(), training_set.model_dump())
    storage.save_workouts(workouts)
    return {"date": workout_date.isoformat(), "set_count": count}
@app.get("/stats/max-weight", summary="查看各动作最大重量")
def get_max_weight() -> dict[str, float]:
    workouts = storage.load_workouts()
    return service.max_weight_by_exercise(workouts)