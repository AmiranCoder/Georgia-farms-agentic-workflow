#!/usr/bin/env python3
"""
Tbilisi Wide Real Dairy Map Publisher
Generates output/tbilisi_dairy_map.html and updates output/index.html.
Features:
- Centered on Tbilisi [41.7200, 44.7800], zoom 12
- District dropdown filters: All Tbilisi, Saburtalo, Vake, Vera / Mtatsminda, Dighomi, Didube / Chugureti, Gldani / Mukhiani, Nadzaladevi / Sanzona, Isani / Samgori, Varketili / Vazisubani, Avlabari / Ortachala
- 4 Dairy categories: Fresh Milk, Matsoni & Sour Cream & Cottage Cheese, Artisanal Cheese, Dairy Delivery
- Near Me button in sidebar controls (with distance calculation and radius filter)
- Google Maps view button with high contrast & readability
- Compact responsive popups for mobile devices
- WhatsApp direct click-to-chat links (wa.me)
- Bilingual KA / EN toggle
- Welcome modal: "ეს არის თბილისის ნატურალური რძის რუკა"
"""

import json
import os
import urllib.parse

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "output", "tbilisi_farms.json")
OUTPUT_PATH = os.path.join(os.path.dirname(__file__), "..", "output", "tbilisi_dairy_map.html")
INDEX_PATH = os.path.join(os.path.dirname(__file__), "..", "output", "index.html")
ROOT_INDEX_PATH = os.path.join(os.path.dirname(__file__), "..", "index.html")

CAT_META = {
    "fresh_milk": {
        "color": "#0284c7",
        "emoji": "🥛",
        "label_en": "Fresh & Bio Milk",
        "label_ka": "ცოცხალი & ბიო რძე"
    },
    "matsoni_cream": {
        "color": "#059669",
        "emoji": "🥣",
        "label_en": "Matsoni, Cream & Curd",
        "label_ka": "მაწონი, არაჟანი & ხაჭო"
    },
    "cheese_artisan": {
        "color": "#d97706",
        "emoji": "🧀",
        "label_en": "Artisanal Cheese",
        "label_ka": "ხელნაკეთი ყველი"
    },
    "delivery_coop": {
        "color": "#7c3aed",
        "emoji": "🚚",
        "label_en": "Dairy Delivery",
        "label_ka": "რძის მიტანა"
    }
}

DISTRICT_GROUPS = [
    {"id": "all", "label_en": "All Tbilisi Districts", "label_ka": "მთელი თბილისი"},
    {"id": "Saburtalo", "label_en": "Saburtalo", "label_ka": "საბურთალო"},
    {"id": "Vake", "label_en": "Vake", "label_ka": "ვაკე"},
    {"id": "Vera", "label_en": "Vera / Mtatsminda", "label_ka": "ვერა / მთაწმინდა"},
    {"id": "Dighomi", "label_en": "Dighomi / Didi Dighomi", "label_ka": "დიღომი / დიდი დიღომი"},
    {"id": "Didube", "label_en": "Didube / Chugureti", "label_ka": "დიდუბე / ჩუღურეთი"},
    {"id": "Gldani", "label_en": "Gldani / Mukhiani", "label_ka": "გლდანი / მუხიანი"},
    {"id": "Nadzaladevi", "label_en": "Nadzaladevi / Sanzona", "label_ka": "ნაძალადევი / სანზონა"},
    {"id": "Isani", "label_en": "Isani / Samgori", "label_ka": "ისანი / სამგორი"},
    {"id": "Varketili", "label_en": "Varketili / Vazisubani", "label_ka": "ვარკეთილი / ვაზისუბანი"},
    {"id": "Avlabari", "label_en": "Avlabari / Ortachala", "label_ka": "ავლაბარი / ორთაჭალა"}
]

def map_district_group(district_name):
    if not district_name or district_name == "All Tbilisi":
        return "all"
    d = district_name.lower()
    if "saburtalo" in d:
        return "Saburtalo"
    elif "vake" in d:
        return "Vake"
    elif "vera" in d or "mtatsminda" in d:
        return "Vera"
    elif "dighomi" in d:
        return "Dighomi"
    elif "didube" in d or "chugureti" in d:
        return "Didube"
    elif "gldani" in d or "mukhiani" in d:
        return "Gldani"
    elif "nadzaladevi" in d or "sanzona" in d:
        return "Nadzaladevi"
    elif "isani" in d or "samgori" in d:
        return "Isani"
    elif "varketili" in d or "vazisubani" in d:
        return "Varketili"
    elif "avlabari" in d or "ortachala" in d:
        return "Avlabari"
    return "all"

def render_html(features):
    geojson_str = json.dumps({"type": "FeatureCollection", "features": features}, ensure_ascii=False)
    district_groups_json = json.dumps(DISTRICT_GROUPS, ensure_ascii=False)

    return f"""<!DOCTYPE html>
<html lang="ka">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AgroRuka — თბილისის ნამდვილი რძის რუკა | Tbilisi Real Dairy Map</title>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; height: 100vh; display: flex; flex-direction: column; background: #f8fafc; color: #0f172a; overflow: hidden; }}
  
  /* Navbar */
  #header {{
    background: linear-gradient(135deg, #0c4a6e 0%, #0369a1 52%, #0f766e 100%);
    color: white; padding: 10px 22px;
    display: flex; align-items: center; justify-content: space-between; gap: 16px;
    border-bottom: 1px solid rgba(255,255,255,0.16);
    box-shadow: 0 4px 16px rgba(12, 74, 110, 0.22); z-index: 1000; flex-shrink: 0;
  }}
  .brand-wrap {{ display: flex; align-items: center; gap: 12px; text-decoration: none; color: inherit; cursor: pointer; }}
  .brand-logo {{
    width: 40px; height: 40px; flex-shrink: 0;
    border-radius: 11px;
    background: rgba(255,255,255,0.12);
    border: 1px solid rgba(255,255,255,0.28);
    box-shadow: 0 2px 8px rgba(0,0,0,0.18), inset 0 1px 0 rgba(255,255,255,0.25);
    display: flex; align-items: center; justify-content: center;
    transition: transform 0.2s ease, background 0.2s ease;
  }}
  .brand-wrap:hover .brand-logo {{ transform: translateY(-1px) scale(1.03); background: rgba(255,255,255,0.2); }}
  .header-left {{ display: flex; flex-direction: column; gap: 2px; }}
  .brand-title-row {{ display: flex; align-items: center; gap: 8px; flex-wrap: wrap; }}
  #header-title {{ font-size: 1.24rem; font-weight: 800; letter-spacing: -0.02em; color: #ffffff; line-height: 1.1; }}
  .brand-badge {{
    font-size: 0.68rem; font-weight: 700; letter-spacing: 0.04em; text-transform: uppercase;
    background: rgba(52, 211, 153, 0.22); color: #a7f3d0;
    border: 1px solid rgba(52, 211, 153, 0.45);
    padding: 2px 8px; border-radius: 999px;
  }}
  #header-sub {{ font-size: 0.75rem; opacity: 0.92; color: #e0f2fe; }}
  .header-right {{ display: flex; align-items: center; gap: 10px; }}
  .nav-links {{ display: flex; align-items: center; gap: 6px; }}
  .nav-btn {{
    background: rgba(255,255,255,0.1); border: 1px solid rgba(255,255,255,0.22);
    color: #f0f9ff; border-radius: 9px; padding: 6px 11px; font-size: 0.79rem;
    font-weight: 600; cursor: pointer; transition: all 0.18s ease;
    display: inline-flex; align-items: center; gap: 5px;
  }}
  .nav-btn:hover {{ background: rgba(255,255,255,0.22); border-color: rgba(255,255,255,0.45); transform: translateY(-1px); }}
  .lang-toggle {{
    background: rgba(255,255,255,0.2); border: 1px solid rgba(255,255,255,0.45);
    color: white; border-radius: 999px; padding: 6px 13px; font-size: 0.8rem;
    font-weight: 700; cursor: pointer; transition: all 0.2s;
  }}
  .lang-toggle:hover {{ background: rgba(255,255,255,0.34); transform: translateY(-1px); }}
  .stats {{
    display: inline-flex; align-items: center; gap: 6px;
    font-size: 0.8rem; font-weight: 700;
    background: rgba(15, 23, 42, 0.28); border: 1px solid rgba(255,255,255,0.18);
    padding: 6px 12px; border-radius: 999px;
  }}
  .live-dot {{
    width: 8px; height: 8px; border-radius: 50%; background: #34d399;
    box-shadow: 0 0 0 3px rgba(52, 211, 153, 0.28);
  }}

  /* Main Layout */
  #main {{ display: flex; flex: 1; min-height: 0; overflow: hidden; position: relative; }}
  
  /* Sidebar */
  #sidebar {{
    width: 380px; background: white; border-right: 1px solid #e2e8f0;
    display: flex; flex-direction: column; min-height: 0; z-index: 500; flex-shrink: 0;
  }}
  #controls {{ padding: 14px; border-bottom: 1px solid #e2e8f0; background: #f8fafc; }}
  
  .search-box {{ position: relative; margin-bottom: 10px; }}
  .search-box input {{
    width: 100%; padding: 8px 12px 8px 34px; border: 1px solid #cbd5e1;
    border-radius: 8px; font-size: 0.88rem; outline: none; transition: border 0.2s;
  }}
  .search-box input:focus {{ border-color: #0284c7; }}
  .search-icon {{ position: absolute; left: 10px; top: 9px; font-size: 0.9rem; color: #64748b; }}
  
  .district-select {{
    width: 100%; padding: 8px 10px; border: 1px solid #cbd5e1;
    border-radius: 8px; font-size: 0.85rem; font-weight: 600;
    background: white; color: #0f172a; margin-bottom: 9px; outline: none; cursor: pointer;
  }}
  .district-select:focus {{ border-color: #0284c7; }}

  /* Near Me Button in Sidebar Controls */
  .near-me-btn {{
    display: flex; align-items: center; justify-content: center; gap: 7px;
    width: 100%; margin-bottom: 9px; padding: 8px 14px;
    background: white; border: 1.5px solid #0284c7; color: #0284c7;
    border-radius: 8px; font-size: 0.85rem; font-weight: 700;
    cursor: pointer; transition: all 0.2s ease;
  }}
  .near-me-btn:hover {{ background: #f0f9ff; }}
  .near-me-btn.active {{ background: #0284c7; color: white; }}

  /* Near Me Status Bar */
  .near-me-status-bar {{
    display: none; background: #e0f2fe; border: 1px solid #bae6fd;
    border-radius: 8px; padding: 7px 10px; margin-bottom: 9px;
    font-size: 0.78rem; color: #0369a1;
  }}
  .near-me-status-bar.visible {{ display: flex; flex-direction: column; gap: 5px; }}
  .nms-top {{ display: flex; align-items: center; justify-content: space-between; }}
  .nms-reset {{ background: none; border: none; color: #0284c7; font-weight: 700; cursor: pointer; font-size: 0.76rem; }}
  .nms-reset:hover {{ text-decoration: underline; }}
  .radius-selector {{ display: flex; align-items: center; gap: 6px; font-size: 0.76rem; }}
  .radius-selector select {{
    padding: 2px 6px; border: 1px solid #bae6fd; border-radius: 4px;
    background: white; font-size: 0.76rem; font-weight: 600; color: #0369a1; cursor: pointer;
  }}

  /* Categories */
  .cat-pills {{ display: flex; gap: 6px; overflow-x: auto; padding-bottom: 2px; }}
  .cat-pills::-webkit-scrollbar {{ height: 4px; }}
  .cat-pills::-webkit-scrollbar-thumb {{ background: #cbd5e1; border-radius: 4px; }}
  .cat-pill {{
    flex: 0 0 auto; padding: 5px 10px; border-radius: 16px; font-size: 0.76rem;
    font-weight: 600; border: 1px solid #cbd5e1; background: white; color: #475569;
    cursor: pointer; transition: all 0.15s;
  }}
  .cat-pill:hover {{ background: #f1f5f9; }}
  .cat-pill.active {{ background: #0284c7; color: white; border-color: #0284c7; }}

  /* Cards List */
  #farm-list {{ flex: 1; overflow-y: auto; padding: 12px; display: flex; flex-direction: column; gap: 10px; }}
  .farm-card {{
    background: white; border: 1px solid #e2e8f0; border-radius: 10px;
    padding: 12px; cursor: pointer; transition: all 0.2s ease;
  }}
  .farm-card:hover {{ border-color: #0284c7; transform: translateY(-1px); box-shadow: 0 4px 12px rgba(0,0,0,0.06); }}
  .farm-card.selected {{ border-color: #0284c7; background: #f0f9ff; }}
  
  .fc-cat {{ display: inline-block; padding: 2px 8px; border-radius: 10px; font-size: 0.7rem; font-weight: 700; color: white; margin-bottom: 6px; }}
  .fc-name {{ font-size: 0.96rem; font-weight: 700; color: #0f172a; margin-bottom: 2px; }}
  .fc-name-sec {{ font-size: 0.78rem; color: #64748b; margin-bottom: 5px; }}
  .fc-loc {{ font-size: 0.78rem; color: #475569; margin-bottom: 4px; display: flex; align-items: center; gap: 4px; }}
  .fc-phone {{ font-size: 0.8rem; margin-bottom: 6px; }}
  .fc-phone a {{ color: #128c7e; text-decoration: none; font-weight: 700; }}
  .fc-phone a:hover {{ text-decoration: underline; }}
  .fc-tags {{ display: flex; flex-wrap: wrap; gap: 4px; margin-bottom: 6px; }}
  .tag {{ background: #f1f5f9; color: #334155; font-size: 0.72rem; padding: 2px 7px; border-radius: 6px; }}
  
  .fc-distance-bar {{
    display: flex; align-items: center; gap: 6px; margin: 6px 0;
    font-size: 0.74rem; font-weight: 600;
  }}
  .dist-badge {{ display: inline-flex; align-items: center; gap: 3px; padding: 2px 6px; border-radius: 6px; }}
  .dist-km {{ background: #e0f2fe; color: #0369a1; }}
  .dist-drive {{ background: #fef3c7; color: #92400e; }}
  .dist-walk {{ background: #dcfce7; color: #166534; }}

  .fc-gmaps {{ margin-top: 6px; }}
  .gmaps-link {{
    display: inline-flex; align-items: center; justify-content: center; gap: 4px; width: 100%;
    background: #0f172a; color: #ffffff !important; border-radius: 6px;
    padding: 6px 10px; font-size: 0.76rem; font-weight: 700; text-decoration: none;
    transition: background 0.15s;
  }}
  .gmaps-link:hover {{ background: #1e293b; color: #38bdf8 !important; }}

  /* Google Rating & Verified Badges */
  .google-rating-badge {{
    display: inline-flex; align-items: center; gap: 4px;
    background: #fef3c7; color: #b45309; border: 1px solid #fde68a;
    padding: 2px 7px; border-radius: 6px; font-size: 0.76rem; font-weight: 800;
    margin-bottom: 6px;
  }}
  .google-verified-tag {{
    display: inline-flex; align-items: center; gap: 3px;
    background: #e0f2fe; color: #0369a1; border: 1px solid #bae6fd;
    padding: 2px 6px; border-radius: 6px; font-size: 0.7rem; font-weight: 700;
  }}

  /* Map Container */
  #map {{ flex: 1; height: 100%; position: relative; }}

  /* Farms Around Style AgroRuka Map Pins */
  .agro-pin-icon {{ background: transparent !important; border: none !important; }}
  .agro-pin-wrap {{
    position: relative; width: 42px; height: 52px;
    display: flex; align-items: flex-start; justify-content: center;
    cursor: pointer;
  }}
  .agro-pin-shadow {{
    position: absolute; bottom: 0; left: 50%; transform: translateX(-50%);
    width: 18px; height: 5px; border-radius: 50%;
    background: rgba(15, 23, 42, 0.28);
    filter: blur(1.5px);
    transition: transform 0.2s ease, opacity 0.2s ease;
  }}
  .agro-pin-pulse {{
    position: absolute; bottom: -2px; left: 50%; transform: translateX(-50%);
    width: 20px; height: 11px; border-radius: 50%;
    border: 2px solid #16a34a; opacity: 0; pointer-events: none;
  }}
  .agro-pin-wrap.is-active .agro-pin-pulse {{
    animation: agroPinPulse 1.6s ease-out infinite;
  }}
  @keyframes agroPinPulse {{
    0% {{ transform: translateX(-50%) scale(0.7); opacity: 0.9; }}
    100% {{ transform: translateX(-50%) scale(2.2); opacity: 0; }}
  }}
  .agro-pin {{
    position: relative; width: 40px; height: 50px;
    transition: transform 0.2s cubic-bezier(0.34, 1.56, 0.64, 1), filter 0.2s ease;
    transform-origin: 50% 92%;
    filter: drop-shadow(0 3px 6px rgba(15, 23, 42, 0.26));
  }}
  .agro-pin-shape {{
    fill: #ffffff;
    stroke: #334155;
    stroke-width: 1.9;
    transition: stroke 0.18s ease, stroke-width 0.18s ease, fill 0.18s ease;
  }}
  .agro-pin-wrap:hover .agro-pin {{
    transform: translateY(-4px) scale(1.13);
    filter: drop-shadow(0 8px 15px rgba(15, 23, 42, 0.34));
  }}
  .agro-pin-wrap:hover .agro-pin-shape {{
    stroke: #15803d;
    stroke-width: 2.3;
  }}
  .agro-pin-wrap:hover .agro-pin-shadow {{
    transform: translateX(-50%) scale(0.8); opacity: 0.2;
  }}
  .agro-pin-wrap.is-active .agro-pin {{
    transform: translateY(-5px) scale(1.18);
    filter: drop-shadow(0 10px 18px rgba(21, 128, 61, 0.42));
  }}
  .agro-pin-wrap.is-active .agro-pin-shape {{
    fill: #f0fdf4;
    stroke: #15803d;
    stroke-width: 2.5;
  }}
  .agro-pin-art {{
    position: absolute; top: 7px; left: 50%; transform: translateX(-50%);
    width: 24px; height: 24px;
    display: flex; align-items: center; justify-content: center;
    pointer-events: none;
  }}
  .agro-pin-art img {{
    width: 24px; height: 24px; display: block;
    filter: drop-shadow(0 1px 1.5px rgba(15, 23, 42, 0.18));
  }}
  .leaflet-tooltip.agro-tooltip {{
    background: rgba(255, 255, 255, 0.97);
    backdrop-filter: blur(6px);
    color: #0f172a;
    border: 1px solid #cbd5e1;
    border-radius: 10px;
    padding: 5px 10px;
    font-size: 0.78rem;
    font-weight: 700;
    box-shadow: 0 8px 20px rgba(15, 23, 42, 0.16);
  }}
  .leaflet-tooltip.agro-tooltip::before {{
    border-top-color: rgba(255, 255, 255, 0.97);
  }}
  .agro-tt-sub {{
    display: block; font-size: 0.68rem; font-weight: 600; color: #64748b; margin-top: 1px;
  }}

  /* Popups */
  .popup-card {{ padding: 4px; max-width: 290px; }}
  .popup-cat {{ display: inline-block; padding: 3px 8px; border-radius: 12px; font-size: 0.7rem; font-weight: 700; color: white; margin-bottom: 6px; }}
  .popup-card h3 {{ font-size: 1.02rem; font-weight: 700; margin-bottom: 2px; color: #0f172a; }}
  .popup-sec {{ font-size: 0.8rem; color: #64748b; margin-bottom: 6px; }}
  .popup-addr {{ font-size: 0.8rem; color: #334155; margin-bottom: 6px; line-height: 1.35; }}
  .popup-phone {{ font-size: 0.82rem; margin-bottom: 5px; }}
  .popup-phone a {{ color: #128c7e; font-weight: 700; text-decoration: none; }}
  .popup-phone a:hover {{ text-decoration: underline; }}
  .popup-tags {{ display: flex; flex-wrap: wrap; gap: 4px; margin: 6px 0; }}
  .popup-desc {{ font-size: 0.78rem; color: #475569; line-height: 1.4; margin: 6px 0; }}
  .popup-gmaps {{ margin-top: 8px; }}
  .gmaps-btn {{
    display: inline-flex; align-items: center; justify-content: center; width: 100%; text-align: center;
    background: #0f172a; color: #ffffff !important; padding: 8px 12px;
    border-radius: 8px; font-size: 0.84rem; font-weight: 700; text-decoration: none;
    box-shadow: 0 2px 6px rgba(15,23,42,0.3); transition: all 0.15s ease;
    border: 1px solid #1e293b; letter-spacing: 0.2px;
  }}
  .gmaps-btn:hover {{
    background: #1e293b; color: #38bdf8 !important;
    box-shadow: 0 4px 10px rgba(15,23,42,0.4);
  }}

  /* Welcome Modal */
  .modal-overlay {{
    position: fixed; top: 0; left: 0; width: 100vw; height: 100vh;
    background: rgba(15, 23, 42, 0.65); backdrop-filter: blur(4px);
    display: flex; align-items: center; justify-content: center;
    z-index: 9999; opacity: 1; transition: opacity 0.25s ease;
  }}
  .modal-overlay.hidden {{ opacity: 0; pointer-events: none; }}
  .modal-card {{
    background: #ffffff; border-radius: 20px;
    padding: 28px 24px 22px; max-width: 440px; width: 90%;
    box-shadow: 0 20px 40px rgba(0,0,0,0.3); text-align: center;
    border: 1.5px solid rgba(2, 132, 199, 0.25);
    animation: modalPop 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275);
  }}
  @keyframes modalPop {{
    0% {{ transform: scale(0.85); opacity: 0; }}
    100% {{ transform: scale(1); opacity: 1; }}
  }}
  .modal-icon {{ font-size: 2.8rem; line-height: 1; margin-bottom: 12px; }}
  .modal-title {{ font-size: 1.25rem; font-weight: 800; color: #0369a1; margin-bottom: 8px; line-height: 1.35; }}
  .modal-desc {{ font-size: 0.9rem; color: #475569; line-height: 1.55; margin-bottom: 20px; }}
  .modal-btn {{
    background: linear-gradient(135deg, #0369a1 0%, #0284c7 100%);
    color: white; border: none; border-radius: 24px;
    padding: 10px 28px; font-size: 0.92rem; font-weight: 700;
    cursor: pointer; box-shadow: 0 4px 12px rgba(2,132,199,0.35);
    transition: all 0.2s ease;
  }}
  .modal-btn:hover {{
    transform: translateY(-1.5px);
    box-shadow: 0 6px 16px rgba(2,132,199,0.45);
    background: linear-gradient(135deg, #02537c 0%, #0369a1 100%);
  }}

  /* Footer */
  #footer {{
    background: #0f172a; color: #cbd5e1;
    border-top: 1px solid #1e293b;
    padding: 8px 22px;
    display: flex; align-items: center; justify-content: space-between; gap: 12px;
    font-size: 0.76rem; flex-shrink: 0; z-index: 900;
  }}
  .footer-left {{ display: flex; align-items: center; gap: 8px; color: #94a3b8; }}
  .footer-brand {{ color: #f8fafc; font-weight: 800; letter-spacing: -0.01em; display: inline-flex; align-items: center; gap: 6px; }}
  .footer-right {{ display: flex; align-items: center; gap: 10px; flex-wrap: wrap; }}
  .footer-chip {{
    display: inline-flex; align-items: center; gap: 4px;
    background: rgba(255,255,255,0.06); border: 1px solid rgba(255,255,255,0.1);
    color: #e2e8f0; padding: 3px 9px; border-radius: 999px; font-size: 0.72rem; font-weight: 600;
  }}
  .footer-link {{
    background: none; border: none; color: #38bdf8; font-size: 0.74rem; font-weight: 700;
    cursor: pointer; padding: 2px 4px; transition: color 0.15s;
  }}
  .footer-link:hover {{ color: #7dd3fc; text-decoration: underline; }}

  /* Mobile Responsive */
  .mobile-toggle-btn {{ display: none; }}
  #no-results {{ display: none; padding: 20px; text-align: center; color: #666; font-size: 0.88rem; }}

  @media (max-width: 768px) {{
    #header {{ padding: 9px 14px; gap: 8px; }}
    .brand-logo {{ width: 34px; height: 34px; border-radius: 9px; }}
    #header-title {{ font-size: 1.06rem; }}
    .brand-badge {{ display: none; }}
    #header-sub {{ display: none; }}
    .nav-links {{ display: none; }}
    .stats {{ padding: 4px 9px; font-size: 0.74rem; }}
    .lang-toggle {{ padding: 5px 10px; font-size: 0.76rem; }}
    #main {{ position: relative; }}
    #sidebar {{
      position: absolute; top: 0; left: 0; width: 100%; height: 100%;
      z-index: 800; transform: translateX(-100%); transition: transform 0.25s ease;
    }}
    #sidebar.mobile-active {{ transform: translateX(0); }}
    #map.mobile-hidden {{ display: none; }}
    .mobile-toggle-btn {{
      display: flex; align-items: center; justify-content: center;
      position: fixed; bottom: 48px; left: 50%; transform: translateX(-50%);
      z-index: 1500; background: #0369a1; color: white;
      border: 2px solid white; border-radius: 30px;
      padding: 10px 22px; font-size: 0.92rem; font-weight: 700;
      box-shadow: 0 4px 14px rgba(0,0,0,0.38); cursor: pointer;
    }}
    #footer {{ padding: 7px 14px; font-size: 0.7rem; }}
    .footer-right .footer-chip-hide-mobile {{ display: none; }}

    /* Compact Leaflet Popups on Mobile */
    .leaflet-popup-content-wrapper {{
      padding: 4px;
      border-radius: 12px;
    }}
    .leaflet-popup-content {{
      margin: 10px 12px;
      max-width: 250px !important;
      min-width: 210px !important;
      line-height: 1.35;
    }}
    .popup-card {{
      max-width: 245px;
      padding: 0;
    }}
    .popup-card h3 {{
      font-size: 0.94rem;
      margin-bottom: 2px;
    }}
    .popup-sec {{
      font-size: 0.74rem;
      margin-bottom: 4px;
    }}
    .popup-addr {{
      font-size: 0.75rem;
      margin-bottom: 4px;
    }}
    .popup-phone {{
      font-size: 0.78rem;
      margin-bottom: 4px;
    }}
    .popup-tags {{
      gap: 3px;
      margin: 4px 0;
    }}
    .tag {{
      font-size: 0.68rem;
      padding: 2px 6px;
    }}
    .popup-desc {{
      font-size: 0.72rem;
      line-height: 1.35;
      margin: 4px 0;
      max-height: 60px;
      overflow-y: auto;
    }}
    .popup-distance-bar {{
      margin: 4px 0;
      gap: 4px;
    }}
    .dist-badge {{
      font-size: 0.68rem;
      padding: 2px 5px;
    }}
    .gmaps-btn {{
      padding: 6px 10px;
      font-size: 0.78rem;
      min-height: 36px;
    }}
  }}
</style>
</head>
<body>

<header id="header">
  <div class="brand-wrap" onclick="resetMapHome()" title="AgroRuka">
    <div class="brand-logo" aria-label="AgroRuka Logo">
      <svg width="28" height="28" viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M18 3C11.373 3 6 8.373 6 15C6 23.25 18 33 18 33C18 33 30 23.25 30 15C30 8.373 24.627 3 18 3Z" fill="#34D399" fill-opacity="0.25" stroke="#A7F3D0" stroke-width="2"/>
        <path d="M18 8.5C18 8.5 12.5 14.3 12.5 18.2C12.5 21.238 14.962 23.7 18 23.7C21.038 23.7 23.5 21.238 23.5 18.2C23.5 14.3 18 8.5 18 8.5Z" fill="#FFFFFF"/>
        <path d="M15.2 18.6C16.2 17.1 18.4 16.4 20.6 17.2C19.8 19.3 17.8 20.6 15.5 20.1C15.2 19.6 15.1 19.1 15.2 18.6Z" fill="#059669"/>
      </svg>
    </div>
    <div class="header-left">
      <div class="brand-title-row">
        <h1 id="header-title">AgroRuka</h1>
        <span class="brand-badge" id="brand-badge">თბილისი • რძე & ყველი</span>
      </div>
      <div id="header-sub">ნამდვილი ფერმერული რძე, მაწონი, ხაჭო და ხელნაკეთი ყველი თბილისის ყველა უბანში</div>
    </div>
  </div>
  <div class="header-right">
    <nav class="nav-links" aria-label="Primary">
      <button class="nav-btn" id="nav-map-btn" onclick="resetMapHome()">🗺️ რუკა</button>
      <button class="nav-btn" id="nav-about-btn" onclick="openWelcomeModal()">ℹ️ შესახებ</button>
    </nav>
    <div class="stats"><span class="live-dot"></span><span id="stat-total">0</span> <span id="stat-label">ობიექტი</span></div>
    <button class="lang-toggle" onclick="toggleLang()" id="lang-btn">English</button>
  </div>
</header>

<div id="main">
  <div id="sidebar">
    <div id="controls">
      <div class="search-box">
        <span class="search-icon">🔍</span>
        <input type="text" id="search-input" placeholder="ძიება: რძე, მაწონი, ხაჭო, არაჟანი..." oninput="onSearchInput()">
      </div>

      <select class="district-select" id="district-select" onchange="onDistrictChange()">
        <!-- Populated via JS -->
      </select>

      <!-- Near Me Button in Sidebar -->
      <button id="near-me-btn" class="near-me-btn" onclick="triggerNearMe()" title="იპოვე უახლოესი ობიექტები">
        📍 ჩემთან ახლოს
      </button>

      <!-- Near Me Status Bar -->
      <div id="near-me-status-bar" class="near-me-status-bar">
        <div class="nms-top">
          <span id="nms-text">📍 ლოკაცია ნაპოვნია</span>
          <button class="nms-reset" onclick="resetNearMe()">ყველას ჩვენება</button>
        </div>
        <div class="radius-selector">
          <span id="radius-label">რადიუსი:</span>
          <select id="radius-select" onchange="changeRadius(this.value)">
            <option value="2">2 კმ</option>
            <option value="5" selected>5 კმ</option>
            <option value="10">10 კმ</option>
            <option value="all">მთელი თბილისი</option>
          </select>
        </div>
      </div>

      <div class="cat-pills">
        <button class="cat-pill active" onclick="setCategory('all')" data-cat="all">🗺 ყველა</button>
        <button class="cat-pill" onclick="setCategory('fresh_milk')" data-cat="fresh_milk">🥛 ცოცხალი & ბიო რძე</button>
        <button class="cat-pill" onclick="setCategory('matsoni_cream')" data-cat="matsoni_cream">🥣 მაწონი, არაჟანი & ხაჭო</button>
        <button class="cat-pill" onclick="setCategory('cheese_artisan')" data-cat="cheese_artisan">🧀 ხელნაკეთი ყველი</button>
        <button class="cat-pill" onclick="setCategory('delivery_coop')" data-cat="delivery_coop">🚚 რძის მიტანა</button>
      </div>
    </div>
    <div id="farm-list"></div>
    <div id="no-results">შესაბამისი რძის ობიექტი ვერ მოიძებნა.</div>
  </div>

  <div id="map"></div>
</div>

<footer id="footer">
  <div class="footer-left">
    <span class="footer-brand">
      <svg width="16" height="16" viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M18 3C11.373 3 6 8.373 6 15C6 23.25 18 33 18 33C18 33 30 23.25 30 15C30 8.373 24.627 3 18 3Z" fill="#10B981" stroke="#6EE7B7" stroke-width="2"/>
        <path d="M18 9C18 9 13 14.5 13 18C13 20.761 15.239 23 18 23C20.761 23 23 20.761 23 18C23 14.5 18 9 18 9Z" fill="#FFFFFF"/>
      </svg>
      AgroRuka
    </span>
    <span id="footer-copy">© 2026 • თბილისის ნამდვილი ფერმერული რძისა და ყველის რუკა</span>
  </div>
  <div class="footer-right">
    <span class="footer-chip footer-chip-hide-mobile" id="footer-districts">📍 თბილისის 10+ უბანი</span>
    <span class="footer-chip" id="footer-verified">✅ Google Maps ვერიფიცირებული</span>
    <button class="footer-link" id="footer-about-btn" onclick="openWelcomeModal()">პროექტის შესახებ</button>
  </div>
</footer>

<button class="mobile-toggle-btn" id="mobile-toggle" onclick="toggleMobileView()">📋 სიის ნახვა</button>

<!-- Welcome Modal -->
<div id="welcome-modal" class="modal-overlay">
  <div class="modal-card">
    <div class="modal-icon">
      <svg width="52" height="52" viewBox="0 0 36 36" fill="none" xmlns="http://www.w3.org/2000/svg">
        <path d="M18 3C11.373 3 6 8.373 6 15C6 23.25 18 33 18 33C18 33 30 23.25 30 15C30 8.373 24.627 3 18 3Z" fill="#0284C7" fill-opacity="0.16" stroke="#0284C7" stroke-width="2"/>
        <path d="M18 8.5C18 8.5 12.5 14.3 12.5 18.2C12.5 21.238 14.962 23.7 18 23.7C21.038 23.7 23.5 21.238 23.5 18.2C23.5 14.3 18 8.5 18 8.5Z" fill="#0284C7"/>
        <path d="M15.2 18.6C16.2 17.1 18.4 16.4 20.6 17.2C19.8 19.3 17.8 20.6 15.5 20.1C15.2 19.6 15.1 19.1 15.2 18.6Z" fill="#34D399"/>
      </svg>
    </div>
    <h2 class="modal-title" id="modal-title">AgroRuka — თბილისის ნატურალური რძის რუკა</h2>
    <p class="modal-desc" id="modal-desc">
      აღმოაჩინეთ მაღალი ხარისხის, ნამდვილი და შემოწმებული რძის პროდუქტების მაღაზიები, ფერმერული დახლები და მიტანის წერტილები თბილისის ყველა უბანში (საბურთალო, ვაკე, ვერა, დიღომი, გლდანი, ისანი, ვარკეთილი და სხვა).
    </p>
    <button class="modal-btn" id="modal-btn" onclick="closeWelcomeModal()">გასაგებია, რუკის გახსნა</button>
  </div>
</div>

<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script>
const SUPABASE_REST_URL = 'https://zvbmuxqwparwublxblxj.supabase.co/rest/v1/spots?status=eq.verified&select=*';
const SUPABASE_ANON_KEY = 'sb_publishable_CEzWer1GroKJLBBVSzpcYQ_k8wrjCDl';
const DISTRICT_GROUPS = {district_groups_json};

let GEOJSON = {geojson_str};
let currentLang = 'ka';
let currentCategory = 'all';
let currentDistrict = 'all';
let currentSearch = '';
let currentRadius = 5; // default 5 km
let userCoords = null; // {{ lat, lon, address }}
let userMarker = null;
let userRadiusCircle = null;
let isNearMeActive = false;

const I18N = {{
  en: {{
    header_title: "AgroRuka",
    brand_badge: "Tbilisi • Dairy & Cheese",
    header_sub: "Real farm milk, matsoni, curd & artisanal cheese across all Tbilisi districts",
    nav_map: "🗺️ Map",
    nav_about: "ℹ️ About",
    footer_copy: "© 2026 • Real Farm Dairy & Cheese Map of Tbilisi",
    footer_districts: "📍 10+ Tbilisi Districts",
    footer_verified: "✅ Google Maps Verified",
    footer_about: "About AgroRuka",
    stat_label: "spots",
    search_placeholder: "Search: milk, matsoni, cottage cheese, sour cream...",
    all_districts: "All Tbilisi Districts",
    all_cats: "🗺 All",
    fresh_milk: "🥛 Milk & Bio Milk",
    matsoni_cream: "🥣 Matsoni & Cream",
    cheese_artisan: "🧀 Artisanal Cheese",
    delivery_coop: "🚚 Dairy Delivery",
    no_results: "No verified dairy producers match your search criteria.",
    call: "Call / WhatsApp",
    website: "Website / Page",
    gmaps_btn: "📍 View on Google Maps",
    google_roadmap: "Google Roadmap",
    google_satellite: "Google Satellite",
    toggle_list: "📋 List View",
    toggle_map: "🗺️ Map View",
    near_me: "📍 Near Me",
    near_me_locating: "📍 Locating...",
    radius_label: "Radius:",
    radius_2: "2 km",
    radius_5: "5 km",
    radius_10: "10 km",
    radius_all: "All Tbilisi",
    reset_filter: "Show All",
    loc_found: "📍 Location detected",
    your_location: "📍 Your Location",
    modal_title: "AgroRuka — Tbilisi Real Dairy Map",
    modal_desc: "Discover verified high-quality dairy shops, farm creameries, artisanal cheese cellars, and fresh milk delivery services across all Tbilisi districts (Saburtalo, Vake, Vera, Dighomi, Gldani, Isani, Varketili, etc.).",
    modal_btn: "Explore the Map"
  }},
  ka: {{
    header_title: "AgroRuka",
    brand_badge: "თბილისი • რძე & ყველი",
    header_sub: "ნამდვილი ფერმერული რძე, მაწონი, ხაჭო და ხელნაკეთი ყველი თბილისის ყველა უბანში",
    nav_map: "🗺️ რუკა",
    nav_about: "ℹ️ შესახებ",
    footer_copy: "© 2026 • თბილისის ნამდვილი ფერმერული რძისა და ყველის რუკა",
    footer_districts: "📍 თბილისის 10+ უბანი",
    footer_verified: "✅ Google Maps ვერიფიცირებული",
    footer_about: "პროექტის შესახებ",
    stat_label: "ობიექტი",
    search_placeholder: "ძიება: რძე, მაწონი, ხაჭო, არაჟანი, ყველი...",
    all_districts: "მთელი თბილისი",
    all_cats: "🗺 ყველა",
    fresh_milk: "🥛 ცოცხალი & ბიო რძე",
    matsoni_cream: "🥣 მაწონი, არაჟანი & ხაჭო",
    cheese_artisan: "🧀 ხელნაკეთი ყველი",
    delivery_coop: "🚚 რძის მიტანა",
    no_results: "მითითებული ფილტრებით რძის ობიექტი ვერ მოიძებნა.",
    call: "დარეკვა / WhatsApp",
    website: "ვებ-გვერდი / ბმული",
    gmaps_btn: "📍 ნახე Google Maps-ზე",
    google_roadmap: "Google რუკა",
    google_satellite: "Google თანამგზავრი",
    toggle_list: "📋 სიის ნახვა",
    toggle_map: "🗺️ რუკის ნახვა",
    near_me: "📍 ჩემთან ახლოს",
    near_me_locating: "📍 ძიება...",
    radius_label: "რადიუსი:",
    radius_2: "2 კმ",
    radius_5: "5 კმ",
    radius_10: "10 კმ",
    radius_all: "მთელი თბილისი",
    reset_filter: "ყველას ჩვენება",
    loc_found: "📍 ლოკაცია ნაპოვნია",
    your_location: "📍 თქვენი ლოკაცია",
    modal_title: "AgroRuka — თბილისის ნატურალური რძის რუკა",
    modal_desc: "აღმოაჩინეთ მაღალი ხარისხის, ნამდვილი და შემოწმებული რძის პროდუქტების მაღაზიები, ფერმერული დახლები და მიტანის წერტილები თბილისის ყველა უბანში (საბურთალო, ვაკე, ვერა, დიღომი, გლდანი, ისანი, ვარკეთილი და სხვა).",
    modal_btn: "გასაგებია, რუკის გახსნა"
  }}
}};

function closeWelcomeModal() {{
  const modal = document.getElementById('welcome-modal');
  if (modal) {{
    modal.classList.add('hidden');
  }}
}}

function openWelcomeModal() {{
  const modal = document.getElementById('welcome-modal');
  if (modal) {{
    modal.classList.remove('hidden');
  }}
}}

function resetMapHome() {{
  currentCategory = 'all';
  currentDistrict = 'all';
  currentSearch = '';
  document.getElementById('search-input').value = '';
  document.querySelectorAll('.cat-pill').forEach(btn => {{
    btn.classList.toggle('active', btn.dataset.cat === 'all');
  }});
  populateDistrictSelect(currentLang);
  render();
  setActivePin(null);
  map.closePopup();
  map.flyTo([41.7200, 44.7800], 12, {{ animate: true, duration: 0.7 }});
}}

// ── Map Init (Centered on Tbilisi) ──────────────────────────────────
const map = L.map('map', {{
  center: [41.7200, 44.7800],
  zoom: 12,
  zoomControl: true
}});

function getGoogleTileUrl(layerType, lang) {{
  return `https://mt{{s}}.google.com/vt/lyrs=${{layerType}}&hl=${{lang}}&x={{x}}&y={{y}}&z={{z}}`;
}}

let roadLayer = L.tileLayer(getGoogleTileUrl('m', currentLang), {{
  maxZoom: 20,
  subdomains: ['0', '1', '2', '3'],
  attribution: '&copy; Google Maps'
}}).addTo(map);

let satLayer = L.tileLayer(getGoogleTileUrl('y', currentLang), {{
  maxZoom: 20,
  subdomains: ['0', '1', '2', '3'],
  attribution: '&copy; Google Maps'
}});

const baseLayers = {{
  [I18N[currentLang].google_roadmap]: roadLayer,
  [I18N[currentLang].google_satellite]: satLayer
}};
let layerControl = L.control.layers(baseLayers, null, {{ position: 'topright' }}).addTo(map);

function updateLayerLabels() {{
  layerControl.remove();
  roadLayer.setUrl(getGoogleTileUrl('m', currentLang));
  satLayer.setUrl(getGoogleTileUrl('y', currentLang));
  const newBase = {{
    [I18N[currentLang].google_roadmap]: roadLayer,
    [I18N[currentLang].google_satellite]: satLayer
  }};
  layerControl = L.control.layers(newBase, null, {{ position: 'topright' }}).addTo(map);
}}

const PIN_TWEMOJI_URLS = {{
  fresh_milk: 'https://cdn.jsdelivr.net/gh/twitter/twemoji@14.0.2/assets/svg/1f95b.svg',
  matsoni_cream: 'https://cdn.jsdelivr.net/gh/twitter/twemoji@14.0.2/assets/svg/1f963.svg',
  cheese_artisan: 'https://cdn.jsdelivr.net/gh/twitter/twemoji@14.0.2/assets/svg/1f9c0.svg',
  delivery_coop: 'https://cdn.jsdelivr.net/gh/twitter/twemoji@14.0.2/assets/svg/1f69a.svg'
}};

function makeIcon(p) {{
  const iconUrl = PIN_TWEMOJI_URLS[p.category] || PIN_TWEMOJI_URLS.fresh_milk;
  const fallbackEmoji = p.emoji || '🥛';
  return L.divIcon({{
    className: 'agro-pin-icon',
    html: `
      <div class="agro-pin-wrap" data-pin-id="${{p.id}}">
        <div class="agro-pin-shadow"></div>
        <div class="agro-pin-pulse"></div>
        <div class="agro-pin">
          <svg width="40" height="50" viewBox="0 0 36 44" fill="none" xmlns="http://www.w3.org/2000/svg">
            <path class="agro-pin-shape" d="M18 2C9.163 2 2 9.163 2 18C2 28.8 14.4 39.2 17.15 41.45C17.64 41.85 18.36 41.85 18.85 41.45C21.6 39.2 34 28.8 34 18C34 9.163 26.837 2 18 2Z"/>
          </svg>
          <div class="agro-pin-art">
            <img src="${{iconUrl}}" alt="${{fallbackEmoji}}" loading="lazy" />
          </div>
        </div>
      </div>`,
    iconSize: [42, 52],
    iconAnchor: [21, 50],
    popupAnchor: [0, -46],
    tooltipAnchor: [0, -44]
  }});
}}

function buildTooltipHtml(p, lang) {{
  const isKa = (lang === 'ka');
  const name = isKa ? p.name_ka : p.name_en;
  const sub = p.sub_district || p.district || '';
  const ratingStr = p.google_rating ? ` • ⭐ ${{p.google_rating}}` : '';
  return `${{name}}<span class="agro-tt-sub">📍 ${{sub}}${{ratingStr}}</span>`;
}}

function setActivePin(slug) {{
  document.querySelectorAll('.agro-pin-wrap.is-active').forEach(el => el.classList.remove('is-active'));
  markers.forEach(mk => mk.setZIndexOffset(mk.featureProps && mk.featureProps.id === slug ? 1000 : 0));
  if (!slug) return;
  const target = document.querySelector(`.agro-pin-wrap[data-pin-id="${{slug}}"]`);
  if (target) target.classList.add('is-active');
}}

function getWhatsAppUrl(phone) {{
  if (!phone) return '#';
  const cleanDigits = phone.replace(/[^0-9]/g, '');
  let intlDigits = cleanDigits;
  if (!intlDigits.startsWith('995') && intlDigits.length === 9) {{
    intlDigits = '995' + intlDigits;
  }}
  return `https://wa.me/${{intlDigits}}`;
}}

function getDistanceKm(lat1, lon1, lat2, lon2) {{
  const R = 6371;
  const dLat = (lat2 - lat1) * Math.PI / 180;
  const dLon = (lon2 - lon1) * Math.PI / 180;
  const a =
    Math.sin(dLat / 2) * Math.sin(dLat / 2) +
    Math.cos(lat1 * Math.PI / 180) * Math.cos(lat2 * Math.PI / 180) *
    Math.sin(dLon / 2) * Math.sin(dLon / 2);
  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  return R * c;
}}

function calculateTravelTimes(distanceKm) {{
  const driveMinutes = Math.round((distanceKm / 30) * 60);
  const walkMinutes = Math.round((distanceKm / 4.5) * 60);
  return {{
    driveMinutes: Math.max(1, driveMinutes),
    walkMinutes: Math.max(1, walkMinutes)
  }};
}}

function formatMinutes(minutes, lang) {{
  if (lang === 'ka') {{
    if (minutes < 60) return `${{minutes}} წთ`;
    const h = Math.floor(minutes / 60);
    const m = minutes % 60;
    return m > 0 ? `${{h}} სთ ${{m}} წთ` : `${{h}} სთ`;
  }} else {{
    if (minutes < 60) return `${{minutes}} min`;
    const h = Math.floor(minutes / 60);
    const m = minutes % 60;
    return m > 0 ? `${{h}} hr ${{m}} min` : `${{h}} hr`;
  }}
}}

function createUserPulseMarker(lat, lon, addressText) {{
  const pulseIcon = L.divIcon({{
    className: 'user-location-pulse-wrapper',
    html: `
      <div class="user-pulse-center">
        <div class="user-pulse-ring"></div>
        <div class="user-pulse-dot"></div>
      </div>
    `,
    iconSize: [36, 36],
    iconAnchor: [18, 18],
    popupAnchor: [0, -18]
  }});

  const marker = L.marker([lat, lon], {{ icon: pulseIcon, zIndexOffset: 2000 }});
  const addrLabel = addressText || (currentLang === 'ka' ? 'მიმდინარე GPS ლოკაცია' : 'Current GPS Location');
  const popupHtml = `
    <div class="user-popup">
      <div class="user-popup-title">${{I18N[currentLang].your_location}}</div>
      <div class="user-popup-coords"><code>${{lat.toFixed(4)}}° N, ${{lon.toFixed(4)}}° E</code></div>
      <div id="user-popup-address" class="user-popup-address">${{addrLabel}}</div>
    </div>
  `;
  marker.bindPopup(popupHtml, {{ maxWidth: getPopupMaxWidth() }});
  return marker;
}}

function updateUserRadiusCircle(lat, lon, radius) {{
  if (userRadiusCircle && map.hasLayer(userRadiusCircle)) {{
    map.removeLayer(userRadiusCircle);
    userRadiusCircle = null;
  }}
  if (radius === 'all') return;
  userRadiusCircle = L.circle([lat, lon], {{
    radius: radius * 1000,
    color: '#0284c7',
    fillColor: '#38bdf8',
    fillOpacity: 0.12,
    weight: 1.5,
    dashArray: '4, 4'
  }}).addTo(map);
}}

function triggerNearMe() {{
  const btn = document.getElementById('near-me-btn');
  btn.textContent = I18N[currentLang].near_me_locating;
  btn.disabled = true;

  if (!navigator.geolocation) {{
    alert(currentLang === 'ka' ? 'გეოლოკაცია არ არის მხარდაჭერილი თქვენს ბრაუზერში.' : 'Geolocation is not supported by your browser.');
    btn.textContent = I18N[currentLang].near_me;
    btn.disabled = false;
    return;
  }}

  navigator.geolocation.getCurrentPosition(
    position => {{
      const lat = position.coords.latitude;
      const lon = position.coords.longitude;
      userCoords = {{ lat, lon, address: '' }};
      isNearMeActive = true;

      if (userMarker && map.hasLayer(userMarker)) {{
        map.removeLayer(userMarker);
      }}

      userMarker = createUserPulseMarker(lat, lon, '');
      userMarker.addTo(map);

      updateUserRadiusCircle(lat, lon, currentRadius);

      document.getElementById('near-me-status-bar').classList.add('visible');
      btn.classList.add('active');
      btn.textContent = I18N[currentLang].near_me;
      btn.disabled = false;

      map.flyTo([lat, lon], 13, {{ animate: true, duration: 1.0 }});

      render();
      updateAllMarkersPopups();
    }},
    err => {{
      console.warn("Geolocation error:", err);
      // Fallback: Tbilisi Center (Rustaveli / Liberty Square)
      const fallbackLat = 41.6965;
      const fallbackLon = 44.7990;
      userCoords = {{ lat: fallbackLat, lon: fallbackLon, address: (currentLang === 'ka' ? 'თბილისის ცენტრი (ნაგულისხმევი)' : 'Tbilisi Center (Default)') }};
      isNearMeActive = true;

      if (userMarker && map.hasLayer(userMarker)) map.removeLayer(userMarker);
      userMarker = createUserPulseMarker(fallbackLat, fallbackLon, userCoords.address);
      userMarker.addTo(map);
      updateUserRadiusCircle(fallbackLat, fallbackLon, currentRadius);

      document.getElementById('near-me-status-bar').classList.add('visible');
      btn.classList.add('active');
      btn.textContent = I18N[currentLang].near_me;
      btn.disabled = false;

      map.flyTo([fallbackLat, fallbackLon], 13, {{ animate: true, duration: 1.0 }});

      render();
      updateAllMarkersPopups();
    }},
    {{ timeout: 7000, maximumAge: 60000 }}
  );
}}

function resetNearMe() {{
  isNearMeActive = false;
  userCoords = null;
  if (userMarker && map.hasLayer(userMarker)) map.removeLayer(userMarker);
  if (userRadiusCircle && map.hasLayer(userRadiusCircle)) map.removeLayer(userRadiusCircle);
  userMarker = null;
  userRadiusCircle = null;

  document.getElementById('near-me-status-bar').classList.remove('visible');
  document.getElementById('near-me-btn').classList.remove('active');

  render();
  updateAllMarkersPopups();
  map.flyTo([41.7200, 44.7800], 12);
}}

function changeRadius(val) {{
  currentRadius = (val === 'all' ? 'all' : parseFloat(val));
  if (userCoords && isNearMeActive) {{
    updateUserRadiusCircle(userCoords.lat, userCoords.lon, currentRadius);
  }}
  render();
}}

function buildPopupHtml(p, lang, lat, lon) {{
  const isKa = (lang === 'ka');
  const nameMain = isKa ? p.name_ka : p.name_en;
  const nameSec = isKa ? p.name_en : p.name_ka;
  const catLabel = isKa ? p.cat_label_ka : p.cat_label_en;
  const subName = isKa ? (p.sub_district || p.district) : (p.sub_district || p.district);
  const addr = isKa ? (p.address_ka || p.address) : p.address;
  const desc = isKa ? (p.description_ka || p.description) : p.description;
  const prodsList = isKa ? (p.products_ka || p.products) : p.products;
  const prods = (prodsList || []).map(t => `<span class="tag">${{t}}</span>`).join('');

  let ratingHtml = '';
  if (p.google_rating) {{
    const countStr = p.google_review_count ? `(${{p.google_review_count}})` : '';
    ratingHtml = `<div class="google-rating-badge">⭐ ${{p.google_rating}} ${{countStr}} <span class="google-verified-tag">Google Verified</span></div>`;
  }}

  let phoneHtml = '';
  if (p.phone) {{
    const waUrl = getWhatsAppUrl(p.phone);
    phoneHtml = `<p class="popup-phone">📞 <a href="${{waUrl}}" target="_blank" rel="noopener noreferrer" title="WhatsApp">${{p.phone}}</a></p>`;
  }}

  let distHtml = '';
  if (userCoords && lat !== undefined && lon !== undefined) {{
    const d = getDistanceKm(userCoords.lat, userCoords.lon, lat, lon);
    const times = calculateTravelTimes(d);
    const driveStr = formatMinutes(times.driveMinutes, lang);
    const walkStr = formatMinutes(times.walkMinutes, lang);
    const dUnit = (lang === 'ka' ? 'კმ' : 'km');
    distHtml = `
      <div class="popup-distance-bar">
        <span class="dist-badge dist-km">📏 ${{d.toFixed(1)}} ${{dUnit}}</span>
        <span class="dist-badge dist-drive">🚗 ${{driveStr}}</span>
        <span class="dist-badge dist-walk">🚶 ${{walkStr}}</span>
      </div>
    `;
  }}

  let gmapsHtml = '';
  if (p.google_maps_url) {{
    gmapsHtml = `<div class="popup-gmaps"><a href="${{p.google_maps_url}}" target="_blank" rel="noopener" class="gmaps-btn">${{I18N[lang].gmaps_btn}}</a></div>`;
  }}

  return `
    <div class="popup-card">
      <div class="popup-cat" style="background:${{p.color}}">${{p.emoji}} ${{catLabel}}</div>
      <h3>${{nameMain}}</h3>
      <div class="popup-sec">${{nameSec}}</div>
      ${{ratingHtml}}
      <p class="popup-addr">📍 <strong>${{subName}}</strong>: ${{addr}}</p>
      ${{phoneHtml}}
      ${{distHtml}}
      <div class="popup-tags">${{prods}}</div>
      <p class="popup-desc">${{desc}}</p>
      ${{gmapsHtml}}
    </div>
  `;
}}

function mapDistrictGroup(districtName) {{
  if (!districtName || districtName === 'All Tbilisi') return 'all';
  const d = districtName.toLowerCase();
  if (d.includes('saburtalo')) return 'Saburtalo';
  if (d.includes('vake')) return 'Vake';
  if (d.includes('vera') || d.includes('mtatsminda')) return 'Vera';
  if (d.includes('dighomi')) return 'Dighomi';
  if (d.includes('didube') || d.includes('chugureti')) return 'Didube';
  if (d.includes('gldani') || d.includes('mukhiani')) return 'Gldani';
  if (d.includes('nadzaladevi') || d.includes('sanzona')) return 'Nadzaladevi';
  if (d.includes('isani') || d.includes('samgori')) return 'Isani';
  if (d.includes('varketili') || d.includes('vazisubani')) return 'Varketili';
  if (d.includes('avlabari') || d.includes('ortachala')) return 'Avlabari';
  return 'all';
}}

const getPopupMaxWidth = () => (window.innerWidth <= 768 ? 260 : 300);
let markers = [];

function initMarkersFromGeojson() {{
  markers.forEach(m => map.removeLayer(m));
  markers = [];
  GEOJSON.features.forEach(f => {{
    const p = f.properties;
    const [lon, lat] = f.geometry.coordinates;
    const marker = L.marker([lat, lon], {{ icon: makeIcon(p), riseOnHover: true }})
      .bindPopup(buildPopupHtml(p, currentLang, lat, lon), {{ maxWidth: getPopupMaxWidth() }})
      .bindTooltip(buildTooltipHtml(p, currentLang), {{ direction: 'top', className: 'agro-tooltip', opacity: 1 }});
    marker.featureProps = p;
    marker.coords = [lat, lon];
    marker.on('popupopen', () => {{
      setActivePin(p.id);
      document.querySelectorAll('.farm-card').forEach(c => {{
        const match = (c.dataset.slug === p.id);
        c.classList.toggle('selected', match);
        if (match) c.scrollIntoView({{ behavior: 'smooth', block: 'nearest' }});
      }});
    }});
    marker.on('popupclose', () => {{
      setActivePin(null);
    }});
    marker.addTo(map);
    markers.push(marker);
  }});
}}

initMarkersFromGeojson();

// ── Live Supabase Real-time Sync ──────────────────────────────────────────
async function syncFromSupabase() {{
  try {{
    const cachedBySlug = {{}};
    GEOJSON.features.forEach(f => {{
      if (f.properties && f.properties.id) cachedBySlug[f.properties.id] = f.properties;
    }});

    const resp = await fetch(SUPABASE_REST_URL, {{
      headers: {{
        'apikey': SUPABASE_ANON_KEY,
        'Authorization': `Bearer ${{SUPABASE_ANON_KEY}}`
      }}
    }});
    if (!resp.ok) return;
    const rawSpots = await resp.json();
    const dbSpots = (rawSpots || []).filter(s => (s.flags_count || 0) < 2);
    if (dbSpots.length > 0) {{
      const CAT_COLORS = {{
        fresh_milk: {{ color: '#0284c7', emoji: '🥛', label_en: 'Fresh & Bio Milk', label_ka: 'ცოცხალი & ბიო რძე' }},
        matsoni_cream: {{ color: '#059669', emoji: '🥣', label_en: 'Matsoni, Cream & Curd', label_ka: 'მაწონი, არაჟანი & ხაჭო' }},
        cheese_artisan: {{ color: '#d97706', emoji: '🧀', label_en: 'Artisanal Cheese', label_ka: 'ხელნაკეთი ყველი' }},
        delivery_coop: {{ color: '#7c3aed', emoji: '🚚', label_en: 'Dairy Delivery', label_ka: 'რძის მიტანა' }}
      }};

      GEOJSON = {{
        type: 'FeatureCollection',
        features: dbSpots.map(s => {{
          const meta = CAT_COLORS[s.category] || CAT_COLORS.fresh_milk;
          const cached = cachedBySlug[s.slug] || {{}};
          return {{
            type: 'Feature',
            geometry: {{
              type: 'Point',
              coordinates: [parseFloat(s.lon), parseFloat(s.lat)]
            }},
            properties: {{
              id: s.slug,
              name_en: s.name_en,
              name_ka: s.name_ka,
              category: s.category,
              color: meta.color,
              emoji: meta.emoji,
              cat_label_en: meta.label_en,
              cat_label_ka: meta.label_ka,
              district: s.district,
              sub_district: s.sub_district || s.district,
              district_group: mapDistrictGroup(s.sub_district || s.district),
              address: s.address_en || s.address_ka,
              address_ka: s.address_ka,
              phone: s.phone,
              google_maps_url: s.google_maps_url || `https://www.google.com/maps/search/?api=1&query=${{parseFloat(s.lat).toFixed(5)}},${{parseFloat(s.lon).toFixed(5)}}`,
              website: s.website_or_social,
              description: s.description_en || s.description_ka,
              description_ka: s.description_ka,
              products: s.products_en || [],
              products_ka: s.products_ka || [],
              google_rating: (s.google_rating !== undefined && s.google_rating !== null) ? s.google_rating : cached.google_rating,
              google_review_count: (s.google_review_count !== undefined && s.google_review_count !== null) ? s.google_review_count : cached.google_review_count,
              source: s.verification_source || 'Supabase Database'
            }}
          }};
        }})
      }};
      initMarkersFromGeojson();
      render();
      console.log(`✅ Live Database Synced: ${{dbSpots.length}} spots loaded from Supabase.`);
    }}
  }} catch (e) {{
    console.warn("Could not sync live from Supabase, using bundled cache:", e);
  }}
}}

function updateAllMarkersPopups() {{
  markers.forEach(m => {{
    const wasOpen = m.isPopupOpen();
    m.bindPopup(buildPopupHtml(m.featureProps, currentLang, m.coords[0], m.coords[1]), {{ maxWidth: getPopupMaxWidth() }});
    m.setTooltipContent(buildTooltipHtml(m.featureProps, currentLang));
    if (wasOpen) m.openPopup();
  }});
}}

function buildSidebar(features, lang) {{
  const isKa = (lang === 'ka');
  const list = document.getElementById('farm-list');
  const noRes = document.getElementById('no-results');
  list.innerHTML = '';
  document.getElementById('stat-total').textContent = features.length;

  if (features.length === 0) {{
    noRes.style.display = 'block';
    return;
  }}
  noRes.style.display = 'none';

  features.forEach(f => {{
    const p = f.properties;
    const [lon, lat] = f.geometry.coordinates;
    const nameMain = isKa ? p.name_ka : p.name_en;
    const nameSec = isKa ? p.name_en : p.name_ka;
    const catLabel = isKa ? p.cat_label_ka : p.cat_label_en;
    const subName = isKa ? (p.sub_district || p.district) : (p.sub_district || p.district);
    const addr = isKa ? (p.address_ka || p.address) : p.address;
    const prodsList = isKa ? (p.products_ka || p.products) : p.products;
    const tags = (prodsList || []).slice(0, 4).map(t => `<span class="tag">${{t}}</span>`).join('');

    let distCardHtml = '';
    if (userCoords) {{
      const d = getDistanceKm(userCoords.lat, userCoords.lon, lat, lon);
      const times = calculateTravelTimes(d);
      const driveStr = formatMinutes(times.driveMinutes, lang);
      const walkStr = formatMinutes(times.walkMinutes, lang);
      const dUnit = (lang === 'ka' ? 'კმ' : 'km');
      distCardHtml = `
        <div class="fc-distance-bar">
          <span class="dist-badge dist-km">📏 ${{d.toFixed(1)}} ${{dUnit}}</span>
          <span class="dist-badge dist-drive">🚗 ${{driveStr}}</span>
          <span class="dist-badge dist-walk">🚶 ${{walkStr}}</span>
        </div>
      `;
    }}

    let waCardHtml = '';
    if (p.phone) {{
      const waUrl = getWhatsAppUrl(p.phone);
      waCardHtml = `<div class="fc-phone">📞 <a href="${{waUrl}}" target="_blank" rel="noopener noreferrer" onclick="event.stopPropagation();" title="WhatsApp">${{p.phone}}</a></div>`;
    }}

    let gmapsCardHtml = '';
    if (p.google_maps_url) {{
      gmapsCardHtml = `<div class="fc-gmaps"><a href="${{p.google_maps_url}}" target="_blank" rel="noopener" class="gmaps-link" onclick="event.stopPropagation();">${{I18N[lang].gmaps_btn}}</a></div>`;
    }}

    let ratingCardHtml = '';
    if (p.google_rating) {{
      const countStr = p.google_review_count ? `(${{p.google_review_count}})` : '';
      ratingCardHtml = `<div class="google-rating-badge">⭐ ${{p.google_rating}} ${{countStr}} <span class="google-verified-tag">Google Verified</span></div>`;
    }}

    const card = document.createElement('div');
    card.className = 'farm-card';
    card.dataset.slug = p.id;
    card.innerHTML = `
      <span class="fc-cat" style="background:${{p.color}}">${{p.emoji}} ${{catLabel}}</span>
      <div class="fc-name">${{nameMain}}</div>
      <div class="fc-name-sec">${{nameSec}}</div>
      ${{ratingCardHtml}}
      <div class="fc-loc">📍 <strong>${{subName}}</strong> • ${{addr.split(',')[0]}}</div>
      <div class="fc-tags">${{tags}}</div>
      ${{distCardHtml}}
      ${{waCardHtml}}
      ${{gmapsCardHtml}}
    `;

    card.addEventListener('click', () => {{
      document.querySelectorAll('.farm-card').forEach(c => c.classList.remove('selected'));
      card.classList.add('selected');
      map.flyTo([lat, lon], 16, {{ animate: true, duration: 0.8 }});
      const m = markers.find(mk => mk.featureProps && mk.featureProps.id === p.id);
      if (m) m.openPopup();
      if (window.innerWidth <= 768) {{
        toggleMobileView();
      }}
    }});

    list.appendChild(card);
  }});
}}

function populateDistrictSelect(lang) {{
  const isKa = (lang === 'ka');
  const sel = document.getElementById('district-select');
  sel.innerHTML = '';
  DISTRICT_GROUPS.forEach(dg => {{
    const opt = document.createElement('option');
    opt.value = dg.id;
    opt.textContent = isKa ? dg.label_ka : dg.label_en;
    if (dg.id === currentDistrict) opt.selected = true;
    sel.appendChild(opt);
  }});
}}

function render() {{
  const query = currentSearch.toLowerCase().trim();

  let filtered = GEOJSON.features.filter(f => {{
    const p = f.properties;
    const [lon, lat] = f.geometry.coordinates;

    // Category filter
    if (currentCategory !== 'all' && p.category !== currentCategory) return false;

    // District filter
    if (currentDistrict !== 'all') {{
      const dGroup = p.district_group || 'all';
      if (dGroup !== currentDistrict) return false;
    }}

    // Text search filter
    if (query) {{
      const haystack = [
        p.name_en, p.name_ka,
        p.sub_district, p.district,
        p.address, p.address_ka,
        p.description, p.description_ka,
        (p.products || []).join(' '),
        (p.products_ka || []).join(' ')
      ].join(' ').toLowerCase();
      if (!haystack.includes(query)) return false;
    }}

    // Radius filter (if Near Me active)
    if (isNearMeActive && userCoords && currentRadius !== 'all') {{
      const d = getDistanceKm(userCoords.lat, userCoords.lon, lat, lon);
      if (d > currentRadius) return false;
    }}

    return true;
  }});

  // Sort by distance if Near Me active
  if (isNearMeActive && userCoords) {{
    filtered.sort((a, b) => {{
      const dA = getDistanceKm(userCoords.lat, userCoords.lon, a.geometry.coordinates[1], a.geometry.coordinates[0]);
      const dB = getDistanceKm(userCoords.lat, userCoords.lon, b.geometry.coordinates[1], b.geometry.coordinates[0]);
      return dA - dB;
    }});
  }}

  // Update map markers visibility
  const visibleCoords = new Set(filtered.map(f => `${{f.geometry.coordinates[1]}},${{f.geometry.coordinates[0]}}`));
  markers.forEach(m => {{
    const key = `${{m.coords[0]}},${{m.coords[1]}}`;
    if (visibleCoords.has(key)) {{
      if (!map.hasLayer(m)) m.addTo(map);
    }} else {{
      if (map.hasLayer(m)) map.removeLayer(m);
    }}
  }});

  buildSidebar(filtered, currentLang);
}}

function onSearchInput() {{
  currentSearch = document.getElementById('search-input').value;
  render();
}}

function onDistrictChange() {{
  currentDistrict = document.getElementById('district-select').value;
  render();
}}

function setCategory(cat) {{
  currentCategory = cat;
  document.querySelectorAll('.cat-pill').forEach(btn => {{
    btn.classList.toggle('active', btn.dataset.cat === cat);
  }});
  render();
}}

function toggleLang() {{
  currentLang = (currentLang === 'ka' ? 'en' : 'ka');
  const t = I18N[currentLang];

  document.getElementById('lang-btn').textContent = (currentLang === 'ka' ? 'English' : 'ქართული');
  document.getElementById('brand-badge').textContent = t.brand_badge;
  document.getElementById('header-sub').textContent = t.header_sub;
  document.getElementById('nav-map-btn').textContent = t.nav_map;
  document.getElementById('nav-about-btn').textContent = t.nav_about;
  document.getElementById('footer-copy').textContent = t.footer_copy;
  document.getElementById('footer-districts').textContent = t.footer_districts;
  document.getElementById('footer-verified').textContent = t.footer_verified;
  document.getElementById('footer-about-btn').textContent = t.footer_about;
  document.getElementById('modal-title').textContent = t.modal_title;
  document.getElementById('modal-desc').textContent = t.modal_desc;
  document.getElementById('modal-btn').textContent = t.modal_btn;
  document.getElementById('stat-label').textContent = t.stat_label;
  document.getElementById('search-input').placeholder = t.search_placeholder;
  document.getElementById('near-me-btn').textContent = t.near_me;
  document.getElementById('nms-text').textContent = t.loc_found;
  document.getElementById('radius-label').textContent = t.radius_label;
  document.querySelector('.nms-reset').textContent = t.reset_filter;
  document.getElementById('no-results').textContent = t.no_results;

  document.querySelectorAll('.cat-pill').forEach(btn => {{
    const cat = btn.dataset.cat;
    if (cat === 'all') btn.textContent = t.all_cats;
    else if (t[cat]) btn.textContent = t[cat];
  }});

  const mobBtn = document.getElementById('mobile-toggle');
  if (mobBtn) mobBtn.textContent = mobileSidebarActive ? t.toggle_map : t.toggle_list;

  populateDistrictSelect(currentLang);
  updateLayerLabels();
  updateAllMarkersPopups();
  render();
}}

let mobileSidebarActive = false;
function toggleMobileView() {{
  mobileSidebarActive = !mobileSidebarActive;
  const sb = document.getElementById('sidebar');
  const btn = document.getElementById('mobile-toggle');
  sb.classList.toggle('mobile-active', mobileSidebarActive);
  btn.textContent = mobileSidebarActive ? I18N[currentLang].toggle_map : I18N[currentLang].toggle_list;
}}

// Initialize
populateDistrictSelect(currentLang);
render();
syncFromSupabase();
</script>
</body>
</html>
"""

def main():
    print(f"Loading verified Tbilisi dairy spots from {DATA_PATH}...")
    with open(DATA_PATH, "r", encoding="utf-8") as f:
        spots = json.load(f)

    features = []
    for s in spots:
        cat = s.get("category", "fresh_milk")
        meta = CAT_META.get(cat, CAT_META["fresh_milk"])
        d_group = map_district_group(s.get("sub_district") or s.get("district"))
        
        feature = {
            "type": "Feature",
            "geometry": {
                "type": "Point",
                "coordinates": [float(s["lon"]), float(s["lat"])]
            },
            "properties": {
                "id": s["id"],
                "name_en": s["name_en"],
                "name_ka": s["name_ka"],
                "category": cat,
                "color": meta["color"],
                "emoji": meta["emoji"],
                "cat_label_en": meta["label_en"],
                "cat_label_ka": meta["label_ka"],
                "district": s.get("district", "Tbilisi"),
                "sub_district": s.get("sub_district", s.get("district", "Tbilisi")),
                "district_group": d_group,
                "address": s.get("address", ""),
                "address_ka": s.get("address_ka", s.get("address", "")),
                "phone": s.get("phone", ""),
                "google_maps_url": s.get("google_maps_url", f"https://www.google.com/maps/search/?api=1&query={s['lat']:.5f},{s['lon']:.5f}"),
                "website": s.get("website_or_social", ""),
                "description": s.get("description", ""),
                "description_ka": s.get("description_ka", s.get("description", "")),
                "products": s.get("products", []),
                "products_ka": s.get("products_ka", s.get("products", [])),
                "google_rating": s.get("google_rating"),
                "google_review_count": s.get("google_review_count"),
                "source": s.get("verification_source", "Verified Registry")
            }
        }
        features.append(feature)

    print(f"Generated {len(features)} GeoJSON features for Tbilisi.")
    html_content = render_html(features)

    # Save to tbilisi_dairy_map.html
    with open(OUTPUT_PATH, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"✅ Generated {OUTPUT_PATH}")

    # Save to index.html as current live app
    with open(INDEX_PATH, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"✅ Updated {INDEX_PATH}")

    # Sync root index.html for GitHub Pages root serving
    with open(ROOT_INDEX_PATH, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"✅ Updated {ROOT_INDEX_PATH}")

if __name__ == "__main__":
    main()
