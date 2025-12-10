"""
Main entry point for DialTutor Flask application
Run with: python run.py
"""

import os
import sys
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Add project directory to path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app
from app.utils.logger import setup_logger

logger = setup_logger(__name__)

# Create application
app = create_app(os.environ.get('FLASK_ENV', 'development'))

# Configure app context
@app.shell_context_processor
def make_shell_context():
    return {'app': app}


if __name__ == '__main__':
    # Development server
    port = int(os.environ.get('PORT', 5000))
    debug = os.environ.get('DEBUG', 'True') == 'True'
    
    logger.info(f"Starting DialTutor on port {port}")
    logger.info(f"Debug mode: {debug}")
    
    app.run(
        host='0.0.0.0',
        port=port,
        debug=debug,
        threaded=True
    )
