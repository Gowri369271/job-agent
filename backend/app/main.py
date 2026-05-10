from fastapi import FastAPI
from app.routes.upload import router as upload_router
from fastapi.middleware.cors import CORSMiddleware


app = FastAPI()

@app.get("/")
def home():
    return {"message": "Job Agent Backend Running"}
app.include_router(upload_router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)