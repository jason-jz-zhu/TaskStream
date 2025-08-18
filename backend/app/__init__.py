import os
from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from celery import Celery
from dotenv import load_dotenv
import structlog

load_dotenv()

db = SQLAlchemy()
migrate = Migrate()
jwt = JWTManager()
logger = structlog.get_logger()

def make_celery(app=None):
    celery = Celery(
        app.import_name if app else 'ai-workflow-builder',
        backend=app.config['CELERY_RESULT_BACKEND'] if app else os.getenv('CELERY_RESULT_BACKEND'),
        broker=app.config['CELERY_BROKER_URL'] if app else os.getenv('CELERY_BROKER_URL')
    )
    
    if app:
        celery.conf.update(app.config)
        
        class ContextTask(celery.Task):
            def __call__(self, *args, **kwargs):
                with app.app_context():
                    return self.run(*args, **kwargs)
        
        celery.Task = ContextTask
    
    return celery

def create_app(config_name='development'):
    app = Flask(__name__)
    
    # Configuration
    app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'dev-secret-key')
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'dev-jwt-secret')
    app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['JWT_TOKEN_LOCATION'] = ['cookies']
    app.config['JWT_COOKIE_SECURE'] = os.getenv('FLASK_ENV') == 'production'
    app.config['JWT_COOKIE_CSRF_PROTECT'] = True
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = False
    
    # Celery configuration
    app.config['CELERY_BROKER_URL'] = os.getenv('CELERY_BROKER_URL', 'redis://localhost:6379/0')
    app.config['CELERY_RESULT_BACKEND'] = os.getenv('CELERY_RESULT_BACKEND', 'redis://localhost:6379/0')
    
    # AWS configuration
    app.config['AWS_REGION'] = os.getenv('AWS_REGION', 'us-east-1')
    app.config['S3_BUCKET'] = os.getenv('S3_BUCKET')
    app.config['SQS_QUEUE_URL'] = os.getenv('SQS_QUEUE_URL')
    app.config['SECRETS_MANAGER_PREFIX'] = os.getenv('SECRETS_MANAGER_PREFIX', '/aiwf/')
    
    # Initialize extensions
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    
    # CORS setup
    allowed_origins = os.getenv('ALLOWED_ORIGINS', 'http://localhost:3000').split(',')
    CORS(app, origins=allowed_origins, supports_credentials=True)
    
    # Register blueprints
    from app.routes.auth import auth_bp
    from app.routes.workflows import workflows_bp
    from app.routes.runs import runs_bp
    from app.routes.files import files_bp
    from app.routes.connections import connections_bp
    from app.routes.health import health_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(workflows_bp, url_prefix='/api/workflows')
    app.register_blueprint(runs_bp, url_prefix='/api/runs')
    app.register_blueprint(files_bp, url_prefix='/api/files')
    app.register_blueprint(connections_bp, url_prefix='/api/connections')
    app.register_blueprint(health_bp, url_prefix='/api/health')
    
    # Initialize observability
    setup_observability(app)
    
    return app

def setup_observability(app):
    """Setup OpenTelemetry tracing and structured logging"""
    if os.getenv('OTEL_EXPORTER_OTLP_ENDPOINT'):
        from opentelemetry import trace
        from opentelemetry.exporter.otlp.proto.grpc.trace_exporter import OTLPSpanExporter
        from opentelemetry.sdk.trace import TracerProvider
        from opentelemetry.sdk.trace.export import BatchSpanProcessor
        from opentelemetry.instrumentation.flask import FlaskInstrumentor
        from opentelemetry.instrumentation.sqlalchemy import SQLAlchemyInstrumentor
        
        # Set up tracing
        trace.set_tracer_provider(TracerProvider())
        tracer = trace.get_tracer(__name__)
        
        otlp_exporter = OTLPSpanExporter(
            endpoint=os.getenv('OTEL_EXPORTER_OTLP_ENDPOINT'),
            insecure=True
        )
        span_processor = BatchSpanProcessor(otlp_exporter)
        trace.get_tracer_provider().add_span_processor(span_processor)
        
        # Instrument Flask and SQLAlchemy
        FlaskInstrumentor().instrument_app(app)
        SQLAlchemyInstrumentor().instrument(engine=db.engine)
    
    # Configure structured logging
    structlog.configure(
        processors=[
            structlog.processors.JSONRenderer()
        ],
        wrapper_class=structlog.make_filtering_bound_logger(20),  # INFO level
        context_class=dict,
        logger_factory=structlog.PrintLoggerFactory(),
        cache_logger_on_first_use=True,
    )

# Create Celery instance
celery = make_celery()