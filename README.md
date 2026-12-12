# GitHub Archive Hub – SQLite Integration

Team: Lastazia Dickens and Jonathan Haynes

## Requirements
- Python 3 (with standard-library sqlite3 support)
- Windows, macOS or Linux terminal, including a Linux virtual machine
- Extracted newline-delimited JSON dataset for import (optional for manual CRUD)
- No third-party Python packages or separate database server required

## Run
Place `sqlite_app.py` and the extracted dataset in your project directory. Run `python3 sqlite_app.py` (or `python sqlite_app.py` on Windows). The program creates `GitHubArchiveHub.db` beside the script. Select option 1 and enter the JSON filename or absolute path. Each line should contain a JSON object with `author` (name and email), `commit`, `message`, and `repo_name` (string or list).

## Features
1. Import JSON records in batches of 1,000.
2. Create commits with contributor and repository information.
3. Count, list and read commits by ID.
4. Update commit messages.
5. Delete commits with confirmation and cascading removal of repository links.
6. Analyze non-empty messages, total words and ten most frequent words (case-insensitive).
7. Display the ten most active contributors by stored commit count.
8. Display the ten most active repositories by linked commit count.
9. Exit and close the database connection.

The relational schema includes Contributors, Commits, Repositories and Commit_Repositories, with foreign keys and indexes. User-supplied SQL values use parameters.

## Testing and limitations
Local tests with synthetic JSON records verified import, CRUD, cascading deletion, analytics and menu exit. The full course dataset and VCASTLE environment have not been tested. Reimporting the same file can create duplicate commit records; rankings count stored records, not unique hashes. A commit linked to multiple repositories counts once in each repository. Future work includes duplicate prevention, broader input validation and large-dataset performance testing.

AI assistance: ChatGPT was used to help implement analytics, test the application and draft documentation. Review the code and follow course disclosure requirements.
