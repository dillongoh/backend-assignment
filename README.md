## Contact Management API (FastAPI)

Simple contact management REST API built with **FastAPI**.  
It exposes endpoints to **list, retrieve, create, and delete** contacts, persisting data to a local `data.json` file and logging requests to `app.log`.

### Features

- **List all contacts**: `GET /contacts`
- **Get a contact by ID**: `GET /contacts/{contact_id}`
- **Create a new contact**: `POST /contacts`
- **Delete a contact**: `DELETE /contacts/{contact_id}`
- **Validation**
  - Uses Pydantic models
  - Email validated with `EmailStr`
  - Phone must match `^\+?\d{3,15}$` (3–15 digits, optional leading `+`)
- **Persistence**: Contacts are stored in `data.json` on shutdown and updated on changes.
- **Logging**: Requests and responses are logged to `app.log` and the console.

### Project Structure

- `main.py` – FastAPI app, endpoints, data loading/saving, logging, and lifespan management.
- `service.py` – `contactService` class that encapsulates CRUD logic over contacts.
- `data.json` – JSON storage file for contacts (auto-created with sample data if missing).
- `test_main.py` – Pytest tests for main API behaviours.
- `requirements.txt` – Python dependencies.

### Requirements

- **Python** 3.12 (recommended; any 3.10+ should generally work)
- Dependencies listed in `requirements.txt`:
  - `fastapi`
  - `uvicorn`
  - `pydantic`
  - `pydantic[email]`
  - `pytest`

### Setup

1. **Create and activate a virtual environment** (optional but recommended):

   ```bash
   python -m venv venv
   # Windows (PowerShell)
   .\venv\Scripts\Activate.ps1
   # Windows (cmd)
   venv\Scripts\activate.bat
   # Unix/macOS
   source venv/bin/activate
   ```

2. **Install dependencies**:

   ```bash
   pip install -r requirements.txt
   ```

### Running the Application

From the project root, start the FastAPI app with Uvicorn:

```bash
uvicorn main:app --reload
```

By default, the API will be available at:

- **Base URL**: `http://127.0.0.1:8000`
- **Interactive docs (Swagger UI)**: `http://127.0.0.1:8000/docs`
- **Alternative docs (ReDoc)**: `http://127.0.0.1:8000/redoc`

### API Overview

- **GET `/contacts`**
  - Returns a list of all contacts.
  - **Response 200**: `[{ "id": 1, "name": "...", "email": "...", "phone": "..." }, ...]`

- **GET `/contacts/{contact_id}`**
  - Retrieves a single contact by ID.
  - **Response 200**: Contact object.
  - **Response 404**: `{"detail": "contact not found"}`

- **POST `/contacts`**
  - Creates a new contact.
  - **Request body** (JSON):

    ```json
    {
      "name": "John Doe",
      "email": "john@example.com",
      "phone": "+123456789"
    }
    ```

  - **Response 201**: Created contact with generated `id`.
  - **Response 422**: Validation error (invalid email or phone, missing fields, etc.).

- **DELETE `/contacts/{contact_id}`**
  - Deletes a contact by ID.
  - **Response 204**: Contact deleted successfully (no content).
  - **Response 404**: `{"detail": "contact not found"}`

### Data Persistence

- On startup, the app attempts to load contacts from `data.json`.
- If `data.json` does not exist, it initializes with two sample contacts (Alice and Bob).
- Contacts are:
  - Saved on every create/delete via `contactService`.
  - Persisted on application shutdown in the FastAPI lifespan handler.

### Logging

- Application logs are written to:
  - `app.log` file in the project root.
  - Standard output (console).
- Each request logs:
  - Method and path.
  - Request body for `POST` requests.
  - Response status code and processing time (ms).

### Testing

Pytest tests are provided in `test_main.py`.

Run the tests with:

```bash
pytest
```

Tests cover:

- Getting a non-existent contact (`404`).
- Creating, fetching, and deleting a contact.
- Validation of invalid email and phone formats.
- Deleting a non-existent contact.

