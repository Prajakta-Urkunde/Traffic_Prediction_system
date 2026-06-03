#!/usr/bin/env python
"""Setup script to install all project dependencies"""
import subprocess
import sys

dependencies = [
    "pydantic-settings",
    "python-jose[cryptography]",
    "passlib[bcrypt]",
    "email-validator",
    "jinja2",
]

print("Installing remaining dependencies...")
for dep in dependencies:
    print(f"Installing {dep}...")
    subprocess.check_call([sys.executable, "-m", "pip", "install", "-q", dep])

print("✓ All dependencies installed successfully!")
