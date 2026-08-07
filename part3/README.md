# HBnB Part 3

This package implements:

- Bcrypt password hashing
- JWT authentication
- Authenticated user endpoints
- Administrator access control
- SQLAlchemy repository persistence
- User, Place, Review, and Amenity mappings
- SQLAlchemy relationships
- Raw SQL schema
- Mermaid ER diagram
- Basic automated tests

## Installation

```bash
cd ~/holbertonschool-hbnb/part3
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python init_db.py
python run.py
```

Swagger documentation:

```text
http://127.0.0.1:5000/api/v1/docs
```

Initial administrator:

```text
Email: admin@hbnb.io
Password: Admin123!
```
