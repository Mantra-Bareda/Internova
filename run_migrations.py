import os
from internova_app import app
from flask_migrate import init, migrate, upgrade, stamp

def run_db_migrations():
    with app.app_context():
        # Initialize the migrations folder if it doesn't exist yet
        if not os.path.exists('migrations'):
            print("Initializing migrations folder...")
            init()
            
        print("Ensuring database is up to date with existing migrations...")
        try:
            upgrade()
        except Exception as e:
            if 'duplicate column' in str(e).lower() or 'already exists' in str(e).lower():
                print("Notice: Columns already exist. Stamping database to sync state...")
                stamp()
            else:
                raise e
        
        print("Generating migration script...")
        migrate(message="Automatic migration update")
        
        print("Applying migrations to the database...")
        try:
            upgrade()
        except Exception as e:
            if 'duplicate column' in str(e).lower() or 'already exists' in str(e).lower():
                print("Notice: Columns already created by app. Syncing state...")
                stamp()
            else:
                raise e
        print("Database update complete! You can now run your app.")

if __name__ == '__main__':
    run_db_migrations()