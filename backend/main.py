from fastapi import FastAPI, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from contextlib import asynccontextmanager
from bson import ObjectId
from pathlib import Path

from database import connect_to_mongo, close_mongo_connection, get_database
from models import InquiryCreate, InquiryInDB, InquiryResponse

BASE_DIR = Path(__file__).resolve().parent
FRONTEND_DIR = BASE_DIR.parent / "frontend"


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    await connect_to_mongo()
    yield
    # Shutdown
    await close_mongo_connection()


app = FastAPI(
    title="Sudhanshu Sharma - DSA Mentorship API",
    description="Backend API for the DSA mentorship landing page (Python, FastAPI, MongoDB)",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def inquiry_helper(doc) -> dict:
    return {
        "id": str(doc["_id"]),
        "full_name": doc["full_name"],
        "email": doc["email"],
        "phone_number": doc["phone_number"],
        "college_name": doc["college_name"],
        "current_year": doc["current_year"],
        "target_company": doc.get("target_company"),
        "message": doc["message"],
        "created_at": doc["created_at"],
        "status": doc.get("status", "new"),
    }


@app.get("/api/health")
async def health_check():
    return {"status": "ok", "service": "sudhanshu-dsa-api"}


@app.get("/api/stats")
async def get_stats():
    """Stats shown across the hero / about sections."""
    return {
        "students_mentored": "500+",
        "students_placed": "150+",
        "years_experience": "4+ yrs",
        "companies": "40+",
        "dsa_sessions": "1200+",
        "mock_interviews": "600+",
    }


@app.get("/api/mentor")
async def get_mentor():
    return {
        "name": "Sudhanshu Sharma",
        "title": "Senior DSA Instructor",
        "tagline": "DSA INSTRUCTOR & MENTOR",
        "bio": (
            "I help students and professionals build strong foundations in "
            "Data Structures and Algorithms and crack top tech company interviews."
        ),
        "highlights": [
            {"icon": "briefcase", "title": "Industry Experience"},
            {"icon": "users", "title": "Mentorship Focus"},
            {"icon": "trending-up", "title": "Placement Strategy"},
            {"icon": "code", "title": "Code Review"},
        ],
    }


@app.get("/api/courses")
async def get_courses():
    return [
        {
            "tag": "FOUNDATION",
            "title": "DSA Foundation",
            "items": ["Arrays & Strings", "Linked List", "Stacks & Queues", "Trees & Graphs"],
        },
        {
            "tag": "PLACEMENT",
            "title": "Placement Prep",
            "items": ["DSA Roadmap", "Company-wise Questions", "Interview Preparation"],
        },
        {
            "tag": "COMPETITIVE",
            "title": "Comp. Programming",
            "items": ["Codeforces Training", "Leetcode Patterns", "Contest Preparation"],
        },
        {
            "tag": "INTERVIEW",
            "title": "Mock Interviews",
            "items": ["DSA Mock", "Resume Review", "HR Round Guidance"],
        },
    ]


@app.get("/api/testimonials")
async def get_testimonials():
    return [
        {"name": "Rahul S.", "rating": 5, "text": "Sudhanshu's mentorship helped me crack my dream offer."},
        {"name": "Priya M.", "rating": 5, "text": "Structured roadmap and constant support made all the difference."},
        {"name": "Amit K.", "rating": 5, "text": "The mock interviews were a game changer for my placement prep."},
    ]


@app.post("/api/inquiry", response_model=InquiryResponse, status_code=status.HTTP_201_CREATED)
async def create_inquiry(inquiry: InquiryCreate):
    """Save a contact-form / inquiry submission to MongoDB."""
    db = get_database()
    if db is None:
        raise HTTPException(status_code=503, detail="Database not available")

    inquiry_doc = InquiryInDB(**inquiry.model_dump())
    result = await db.inquiries.insert_one(inquiry_doc.model_dump())
    created = await db.inquiries.find_one({"_id": result.inserted_id})
    return inquiry_helper(created)


@app.get("/api/inquiries", response_model=list[InquiryResponse])
async def list_inquiries():
    """List all inquiries (simple admin endpoint)."""
    db = get_database()
    if db is None:
        raise HTTPException(status_code=503, detail="Database not available")

    inquiries = []
    cursor = db.inquiries.find().sort("created_at", -1)
    async for doc in cursor:
        inquiries.append(inquiry_helper(doc))
    return inquiries


@app.get("/api/inquiries/{inquiry_id}", response_model=InquiryResponse)
async def get_inquiry(inquiry_id: str):
    db = get_database()
    if db is None:
        raise HTTPException(status_code=503, detail="Database not available")
    try:
        oid = ObjectId(inquiry_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid inquiry id")

    doc = await db.inquiries.find_one({"_id": oid})
    if not doc:
        raise HTTPException(status_code=404, detail="Inquiry not found")
    return inquiry_helper(doc)


# Serve the frontend (static HTML/CSS/JS) at the root
app.mount("/static", StaticFiles(directory=str(FRONTEND_DIR)), name="static")


@app.get("/")
async def serve_index():
    return FileResponse(str(FRONTEND_DIR / "index.html"))
