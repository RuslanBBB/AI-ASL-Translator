import hashlib
import hmac
import os
import secrets
import sqlite3
import time
from contextlib import contextmanager
from pathlib import Path
from string.templatelib import Template
from typing import Annotated

from fastapi import APIRouter, Depends, Header, HTTPException, Request, Response
from pydantic import BaseModel, StringConstraints

from backend.alphabets import ALPHABET, Language

PROJECT_DIR = Path(__file__).resolve().parent.parent
COOKIE_NAME = "aslt_session"
SESSION_SECONDS = 7 * 24 * 60 * 60
router = APIRouter(prefix="/api", tags=["Account"])


class Credentials(BaseModel):
    username: Annotated[
        str, StringConstraints(strip_whitespace=True, pattern=r"^[a-zA-Z0-9_]{3,30}$")
    ]
    password: Annotated[str, StringConstraints(min_length=10, max_length=128)]


class Account(BaseModel):
    username: str


class Progress(BaseModel):
    learned: list[str]


class ProgressChange(BaseModel):
    learned: bool


Letter = Annotated[str, StringConstraints(pattern=r"^[A-ZА-ЯЁ]$")]


def database_path() -> Path:
    return PROJECT_DIR / os.environ.get("ASLT_DB_PATH", "data/aslt.sqlite3")


@contextmanager
def database():
    connection = sqlite3.connect(database_path())
    connection.row_factory = sqlite3.Row
    try:
        connection.execute("PRAGMA foreign_keys = ON")
        with connection:
            yield connection
    finally:
        connection.close()


def execute_sql(connection: sqlite3.Connection, query: Template) -> sqlite3.Cursor:
    # Each interpolation is a SQLite value, never part of the SQL text.
    return connection.execute("?".join(query.strings), query.values)


def initialize_database():
    database_path().parent.mkdir(parents=True, exist_ok=True)
    with database() as connection:
        connection.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                username TEXT NOT NULL COLLATE NOCASE UNIQUE,
                salt BLOB NOT NULL,
                password_hash BLOB NOT NULL
            );
            CREATE TABLE IF NOT EXISTS sessions (
                token_hash TEXT PRIMARY KEY,
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                expires_at INTEGER NOT NULL
            );
            CREATE TABLE IF NOT EXISTS progress (
                user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
                letter TEXT NOT NULL,
                PRIMARY KEY (user_id, letter)
            );
            CREATE TABLE IF NOT EXISTS auth_attempts (
                client TEXT PRIMARY KEY,
                window INTEGER NOT NULL,
                attempts INTEGER NOT NULL
            );
        """)


def password_hash(password: str, salt: bytes) -> bytes:
    return hashlib.scrypt(
        password.encode(), salt=salt, n=2**15, r=8, p=3, maxmem=64 * 1024**2
    )


def session_hash(token: str) -> str:
    return hashlib.sha256(token.encode()).hexdigest()


def require_write_header(x_aslt_request: Annotated[str | None, Header()] = None):
    # A cross-origin browser request cannot send this header without a CORS preflight.
    if x_aslt_request != "1":
        raise HTTPException(403, "Недопустимый источник запроса.")


def limit_auth_attempts(request: Request):
    client = request.client.host if request.client else "unknown"
    window = int(time.time()) // 60
    with database() as connection:
        execute_sql(connection, t"DELETE FROM auth_attempts WHERE window < {window}")
        attempts = execute_sql(
            connection,
            t"""
            INSERT INTO auth_attempts (client, window, attempts) VALUES ({client}, {window}, 1)
            ON CONFLICT(client) DO UPDATE SET attempts = attempts + 1
            RETURNING attempts
            """,
        ).fetchone()["attempts"]
    if attempts > 12:
        raise HTTPException(429, "Слишком много попыток. Попробуй через минуту.")


def secure_cookie(request: Request) -> bool:
    return request.url.scheme == "https" or os.environ.get("ASLT_SECURE_COOKIE") == "1"


def start_session(request: Request, response: Response, user_id: int):
    token = secrets.token_urlsafe(32)
    now = int(time.time())
    old_token = request.cookies.get(COOKIE_NAME)
    with database() as connection:
        execute_sql(connection, t"DELETE FROM sessions WHERE expires_at <= {now}")
        if old_token:
            execute_sql(connection, t"DELETE FROM sessions WHERE token_hash = {session_hash(old_token)}")
        execute_sql(
            connection,
            t"""
            INSERT INTO sessions (token_hash, user_id, expires_at)
            VALUES ({session_hash(token)}, {user_id}, {now + SESSION_SECONDS})
            """,
        )

    response.set_cookie(
        COOKIE_NAME, token, max_age=SESSION_SECONDS, httponly=True,
        secure=secure_cookie(request), samesite="lax",
    )


def require_user(request: Request):
    token = request.cookies.get(COOKIE_NAME)
    if token:
        with database() as connection:
            user = execute_sql(
                connection,
                t"""
                SELECT users.id, users.username FROM users
                JOIN sessions ON sessions.user_id = users.id
                WHERE token_hash = {session_hash(token)} AND expires_at > {int(time.time())}
                """,
            ).fetchone()
        if user:
            return user
    raise HTTPException(401, "Войди, чтобы сохранить прогресс.")


User = Annotated[sqlite3.Row, Depends(require_user)]
write_only = [Depends(require_write_header)]
auth_write = [Depends(require_write_header), Depends(limit_auth_attempts)]


@router.post("/register", status_code=201, dependencies=auth_write)
def register(credentials: Credentials, request: Request, response: Response) -> Account:
    salt = secrets.token_bytes(16)
    digest = password_hash(credentials.password, salt)
    try:
        with database() as connection:
            cursor = execute_sql(
                connection,
                t"""
                INSERT INTO users (username, salt, password_hash)
                VALUES ({credentials.username}, {salt}, {digest})
                """,
            )
            user_id = cursor.lastrowid
    except sqlite3.IntegrityError as error:
        raise HTTPException(409, "Это имя уже занято.") from error

    start_session(request, response, user_id)
    return Account(username=credentials.username)


@router.post("/login", dependencies=auth_write)
def login(credentials: Credentials, request: Request, response: Response) -> Account:
    with database() as connection:
        user = execute_sql(
            connection,
            t"SELECT id, username, salt, password_hash FROM users WHERE username = {credentials.username}",
        ).fetchone()

    digest = password_hash(credentials.password, user["salt"] if user else bytes(16))
    expected = user["password_hash"] if user else bytes(len(digest))
    if not hmac.compare_digest(digest, expected) or user is None:
        raise HTTPException(401, "Неверное имя или пароль.")

    start_session(request, response, user["id"])
    return Account(username=user["username"])


@router.post("/logout", status_code=204, dependencies=write_only)
def logout(request: Request, response: Response) -> None:
    token = request.cookies.get(COOKIE_NAME)
    if token:
        with database() as connection:
            execute_sql(connection, t"DELETE FROM sessions WHERE token_hash = {session_hash(token)}")
    response.delete_cookie(
        COOKIE_NAME, httponly=True, secure=secure_cookie(request), samesite="lax"
    )


@router.get("/me")
def me(user: User, response: Response) -> Account:
    response.headers["Cache-Control"] = "no-store"
    return Account(username=user["username"])


@router.get("/progress")
def get_progress(user: User, response: Response, language: Language = "ASL") -> Progress:
    response.headers["Cache-Control"] = "no-store"
    with database() as connection:
        rows = execute_sql(connection, t"SELECT letter FROM progress WHERE user_id = {user["id"]} ORDER BY letter")
        return Progress(learned=[row["letter"] for row in rows if row["letter"] in ALPHABET[language]])


@router.put("/progress/{letter}", status_code=204, dependencies=write_only)
def set_progress(letter: Letter, change: ProgressChange, user: User, language: Language = "ASL") -> None:
    # Latin and Cyrillic code points are disjoint, including A and А.
    if letter not in ALPHABET[language]:
        raise HTTPException(422, "Буква не входит в выбранный алфавит.")
    with database() as connection:
        if change.learned:
            execute_sql(
                connection,
                t"""
                INSERT INTO progress (user_id, letter) VALUES ({user["id"]}, {letter})
                ON CONFLICT DO NOTHING
                """,
            )
        else:
            execute_sql(connection, t"DELETE FROM progress WHERE user_id = {user["id"]} AND letter = {letter}")
