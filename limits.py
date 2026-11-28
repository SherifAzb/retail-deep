"""Usage limits so one visitor (or a bot) cannot burn the Gemini quota.

Three layers, all in memory (per server process):
  - global per-minute cap      RD_GLOBAL_PER_MIN   (default 30)
  - global daily cap           RD_DAILY_CAP        (default 2000)
  - per-visitor hourly cap     RD_CLIENT_PER_HOUR  (default 40)
A "call" is one Gemini request: a chat message, a voice transcription, or a photo match.
The Limiter class is plain Python (testable); allow() is the thin Streamlit wrapper.
"""
import hashlib
import os
import threading
import time
from collections import defaultdict, deque


class Limiter:
    def __init__(self, per_min=30, per_day=2000, per_client_hour=40, clock=time.time):
        self.per_min, self.per_day, self.per_client_hour, self.clock = per_min, per_day, per_client_hour, clock
        self._lock = threading.Lock()
        self._minute = deque()
        self._day_key, self._day_count = None, 0
        self._clients = defaultdict(deque)

    def allow(self, client, cost=1):
        """Returns (True, '') and records the call, or (False, reason) with reason in {'busy', 'client', 'day'}."""
        now = self.clock()
        with self._lock:
            while self._minute and now - self._minute[0] > 60:
                self._minute.popleft()
            day = time.strftime('%Y-%m-%d', time.localtime(now))
            if day != self._day_key:
                self._day_key, self._day_count = day, 0
            q = self._clients[client]
            while q and now - q[0] > 3600:
                q.popleft()
            if self._day_count + cost > self.per_day:
                return False, 'day'
            if len(self._minute) + cost > self.per_min:
                return False, 'busy'
            if len(q) + cost > self.per_client_hour:
                return False, 'client'
            for _ in range(cost):
                self._minute.append(now)
                q.append(now)
            self._day_count += cost
            if len(self._clients) > 5000:  # forget visitors with an empty window
                for k in [k for k, v in self._clients.items() if not v]:
                    del self._clients[k]
            return True, ''


MESSAGES = {
    'busy': 'الخدمة عليها ضغط دلوقتي. جرّب تاني بعد دقيقة.',
    'client': 'وصلت للحد الأقصى من الطلبات في الساعة. جرّب تاني بعد شوية.',
    'day': 'الخدمة وصلت للحد اليومي. جرّب بكرة.',
}


def _env_int(name, default):
    try:
        return int(os.environ.get(name, default))
    except ValueError:
        return default


def _limiter():
    import streamlit as st

    @st.cache_resource
    def make():
        return Limiter(_env_int('RD_GLOBAL_PER_MIN', 30), _env_int('RD_DAILY_CAP', 2000), _env_int('RD_CLIENT_PER_HOUR', 40))
    return make()


def client_id():
    """Hashed IP behind the proxy when Streamlit exposes headers, else a random id per browser session."""
    import streamlit as st
    try:
        h = st.context.headers
        ip = (h.get('X-Forwarded-For') or '').split(',')[0].strip() or (h.get('X-Real-Ip') or '')
        if ip:
            return hashlib.sha256(ip.encode()).hexdigest()[:12]
    except Exception:
        pass
    return st.session_state.setdefault('_cid', os.urandom(4).hex())


def allow(cost=1):
    """(ok, message_in_arabic). Call before every Gemini request."""
    ok, why = _limiter().allow(client_id(), cost)
    return ok, MESSAGES.get(why, '')
