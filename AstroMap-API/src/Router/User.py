from fastapi import APIRouter

router = APIRouter(prefix="/user", tags=["user"])


@router.get("/")
async def root():
    return {"message": "Hello User"}


@router.get("/{name}")
async def say_hello(name: str):
    return {"message": f"Hello {name}"}
