import math
import time
from collections import deque
from collections.abc import Callable, Hashable
from threading import Lock


class RateLimiter:
    """Kayan pencereli istek sınırı: her anahtar, son `window_seconds` içinde en fazla `limit` istek yapar.

    Sayaçlar süreç belleğindedir. Uygulama tek süreçle çalıştığı için yeterlidir; yeniden başlatılınca
    sıfırlanır. Birden fazla süreç ya da sunucuya geçilirse ortak bir depo (ör. Redis) gerekir.
    """

    def __init__(
        self, *, limit: int, window_seconds: float, clock: Callable[[], float] = time.monotonic
    ) -> None:
        self._limit = limit
        self._window = window_seconds
        self._clock = clock
        self._hits: dict[Hashable, deque[float]] = {}
        self._lock = Lock()  # uç noktalar thread havuzunda aynı anda çalışabilir

    def hit(self, key: Hashable) -> int | None:
        """İsteği sayar. İzin varsa `None`, sınır aşıldıysa beklenmesi gereken saniyeyi döner.

        Reddedilen istek sayılmaz; ısrarla deneyen kullanıcının bekleme süresi uzamaz.
        """
        with self._lock:
            now = self._clock()
            self._forget_expired(now)
            hits = self._hits.setdefault(key, deque())
            if len(hits) >= self._limit:
                return max(1, math.ceil(hits[0] + self._window - now))
            hits.append(now)
            return None

    def reset(self, key: Hashable) -> None:
        """Anahtarın sayacını sıfırlar."""
        with self._lock:
            self._hits.pop(key, None)

    def _forget_expired(self, now: float) -> None:
        """Süresi geçen istekleri ve boşalan anahtarları siler; bellek kullanıcı sayısıyla sürekli büyümez."""
        for key in list(self._hits):
            hits = self._hits[key]
            while hits and hits[0] <= now - self._window:
                hits.popleft()
            if not hits:
                del self._hits[key]
