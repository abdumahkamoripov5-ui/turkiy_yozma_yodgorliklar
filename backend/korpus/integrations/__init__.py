"""Tashqi lugʻat va korpus manbalari bilan integratsiya.

Har bir modul bitta manbaga javob beradi (masalan :mod:`korpus.integrations.tdk`).
Umumiy HTTP, xatolik va cheklov qatlami :mod:`korpus.integrations.http` da.
"""
from .http import IntegrationError, RateLimiter, fetch_json  # noqa: F401
