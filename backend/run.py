import os
import sys
import django
from django.core.management import execute_from_command_line

if __name__ == "__main__":
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
    django.setup()

    debug_mode = os.getenv('DEBUG', 'True') == 'True'
    port = int(os.getenv('PORT', 5001))
    host = '0.0.0.0'

    print(f"Starting Medical College Inventory API")
    print(f"Debug: {debug_mode}")
    print(f"Listening on {host}:{port}")

    if debug_mode:
        execute_from_command_line(['manage.py', 'runserver', f'{host}:{port}'])
    else:
        print("\nFor production, run: gunicorn config.wsgi")
        print("Using development server for now...")
        execute_from_command_line(['manage.py', 'runserver', f'{host}:{port}'])
