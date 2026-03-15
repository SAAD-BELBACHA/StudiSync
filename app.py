from flask import Flask
from config import UPLOAD_DIR, MAX_PDF_MB
from database import init_db, close_db


def create_app():
    app = Flask(__name__)
    app.config["UPLOAD_FOLDER"] = UPLOAD_DIR
    app.config["MAX_CONTENT_LENGTH"] = MAX_PDF_MB * 1024 * 1024

    app.teardown_appcontext(close_db)
    init_db()

    from routes.main import main_bp
    from routes.upload import upload_bp
    from routes.document import document_bp
    from routes.vote import vote_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(upload_bp)
    app.register_blueprint(document_bp)
    app.register_blueprint(vote_bp)

    @app.after_request
    def security_headers(response):
        response.headers["X-Frame-Options"] = "DENY"
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["Permissions-Policy"] = "interest-cohort=()"
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self'; "
            "style-src 'self'; "
            "img-src 'self' data:; "
            "font-src 'self'; "
            "connect-src 'self'"
        )
        return response

    return app


if __name__ == "__main__":
    app = create_app()
    app.run(debug=True, port=8080)
