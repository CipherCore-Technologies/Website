# test_urls.py
from app import app

with app.test_request_context():
    for rule in app.url_map.iter_rules():
        if rule.endpoint == 'static':
            continue
        try:
            url = app.url_for(rule.endpoint, **{
                k: 1 for k in rule.arguments
            })
            print(f"OK   {rule.endpoint:30s} → {url}")
        except Exception as e:
            print(f"FAIL {rule.endpoint:30s} → {e}")