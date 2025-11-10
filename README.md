# Ticket Manager API (Python / Flask)

Install:
  pip install -r requirements.txt

Run:
  python app.py
  # or for development with FLASK environment
  FLASK_APP=app.py FLASK_ENV=development flask run

Endpoints:
  GET    /api/tickets
  GET    /api/tickets/:id
  POST   /api/tickets      { "title": string, "description"?: string }
  PUT    /api/tickets/:id  { "title"?: string, "description"?: string, "status"?: "open"|"closed" }
