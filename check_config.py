from app import create_app

app = create_app()
print(f"Database URI: {app.config['SQLALCHEMY_DATABASE_URI']}")
print(f"Instance path: {app.instance_path}")
