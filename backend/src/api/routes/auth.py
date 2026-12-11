from fastapi import APIRouter

router = APIRouter()

@router.post("/register")
async def signup():
    ...

@router.post("/login")
async def login():
    ...
