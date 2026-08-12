import os

# Supabase project settings
SUPABASE_URL = os.environ.get("SUPABASE_URL", "https://xqdgytneindepupcgkme.supabase.co")
SUPABASE_KEY = os.environ.get(
    "SUPABASE_KEY",
    "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6InhxZGd5dG5laW5kZXB1cGNna21lIiwicm9sZSI6ImFub24iLCJpYXQiOjE3ODY1MzQ1MDQsImV4cCI6MjEwMjExMDUwNH0.HjzKM6Z6ytGUl7WAbdctvgEpimOvjlYDd3zGcfRKJeA",
)

# Flask login credentials
ADMIN_USER = "admin"
ADMIN_PASS = "admin123"