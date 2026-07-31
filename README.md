# AI Customer Support Chatbot

An AI-powered customer support chatbot with FAQ search, RAG (Retrieval-Augmented Generation) over uploaded documents, automatic ticket creation, and multi-language support.

## Overview

When a customer asks a question, the system tries — in order — to answer it:

1. **FAQ search** (Qdrant vector search over stored FAQs)
2. **RAG search** (Qdrant vector search over uploaded PDF/DOCX/TXT knowledge base + Groq LLM)
3. **Support ticket** (created automatically, with AI-predicted category, priority, and sentiment, if no confident answer is found)

Customer messages are auto-detected for language and translated to/from English as needed.

## Tech Stack

| Layer | Technology |
|---|---|
| API | FastAPI |
| Database | PostgreSQL + SQLAlchemy |
| Auth | JWT (access + refresh tokens) |
| Vector search | Qdrant |
| Embeddings | HuggingFace `sentence-transformers/all-MiniLM-L6-v2` |
| LLM | Groq (`llama-3.3-70b-versatile`) |
| Chunking / retrieval | LangChain |
| Document parsing | pypdf, python-docx |
| Language detection | `lingua-language-detector` |
| Frontend | Vanilla HTML / CSS / JS (no build step) |

## Roles

- **Customer** — register, log in, chat, view own tickets
- **Admin** — manage FAQs, upload knowledge base documents, create agents, view all tickets
- **Agent** — *(dashboard not yet built — backend workflow pending)*

## Project Structure (backend)

```
main.py
routers/         # FastAPI route definitions
services/        # business logic
models/          # SQLAlchemy models
schemas/         # Pydantic request/response schemas
db/              # database connection (Base, engine, session)
vectorstore/     # Qdrant clients for FAQs and knowledge base
utils/           # auth, JWT, password hashing, role checks
```

## Frontend

Three static files — `index.html`, `style.css`, `app.js` — no build step required. They talk to the backend over `fetch()` using a configurable API base URL (set via the connection button in the top-left of the UI).

## Prerequisites

- Python 3.11+
- PostgreSQL (running, with a database created for this project)
- [Qdrant](https://qdrant.tech/) (via Docker is easiest)
- A Groq API key
- A Gmail account + [App Password](https://support.google.com/accounts/answer/185833) for sending activation/reset emails

## Setup

### 1. Clone and create a virtual environment

```bash
git clone <repo-url>
cd customer_support_chatbot
python -m venv venv
venv\Scripts\Activate.ps1      # Windows PowerShell
# source venv/bin/activate     # macOS/Linux
```

> ⚠️ Virtual environments store absolute paths internally. If you ever move or rename the project folder, delete `venv/` and recreate it — reusing a moved `venv` will break `uvicorn`/`pip` with "file not found" errors.

### 2. Install dependencies

```bash
pip install fastapi uvicorn[standard] sqlalchemy psycopg2-binary python-dotenv \
  python-jose[cryptography] passlib[bcrypt] python-multipart email-validator \
  qdrant-client langchain-huggingface langchain-qdrant langchain-text-splitters \
  sentence-transformers groq pypdf python-docx lingua-language-detector
```

(Or `pip install -r requirements.txt` if one is maintained.)

### 3. Start Qdrant

```bash
docker run -p 6333:6333 qdrant/qdrant
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
DATABASE_URL=postgresql://<user>:<password>@localhost:5432/<db_name>
SECRET_KEY=<a long random string>
GROQ_API_KEY=<your groq api key>
APP_PASSWORD=<gmail app password>
IP_ADDRESS=http://<your-lan-ip>          # used to build activation email links -> backend
FRONTEND_URL=http://<your-lan-ip>:5500   # used to build password-reset email links -> frontend
```

> ⚠️ `IP_ADDRESS` changes whenever your machine reconnects to Wi-Fi. Re-check it with `ipconfig` (Windows) if emails start linking to an unreachable address.

### 5. Run the backend

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

`--host 0.0.0.0` is required if you want to access the API from another device on your network (not just `localhost`).

### 6. Run the frontend

In the folder containing `index.html`, `style.css`, `app.js`:

```bash
python3 -m http.server 5500
```

Then open **http://localhost:5500** in a browser.

> ⚠️ Don't open `index.html` by double-clicking it. A `file://` URL blocks the `fetch()` calls the app needs to talk to the backend — always go through the `http://localhost:5500` server.

### 7. Point the frontend at the backend

On first load, click the connection pill (top-left) and set the API base URL to match your backend, e.g. `http://192.168.1.51:8000`. It will show a green dot once reachable.

## API Endpoints

### Auth
| Method | Path |
|---|---|
| POST | `/register` |
| GET | `/activate?token=` |
| POST | `/login` |
| POST | `/refresh` |
| POST | `/logout` |
| POST | `/forgot-password` |
| POST | `/reset-password?token=` |

### Chat
| Method | Path |
|---|---|
| POST | `/chat` |
| PUT | `/chat-closed` |

### FAQ
| Method | Path |
|---|---|
| POST | `/faqs` |
| GET | `/show-faq?category=` |
| PUT | `/update-faq/{id}` |
| DELETE | `/delete-faq/{id}` |

### Knowledge base
| Method | Path |
|---|---|
| POST | `/admin-upload` |

### Tickets
| Method | Path |
|---|---|
| GET | `/my-tickets` |

### Agents
| Method | Path |
|---|---|
| POST | `/admin/create-agent` |

## How confidence thresholds work

`services/chat_service.py` decides the response source using two thresholds:

1. **FAQ match** — if the top FAQ similarity score is below its threshold, FAQ is skipped and RAG is tried.
2. **RAG match** — if the top knowledge-base similarity score is below its threshold, a support ticket is created instead of an AI-generated answer.

These thresholds are tunable constants (`faq_service.py` and `chat_service.py`) and should be adjusted empirically for your embedding model and data — there's no universally "correct" number. Logging the score (`print("... Score:", score)`) next to each check is the fastest way to tune them.

## Known issues / open items

- [ ] `models/upload.py`'s `Upload` table intermittently fails to exist in Postgres (`relation "uploads" does not exist`), causing `/admin-upload` to fail. Verify `Base.metadata.create_all(bind=engine)` in `main.py` actually registers `Upload` (it must be imported somewhere before `create_all()` runs).
- [ ] Agent-facing dashboard (assigned tickets, replies, status updates) is not yet built on the backend or frontend — only the "Future Agent Workflow" outlined in project scope.
- [ ] `/my-tickets` doesn't currently return the `sentiment` field even though it's stored — add it to the response dict in the ticket router if needed in the UI.

## Troubleshooting notes

- **IP address changes**: if login/chat suddenly can't reach the backend, your LAN IP likely changed (Wi-Fi reconnect). Re-check with `ipconfig` and update the frontend's connection settings.
- **CORS**: the backend must have `CORSMiddleware` configured to allow the frontend's origin, or all `fetch()` calls will fail silently/with network errors.
- **Validation errors (422)**: FastAPI returns an array of `{loc, msg, type}` objects under `detail` — the frontend formats these into readable "field: message" text automatically.
- **Semantic search scores**: a low similarity score doesn't mean the content isn't relevant — short queries compared against long chunks naturally score lower. Reducing `chunk_size` in the text splitter and tuning thresholds down are more effective than raising them.

## License

Add your license here.
