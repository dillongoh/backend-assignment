
import json
import logging
import time
from contextlib import asynccontextmanager
from fastapi import FastAPI, HTTPException, Depends, Request
from service import contactService, get_contact_service
from pydantic import BaseModel, EmailStr, Field

# Setup logger
logger = logging.getLogger("app_logger")
logger.setLevel(logging.INFO)

file_handler = logging.FileHandler("app.log")
console_handler = logging.StreamHandler()

formatter = logging.Formatter(
    "%(asctime)s [%(levelname)s] %(message)s",
    "%Y-%m-%d %H:%M:%S"
)

file_handler.setFormatter(formatter)
console_handler.setFormatter(formatter)

logger.addHandler(file_handler)
logger.addHandler(console_handler)

# Pydantic model 
class Contact(BaseModel):
    name: str
    email: EmailStr
    phone: str = Field(
        ...,
        pattern=r'^\+?\d{3,15}$',  #3-15 digits, can start with +
        description="Phone number must be 3-15 digits, can start with +"
    )

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Load data from JSON on startup
    try:
        with open("data.json", "r") as f:
            data = json.load(f)
    except FileNotFoundError:
        # If file not found start with template data.
        logger.info("data.json not found. Starting with template data.")
        data = [
                {
                    "id": 1,
                    "name": "Alice",
                    "email": "alice@example.com",
                    "phone": "91234567"
                },
                {
                    "id": 2,
                    "name": "Bob",
                    "email": "bob@example.com",
                    "phone": "92345678"
                }
                ]
    app.state.contacts = {contact["id"]: contact for contact in data} #dict with id as key
    app.state.next_id = max(app.state.contacts.keys(), default=0) + 1 #next id
    logger.info(f"Startup: Loaded {len(app.state.contacts)} contacts")
    
    # Startup complete
    yield  

    # Save data to JSON on shutdown
    with open("data.json", "w") as f:
        json.dump(list(app.state.contacts.values()), f, indent=2)
    logger.info(f"Shutdown: Saved {len(app.state.contacts)} contacts to data.json")

app = FastAPI(lifespan=lifespan)

# Middleware for logging
@app.middleware("http")
async def log_requests(request: Request, call_next):
    #before request
    start_time = time.time()
    logger.info(f"Incoming request: {request.method} {request.url.path}")

    # Log request body for POST
    if request.method == "POST": #update this for PUT if needed
        body = await request.body()
        if body:
            logger.info(f"Request body: {body.decode('utf-8')}")

    #execute request
    response = await call_next(request)

    #after request
    process_time = (time.time() - start_time) * 1000  # in ms
    logger.info(f"Completed {response.status_code} in {process_time:.2f} ms")
    return response

# GET contacts
@app.get("/contacts")
def list_contacts(service: contactService = Depends(get_contact_service)):
    return service.getContacts()

# GET specific contact
@app.get("/contacts/{contact_id}")
def get_contact(contact_id: int, service: contactService = Depends(get_contact_service)):
    contact = service.get(contact_id)
    if not contact:
        raise HTTPException(status_code=404, detail="contact not found")
    return contact

# POST contact
@app.post("/contacts", status_code=201)
def add_contact(payload: Contact, service: contactService = Depends(get_contact_service)):
    contact = service.add(payload)
    return contact

# DELETE contact
@app.delete("/contacts/{contact_id}", status_code=204)
def delete_contact(contact_id: int, service: contactService = Depends(get_contact_service)):
    deleted = service.delete(contact_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="contact not found")
    return None


