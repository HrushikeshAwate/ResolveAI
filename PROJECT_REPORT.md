# ResolveAI: Engineering Knowledge Assistant

## Final-Year Project Report

**Project domain:** Software Engineering, Natural Language Processing, Retrieval-Augmented Generation (RAG)  
**Prepared by:** [Student name]  
**Department:** [Department name]  
**Institution:** [Institution name]  
**Supervisor:** [Supervisor name]  
**Academic year:** [Academic year]

> Replace the bracketed details with your own information. This report describes the implementation present in the project repository. It does not claim deployment, performance benchmarks, or results that have not been measured.

## Abstract

Engineering teams depend on technical documents such as specifications, runbooks, design notes, and presentations. Finding a precise answer in these files can be slow, and answers from general-purpose AI systems may be difficult to verify when they do not identify their evidence. ResolveAI is a web-based engineering knowledge assistant designed to make document-based question answering more focused and traceable.

Users can register or sign in, upload PDF, TXT, DOCX, or PPTX files, create chats, and select which documents each chat may use. The backend extracts document text, divides it into overlapping chunks, stores chunk metadata, retrieves relevant chunks within the chat’s selected document scope, and generates a grounded answer through Google Gemini when configured. Each answer includes filename and chunk citations. In local demo mode, a clearly labeled retrieval excerpt can be returned when Gemini is absent or unavailable. The project uses a React and TypeScript frontend, a FastAPI backend, SQLAlchemy data models, SQLite and lexical retrieval defaults for local demonstration, and configurable PostgreSQL and ChromaDB services.

## 1. Introduction

Technical knowledge is often distributed across files rather than captured in one searchable source. A person answering an engineering question may need to open several documents, search for relevant terminology, compare sections, and communicate where the answer came from. ResolveAI provides a single interface for uploading such documents and asking questions against a chosen subset of them.

The application combines conventional web application components—authentication, storage, data models, APIs, and a browser interface—with an information retrieval pipeline and optional language model generation. Its central design idea is to keep answers tied to a bounded set of document evidence and to show citations that help a user inspect that evidence.

## 2. Problem Statement

Users need to locate and understand information in engineering documents. Manual search becomes inefficient as the document set grows. General AI responses can also be unsuitable for technical work if the response is not grounded in the supplied material or if the user cannot trace the supporting source.

The project addresses this need by providing document ingestion, chat-based questions, per-chat document selection, retrieval over the selected documents, and source citations.

## 3. Aim and Objectives

### 3.1 Aim

To develop a web application that helps users ask questions about engineering documents and receive answers grounded in a user-selected document set.

### 3.2 Objectives

1. Provide registration, login, session restoration, and logout.
2. Accept and validate common technical document formats.
3. Extract readable text and divide it into overlapping chunks suitable for retrieval.
4. Store document, user, organization, conversation, and message metadata.
5. Support multiple conversations and associate a document selection with each conversation.
6. Restrict retrieval to the organization and selected documents associated with the active conversation.
7. Generate concise responses from retrieved context when a Gemini API key is configured.
8. Provide a clearly identified retrieved-excerpt fallback when Gemini is unavailable.
9. Attach filename and chunk citations to answers.

## 4. Project Scope

### 4.1 Implemented scope

- User registration and email/password authentication.
- Argon2 password hashing and signed, expiring JWT bearer tokens.
- Frontend session restoration through the authenticated `/auth/me` endpoint.
- Document upload, metadata persistence, asynchronous processing, and status tracking.
- Text extraction from PDF, TXT, DOCX, and PPTX files.
- Character-based text chunking with overlap.
- Creation and listing of conversations, message history, and per-chat document selections.
- Organization and document-scoped retrieval.
- Gemini-backed grounded answer generation when configured.
- Labeled retrieved excerpts when Gemini is not available.

### 4.2 Out of scope or not demonstrated

- Organization invitations, joining an existing organization, or organization switching.
- Administrative roles and organization membership management.
- Document deletion, replacement, or re-indexing controls in the frontend.
- Password reset, multi-factor authentication, or token revocation at logout.
- OCR for scanned or image-only documents.
- A deployed production environment, independent security audit, or measured user study.
- Quantitative retrieval or answer quality benchmarks.

## 5. Users and Main Use Case

The primary user is an engineer, student, or technical team member who has a collection of reference documents and wants to ask focused questions about them.

### Typical workflow

1. The user registers or signs in.
2. The user uploads a technical document.
3. ResolveAI saves the file and creates its metadata record.
4. A background task extracts text, chunks it, and indexes the chunks.
5. The user creates a chat and chooses the documents available to that chat.
6. The user submits a question.
7. The backend retrieves relevant chunks within the selected scope.
8. Gemini generates an answer from the retrieved context, if configured and available; otherwise the backend can return labeled excerpts.
9. The response includes citations to the source filename and chunk number.

## 6. Functional Requirements

| ID | Requirement | Implementation |
|---|---|---|
| FR-01 | Register a user | `POST /auth/register`; creates a user and an organization |
| FR-02 | Authenticate a user | `POST /auth/login`; verifies password and returns a bearer token |
| FR-03 | Validate an existing session | `GET /auth/me`; identifies the user from the bearer token |
| FR-04 | Upload a document | `POST /documents/upload`; checks type and enforces a 10 MB maximum |
| FR-05 | List user documents | `GET /documents`; filters records by current user and organization |
| FR-06 | Process uploaded content | Background processing extracts, chunks, and indexes text |
| FR-07 | Create and list chats | `POST /conversations` and `GET /conversations` |
| FR-08 | Select chat documents | `PUT /conversations/{id}/documents`; validates document ownership |
| FR-09 | Send a chat message | `POST /conversations/{id}/messages` |
| FR-10 | Read chat history | `GET /conversations/{id}/messages` |
| FR-11 | Keep retrieval in scope | Retrieval filters by organization ID and selected document IDs |
| FR-12 | Cite evidence | Response citations include filename and chunk index |

## 7. Non-Functional Requirements and Design Qualities

- **Usability:** A browser-based interface exposes login, upload, chat selection, and question entry.
- **Modularity:** API routes, services, database models, schemas, document processing, retrieval, and generation are separated into backend modules.
- **Traceability:** Retrieved content is returned with document metadata and citations.
- **Portability for demonstration:** SQLite and local lexical retrieval allow a local demo without PostgreSQL, ChromaDB, or Gemini credentials.
- **Configurability:** Settings allow a configured database, ChromaDB-backed retrieval, and Gemini model/API key.
- **Data isolation:** Authenticated user and organization checks are combined with per-chat document selection.

## 8. System Architecture

```mermaid
flowchart LR
    U[User] --> UI[React + TypeScript frontend]
    UI -->|Bearer token, JSON, file upload| API[FastAPI API]
    API --> AUTH[Authentication and authorization]
    API --> DB[(SQL database via SQLAlchemy)]
    API --> PROC[Document processing]
    PROC --> EXTRACT[Text extraction]
    EXTRACT --> CHUNK[Chunking]
    CHUNK --> INDEX[(Local lexical store or ChromaDB)]
    API --> RET[Scoped retrieval]
    INDEX --> RET
    RET --> GEN[Answer service]
    GEN -->|Configured| GEM[Google Gemini API]
    GEN -->|Fallback| LOCAL[Labeled retrieved excerpts]
    GEM --> API
    LOCAL --> API
    API -->|Answer and citations| UI
```

### 8.1 Frontend

The frontend is a React application written in TypeScript and built with Vite. It provides registration and login, restores a token-backed session, displays the workspace and document list, supports multiple chats, allows document selection per chat, and renders messages and citations. The token is stored in browser `localStorage` and sent in the HTTP `Authorization: Bearer` header. Logout clears the browser-side token and user-specific frontend state.

### 8.2 Backend API

The backend is implemented with FastAPI. Authentication dependencies resolve the current user from the bearer token. Route handlers delegate core operations to service modules for document storage, conversation handling, message processing, retrieval, and answer generation.

### 8.3 Persistence

SQLAlchemy models represent users, organizations, documents, document-processing records, conversations, and messages. SQLite is the default database in demo mode. Configuration also supports a PostgreSQL connection. Alembic migration files describe schema changes, including the per-conversation document-selection field.

### 8.4 Retrieval storage

Demo mode stores chunk text and metadata in a local JSON-backed lexical collection. When demo mode is disabled, the vector module uses a persistent ChromaDB collection and a Sentence Transformers embedding function (`all-MiniLM-L6-v2`).

## 9. Data Model

| Entity | Important fields | Purpose |
|---|---|---|
| Organization | `id`, `name`, `created_at` | Tenant boundary associated with users and content |
| User | `id`, `organization_id`, `email`, `password_hash`, `role` | Account identity and authentication record |
| Document | `id`, `user_id`, `organization_id`, `filename`, `stored_filename`, `file_type`, `file_size`, `status` | Uploaded file metadata and processing state |
| DocumentProcessing | `document_id`, `user_id`, `status`, `chunk_count`, timestamps, `error_message` | Processing history and outcome |
| Conversation | `id`, `user_id`, `organization_id`, `title`, `document_ids` | Chat ownership and selected retrieval scope |
| Message | `conversation_id`, `user_id`, `organization_id`, `role`, `content`, `citations` | User/assistant exchange and answer evidence |

On registration, the current implementation creates a new organization for the user. There is not currently a user-facing workflow for inviting additional members into an existing organization.

## 10. Document Ingestion and Processing

### 10.1 Upload validation

The upload service checks for a filename, validates the extension and MIME type, limits the upload to 10 MiB, and saves the file using a UUID-based storage name. The original filename is retained as document metadata and later used for citations.

Supported extensions and content types:

- PDF (`.pdf`)
- Plain text (`.txt`)
- Word Open XML (`.docx`)
- PowerPoint Open XML (`.pptx`)

### 10.2 Extraction

- PDF text is read page by page using `pypdf`.
- TXT content is decoded as UTF-8.
- DOCX paragraphs are read using `python-docx`.
- PPTX slide text is read using `python-pptx`.

These extractors work with machine-readable text. OCR for scanned PDFs or embedded images is not implemented.

### 10.3 Chunking

Whitespace is normalized and the extracted text is split into chunks of approximately 1,000 characters, with 150 characters of overlap. The overlap helps preserve context near chunk boundaries. Each indexed chunk carries a document ID, organization ID, chunk index, and optional filename.

### 10.4 Processing states

The document and processing record progress through states such as `uploaded`, `processing`, `indexed`, or `failed`. The processing record stores chunk count, timestamps, and an error message when an exception occurs.

## 11. Chat and Retrieval Design

Each conversation stores the selected document IDs. The backend validates those IDs against the current user and organization when a chat is created or its selection is updated. When a message arrives, the message service retrieves candidate chunks separately for the selected documents, sorts candidates by distance, and returns up to five chunks.

The local lexical retriever tokenizes the query and chunk text into lowercase alphanumeric terms. Its distance score is:

```text
distance = 1 - (number of overlapping query terms / number of query terms)
```

Chunks above the configured `rag_distance_threshold` are excluded. The default configured threshold is `0.9`. This is a simple lexical relevance score and should not be interpreted as a semantic similarity metric. In the configured ChromaDB path, embeddings are used for retrieval.

If a chat has no selected documents, the per-chat retrieval function returns no document chunks. The answer service then tells the user it could not find supporting content, rather than silently searching all organization documents.

## 12. Answer Generation and Citations

The answer service builds a prompt containing the current question, conversation history, and retrieved document chunks. The instructions ask the model to use the supplied documents as its factual source, avoid inventing unsupported facts, and report when there is insufficient evidence.

When `GEMINI_API_KEY` is configured, the backend calls the selected Gemini model (default setting: `gemini-3.5-flash-lite`). The Gemini integration maps API, setup, and service errors into application-level errors. If Gemini is not configured or a request fails, the answer service returns the top retrieved excerpts with an explicit `Local retrieval result` label. This fallback quotes retrieved content and must not be described as a generated AI answer.

Citations use the original filename and chunk index, for example:

```text
architecture.pdf#chunk:4
```

Citation metadata stored with assistant messages includes citation text, document ID, filename, chunk index, and retrieval distance.

## 13. Authentication and Isolation

### 13.1 Authentication flow

1. A user registers with email and password.
2. The backend hashes the password with Argon2 and stores only the hash.
3. On login, the backend verifies the password and issues a signed JWT with an expiration time.
4. Protected API routes decode the token and look up the associated user.
5. The frontend restores a stored token by calling `/auth/me`; if validation fails, it clears the token and asks the user to sign in again.
6. Logout clears the frontend token. There is no server-side token revocation endpoint in the current implementation.

### 13.2 Organization and document scope

- Users, documents, and conversations carry organization identifiers.
- Document listing filters records by both the authenticated user's ID and organization ID.
- Conversation lookup filters by conversation ID, user ID, and organization ID.
- Chat document selection is validated against the authenticated user's documents and organization.
- Retrieval filters by organization ID and then by the document IDs selected for the conversation.

These are application-level access checks. This report does not claim an independent security audit or provide a security certification.

## 14. API Overview

| Method | Endpoint | Authentication | Description |
|---|---|---|---|
| POST | `/auth/register` | No | Create an account and its initial organization |
| POST | `/auth/login` | No | Verify credentials and issue an access token |
| GET | `/auth/me` | Yes | Return the current authenticated user |
| GET | `/auth/my-organization` | Yes | Return the current user's organization |
| GET | `/documents` | Yes | List current user's documents |
| POST | `/documents/upload` | Yes | Upload and queue a document for processing |
| POST | `/conversations` | Yes | Create a conversation with selected document IDs |
| GET | `/conversations` | Yes | List current user's conversations |
| PUT | `/conversations/{id}/documents` | Yes | Update the selected documents for a chat |
| POST | `/conversations/{id}/messages` | Yes | Add a question and generate an answer |
| GET | `/conversations/{id}/messages` | Yes | Read messages in an authorized conversation |
| GET | `/health` | No | Basic API health response |

## 15. Technology Stack

| Layer | Technologies |
|---|---|
| Frontend | React, TypeScript, Vite, CSS |
| API | Python, FastAPI, Pydantic |
| ORM and schema migration | SQLAlchemy, Alembic |
| Demo database | SQLite |
| Configurable database | PostgreSQL through SQLAlchemy/psycopg2 |
| Local demo retrieval | JSON-backed lexical retrieval |
| Configurable retrieval | ChromaDB, Sentence Transformers (`all-MiniLM-L6-v2`) |
| Document extraction | pypdf, python-docx, python-pptx, UTF-8 text reader |
| Answer generation | Google GenAI SDK and configured Gemini model |
| Password security | Argon2 password hashing |
| Token authentication | JWT bearer token via `python-jose` |

## 16. User Interface

The frontend contains:

- A registration and login screen.
- A workspace overview with document and indexing counts.
- A knowledge base view listing uploaded documents and statuses.
- A chat list with a New chat action.
- A document selector within each chat.
- A message area with user/assistant messages and citations.
- A signed-in account area and logout control.

The current visual design uses a dark forest navigation rail, lime highlights, warm neutral page surfaces, and responsive layout rules for smaller screens.

## 17. Testing and Verification Status

The repository includes backend tests for registration, duplicate account handling, login, invalid credentials, authentication requirements, user information, organization access, citation formatting, document-level retrieval isolation, and unrelated-query filtering.

The frontend has a Vite production build script (`npm run build`). A successful frontend build was run after the UI changes. The available report preparation did not run the backend test suite or validate a live Gemini request; no backend pass rate or model quality result is claimed here. For a project defense, run the backend suite in the target environment and record the actual output and date.

## 18. Limitations

1. The local lexical retriever relies on word overlap and may miss synonyms or conceptually related text.
2. Text extraction does not include OCR for scanned documents or image content.
3. Chunking uses fixed character limits rather than semantic or document-structure-aware boundaries.
4. Gemini answers require a valid API key, network access, quota, and model availability.
5. The local fallback returns excerpts and does not synthesize a full AI response.
6. Local JSON retrieval storage is intended for a demo and is not a substitute for a production-grade multi-process vector service.
7. New registrations each create an organization; shared membership and invitations are not implemented.
8. Logout removes the local token but does not revoke a JWT already issued on the server.
9. Production deployment, operational monitoring, backup strategy, rate limiting, and security review are not established by the source code alone.
10. No benchmark results, latency measurements, or user-study findings are currently included.

## 19. Future Enhancements

- Add organization membership, invitation, and role-based administration.
- Add document deletion, replacement, re-indexing, and processing retry controls.
- Add OCR support for scanned PDFs and image-based technical content.
- Improve retrieval with semantic or hybrid search and evaluate it on a representative question set.
- Add support for document structure such as headings, tables, and page/slide references.
- Provide richer citation navigation to the exact page, slide, or passage.
- Add automated evaluation of retrieval relevance, groundedness, and citation correctness.
- Add rate limiting, audit logs, stronger production secret management, monitoring, and backup procedures.
- Consider secure cookie-based session handling and server-side revocation depending on deployment needs.
- Run usability sessions with engineering students or practitioners and report measured findings.

## 20. Conclusion

ResolveAI implements a full document question-answering workflow: authenticated users upload technical files, the backend extracts and indexes their text, users create conversations with explicit document selections, and retrieval is restricted to those selections. The answer layer can use Gemini to generate grounded responses and includes citations to supporting chunks. A clearly labeled retrieved-excerpt fallback keeps the document workflow usable when Gemini is not configured or unavailable.

The project demonstrates how frontend development, API design, database modeling, authentication, document processing, information retrieval, and language model integration can be combined into one application. Its strongest current contribution is explicit per-chat evidence scope and source traceability. Semantic quality, production operations, OCR, shared organization management, and empirical evaluation remain areas for further development.

## Appendix A: Local Demonstration Setup

The repository README provides commands for starting the backend and frontend. In general:

1. Install Python dependencies from `backend/requirements.txt` in a virtual environment.
2. Start the FastAPI application from the backend directory with Uvicorn.
3. Install frontend dependencies and start the Vite development server.
4. Open the frontend in a browser, register an account, upload a supported document, create a chat, select the document, and ask a question.
5. Optionally set `GEMINI_API_KEY` in the project environment file to use Gemini-generated answers.

Configuration details and exact commands may vary by operating system. Demo mode is enabled by default in the project settings.

## Appendix B: Suggested Demonstration Script

1. Show the sign-in and account creation screen.
2. Sign in and point out the signed-in identity and logout action.
3. Upload a short, machine-readable technical document.
4. Open the Knowledge Base and show its processing status.
5. Create a new chat and select that document.
6. Ask a question whose answer is clearly stated in the document.
7. Point to the filename/chunk citation and explain the selected-document boundary.
8. Create another chat, leave the document unselected, and explain that this chat has no document context until a file is selected.
9. If Gemini is unavailable, explain that the demo may return labeled local excerpts rather than a generated answer.
