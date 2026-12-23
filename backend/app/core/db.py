import os
import re
import sqlite3
from app.config import settings


class Row(tuple):
    def __new__(cls, values, columns):
        row = super().__new__(cls, values)
        row.columns = columns
        return row

    def keys(self):
        return self.columns

    def __getitem__(self, key):
        if isinstance(key, str):
            key = self.columns.index(key)
        return super().__getitem__(key)


def postgres_sql(sql):
    # Translate the SQLite parameter and date conventions used by existing services.
    sql = re.sub(r"julianday\('now'\)", "(EXTRACT(EPOCH FROM CURRENT_TIMESTAMP) / 86400.0)", sql, flags=re.I)
    sql = re.sub(r"julianday\((MAX\([\w.]+\)|[\w.]+)\)", r"(EXTRACT(EPOCH FROM (\1)::timestamp) / 86400.0)", sql, flags=re.I)
    sql = re.sub(r"date\('now',\s*'([+-]\d+) days'\)", r"(CURRENT_DATE + (\1))::text", sql, flags=re.I)
    sql = re.sub(r"date\('now'\)", "CURRENT_DATE::text", sql, flags=re.I)
    sql = re.sub(r"\bIFNULL\(", "COALESCE(", sql, flags=re.I)
    if re.search(r"INSERT OR IGNORE INTO", sql, re.I):
        sql = re.sub(r"INSERT OR IGNORE INTO", "INSERT INTO", sql, flags=re.I).rstrip().rstrip(';') + " ON CONFLICT DO NOTHING"
    return sql.replace('%', '%%').replace('?', '%s')


class PostgresCursor:
    def __init__(self, cursor):
        self.cursor = cursor

    def execute(self, sql, parameters=()):
        self.cursor.execute(postgres_sql(sql), parameters)
        return self

    def executemany(self, sql, parameters):
        self.cursor.executemany(postgres_sql(sql), parameters)
        return self

    def __getattr__(self, name):
        return getattr(self.cursor, name)

    def __iter__(self):
        return iter(self.cursor)


class PostgresConnection:
    def __init__(self, url):
        import psycopg

        def row_factory(cursor):
            columns = [column.name for column in cursor.description] if cursor.description else []
            return lambda values: Row(values, columns)

        self.connection = psycopg.connect(url, row_factory=row_factory, connect_timeout=10)
        self.row_factory = sqlite3.Row

    def cursor(self):
        return PostgresCursor(self.connection.cursor())

    def execute(self, sql, parameters=()):
        return self.cursor().execute(sql, parameters)

    def __getattr__(self, name):
        return getattr(self.connection, name)

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, traceback):
        return self.connection.__exit__(exc_type, exc, traceback)


def connect(path=None, **kwargs):
    url = os.getenv("DATABASE_URL")
    if url:
        return PostgresConnection(url)
    return sqlite3.connect(path or settings.DB_PATH, **kwargs)


def get_connection():
    conn = connect(check_same_thread=False)
    if isinstance(conn, sqlite3.Connection):
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA synchronous=NORMAL")
        conn.row_factory = sqlite3.Row
    return conn
