#!/usr/bin/env python3
"""Walk a directory tree and record file metadata into a SQLite database."""

import argparse
import os
import sqlite3
import sys
import time


def create_db(db_path):
    conn = sqlite3.connect(db_path)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS files (
            id INTEGER PRIMARY KEY,
            path TEXT NOT NULL UNIQUE,
            filename TEXT NOT NULL,
            parent_dir TEXT NOT NULL,
            depth INTEGER NOT NULL,
            size INTEGER,
            mtime REAL
        )
    """)
    conn.execute("CREATE INDEX IF NOT EXISTS idx_filename ON files(filename)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_parent_dir ON files(parent_dir)")
    conn.execute("CREATE INDEX IF NOT EXISTS idx_size ON files(size)")
    conn.commit()
    return conn


def scan(root, conn):
    root = os.path.abspath(root)
    count = 0
    errors = 0
    t0 = time.monotonic()

    for dirpath, _, filenames in os.walk(root):
        for fname in filenames:
            full = os.path.join(dirpath, fname)
            rel = os.path.relpath(full, root)
            parent = os.path.basename(dirpath)
            depth = rel.count(os.sep)

            try:
                st = os.lstat(full)
                size = st.st_size
                mtime = st.st_mtime
            except OSError:
                size = None
                mtime = None
                errors += 1

            conn.execute(
                "INSERT OR IGNORE INTO files (path, filename, parent_dir, depth, size, mtime) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (rel, fname, parent, depth, size, mtime),
            )
            count += 1
            if count % 5000 == 0:
                conn.commit()
                elapsed = time.monotonic() - t0
                print(f"  {count:,} files scanned ({elapsed:.0f}s, {errors} errors)", flush=True)

    conn.commit()
    elapsed = time.monotonic() - t0
    print(f"Done: {count:,} files in {elapsed:.1f}s ({errors} errors)")
    return count


def main():
    parser = argparse.ArgumentParser(description="Scan a directory tree into a SQLite inventory.")
    parser.add_argument("root", help="Root directory to scan")
    parser.add_argument("-o", "--output", default="inventory.db", help="Output database path (default: inventory.db)")
    args = parser.parse_args()

    if not os.path.isdir(args.root):
        print(f"Error: {args.root} is not a directory", file=sys.stderr)
        sys.exit(1)

    print(f"Scanning: {args.root}")
    print(f"Database: {args.output}")

    conn = create_db(args.output)
    scan(args.root, conn)
    conn.close()


if __name__ == "__main__":
    main()
