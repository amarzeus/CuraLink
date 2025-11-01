from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes import auth, users, trials, publications, experts, forums
from app.core.config import settings

app = FastAPI(
    title="CuraLink API",
    description="AI-powered platform connecting patients and researchers",
    version="1.0.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],  # Next.js dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["authentication"])
app.include_router(users.router, prefix="/api/users", tags=["users"])
app.include_router(trials.router, prefix="/api/trials", tags=["clinical trials"])
app.include_router(publications.router, prefix="/api/publications", tags=["publications"])
app.include_router(experts.router, prefix="/api/experts", tags=["health experts"])
app.include_router(forums.router, prefix="/api/forums", tags=["forums"])

@app.get("/")
async def root():
    return {"message": "Welcome to CuraLink API", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "CuraLink API"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
