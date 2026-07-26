from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import song, recommendation
from app.api import playlist

# 1. Instantiate FastAPI once with all configurations
app = FastAPI(redirect_slashes=True)

# 2. Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # your Next.js dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 3. Include routers AFTER app is instantiated
app.include_router(song.router)
app.include_router(recommendation.router)
app.include_router(playlist.router)

@app.get("/")
def root():
    return {"message": "Welcome to Soundora!"}