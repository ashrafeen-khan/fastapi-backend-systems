from io import BytesIO
import os
import numpy as np

from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
from pypdf import PdfReader
from sentence_transformers import SentenceTransformer

from google import genai
from dotenv import load_dotenv
app = FastAPI(title="PDF RAG API")

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise RuntimeError("GEMINI_API_KEY missing in .env file")

client = genai.Client(api_key=api_key)

MODEL_NAME = "gemini-3.5-flash-lite"
embedding_model = SentenceTransformer("all-MiniLM-L6-v2")

def extract_pdf_text(file):
    reader = PdfReader(file)

    text = ""

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    if not text.strip():
        raise HTTPException(
            status_code=400,
            detail="No readable text found in PDF"
        )

    return text

def split_into_chunks(text, chunk_size=500, overlap=50):
    words = text.split()

    chunks = []

    start = 0

    while start < len(words):
        end = start + chunk_size

        chunk = " ".join(words[start:end])
        chunks.append(chunk)

        start += chunk_size - overlap

    return chunks
chunks = []
embeddings = None

@app.post("/upload")
async def upload_pdf(file: UploadFile = File(...)):
    global chunks, embeddings

    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(
            status_code=400,
            detail="Only PDF files are allowed"
        )

    content = await file.read()

    pdf_text = extract_pdf_text(BytesIO(content))
    chunks = split_into_chunks(pdf_text)

    embeddings = embedding_model.encode(
        chunks,
        convert_to_numpy=True,
        normalize_embeddings=True
    )

    return {
        "message": "PDF uploaded and processed successfully",
        "filename": file.filename,
        "total_chunks": len(chunks)
    }
class AskRequest(BaseModel):
    question: str


@app.post("/ask")
def ask_question(data: AskRequest):

    if not chunks or embeddings is None:
        raise HTTPException(
            status_code=400,
            detail="Please upload a PDF first"
        )

    question_embedding = embedding_model.encode(
        [data.question],
        convert_to_numpy=True,
        normalize_embeddings=True
    )[0]

    scores = np.dot(embeddings, question_embedding)

    top_indices = np.argsort(scores)[::-1][:3]

    context = "\n\n".join(
        chunks[index] for index in top_indices
    )

    prompt = f"""
    Answer the question using ONLY the context below.

    If the answer is not present in the context,
    say that the information is not available in the PDF.

    Context:
    {context}

    Question:
    {data.question}
    """

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )

    return {
        "question": data.question,
        "answer": response.text
    }
