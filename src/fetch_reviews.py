#!/usr/bin/env python3
"""Refresh src/data/reviews.json from the official Yelp Fusion and Google Places APIs.

Env vars (set as GitHub Actions secrets):
  YELP_API_KEY           Yelp Fusion API key
  YELP_BUSINESS_ID       defaults to phoenix-heating-and-air-ceres
  GOOGLE_PLACES_API_KEY  Google Places API (New) key
  GOOGLE_PLACE_ID        the business's Google Place ID
Any source without credentials keeps its last saved values, so the build never breaks.
"""
import json, os, urllib.request, datetime
from pathlib import Path

PATH = Path(__file__).resolve().parent / 'data' / 'reviews.json'
data = json.loads(PATH.read_text())
today = datetime.date.today().isoformat()

def get(url, headers):
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.loads(r.read())

yk, yid = os.environ.get('YELP_API_KEY'), os.environ.get('YELP_BUSINESS_ID', 'phoenix-heating-and-air-ceres')
if yk:
    try:
        h = {'Authorization': f'Bearer {yk}', 'Accept': 'application/json'}
        b = get(f'https://api.yelp.com/v3/businesses/{yid}', h)
        rv = get(f'https://api.yelp.com/v3/businesses/{yid}/reviews?limit=3&sort_by=newest', h)
        data['yelp'].update(rating=b.get('rating'), count=b.get('review_count'), url=b.get('url', data['yelp']['url']).split('?')[0], updated=today,
            reviews=[{'author': (r['user'].get('name') or 'Yelp user'), 'rating': r['rating'], 'date': r['time_created'][:10],
                      'text': r['text'], 'url': r['url'].split('?')[0]} for r in rv.get('reviews', [])])
        print('Yelp updated')
    except Exception as ex:
        print('Yelp fetch failed, keeping saved data:', ex)

gk, gid = os.environ.get('GOOGLE_PLACES_API_KEY'), os.environ.get('GOOGLE_PLACE_ID')
if gk and gid:
    try:
        p = get(f'https://places.googleapis.com/v1/places/{gid}', {'X-Goog-Api-Key': gk,
                'X-Goog-FieldMask': 'rating,userRatingCount,googleMapsUri,reviews'})
        data['google'].update(rating=p.get('rating'), count=p.get('userRatingCount'), url=p.get('googleMapsUri'), updated=today,
            reviews=[{'author': r.get('authorAttribution', {}).get('displayName', 'Google user'), 'rating': r.get('rating'),
                      'date': (r.get('publishTime') or '')[:10], 'text': (r.get('text') or {}).get('text', ''),
                      'url': r.get('authorAttribution', {}).get('uri', p.get('googleMapsUri'))} for r in p.get('reviews', [])[:3]])
        print('Google updated')
    except Exception as ex:
        print('Google fetch failed, keeping saved data:', ex)

PATH.write_text(json.dumps(data, indent=2) + '\n')
