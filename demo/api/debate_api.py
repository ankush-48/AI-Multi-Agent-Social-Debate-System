import json
import os
import time
import threading
from http.server import BaseHTTPRequestHandler
import debate

hits = {}
lock = threading.Lock()


def allowed(ip, cost):
    now = time.monotonic()
    with lock:
        for key in list(hits):
            if now - hits[key][0] >= 600:
                del hits[key]
        start, used = hits.get(ip, (now, 0))
        if used + cost > 12 or sum(v[1] for v in hits.values()) + cost > 90:
            return False
        hits[ip] = (start, used + cost)
        return True


class handler(BaseHTTPRequestHandler):
    def send(self, status, data):
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())

    def do_GET(self):
        self.send(200, dict(configured=bool(os.getenv('GROQ_API_KEY'))))

    def do_POST(self):
        try:
            size = int(self.headers.get('Content-Length', 0))
            if not 0 < size <= 4096 or self.headers.get_content_type() != 'application/json':
                raise ValueError()
            data = json.loads(self.rfile.read(size))
            topic = data['topic'].strip()
            keywords = data.get('keywords', '').strip()
            rounds = data.get('rounds', 1)
            if not 1 <= len(topic) <= 300 or len(keywords) > 80 or type(rounds) != int or rounds not in (1,2,3):
                raise ValueError()
        except (ValueError, TypeError, AttributeError, KeyError):
            return self.send(400, dict(error='Check the motion, keywords and rounds.'))
        preview = data.get('preview') is True
        if not allowed(self.headers.get('x-real-ip', 'shared'), 1 if preview else rounds * 3):
            return self.send(429, dict(error='Usage limit reached. Try again in ten minutes.'))
        try:
            from phase1_router import route_post_to_bots
            if preview:
                result = dict(topic=topic, ranking=route_post_to_bots(topic, -2),
                              sources=debate.research(keywords) if keywords else [], turns=[], mode='Research preview')
            elif not os.getenv('GROQ_API_KEY'):
                return self.send(503, dict(error='Groq is not configured yet. Try Preview research.'))
            else:
                result = debate.live(topic, rounds, keywords)
            self.send(200, result)
        except Exception as exc:
            print('Debate error', type(exc).__name__, getattr(exc, 'code', None))
            self.send(502, dict(error='Service unavailable. Retry with fewer rounds or without search keywords.'))
