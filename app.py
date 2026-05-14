from flask import Flask
from config import Config
from extensions import mysql, bcrypt, mail, oauth
import os

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # =========================
    # INIT EXTENSIONS
    # =========================
    mysql.init_app(app)
    bcrypt.init_app(app)
    mail.init_app(app)
    oauth.init_app(app)

    # =========================
    # REGISTER OAUTH PROVIDERS
    # =========================
    oauth.register(
        name='google',
        client_id=app.config['GOOGLE_CLIENT_ID'],
        client_secret=app.config['GOOGLE_CLIENT_SECRET'],
        access_token_url='https://oauth2.googleapis.com/token',
        authorize_url='https://accounts.google.com/o/oauth2/auth',
        api_base_url='https://www.googleapis.com/oauth2/v1/',
        client_kwargs={'scope': 'email profile'},
    )

    oauth.register(
        name='github',
        client_id=app.config['GITHUB_CLIENT_ID'],
        client_secret=app.config['GITHUB_CLIENT_SECRET'],
        access_token_url='https://github.com/login/oauth/access_token',
        authorize_url='https://github.com/login/oauth/authorize',
        api_base_url='https://api.github.com/',
        client_kwargs={'scope': 'user:email'},
    )

    # =========================
    # ENSURE UPLOAD FOLDER
    # =========================
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])

    # =========================
    # REGISTER BLUEPRINTS
    # =========================
    from routes.auth      import auth_bp
    from routes.documents import documents_bp
    from routes.admin     import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(documents_bp)
    app.register_blueprint(admin_bp)

    return app


if __name__ == '__main__':
    app = create_app()

    app.run(
        debug=True,
        ssl_context=('cert.pem', 'key.pem')
    )