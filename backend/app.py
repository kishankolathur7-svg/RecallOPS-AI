from backend.routes.ml_analytics import ml_analytics_bp
from flask import Flask, jsonify, g
from flask_cors import CORS
from sqlalchemy import text
from backend.routes.telemetry import telemetry_bp

from backend.config import Config
from backend.database import engine, SessionLocal

from backend.routes.incidents import incidents_bp
from backend.routes.incident_logs import incident_logs_bp
from backend.routes.predictions import predictions_bp
from backend.routes.resolutions import resolutions_bp
from backend.telemetry.instrumentation import RequestMetrics
from backend.routes.memory import memory_bp


def create_app():
    app = Flask(__name__)

    # Load application configuration
    app.config.from_object(Config)
    origins = app.config.get("CORS_ORIGINS", "")
    if origins:
        CORS(app, resources={r"/api/*": {"origins": [item.strip() for item in origins.split(",") if item.strip()]}})

    # Store database engine
    app.extensions["database_engine"] = engine
    app.extensions["request_metrics"] = RequestMetrics()

    # Register API blueprints
    app.register_blueprint(incidents_bp)
    app.register_blueprint(incident_logs_bp)
    app.register_blueprint(predictions_bp)
    app.register_blueprint(resolutions_bp)
    app.register_blueprint(telemetry_bp)
    app.register_blueprint(ml_analytics_bp)
    app.register_blueprint(memory_bp)

    # Create database session for each request
    @app.before_request
    def create_database_session():
        app.extensions["request_metrics"].request_started()
        g.db_session = SessionLocal()

    # Close database session after each request
    @app.teardown_appcontext
    def close_database_session(exception=None):
        app.extensions["request_metrics"].request_finished(
            error=exception is not None
        )
        session = g.pop("db_session", None)

        if session is not None:
            try:
                if exception is not None:
                    session.rollback()
            finally:
                session.close()

    # Homepage
    @app.route("/", methods=["GET"])
    def home():
        return jsonify({
            "application": "RecallOPS-AI",
            "message": "Welcome to RecallOPS-AI Backend!",
            "status": "running"
        }), 200

    # Database health check
    @app.route("/api/health", methods=["GET"])
    def health_check():
        try:
            with engine.connect() as connection:
                connection.execute(text("SELECT 1"))

            return jsonify({
                "application": "RecallOPS-AI",
                "status": "healthy",
                "database": "connected"
            }), 200

        except Exception:
            app.logger.exception("Health check failed")

            return jsonify({
                "application": "RecallOPS-AI",
                "status": "unhealthy",
                "database": "disconnected"
            }), 503

    # Database tables information
    @app.route("/api/database/tables", methods=["GET"])
    def database_tables():
        return jsonify({
            "tables": [
                "users",
                "incidents",
                "incident_logs",
                "predictions",
                "resolutions"
            ],
            "total_tables": 5
        }), 200

    return app


# Create Flask application
app = create_app()


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=app.config["DEBUG"]
    )
