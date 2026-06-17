from database import DB_PATH, init_database

if __name__ == "__main__":
    init_database(force=True)
    print(f"Database created successfully: {DB_PATH}")
