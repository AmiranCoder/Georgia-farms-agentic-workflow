#!/usr/bin/env python3
"""
execution/seed_supabase.py
Script to push clean verified spots from tbilisi_farms.json into Supabase PostgreSQL.
Reads SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY from environment variables or .env.
"""

import json
import os
import sys

def main():
    supabase_url = os.environ.get("SUPABASE_URL")
    supabase_key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY") or os.environ.get("SUPABASE_KEY")

    if not supabase_url or not supabase_key:
        print("❌ Error: SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY environment variables are required.")
        print("   Set them in your terminal or in a .env file:")
        print("   export SUPABASE_URL='https://your-project.supabase.co'")
        print("   export SUPABASE_SERVICE_ROLE_KEY='your-service-role-secret-key'")
        sys.exit(1)

    try:
        from supabase import create_client
    except ImportError:
        print("Installing supabase client...")
        os.system("pip install supabase")
        from supabase import create_client

    supabase = create_client(supabase_url, supabase_key)

    farms_path = os.path.join(os.path.dirname(__file__), "..", "output", "tbilisi_farms.json")
    with open(farms_path, "r", encoding="utf-8") as f:
        farms = json.load(f)

    print(f"Uploading {len(farms)} verified spots to Supabase...")
    success = 0
    errors = 0

    for f in farms:
        payload = {
            "slug": f["id"],
            "name_ka": f["name_ka"],
            "name_en": f["name_en"],
            "category": f.get("category", "fresh_milk"),
            "district": f.get("district", "Tbilisi"),
            "sub_district": f.get("sub_district", f.get("district", "Tbilisi")),
            "address_ka": f.get("address_ka", f.get("address", "")),
            "address_en": f.get("address", ""),
            "phone": f.get("phone", ""),
            "whatsapp_url": f"https://wa.me/{f['phone'].replace(' ', '').replace('+', '')}" if f.get("phone") else "",
            "google_maps_url": f.get("google_maps_url", ""),
            "website_or_social": f.get("website_or_social", ""),
            "lat": f["lat"],
            "lon": f["lon"],
            "products_ka": f.get("products_ka", []),
            "products_en": f.get("products", []),
            "description_ka": f.get("description_ka", ""),
            "description_en": f.get("description", ""),
            "confidence_score": 0.95,
            "status": "verified",
            "verification_source": f.get("verification_source", "Verified Registry")
        }

        try:
            res = supabase.table("spots").upsert(payload, on_conflict="slug").execute()
            success += 1
            print(f"  ✅ [Uploaded] {f['name_ka']}")
        except Exception as e:
            errors += 1
            print(f"  ❌ [Failed] {f['name_ka']}: {e}")

    print(f"\nDone! Successfully seeded {success} spots. (Errors: {errors})")

if __name__ == "__main__":
    main()
