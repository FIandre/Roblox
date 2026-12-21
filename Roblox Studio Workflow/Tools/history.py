"""On-demand Roblox studio references. Local only. Start without an archive path."""
import argparse
import csv
import io
import re
import sqlite3
import sys
import zipfile
from contextlib import closing


if __package__:
    from . import archive, routes
else:
    from pathlib import Path
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import archive, routes


def brief(text, size=900):
    text = " ".join(text.split())
    return text[:size] + (" …" if len(text) > size else "")


def find(db, args):
    words = re.findall(r"\w+", args.term)
    if not 1 <= len(words) <= 24:
        raise ValueError("Search for 1–24 words")
    query = "body : (" + " AND ".join(f'"{w}"' for w in words) + ")"
    sql = """SELECT e.id, e.chat, snippet(search,2,'[',']',' … ',20)
             FROM search JOIN entry e ON search.rowid=e.id
             WHERE search MATCH ? AND e.kind='owner' AND (? IS NULL OR e.chat=?)
             ORDER BY bm25(search), e.id LIMIT ?"""
    rows = db.execute(sql, (query, args.chat, args.chat, args.limit)).fetchall()
    for record, chat, snippet in rows:
        print(f"#{record} · chat {chat} · {brief(snippet, 260)}")
    if not rows:
        print("No matching owner messages. Try fewer words or omit --chat.")


def read(db, args):
    row = db.execute("SELECT chat,member,label,body FROM entry WHERE id=? AND kind='owner'",
                     (args.id,)).fetchone()
    if not row:
        raise ValueError("No owner message with that ID")
    chat, member, label, body = row
    print(f"Owner #{args.id} · chat {chat} · {label[:10]}\n{brief(body)}")
    # Only associate a reply if no other owner message intervenes in this thread.
    following = db.execute("""SELECT id,kind,body FROM entry WHERE chat=? AND member=?
                              AND id>? AND kind IN ('owner','reply') ORDER BY id LIMIT 1""",
                           (chat, member, args.id)).fetchone()
    if following and following[1] == "reply":
        print(f"Next assistant reply #{following[0]} · owner acceptance unverified")
        if args.reply:
            print(brief(following[2], 600))
    else:
        print("No linked reply before the next owner message or thread end.")


def locate(z, args):
    term = args.term.strip().casefold()
    if not term:
        raise ValueError("Supply a path fragment")
    matches = [name for name in z.namelist() if term in name.casefold()]
    cleanup = archive.verified(z, "Index/Video cleanup.csv").decode("utf-8-sig")
    for row in csv.DictReader(io.StringIO(cleanup)):
        old, new = row["Original path"], row["Where to find it"]
        if (old != new or " :: " in old) and term in old.casefold():
            matches.append(f"{row['Action']} · {old} → {new or 'omitted'}")
    if len(matches) < args.limit:
        register = archive.verified(z, "Index/Archive register.csv").decode("utf-8-sig")
        names = {r["ID"]: r["Inside the master ZIP"] for r in csv.DictReader(io.StringIO(register))}
        listing = archive.verified(z, "Index/Private source tools.csv").decode("utf-8-sig")
        for row in csv.DictReader(io.StringIO(listing)):
            if term in row["Member"].casefold() and row["Archive"] in names:
                matches.append(names[row["Archive"]] + " :: " + row["Member"])
    print(f"{len(matches)} matching paths and index records")
    for match in matches[:args.limit]:
        print(brief(match, 400))


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--archive", help="Optional exact location of the known master ZIP")
    commands = parser.add_subparsers(dest="action")
    commands.add_parser("start", help="Locate the library and verify the manifest only")
    sub = commands.add_parser("use", help="Retrieve the current task's guide, memory, tool and relevant reference")
    sub.add_argument("topic", choices=routes.TOPICS)
    sub.add_argument("--notes-only", action="store_true", help="Skip media when the question needs only text")
    sub.add_argument("--out", help="Local reference cache directory")
    for action, default in [("find", 3), ("locate", 8)]:
        sub = commands.add_parser(action)
        sub.add_argument("term")
        sub.add_argument("--limit", type=int, choices=range(1, 13), default=default)
        if action == "find":
            sub.add_argument("--chat", type=int)
    sub = commands.add_parser("read")
    sub.add_argument("id", type=int, help="Owner message ID from find")
    sub.add_argument("--reply", action="store_true", help="Include up to 600 reply characters")
    sub = commands.add_parser("media", help="Save one exact video, image or audio member locally")
    sub.add_argument("member")
    sub.add_argument("--out", help="Local reference cache directory")
    sub = commands.add_parser("text", help="Read a bounded excerpt of an exact member")
    sub.add_argument("member")
    sub.add_argument("--offset", type=int, default=0)
    argv = sys.argv[1:]
    if argv and argv[0].lower().endswith(".zip"):
        argv.insert(0, "--archive")  # Also accept the original v1 explicit path syntax.
    args = parser.parse_args(argv)
    try:
        try:
            z = archive.connect(args.archive)
        except FileNotFoundError as error:
            if args.action != "use":
                raise
            print(error)
            return routes.topic(args.topic, archive, None, args)
        with z:
            if args.action in (None, "start"):
                print(f"Local master found · {z.filename}")
                print(f"Known manifest matched · {len(z.expected)} entries · no transcripts or media opened.")
                print("For the current task use one topic:", ", ".join(routes.TOPICS))
                return
            if args.action == "use":
                return routes.topic(args.topic, archive, z, args)
            if args.action == "locate":
                return locate(z, args)
            if args.action == "text":
                return archive.excerpt(z, args.member, args.offset)
            if args.action == "media":
                return archive.media(z, args.member, args.out)
            with closing(sqlite3.connect(":memory:")) as db:
                if not hasattr(db, "deserialize"):
                    raise ValueError("Use Python 3.11+ with SQLite deserialize and FTS5")
                db.deserialize(archive.verified(z, "Recovery/index.sqlite"))
                db.execute("PRAGMA trusted_schema=OFF")
                db.execute("PRAGMA query_only=ON")
                print("Private historical evidence only. Check later corrections and the actual cut.")
                (find if args.action == "find" else read)(db, args)
    except (OSError, KeyError, ValueError, RuntimeError, sqlite3.Error, zipfile.BadZipFile) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
