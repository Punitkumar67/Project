from fastapi import APIRouter, UploadFile, File, BackgroundTasks
from pydantic import BaseModel
from api.services.schema_discovery import SchemaDiscovery
from api.services.document_processor import DocumentProcessor
from api.services.query_engine import get_runtime
from typing import List
import uuid

router = APIRouter()
_jobs = {}

class ConnectIn(BaseModel):
    connection_string: str

@router.post("/ingest/database")
async def connect_database(payload: ConnectIn):
    runtime = await get_runtime(payload.connection_string)
    discovery = SchemaDiscovery(runtime)
    schema = await discovery.analyze_database()
    return {"schema": schema, "message": "Schema discovered"}

@router.post("/ingest/documents")
async def upload_documents(files: List[UploadFile] = File(...), background_tasks: BackgroundTasks = None):
    job_id = str(uuid.uuid4())
    _jobs[job_id] = {"processed": 0, "total": len(files), "status": "started"}
    runtime = await get_runtime()  # uses previously set connection OR a doc-only mode
    dp = DocumentProcessor(runtime, job_id, job_state=_jobs[job_id])

    def _bg():
        dp.process_documents_sync(files)
    background_tasks.add_task(_bg)

    return {"job_id": job_id, "accepted": len(files)}

@router.get("/ingest/status")
async def ingestion_status(job_id: str):
    job = _jobs.get(job_id)
    return job or {"error": "unknown job_id"}
