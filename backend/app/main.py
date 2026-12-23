from fastapi import FastAPI

app = FastAPI(
    title="DecisionTrace API",
    description="AI-powered meeting intelligence and decision tracking platform",
    version="1.0.0"
)


@app.get("/")
def root():
    return {
        "message": "Welcome to DecisionTrace API",
        "status": "running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "project": "DecisionTrace"
    }
