# Copyright 2026 teamprof.net@gmail.com
#
# Permission is hereby granted, free of charge, to any person obtaining a copy of this
# software and associated documentation files (the "Software"), to deal in the Software
# without restriction, including without limitation the rights to use, copy, modify,
# merge, publish, distribute, sublicense, and/or sell copies of the Software, and to
# permit persons to whom the Software is furnished to do so, subject to the following
# conditions:
#
# The above copyright notice and this permission notice shall be included in all
# copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED,
# INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A
# PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT
# HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION
# OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE
# SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.
import uasyncio as asyncio
import time

from mpyprof.log import Debug


class IdleProfiler:
    def __init__(self, report_interval_ms=1000):
        self.interval_ms = report_interval_ms
        self.idle_count = 0
        self.baseline_per_ms = 0
        self.load = 0
        self._running = False

    async def calibrate(self, duration_ms=200):
        """Measure max idle loop speed before starting heavy tasks"""
        self.idle_count = 0
        t0 = time.ticks_ms()
        while time.ticks_diff(time.ticks_ms(), t0) < duration_ms:
            self.idle_count += 1
            await asyncio.sleep_ms(0)
        elapsed = time.ticks_diff(time.ticks_ms(), t0)
        self.baseline_per_ms = self.idle_count / elapsed if elapsed > 0 else 1

    async def _idle_worker(self):
        """Consumes leftover scheduler cycles whenever other tasks sleep"""
        while self._running:
            self.idle_count += 1
            await asyncio.sleep_ms(0)

    async def _reporter(self):
        last_ms = time.ticks_ms()
        self.idle_count = 0

        while self._running:
            await asyncio.sleep_ms(self.interval_ms)

            now_ms = time.ticks_ms()
            elapsed_ms = time.ticks_diff(now_ms, last_ms)
            last_ms = now_ms

            expected_idle = self.baseline_per_ms * elapsed_ms
            if expected_idle > 0:
                idle_pct = min(100, int((self.idle_count * 100) / expected_idle))
                self.load = max(0, 100 - idle_pct)
            else:
                self.load = 0

            self.idle_count = 0

            bar_len = self.load // 5
            bar = "#" * bar_len + "-" * (20 - bar_len)
            warn = " <-- heavy load" if self.load > 70 else ""
            Debug.log(f"[CPU] {self.load:3}% [{bar}] idle_pct={idle_pct}%{warn}")

    async def start(self):
        await self.calibrate()
        self._running = True
        asyncio.create_task(self._idle_worker())
        asyncio.create_task(self._reporter())