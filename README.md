# IT-Repair Manager

A professional Flask web application for tracking smartphone and IT repair shop orders.

## Project Structure

```
IT-Repair-Manager/
├── app.py
├── requirements.txt
├── repairs.db          ← auto-created on first run
└── templates/
    ├── base.html
    ├── index.html
    ├── add_repair.html
    └── view_repair.html
```

## Setup & Run

### 1. Create a virtual environment
```bash
python -m venv venv

# Activate on macOS/Linux:
source venv/bin/activate

# Activate on Windows:
venv\Scripts\activate
```

### 2. Install dependencies
```bash
pip install -r requirements.txt
```

### 3. Run the application
```bash
python app.py
```

### 4. Open in your browser
```
http://127.0.0.1:5000
```

The SQLite database (`repairs.db`) is created automatically on first launch.

## Features

| Feature | Description |
|---|---|
| Dashboard | Table view of all orders with live stats cards |
| Search | Filter by customer name, device, or phone number |
| Status Filter | Quickly view Pending / In Progress / Completed |
| Add Repair | Form with validation to create new orders |
| Edit Repair | Update any field on an existing order |
| Update Status | Change status inline from the dashboard table |
| View Detail | Full detail page for each repair order |
| Delete | Confirmation modal before permanent deletion |

## Tech Stack
- **Backend**: Python 3.10+ / Flask 3
- **Database**: SQLite via Flask-SQLAlchemy
- **Frontend**: Bootstrap 5.3, Bootstrap Icons, Google Fonts (DM Sans)
