#!/usr/bin/env python3
"""
execution/sync_supabase_clean.py
--------------------------------
Synchronizes Supabase `spots` table with the curated Google-Places-verified
`output/tbilisi_farms.json`:
1. Deletes stale/unverified/mismatched slugs no longer in `tbilisi_farms.json`
2. Upserts all verified spots from `tbilisi_farms.json`
3. Detects whether `google_rating` / `google_review_count` columns exist in DB
"""

import json
import os
import urllib.error
import urllib.parse
import urllib.request

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FARMS_PATH = os.path.join(BASE_DIR, "output", "tbilisi_farms.json")

SUPABASE_URL = os.environ.get("SUPABASE_URL", "https://zvbmuxqwparwublxblxj.supabase.co")
SUPABASE_KEY = (
    os.environ.get("SUPABASE_SERVICE_ROLE_KEY")
    or os.environ.get("SUPABASE_KEY")
    or "sb_publishable_CEzWer1GroKJLBBVSzpcYQ_k8wrjCDl"
)
REST_ENDPOINT = f"{SUPABASE_URL}/rest/v1/spots"


def request_json(url, method="GET", payload=None, extra_headers=None):
    headers = {
        "apikey": SUPABASE_KEY,
        "Authorization": f"Bearer {SUPABASE_KEY}",
        "Content-Type": "application/json",
    }
    if extra_headers:
        headers.update(extra_headers)
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers=headers)
    with urllib.request.urlopen(req, timeout=15) as resp:
        body = resp.read().decode("utf-8")
        return json.loads(body) if body else None


def main():
    with open(FARMS_PATH, "r", encoding="utf-8") as f:
        spots = json.load(f)

    valid_slugs = {s["id"] for s in spots}

    # 1. Inspect current DB rows & columns
    existing = request_json(f"{REST_ENDPOINT}?select=*") or []
    existing_cols = set(existing[0].keys()) if existing else set()
    has_rating_cols = "google_rating" in existing_cols and "google_review_count" in existing_cols
    print(f"Supabase existing rows: {len(existing)} | has google_rating columns: {has_rating_cols}")

    # 2. Delete stale rows not in valid_slugs
    stale_slugs = [r["slug"] for r in existing if r.get("slug") not in valid_slugs]
    deleted = 0
    for slug in stale_slugs:
        try:
            del_url = f"{REST_ENDPOINT}?slug=eq.{urllib.parse.quote(slug)}"
            request_json(del_url, method="DELETE")
            deleted += 1
        except Exception as e:
            print(f"  ⚠️ Could not delete stale slug '{slug}': {e}")
    print(f"Deleted stale/mismatched rows: {deleted}/{len(stale_slugs)}")

    # 3. Upsert all 64 clean verified spots
    rows = []
    for s in spots:
        phone = s.get("phone", "")
        clean_digits = "".join(c for c in phone if c.isdigit())
        wa_url = f"https://wa.me/{clean_digits}" if clean_digits else ""
        row = {
            "slug": s["id"],
            "name_ka": s["name_ka"],
            "name_en": s["name_en"],
            "category": s.get("category", "fresh_milk"),
            "district": s.get("district", "Tbilisi"),
            "sub_district": s.get("sub_district", s.get("district", "Tbilisi")),
            "address_ka": s.get("address_ka", s.get("address", "")),
            "address_en": s.get("address", ""),
            "phone": phone,
            "whatsapp_url": wa_url,
            "website_or_social": s.get("website_or_social", ""),
            "google_maps_url": s.get("google_maps_url", ""),
            "lat": s["lat"],
            "lon": s["lon"],
            "products_ka": s.get("products_ka", []),
            "products_en": s.get("products", []),
            "description_ka": s.get("description_ka", ""),
            "description_en": s.get("description", ""),
            "place_id": s.get("place_id"),
            "confidence_score": s.get("confidence_score", 0.99),
            "status": "verified",
            "verification_source": s.get("verification_source", "Google Places API Verified"),
            "flags_count": 0,
        }
        if has_rating_cols:
            row["google_rating"] = s.get("google_rating")
            row["google_review_count"] = s.get("google_review_count")
        rows.append(row)

    try:
        request_json(
            f"{REST_ENDPOINT}?on_conflict=slug",
            method="POST",
            payload=rows,
            extra_headers={"Prefer": "resolution=merge-duplicates,return=minimal"},
        )
        print(f"✅ Upserted {len(rows)} clean Google-verified spots to Supabase!")
    except urllib.error.HTTPError as e:
        err_body = e.read().decode("utf-8", errors="ignore")
        print(f"❌ Bulk upsert HTTP Error {e.code}: {err_body}")
        raise

    # 4. Final count verify
    final_rows = request_json(f"{REST_ENDPOINT}?status=eq.verified&select=slug") or []
    print(f"✅ Final verified count in Supabase: {len(final_rows)}")
    if not has_rating_cols:
        print(
            "\nℹ️ Note: `google_rating` & `google_review_count` columns are not yet in Supabase schema.\n"
            "   The live map preserves bundled Google ratings automatically, and you can add the columns\n"
            "   anytime in Supabase SQL Editor:\n"
            "     ALTER TABLE spots ADD COLUMN IF NOT EXISTS google_rating NUMERIC(2,1);\n"
            "     ALTER TABLE spots ADD COLUMN IF NOT EXISTS google_review_count INTEGER;"
        )


if __name__ == "__main__":
    main()
