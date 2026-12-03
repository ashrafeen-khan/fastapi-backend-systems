# FastAPI Backend Systems

A collection of five practical backend applications built using Python and FastAPI. This project explores REST API development, authentication, database integration, AI-powered chat applications, and Retrieval-Augmented Generation (RAG).

## Projects

### 1. CRUD API
- Create, read, update, and delete operations
- Request validation using Pydantic
- HTTP status codes and error handling

### 2. Authentication API
- User signup and login
- Password hashing and verification
- JWT-based authentication
- Role-based access control

### 3. Database API
- SQLAlchemy and SQLite integration
- Buyer and order management
- Filtering, searching, and pagination

### 4. AI Chatbot API
- Google Gemini API integration
- Conversation history
- Streaming responses

### 5. PDF RAG API
- PDF text extraction
- Text chunking
- Semantic embeddings
- Similarity-based retrieval
- Gemini-powered question answering

## Tech Stack

- Python
- FastAPI
- Pydantic
- SQLAlchemy
- SQLite
- JWT Authentication
- Google Gemini API
- Sentence Transformers
- NumPy
- PyPDF

## Project Structure

```text
fastapi-backend-systems/
│
├── 01-crud-api/
│   └── ex1_crud.py
│
├── 02-authentication/
│   └── ex2_auth.py
│
├── 03-database-api/
│   └── ex3_orders.py
│
├── 04-ai-chatbot/
│   └── ex4_chat.py
│
├── 05-pdf-rag/
│   └── ex5_rag.py
│
├── db.py
├── requirements.txt
├── .gitignore
├── .env.example
└── README.md
```

## Getting Started

### 1. Clone the repository

```bash
git clone YOUR_REPOSITORY_URL
cd fastapi-backend-systems
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```bash
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the root directory and add your Gemini API key:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Never commit your actual API key to GitHub.

### 5. Run the applications

Run each application from the project root using its corresponding command.

**CRUD API**

```bash
python -m uvicorn ex1_crud:app --reload --port 8001 --app-dir 01-crud-api
```

**Authentication API**

```bash
python -m uvicorn ex2_auth:app --reload --port 8002 --app-dir 02-authentication
```

**Database API**

```bash
python -m uvicorn ex3_orders:app --reload --port 8003 --app-dir 03-database-api
```

**AI Chatbot API**

```bash
python -m uvicorn ex4_chat:app --reload --port 8004 --app-dir 04-ai-chatbot
```

**PDF RAG API**

```bash
python -m uvicorn ex5_rag:app --reload --port 8005 --app-dir 05-pdf-rag
```

### API Documentation

After starting an application, access its interactive Swagger documentation at:

`http://127.0.0.1:PORT/docs`

Replace `PORT` with the corresponding application port.

## Learning Outcomes

Through these implementations, I gained practical experience with:

- Building REST APIs using FastAPI
- Validating requests using Pydantic
- Implementing authentication and authorization
- Working with relational databases and SQLAlchemy
- Integrating external AI APIs
- Handling streaming responses
- Understanding the fundamentals of Retrieval-Augmented Generation (RAG)

## Future Improvements

- Improve project structure and modularity
- Add automated testing
- Improve error handling and documentation
- Explore deployment and production practices

## Author

**Ashrafeen Khan**

