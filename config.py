import os

DB_CONFIG = {
    "host": os.environ.get("DB_HOST", "localhost"),
    "user": os.environ.get("DB_USER", "root"),
    "password": os.environ.get("DB_PASSWORD", "Root"),
    "database": os.environ.get("DB_NAME", "placement_analyzer"),
}

SECRET_KEY = os.environ.get("FLASK_SECRET_KEY", "dev-placement-skill-gap-secret-key-change-in-prod")

# Default single main admin account (auto-seeded if no admin exists)
ADMIN_CONFIG = {
    "full_name": os.environ.get("ADMIN_NAME", "Main Admin"),
    "email": os.environ.get("ADMIN_EMAIL", "admin@placement.ai"),
    "password": os.environ.get("ADMIN_PASSWORD", "Admin@123"),
}
