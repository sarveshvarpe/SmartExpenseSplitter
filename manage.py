import os
from flask.cli import FlaskGroup
from app import create_app, db
from app.models import user, friend, group, expense, balance, receipt # Import models so they are registered for migrations

app = create_app(os.getenv('FLASK_ENV', 'dev'))
cli = FlaskGroup(create_app=lambda _: app)

@cli.command('create_db')
def create_db():
    db.drop_all()
    db.create_all()
    print("Database tables created.")

if __name__ == '__main__':
    cli()
