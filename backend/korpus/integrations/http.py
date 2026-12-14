"""Tashqi xizmatlar uchun kichik HTTP qatlami.

Faqat standart kutubxona ishlatiladi: yangi bogʻliqlik qoʻshmaydi va sinovlarda
``fetch_json`` funksiyasini monkeypatch qilish oson.
"""
import json
import time
import urllib.error
import urllib.request
from urllib.parse import urlencode

DEFAULT_USER_AGENT = (
    'TurkiyMerosBot/1.0 (+https://turkiymeros.uz; ilmiy korpus sinxronizatsiyasi)'
)


class IntegrationError(RuntimeError):
    """Tashqi manbadan maʼlumot olishda yuz bergan xatolik."""


class RateLimiter:
    """Soʻrovlar orasidagi minimal intervalni saqlaydi (manbani hurmat qilish)."""

    def __init__(self, min_interval=1.0, clock=time.monotonic, sleep=time.sleep):
        self.min_interval = max(0.0, float(min_interval))
        self._clock = clock
        self._sleep = sleep
        self._last = None

    def wait(self):
        if self.min_interval <= 0:
            return 0.0
        now = self._clock()
        delay = 0.0
        if self._last is not None:
            delay = max(0.0, self.min_interval - (now - self._last))
            if delay:
                self._sleep(delay)
        self._last = self._clock()
        return delay


def fetch_json(url, params=None, timeout=15, retries=2, headers=None, rate_limiter=None):
    """URL dan JSON oladi; vaqtinchalik xatoliklarda qayta urinadi.

    ``params`` berilsa URL ga qoʻshiladi. 4xx xatoliklar qayta urinilmaydi,
    5xx va tarmoq xatoliklari ``retries`` marta takrorlanadi.
    """
    if params:
        separator = '&' if '?' in url else '?'
        url = f'{url}{separator}{urlencode(params)}'

    request_headers = {'Accept': 'application/json', 'User-Agent': DEFAULT_USER_AGENT}
    if headers:
        request_headers.update(headers)

    last_error = None
    for attempt in range(retries + 1):
        if rate_limiter is not None:
            rate_limiter.wait()
        request = urllib.request.Request(url, headers=request_headers)
        try:
            with urllib.request.urlopen(request, timeout=timeout) as response:
                charset = response.headers.get_content_charset() or 'utf-8'
                payload = response.read().decode(charset, errors='replace')
            return json.loads(payload)
        except urllib.error.HTTPError as exc:
            last_error = exc
            if 400 <= exc.code < 500:
                raise IntegrationError(f'{url} — HTTP {exc.code}: {exc.reason}') from exc
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
            last_error = exc
        if attempt < retries:
            time.sleep(min(2 ** attempt, 5))
    raise IntegrationError(f'{url} — manbaga ulanib boʻlmadi: {last_error}')
