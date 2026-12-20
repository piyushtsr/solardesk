from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError
from app.core.config import settings
from app.db.session import engine, Base
from app.api.routes import router
from app.agent.router import router as agent_router

Base.metadata.create_all(bind=engine)
app=FastAPI(title="SolarDesk API",version="0.1.0")
app.add_middleware(CORSMiddleware,allow_origins=[x.strip() for x in settings.cors_origins.split(',')],allow_credentials=True,allow_methods=['*'],allow_headers=['*'])
app.include_router(router,prefix='/api')
app.include_router(agent_router,prefix='/api')

@app.get('/health')
def health(): return {"status":"ok"}

@app.exception_handler(IntegrityError)
def integrity_handler(request: Request, exc: IntegrityError):
    return JSONResponse(status_code=409,content={"detail":"Database constraint violation or record is referenced by another record"})
