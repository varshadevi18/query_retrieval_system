from fastapi import FastAPI, HTTPException, Header, Depends, Security
from fastapi.security.api_key import APIKeyHeader, APIKey
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List
import time
import logging
import traceback

from app import parser, embedding, logic, config

app = FastAPI(title="LLM-Powered Intelligent Query-Retrieval System")

logging.basicConfig(level=logging.INFO)

api_key_scheme = APIKeyHeader(name="Authorization", auto_error=False)

class QueryRequest(BaseModel):
    documents: str
    questions: List[str]

async def get_api_key(api_key_header: str = Security(api_key_scheme)) -> str:
    token_prefix = "Bearer "
    if api_key_header is None:
        raise HTTPException(status_code=401, detail="Authorization header missing")
    if not api_key_header.startswith(token_prefix):
        raise HTTPException(status_code=401, detail="Invalid authorization scheme")
    token = api_key_header[len(token_prefix):]
    if token != config.API_TOKEN:
        raise HTTPException(status_code=401, detail="Invalid API token")
    return token

@app.post("/api/v1/hackrx/run")
async def process_documents(body: QueryRequest, api_key: APIKey = Depends(get_api_key)):
    try:
        start_time = time.time()

        ext = parser.get_file_extension(body.documents)
        if ext == ".pdf":
            docs = parser.extract_text_from_pdf_url(body.documents)
        elif ext == ".docx":
            docs = parser.extract_text_from_docx_url(body.documents)
        elif ext == ".eml":
            docs = parser.extract_text_from_eml_url(body.documents)
        else:
            raise HTTPException(status_code=400, detail=f"Unsupported document type: {ext}")

        if not docs:
            raise HTTPException(status_code=400, detail="Failed to extract text from the document")

        index, embeddings = embedding.build_faiss_index(docs)

        answers = []
        for question in body.questions:
            clauses = embedding.find_best_match(index, docs, question, top_k=3)
            # Just take the top clause text, truncate if needed
            best_clause = clauses[0]["clause"] if isinstance(clauses[0], dict) else clauses[0]
            short_clause = best_clause.strip().replace("\n", " ")
            if len(short_clause) > 400:
                short_clause = short_clause[:400] + "..."
            answers.append(short_clause)

        duration = time.time() - start_time

        # Return minimal response with just answers
        return JSONResponse({
            "answers": answers,
            # "processing_time_seconds": duration  # Comment out for submission
        })

    except HTTPException as he:
        raise he
    except Exception as e:
        logging.error(f"Error in /api/v1/hackrx/run: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")
