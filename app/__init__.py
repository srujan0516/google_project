"""
DialTutor - AI-Powered Spoken English Learning Over Phone Calls
Main Flask application factory
"""

from flask import Flask
from flask_cors import CORS
from app.utils.logger import setup_logger

logger = setup_logger(__name__)


def create_app(config_name="development"):
    """
    Application factory for creating Flask app instances
    
    Args:
        config_name: 'development', 'testing', or 'production'
    
    Returns:
        Configured Flask application instance
    """
    app = Flask(__name__)
    
    # Load configuration
    if config_name == "production":
        from config.config import ProductionConfig
        app.config.from_object(ProductionConfig)
    elif config_name == "testing":
        from config.config import TestingConfig
        app.config.from_object(TestingConfig)
    else:
        from config.config import DevelopmentConfig
        app.config.from_object(DevelopmentConfig)
    
    # Enable CORS
    CORS(app)
    
    # Register blueprints
    from app.telephony.routes import telephony_bp
    from app.routes import main_bp
    
    app.register_blueprint(main_bp)
    app.register_blueprint(telephony_bp)
    
    logger.info(f"Flask app created with config: {config_name}")
    
    return app
