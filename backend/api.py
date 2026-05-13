import asyncio
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from database import create_database
from agent import get_reply
import os

app = FastAPI()

app.add_middleware(
   CORSMiddleware,
   allow_origins=["*"],
   allow_methods=["*"],
   allow_headers=["*"],
)

@app.on_event("startup")
async def startup():
   if not os.path.exists("wc.db"):
       print("Loading Excel into database...")
       create_database()
   else:
       print("Database ready.")

class ChatRequest(BaseModel):
   message: str

@app.post("/chat")
async def chat(req: ChatRequest):
   reply = await get_reply(req.message)
   return {"reply": reply}