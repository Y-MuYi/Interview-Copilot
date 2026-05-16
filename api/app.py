"""FastAPI 应用入口。"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from api.users import router as users_router
from api.resumes import router as resumes_router
from api.interviews import router as interviews_router
from api.questions import router as questions_router
from api.delivery import router as delivery_router

app = FastAPI(title="Interview Copilot API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(users_router, prefix="/api/users", tags=["用户"])
app.include_router(resumes_router, prefix="/api/resumes", tags=["简历"])
app.include_router(interviews_router, prefix="/api/interviews", tags=["面试"])
app.include_router(questions_router, prefix="/api/questions", tags=["题目"])
app.include_router(delivery_router, prefix="/api/delivery", tags=["投递记录"])


@app.get("/api/health")
def health():
    return {"status": "ok"}
