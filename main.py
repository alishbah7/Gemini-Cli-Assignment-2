from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from fastapi.staticfiles import StaticFiles

app = FastAPI()

app.mount("/static", StaticFiles(directory="static"), name="static")

templates = Jinja2Templates(directory="templates")

# In-memory database
db = {
    "Alice": {"pin_number": "1234", "bank_balance": 1000},
    "Bob": {"pin_number": "5678", "bank_balance": 500},
    "Charlie": {"pin_number": "9012", "bank_balance": 2000}
}

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "message": "Welcome!"})

@app.post("/authenticate", response_class=HTMLResponse)
async def authenticate(request: Request, name: str = Form(...), pin_number: str = Form(...)):
    if name in db and db[name]["pin_number"] == pin_number:
        message = f"Authentication successful! Your balance is {db[name]['bank_balance']}"
    else:
        message = "Authentication failed!"
    return templates.TemplateResponse("index.html", {"request": request, "message": message})

@app.post("/bank-transfer", response_class=HTMLResponse)
async def bank_transfer(request: Request, sender_name: str = Form(...), recipient_name: str = Form(...), amount: int = Form(...)):
    if sender_name not in db:
        message = "Sender not found!"
    elif recipient_name not in db:
        message = "Recipient not found!"
    elif db[sender_name]["bank_balance"] < amount:
        message = "Insufficient funds!"
    else:
        db[sender_name]["bank_balance"] -= amount
        db[recipient_name]["bank_balance"] += amount
        
        # Authenticate the receiver
        if recipient_name in db:
            message = f"Transfer successful! {recipient_name}'s new balance is {db[recipient_name]['bank_balance']}"
        else:
            # This case should ideally not happen due to the checks above
            message = "Transfer successful, but could not retrieve recipient's balance."

    return templates.TemplateResponse("index.html", {"request": request, "message": message, "sender_name": sender_name})
