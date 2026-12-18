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
import utime
from machine import Pin

from mpyprof.mpyprof import mpyProf
from mpyprof.log import Debug
from app_event import AppEvent


###############################################################################
class App(mpyProf):

    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, '_initialized'):  # Prevent re-initialization on subsequent calls
            super().__init__()
            self._initialized = True
            self._started = False
            self._class_name = type(self).__name__
            # self._led = Pin(25,Pin.OUT)     # Onboard blue LED on Pro Micro nRF52840

    @classmethod
    def get_instance(cls, *args, **kwargs):
        return cls(*args, **kwargs)
    

    async def _timer_1hz(self):
        """ generate timer event: 1Hz """
        while True:
            await asyncio.sleep(1)  # wait for 1 second
            await self.post_event(AppEvent.Timer1Hz)


    # async def start(self, app_context):
    async def start(self, app_context, profiler = None):
        """ app task """
        if self._started:
            Debug.log(f'{self._class_name}: already started')
            return

        self._started = True
        self._profiler = profiler

        Debug.log(f'{self._class_name}: start() ...')
        self._app_context = app_context
        self._handlers = {
            AppEvent.Timer1Hz: self._handler_timer1hz,
        }

        self.timer_task = asyncio.create_task(self._timer_1hz())
        await super().message_loop_forever()


    ###############################################################################
    async def _handler_timer1hz(self, msg):
        """ Timer 1Hz handler """
        Debug.log(f'{self._class_name}: handler_timer1hz')

        await self._app_context.gui.post_event(event=AppEvent.Timer1Hz)
        # self._led.value(not self._led.value())
