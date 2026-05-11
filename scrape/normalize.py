#!/usr/bin/env python3
"""Normalize raw NDJSON dumps from Apify actors into a canonical schema.

Canonical record:
  {source, id, type, text, author, engagement, timestamp, url, parent_id, raw}

Sources handled:
  - skool   (memo23/skool-posts-with-comments-scraper)
  - instagram (apify/instagram-scraper)

Run from project root:
  python3 scrape/normalize.py
"""
from __future__ import annotations

import json
from collections.abc import Iterator
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path("/opt/k1-bookcamp/low-ticket")
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "processed"


def iso(ts) -> str | None:
    if ts in (None, "", 0):
        return None
    if isinstance(ts, (int, float)):
        # Skool sometimes ships seconds, sometimes ms — distinguish by magnitude
        if ts > 1e12:
            ts = ts / 1000
        return datetime.fromtimestamp(ts, tz=timezone.utc).isoformat()
    return str(ts)


def get(obj, *path, default=None):
    """Safe nested-attr lookup. get(rec, 'metadata', 'content') -> rec['metadata']['content'] or default."""
    cur = obj
    for p in path:
        if not isinstance(cur, dict):
            return default
        cur = cur.get(p)
        if cur is None:
            return default
    return cur


# ---------------------------------------------------------------------------
# Skool (memo23 output schema)
# ---------------------------------------------------------------------------

def _skool_user(u: dict | None) -> dict:
    u = u or {}
    return {
        "id": u.get("id"),
        "handle": (u.get("firstName", "") + " " + u.get("lastName", "")).strip().lower().replace(" ", "_") or None,
        "displayName": u.get("name") or (f"{u.get('firstName','')} {u.get('lastName','')}").strip() or None,
        "bio": get(u, "metadata", "bio"),
        "instagram": get(u, "metadata", "linkInstagram") or get(u, "metadata", "link_instagram"),
    }


def normalize_skool_post(rec: dict) -> dict:
    # Classroom modules have flat content + courseMetaDetails; community posts have metadata.content + user.
    rec_type = rec.get("type") or "post"
    is_module = rec_type == "module"
    course_meta = rec.get("courseMetaDetails") or {}

    if is_module:
        author = {
            "id": None,
            "handle": "pradajones",
            "displayName": "Prada Jones",
            "bio": None,
            "instagram": "pradajones",
        }
        text = rec.get("content") or ""
        title = rec.get("title") or course_meta.get("title")
        timestamp = iso(rec.get("createdAt") or course_meta.get("createdAt"))
        likes = 0
        comments_count = 0
    else:
        author = _skool_user(rec.get("user"))
        text = get(rec, "metadata", "content") or rec.get("content") or ""
        title = rec.get("title") or get(rec, "metadata", "title")
        timestamp = iso(rec.get("createdAt"))
        likes = get(rec, "metadata", "upvotes", default=0) or 0
        comments_count = get(rec, "metadata", "comments", default=0) or 0

    return {
        "source": "skool",
        "id": rec.get("id"),
        "type": rec_type,
        "text": text,
        "title": title,
        "author": author,
        "engagement": {
            "likes": likes,
            "comments": comments_count,
            "saves": None,
            "shares": None,
        },
        "timestamp": timestamp,
        "url": rec.get("url") or rec.get("urlAjax"),
        "parent_id": rec.get("parentId") or rec.get("rootId"),
        "course_id": course_meta.get("id") if is_module else None,
        "course_title": course_meta.get("title") if is_module else None,
        "raw": rec,
    }


def _skool_comment(c: dict, root_post_id: str | None) -> Iterator[dict]:
    """memo23 nests comments as {post, user, videos, children}. Flatten recursively."""
    post = c.get("post") or {}
    yield {
        "source": "skool",
        "id": post.get("id"),
        "type": "comment",
        "text": get(post, "metadata", "content") or "",
        "title": None,
        "author": _skool_user(c.get("user") or post.get("user")),
        "engagement": {
            "likes": get(post, "metadata", "upvotes", default=0) or 0,
            "comments": 0,  # comments don't have nested counts at this level
            "saves": None,
            "shares": None,
        },
        "timestamp": iso(post.get("created_at") or post.get("createdAt")),
        "url": None,
        "parent_id": post.get("parent_id") or post.get("parentId") or root_post_id,
        "raw": c,
    }
    for child in c.get("children") or []:
        yield from _skool_comment(child, root_post_id)


def emit_skool(rec: dict) -> Iterator[dict]:
    yield normalize_skool_post(rec)
    for c in rec.get("comments") or []:
        yield from _skool_comment(c, rec.get("id"))


# ---------------------------------------------------------------------------
# Instagram (apify/instagram-scraper output schema)
# ---------------------------------------------------------------------------

def _ig_owner(rec: dict) -> dict:
    return {
        "id": rec.get("ownerId"),
        "handle": rec.get("ownerUsername"),
        "displayName": rec.get("ownerFullName"),
        "bio": None,
        "instagram": rec.get("ownerUsername"),
    }


def normalize_instagram_post(rec: dict) -> dict:
    raw_type = (rec.get("type") or "post").lower()
    # Instagram types: "Image", "Video", "Sidecar" — normalize to "post" with sub-info preserved in raw
    return {
        "source": "instagram",
        "id": rec.get("id") or rec.get("shortCode"),
        "type": "reel" if rec.get("productType") == "clips" else raw_type,
        "text": rec.get("caption") or "",
        "title": None,
        "author": _ig_owner(rec),
        "engagement": {
            "likes": rec.get("likesCount") or 0,
            "comments": rec.get("commentsCount") or 0,
            "saves": None,
            "shares": None,
            "videoViews": rec.get("videoViewCount") or rec.get("videoPlayCount"),
        },
        "timestamp": iso(rec.get("timestamp")),
        "url": rec.get("url"),
        "parent_id": None,
        "raw": rec,
    }


def _ig_comment(c: dict, parent_post_id: str | None) -> Iterator[dict]:
    owner = c.get("owner") or {}
    yield {
        "source": "instagram",
        "id": c.get("id"),
        "type": "comment",
        "text": c.get("text") or "",
        "title": None,
        "author": {
            "id": owner.get("id"),
            "handle": owner.get("username") or c.get("ownerUsername"),
            "displayName": None,
            "bio": None,
            "instagram": owner.get("username") or c.get("ownerUsername"),
        },
        "engagement": {
            "likes": c.get("likesCount") or 0,
            "comments": c.get("repliesCount") or 0,
            "saves": None,
            "shares": None,
        },
        "timestamp": iso(c.get("timestamp")),
        "url": None,
        "parent_id": parent_post_id,
        "raw": c,
    }
    for reply in c.get("replies") or []:
        yield from _ig_comment(reply, parent_post_id)


def emit_instagram(rec: dict) -> Iterator[dict]:
    yield normalize_instagram_post(rec)
    parent_id = rec.get("id") or rec.get("shortCode")
    for c in rec.get("latestComments") or []:
        yield from _ig_comment(c, parent_id)


# ---------------------------------------------------------------------------
# Driver
# ---------------------------------------------------------------------------

EMITTERS = {
    "skool": emit_skool,
    "instagram": emit_instagram,
}


def process(source: str) -> int:
    src_dir = RAW / source
    if not src_dir.exists():
        print(f"{source}: no raw dir, skipping")
        return 0
    out_path = OUT / source / "normalized.ndjson"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    emitter = EMITTERS[source]
    count = 0
    skipped = 0
    with out_path.open("w") as out:
        for nd in sorted(src_dir.glob("*.ndjson")):
            for line in nd.open():
                line = line.strip()
                if not line:
                    continue
                try:
                    rec = json.loads(line)
                except json.JSONDecodeError:
                    skipped += 1
                    continue
                for norm in emitter(rec):
                    if not norm.get("id"):
                        skipped += 1
                        continue
                    out.write(json.dumps(norm, default=str) + "\n")
                    count += 1
    print(f"{source}: wrote {count:,} records → {out_path}  ({skipped} skipped)")
    return count


if __name__ == "__main__":
    total = 0
    for s in ("skool", "instagram"):
        total += process(s)
    print(f"Total: {total:,} records")
