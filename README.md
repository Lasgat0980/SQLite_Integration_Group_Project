# GitHub Archive Hub - SQLite Integration

## Application Description

GitHub Archive Hub is a Python application that integrates SQLite to store, manage, and analyze information from the GitHub Archive dataset. The application provides an interactive menu that allows users to import JSON data, perform CRUD operations, and analyze commit messages, contributor activity, and repository activity within a relational database.

## Group Members

- Lastazia Dickens
- Jonathan Haynes

## Technologies and Dependencies

- Python 3.11
- Python IDLE
- SQLite
- sqlite3
- json
- os
- uuid
- re
- collections (Counter)
- GitHub Desktop
- GitHub

All required Python modules are included in the Python standard library. No additional packages or separate database server are required.

## Database Structure

The application utilizes four relational tables:

- **Contributors:** Stores contributor names and email addresses.
- **Commits:** Stores unique commit IDs, commit hashes, messages, contributor IDs, and original JSON data.
- **Repositories:** Stores unique repository names.
- **Commit_Repositories:** Establishes relationships between commits and repositories, allowing a single commit to be associated with multiple repositories.

Primary keys, foreign keys, unique constraints, indexes, and parameterized queries are implemented to support data integrity, efficient data retrieval, and secure database operations. SQL joins are used to retrieve related information across multiple tables.

## Installation and Setup

1. Clone or download the GitHub repository.
2. Ensure Python 3.11 is installed.
3. Place the Commits.json dataset in the project folder.
4. Open sqlite_app.py in Python IDLE.
5. Press F5 to run the application.
6. Select option 1 and enter Commits.json or the full file path to import the dataset.

The SQLite database file, GitHubArchiveHub.db, and its associated tables are automatically created when the application runs.

## Application Features

### 1. Import JSON Data

Imports JSON-formatted commit records from the GitHub Archive dataset into SQLite in batches of 1,000 records. Each commit is assigned a unique ID, and relationships are established between contributors, commits, and repositories.

### 2. Create Commit

Allows users to create new commit records by entering contributor information, a commit hash, a commit message, and a repository name.

### 3. View and Read Commits

Displays the total number of commit records and a sample of up to 10 records. Users can retrieve detailed information about an individual commit by entering its unique commit ID.

### 4. Update Commit

Allows users to modify the message of an existing commit using its unique commit ID.

### 5. Delete Commit

Allows users to delete a specific commit after confirming the operation. Associated records in the Commit_Repositories table are automatically removed through cascading deletion.

### 6. Commit Message Analysis

Analyzes non-empty commit messages using regular expressions and Python's Counter to identify the 10 most frequently used words. Displays the total number of non-empty commit messages, total word occurrences, and individual word frequencies.

### 7. Most Active Contributors

Identifies the top 10 contributors based on commit counts using SQL joins, grouping, and aggregation. Contributors are distinguished by their unique contributor IDs, which correspond to their names and email addresses.

### 8. Most Active Repositories

Identifies the top 10 repositories based on the number of associated commits using SQL joins, grouping, aggregation, and sorting.

### 9. Exit

Safely exits the application and closes the SQLite database connection.

## Database Security and Data Integrity

The application incorporates several techniques to maintain database security, reliability, and data integrity:

- Parameterized SQL queries to reduce SQL injection risks.
- Primary keys to uniquely identify records.
- Foreign keys to maintain relationships between tables.
- Unique constraints to prevent duplicate contributor and repository entries.
- Indexes to improve database query performance.
- Cascading deletion to maintain referential integrity.
- Transaction commits and rollbacks to manage database changes.
- User input validation and exception handling.

SQLite operates using a local database file and does not require separate database authentication or a running database server. Access to the database file can be managed through operating system file permissions.

## Application Testing

The application successfully imported all 25,000 commit records from the GitHub Archive dataset. Database connectivity, table creation, CRUD operations, record retrieval, invalid menu selections, missing file handling, and proper database connection closure were successfully tested.

All three analytical features were successfully tested and produced the following results:

- **Commit Message Analysis:** Identified 24,940 non-empty commit messages containing 352,668 total word occurrences.
- **Most Active Contributors:** Identified Zyun Lam as the most active contributor with 197 commits.
- **Most Active Repositories:** Identified EhWhoAmI/Monster-Quest as the most active repository with 220 commits.

Additional inline comments and exception handling were incorporated into the analytical functions to maintain consistent coding standards and improve application reliability.

Following final integration and testing, all 25,000 original commit records remained intact. All application features executed successfully during testing.

## Known Limitations and Future Improvements

Although the application provides database management and analytical functionality, additional improvements could include:

- Preventing duplicate commit records when importing the same dataset multiple times.
- Supporting additional GitHub Archive datasets.
- Filtering common words from commit message analysis to highlight meaningful development-related terms.
- Expanding analytical features and incorporating data visualizations.
- Developing a graphical user interface.
- Further optimizing database queries and import performance.
- Implementing additional data validation and security measures.

## Usage Notes

The Commits.json dataset and locally generated SQLite database files are excluded from the GitHub repository through the .gitignore file. Users must provide their own copy of the GitHub Archive dataset before importing data.

The database retains previously imported records between application sessions. Users should avoid importing the same dataset multiple times to prevent duplicate commit records.

## Project Summary

The SQLite integration represents the final stage of the GitHub Archive Hub group project. Throughout this project, we developed Python applications integrating Redis, MongoDB, Cassandra, Neo4j, and SQLite.

Each implementation demonstrates different approaches to database storage, retrieval, data management, security, and analysis while maintaining consistent application functionality. This project provided practical experience working with both relational and NoSQL databases, integrating database technologies with Python, and collaborating through GitHub.

The completed project demonstrates our understanding of database integration, CRUD operations, data analysis, error handling, and application documentation across five different database technologies.
