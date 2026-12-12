import sqlite3


def get_connection():
    connection = sqlite3.connect("database/sitesure.db")
    return connection


def create_table():
    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_name TEXT,
            location TEXT,
            contractor_name TEXT,
            budget REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    connection.commit()
    connection.close()


def save_project(project_name, location, contractor_name, budget):

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO projects
        (project_name, location, contractor_name, budget)
        VALUES (?, ?, ?, ?)
    """, (project_name, location, contractor_name, budget))
def get_projects():

    connection = get_connection()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM projects")

    projects = cursor.fetchall()

    connection.close()

    return projects

    connection.commit()
    connection.close()
