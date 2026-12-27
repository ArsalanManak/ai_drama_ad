"""Local-only database lifecycle. Docker is optional for an existing PostgreSQL host."""
from contextlib import contextmanager
import os
import re
import secrets
import subprocess

from .memory import journal
from .plan import require
from .routing import ROOT

CONFIG = ROOT / "private" / "local.env"
BACKUPS = ROOT / "private" / "backups"


def settings():
    values = {}
    if CONFIG.exists():
        for line in CONFIG.read_text(encoding="utf-8").splitlines():
            if line and not line.startswith("#"):
                key, value = line.split("=", 1)
                values[key] = value
    return {**values, **os.environ}


def enabled():
    mode = os.getenv("DRAMA_BACKEND", "postgres" if CONFIG.exists() else "files")
    require(mode in ("files", "postgres"), "DRAMA_BACKEND must be postgres or files")
    return mode == "postgres"


@contextmanager
def store(owner, *, postgres=False):
    path = journal(owner)
    if not postgres and not enabled():
        yield path
        return
    try:
        import psycopg
        from psycopg.rows import dict_row
    except ImportError:
        raise ValueError("Install requirements-local.txt for local PostgreSQL") from None
    from .postgres import Postgres
    config = settings()
    require(config.get("DRAMA_PASSWORD"), "Run python -m drama local up before using PostgreSQL")
    try:
        with psycopg.connect(host="127.0.0.1", hostaddr="127.0.0.1",
                             port=int(config.get("DRAMA_PORT", "55432")),
                             dbname=config.get("DRAMA_DATABASE", "drama"),
                             user="drama_app", password=config["DRAMA_PASSWORD"],
                             row_factory=dict_row, connect_timeout=5) as db:
            db.execute("select set_config('drama.owner',%s,true)", (owner,))
            # Serialize writes and lazy index refreshes per local profile.
            db.execute("select pg_advisory_xact_lock(hashtextextended(%s,0))", (owner,))
            yield Postgres(db, owner)
    except psycopg.OperationalError:
        raise ValueError("Local PostgreSQL unavailable. Check the service, port and credentials.") from None
    except psycopg.Error as exc:
        raise ValueError(f"Local database operation failed ({exc.sqlstate}). Check schema and inputs.") from None


def compose(*args, data=None):
    # Use the credentials from this checkout even when another profile is active.
    env = {k: v for k, v in os.environ.items() if not k.startswith("DRAMA_")}
    subprocess.run(["docker", "compose", "--env-file", str(CONFIG), *args],
                   cwd=ROOT, env=env, check=True, input=data)


def manage(action, filename=None):
    if action == "up":
        subprocess.run(["docker", "compose", "version"], check=True, cwd=ROOT)
        CONFIG.parent.mkdir(mode=0o700, exist_ok=True)
        BACKUPS.mkdir(mode=0o700, exist_ok=True)
        if not CONFIG.exists():
            fd = os.open(CONFIG, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
            with os.fdopen(fd, "w") as f:
                if hasattr(os, "getuid"):
                    f.write(f"DRAMA_UID={os.getuid()}\nDRAMA_GID={os.getgid()}\n")
                f.write(f"DRAMA_ADMIN_PASSWORD={secrets.token_hex(32)}\n"
                        f"DRAMA_PASSWORD={secrets.token_hex(32)}\nDRAMA_PORT=55432\n")
        compose("up", "-d", "--wait", "db")
        compose("exec", "-T", "db", "psql", "-U", "postgres", "-d", "drama",
                data=(ROOT / "local/schema.sql").read_bytes())
        compose("up", "-d", "backup")
    elif action == "stop":
        compose("stop")
    elif action == "backup":
        compose("run", "--rm", "--no-deps", "backup", "once")
    elif action == "recover":
        require(filename and re.fullmatch(r"drama-[A-Za-z0-9-]+\.dump", filename),
                "Choose a trusted backup filename from private/backups")
        archive = BACKUPS / filename
        require(archive.is_file() and not archive.is_symlink(), "Missing backup")
        name = "drama_recovered_" + secrets.token_hex(5)
        compose("exec", "-T", "db", "createdb", "-U", "postgres", name)
        with archive.open("rb") as stream:
            subprocess.run(["docker", "compose", "--env-file", str(CONFIG), "exec", "-T", "db",
                            "pg_restore", "-U", "postgres", "--exit-on-error", "--single-transaction",
                            "-d", name], stdin=stream, cwd=ROOT, check=True)
        return {"recovered_database": name, "active_database_changed": False}
    elif action == "status":
        if not enabled():
            return {"backend": "files"}
        with store("status") as pg:
            return pg.db.execute("""select current_database() as database, current_user as role,
                extversion as pgvector, to_regclass('drama.runs') as checkpoints
                from pg_extension where extname='vector'""").fetchone()
    return {"completed": action}
