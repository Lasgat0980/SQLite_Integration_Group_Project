# Group Members: Lastazia Dickens and Jonathan Haynes
# Date: December 12, 2026
# Project: GitHub Archive Hub - SQLite Integration
# Objective: Develop a Python application that integrates
# SQLite to store, manage, and analyze GitHub Archive data.

import sqlite3
import json
import os
import re
from collections import Counter
from uuid import uuid4


# Establish the SQLite database path
database_path = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "GitHubArchiveHub.db"
)

# Connect to the SQLite database
db = sqlite3.connect(database_path)
cursor = db.cursor()

# Enable foreign key enforcement
cursor.execute("PRAGMA foreign_keys = ON;")

print("Connected to SQLite successfully!")


# *** DATABASE SETUP ***

def setup_database():

    # Create the Contributors table
    query = '''
        CREATE TABLE IF NOT EXISTS Contributors (
            contributor_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            email TEXT NOT NULL,
            UNIQUE(name, email)
        );
    '''

    cursor.execute(query)

    # Create the Commits table
    query = '''
        CREATE TABLE IF NOT EXISTS Commits (
            commit_id TEXT PRIMARY KEY,
            contributor_id INTEGER NOT NULL,
            commit_hash TEXT NOT NULL,
            message TEXT,
            raw_data TEXT,
            FOREIGN KEY(contributor_id)
                REFERENCES Contributors(contributor_id)
        );
    '''

    cursor.execute(query)

    # Create the Repositories table
    query = '''
        CREATE TABLE IF NOT EXISTS Repositories (
            repository_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE
        );
    '''

    cursor.execute(query)

    # Create a junction table connecting commits and repositories
    query = '''
        CREATE TABLE IF NOT EXISTS Commit_Repositories (
            commit_id TEXT,
            repository_id INTEGER,
            PRIMARY KEY(commit_id, repository_id),
            FOREIGN KEY(commit_id)
                REFERENCES Commits(commit_id)
                ON DELETE CASCADE,
            FOREIGN KEY(repository_id)
                REFERENCES Repositories(repository_id)
        );
    '''

    cursor.execute(query)

    # Create indexes to improve database lookups
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS contributor_index
        ON Commits(contributor_id);
    ''')

    cursor.execute('''
        CREATE INDEX IF NOT EXISTS repository_index
        ON Commit_Repositories(repository_id);
    ''')

    db.commit()

    print("Database tables initialized successfully!")


# *** HELPER FUNCTIONS ***

def get_contributor(name, email):

    # Insert the contributor if they do not already exist
    query = '''
        INSERT OR IGNORE INTO Contributors (name, email)
        VALUES (?, ?);
    '''

    cursor.execute(query, (name, email))

    # Retrieve the contributor's unique ID
    query = '''
        SELECT contributor_id FROM Contributors
        WHERE name = ? AND email = ?;
    '''

    cursor.execute(query, (name, email))

    return cursor.fetchone()[0]


def get_repository(name):

    # Insert the repository if it does not already exist
    query = '''
        INSERT OR IGNORE INTO Repositories (name)
        VALUES (?);
    '''

    cursor.execute(query, (name,))

    # Retrieve the repository's unique ID
    query = '''
        SELECT repository_id FROM Repositories
        WHERE name = ?;
    '''

    cursor.execute(query, (name,))

    return cursor.fetchone()[0]


# *** IMPORT JSON DATA ***

def import_json():

    filename = input("Enter JSON filename or file path: ")
    filename = filename.strip().strip('"')

    # Support both filenames and full file paths
    if not os.path.isabs(filename):
        filename = os.path.join(
            os.path.dirname(os.path.abspath(__file__)),
            filename
        )

    # Verify that the file exists
    if not os.path.isfile(filename):
        print("File not found.")
        return

    count = 0
    commit_batch = []
    repository_batch = []

    # Prepare the commit insertion query
    commit_query = '''
        INSERT INTO Commits (
            commit_id,
            contributor_id,
            commit_hash,
            message,
            raw_data
        )
        VALUES (?, ?, ?, ?, ?);
    '''

    # Prepare the relationship insertion query
    repository_query = '''
        INSERT OR IGNORE INTO Commit_Repositories (
            commit_id,
            repository_id
        )
        VALUES (?, ?);
    '''

    try:

        print("\nImporting JSON data...")

        with open(filename, "r", encoding="utf-8") as file:

            for line in file:

                # Skip empty lines
                if not line.strip():
                    continue

                data = json.loads(line)

                # Retrieve contributor information
                author = data.get("author") or {}
                name = author.get("name") or "Unknown"
                email = author.get("email") or ""

                contributor_id = get_contributor(name, email)

                # Generate a unique commit ID
                commit_id = str(uuid4())

                commit_hash = data.get("commit") or ""
                message = data.get("message") or ""

                # Add commit information to the batch
                commit_batch.append((
                    commit_id,
                    contributor_id,
                    commit_hash,
                    message,
                    json.dumps(data)
                ))

                # Retrieve repositories associated with the commit
                repositories = data.get("repo_name") or []

                if isinstance(repositories, str):
                    repositories = [repositories]

                for repository in repositories:

                    if repository:

                        repository_id = get_repository(repository)

                        repository_batch.append((
                            commit_id,
                            repository_id
                        ))

                # Insert records in batches of 1000
                if len(commit_batch) >= 1000:

                    cursor.executemany(
                        commit_query,
                        commit_batch
                    )

                    cursor.executemany(
                        repository_query,
                        repository_batch
                    )

                    db.commit()

                    count += len(commit_batch)

                    commit_batch.clear()
                    repository_batch.clear()

                    print(count, "records imported...")

            # Insert any remaining records
            if commit_batch:

                cursor.executemany(
                    commit_query,
                    commit_batch
                )

                cursor.executemany(
                    repository_query,
                    repository_batch
                )

                db.commit()

                count += len(commit_batch)

        print("\nImport completed successfully!")
        print("Total records imported:", count)

    except json.JSONDecodeError as error:

        db.rollback()

        print("JSON formatting error:", error)
        print("Records successfully imported:", count)

    except Exception as error:

        db.rollback()

        print("Import error:", error)
        print("Records successfully imported:", count)


# *** CREATE OPERATION ***

def create_commit():

    print("\n--- Create Commit ---")

    name = input("Enter contributor name: ").strip()
    email = input("Enter contributor email: ").strip()
    commit_hash = input("Enter commit hash: ").strip()
    message = input("Enter commit message: ").strip()
    repository = input("Enter repository name: ").strip()

    # Validate required information
    if not name or not commit_hash or not repository:

        print("Contributor name, commit hash, and repository are required.")
        return

    try:

        # Retrieve contributor and repository IDs
        contributor_id = get_contributor(name, email)
        repository_id = get_repository(repository)

        # Generate a unique commit ID
        commit_id = str(uuid4())

        # Insert the new commit
        query = '''
            INSERT INTO Commits (
                commit_id,
                contributor_id,
                commit_hash,
                message
            )
            VALUES (?, ?, ?, ?);
        '''

        cursor.execute(query, (
            commit_id,
            contributor_id,
            commit_hash,
            message
        ))

        # Connect the commit to its repository
        query = '''
            INSERT INTO Commit_Repositories (
                commit_id,
                repository_id
            )
            VALUES (?, ?);
        '''

        cursor.execute(query, (
            commit_id,
            repository_id
        ))

        db.commit()

        print("\nCommit created successfully!")
        print("Commit ID:", commit_id)

    except Exception as error:

        db.rollback()

        print("Create error:", error)


# *** READ OPERATIONS ***

def count_commits():

    try:

        # Retrieve the total number of commits
        cursor.execute("SELECT COUNT(*) FROM Commits;")

        total = cursor.fetchone()[0]

        print("\nTotal commit records:", total)

    except Exception as error:

        print("Count error:", error)


def view_commits():

    print("\n--- Sample Commit Records ---")

    try:

        # Retrieve commit and contributor information
        query = '''
            SELECT
                Commits.commit_id,
                Contributors.name,
                Commits.message
            FROM Commits
            INNER JOIN Contributors
            ON Commits.contributor_id =
                Contributors.contributor_id
            LIMIT 10;
        '''

        cursor.execute(query)

        results = cursor.fetchall()

        if not results:

            print("No commit records found.")
            return

        for row in results:

            message = row[2] or ""

            # Shorten long messages for readability
            if len(message) > 100:
                message = message[:100] + "..."

            print("\nCommit ID:", row[0])
            print("Contributor:", row[1])
            print("Message:", message)

    except Exception as error:

        print("View error:", error)


def read_commit():

    print("\n--- Read Commit ---")

    commit_id = input("Enter commit ID: ").strip()

    try:

        # Retrieve the selected commit and contributor
        query = '''
            SELECT
                Commits.commit_id,
                Commits.commit_hash,
                Commits.message,
                Contributors.name,
                Contributors.email
            FROM Commits
            INNER JOIN Contributors
            ON Commits.contributor_id =
                Contributors.contributor_id
            WHERE Commits.commit_id = ?;
        '''

        cursor.execute(query, (commit_id,))

        result = cursor.fetchone()

        if result:

            print("\nCommit ID:", result[0])
            print("Commit Hash:", result[1])
            print("Message:", result[2])
            print("Contributor:", result[3])
            print("Email:", result[4])

            # Retrieve all repositories associated with the commit
            query = '''
                SELECT Repositories.name
                FROM Repositories
                INNER JOIN Commit_Repositories
                ON Repositories.repository_id =
                    Commit_Repositories.repository_id
                WHERE Commit_Repositories.commit_id = ?;
            '''

            cursor.execute(query, (commit_id,))

            repositories = cursor.fetchall()

            print("\nRepositories:")

            for repository in repositories:
                print(repository[0])

        else:

            print("Commit not found.")

    except Exception as error:

        print("Read error:", error)


# *** UPDATE OPERATION ***

def update_commit():

    print("\n--- Update Commit ---")

    commit_id = input("Enter commit ID: ").strip()
    message = input("Enter new commit message: ").strip()

    if not message:

        print("Commit message cannot be empty.")
        return

    try:

        # Update the selected commit message
        query = '''
            UPDATE Commits
            SET message = ?
            WHERE commit_id = ?;
        '''

        cursor.execute(query, (message, commit_id))

        if cursor.rowcount > 0:

            db.commit()

            print("Commit updated successfully!")

        else:

            print("Commit not found.")

    except Exception as error:

        db.rollback()

        print("Update error:", error)


# *** DELETE OPERATION ***

def delete_commit():

    print("\n--- Delete Commit ---")

    commit_id = input("Enter commit ID: ").strip()

    confirm = input(
        "Are you sure you want to delete this commit? (y/n): "
    ).strip().lower()

    if confirm != "y":

        print("Delete operation canceled.")
        return

    try:

        # Delete the selected commit
        # Associated junction table records are deleted automatically
        query = '''
            DELETE FROM Commits
            WHERE commit_id = ?;
        '''

        cursor.execute(query, (commit_id,))

        if cursor.rowcount > 0:

            db.commit()

            print("Commit deleted successfully!")

        else:

            print("Commit not found.")

    except Exception as error:

        db.rollback()

        print("Delete error:", error)


# *** ANALYTICAL FEATURES ***

def commit_message_analysis():

    print("\n--- Commit Message Analysis ---")

    try:

        # Retrieve all non-null commit messages
        cursor.execute(
            "SELECT message FROM Commits WHERE message IS NOT NULL"
        )

        words = Counter()
        messages = 0

        # Count non-empty messages and individual word occurrences
        for (message,) in cursor:

            if message.strip():
                messages += 1
                words.update(re.findall(r"[a-z0-9]+", message.lower()))

        print("Non-empty commit messages:", messages)
        print("Total words:", sum(words.values()))

        if not words:
            print("No words found.")

        # Display the 10 most frequently used words
        for word, count in sorted(
            words.items(),
            key=lambda item: (-item[1], item[0])
        )[:10]:

            print(f"{word}: {count}")

    except Exception as error:

        print("Commit message analysis error:", error)


def most_active_contributors():

    print("\n--- Most Active Contributors ---")

    try:

        # Join contributors and commits to calculate commit totals
        cursor.execute("""
            SELECT c.name, c.email, COUNT(m.commit_id) AS total
            FROM Contributors c JOIN Commits m
            ON c.contributor_id = m.contributor_id
            GROUP BY c.contributor_id
            ORDER BY total DESC, c.name, c.email LIMIT 10
        """)

        rows = cursor.fetchall()

        if not rows:
            print("No contributor activity found.")

        # Display the top 10 contributors
        for name, email, total in rows:

            print(f"{name} ({email}): {total} commits")

    except Exception as error:

        print("Contributor analysis error:", error)


def most_active_repositories():

    print("\n--- Most Active Repositories ---")

    try:

        # Join repositories and commit relationships
        # to calculate the total commits per repository
        cursor.execute("""
            SELECT r.name, COUNT(cr.commit_id) AS total
            FROM Repositories r JOIN Commit_Repositories cr
            ON r.repository_id = cr.repository_id
            GROUP BY r.repository_id
            ORDER BY total DESC, r.name LIMIT 10
        """)

        rows = cursor.fetchall()

        if not rows:
            print("No repository activity found.")

        # Display the top 10 repositories
        for name, total in rows:

            print(f"{name}: {total} commits")

    except Exception as error:

        print("Repository analysis error:", error)


# *** INTERACTIVE MENU ***

def main():

    while True:

        print("\n================================")
        print("       GitHub Archive Hub")
        print("        SQLite Integration")
        print("================================")
        print("1. Import JSON Data")
        print("2. Create Commit")
        print("3. View and Read Commits")
        print("4. Update Commit")
        print("5. Delete Commit")
        print("6. Commit Message Analysis")
        print("7. Most Active Contributors")
        print("8. Most Active Repositories")
        print("9. Exit")
        print("================================")

        choice = input("Enter your choice: ").strip()

        if choice == "1":

            import_json()

        elif choice == "2":

            create_commit()

        elif choice == "3":

            count_commits()
            view_commits()

            answer = input(
                "\nWould you like to read a specific commit? (y/n): "
            ).strip().lower()

            if answer == "y":
                read_commit()

        elif choice == "4":

            update_commit()

        elif choice == "5":

            delete_commit()

        elif choice == "6":

            commit_message_analysis()

        elif choice == "7":

            most_active_contributors()

        elif choice == "8":

            most_active_repositories()

        elif choice == "9":

            print("\nExiting GitHub Archive Hub...")
            break

        else:

            print("Invalid choice. Please try again.")


# *** RUN APPLICATION ***

if __name__ == "__main__":

    try:

        setup_database()
        main()

    except Exception as error:

        print("Application error:", error)

    finally:

        db.close()

        print("Database connection closed.")


