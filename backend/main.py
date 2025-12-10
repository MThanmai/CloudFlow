from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, EmailStr
from datetime import datetime, timedelta

# Import DB models
from src.db.models import User, QueryLog, Feedback
from src.db.database import get_db, init_db
from src.auth.auth_handler import create_access_token, verify_token, hash_password, verify_password
from src.rag.pipeline import RAGPipeline

# ============ LIFESPAN ============

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Startup and shutdown"""
    print("🚀 Starting CloudFlow Support Copilot...")
    try:
        init_db()
        print("✅ Database initialized")
        rag = RAGPipeline()
        print("✅ RAG Pipeline ready")
    except Exception as e:
        print(f"❌ Error during startup: {e}")
        raise
    yield
    print("🛑 Shutting down...")

# ============ APP ============

app = FastAPI(
    title="CloudFlow Support Copilot",
    description="RAG system for FAQ support",
    version="1.0.0",
    lifespan=lifespan
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ============ MODELS ============

class SignupRequest(BaseModel):
    email: EmailStr
    password: str

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class LoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: int
    email: str

class QueryRequest(BaseModel):
    query: str

class QueryResponse(BaseModel):
    answer: str
    confidence: str
    similarity_score: float
    retrieved_faqs: list
    sources: list
    query_id: int
    best_match: dict

class FeedbackRequest(BaseModel):
    query_id: int
    rating: str
    comment: str = None

class FeedbackResponse(BaseModel):
    status: str
    message: str

class AnalyticsResponse(BaseModel):
    total_queries: int
    helpful_rate: float
    average_confidence: float

# ============ HELPER FUNCTIONS ============

def similarity_to_confidence(similarity: float) -> str:
    """Convert similarity score to confidence label"""
    if similarity >= 0.8:
        return "High"
    elif similarity >= 0.65:
        return "Medium"
    else:
        return "Low"

# ============ AUTH ROUTES ============

@app.post("/auth/signup", response_model=dict)
async def signup(request: SignupRequest):
    try:
        db = next(get_db())
        existing_user = db.query(User).filter(User.email == request.email).first()
        if existing_user:
            raise HTTPException(status_code=400, detail="Email already registered")
        hashed_password = hash_password(request.password)
        new_user = User(email=request.email, password_hash=hashed_password, created_at=datetime.utcnow())
        db.add(new_user)
        db.commit()
        db.refresh(new_user)
        return {"status": "success", "message": "User registered successfully", "user_id": new_user.id}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/auth/login", response_model=LoginResponse)
async def login(request: LoginRequest):
    try:
        db = next(get_db())
        user = db.query(User).filter(User.email == request.email).first()
        if not user or not verify_password(request.password, user.password_hash):
            raise HTTPException(status_code=401, detail="Invalid credentials")
        access_token = create_access_token(data={"sub": str(user.id)}, expires_delta=timedelta(hours=24))
        return LoginResponse(access_token=access_token, user_id=user.id, email=user.email)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============ QUERY ROUTES ============

@app.post("/query", response_model=QueryResponse)
async def process_query(request: QueryRequest, current_user: int = Depends(verify_token)):
    try:
        if not request.query or len(request.query.strip()) == 0:
            raise HTTPException(status_code=400, detail="Query cannot be empty")

        # Initialize RAG Pipeline
        rag = RAGPipeline()
        result = rag.process_query(request.query)

        # Ensure each retrieved FAQ has confidence, similarity_score, and sources
        retrieved_faqs = []
        for faq in result.get("retrieved_faqs", []):
            sim_score = float(faq.get("similarity_score", 0.0))
            retrieved_faqs.append({
                "id": faq.get("id"),
                "question": faq.get("question"),
                "answer": faq.get("answer"),
                "similarity_score": sim_score,
                "confidence": similarity_to_confidence(sim_score),
                "sources": faq.get("sources", [faq.get("id")])
            })

        # Determine best match based on highest similarity
        best_match = max(retrieved_faqs, key=lambda x: x["similarity_score"], default=None)

        # Log the query in database
        db = next(get_db())
        query_log = QueryLog(
            user_id=current_user,
            query=request.query,
            answer=best_match["answer"] if best_match else "",
            confidence=best_match["confidence"] if best_match else "Low",
            similarity_score=best_match["similarity_score"] if best_match else 0.0,
            retrieved_faq_ids=str([f["id"] for f in retrieved_faqs]),
            created_at=datetime.utcnow()
        )
        db.add(query_log)
        db.commit()
        db.refresh(query_log)

        return {
            "answer": query_log.answer,
            "confidence": query_log.confidence,
            "similarity_score": query_log.similarity_score,
            "retrieved_faqs": retrieved_faqs,
            "sources": [f["id"] for f in retrieved_faqs],
            "query_id": query_log.id,
            "best_match": best_match or {}
        }

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============ FEEDBACK ROUTES ============

@app.post("/feedback", response_model=FeedbackResponse)
async def submit_feedback(request: FeedbackRequest, current_user: int = Depends(verify_token)):
    try:
        db = next(get_db())
        query_log = db.query(QueryLog).filter(
            QueryLog.id == request.query_id,
            QueryLog.user_id == current_user
        ).first()
        if not query_log:
            raise HTTPException(status_code=404, detail="Query not found")
        feedback = Feedback(
            query_id=request.query_id,
            user_id=current_user,
            rating=request.rating,
            comment=request.comment,
            created_at=datetime.utcnow()
        )
        db.add(feedback)
        db.commit()
        return {"status": "success", "message": "Feedback recorded"}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============ ANALYTICS ROUTES ============

@app.get("/analytics", response_model=AnalyticsResponse)
async def get_analytics(current_user: int = Depends(verify_token)):
    try:
        db = next(get_db())
        queries = db.query(QueryLog).filter(QueryLog.user_id == current_user).all()
        feedbacks = db.query(Feedback).filter(Feedback.user_id == current_user).all()

        total_queries = len(queries)
        helpful_count = sum(1 for f in feedbacks if f.rating.lower() == "helpful")
        helpful_rate = (helpful_count / len(feedbacks) * 100) if feedbacks else 0.0
        average_confidence = sum(q.similarity_score for q in queries) / total_queries if total_queries else 0.0

        return AnalyticsResponse(
            total_queries=total_queries,
            helpful_rate=helpful_rate,
            average_confidence=average_confidence
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# ============ HEALTH CHECK & ROOT ============

@app.get("/health")
async def health_check():
    return {"status": "healthy", "service": "CloudFlow Support Copilot", "version": "1.0.0"}

@app.get("/")
async def root():
    return {"message": " Support Copilot API", "docs": "http://localhost:8000/docs", "version": "1.0.0"}

# ============ RUN APP ============

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

