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
import sys 
import os 
import machine 

from mpyprof.log import Debug
from app_ver import AppVersion


def get_info(): 
    platform = sys.platform 
    uname = os.uname()

    info = { 
        'platform': platform, 
        'machine': uname.machine, 
        'sysname': uname.sysname, 
        'version': uname.version, 
        'unique_id': machine.unique_id().hex(), 
    } 

    # Normalize to a friendly name 
    if 'esp32' in platform:
        machine_upper = uname.machine.upper()
        if "ESP32C3" in machine_upper or "ESP32-C3" in machine_upper:
            info['mcu'] = 'ESP32-C3'
        elif "ESP32C6" in machine_upper or "ESP32-C6" in machine_upper: 
            info['mcu'] = 'ESP32-C6'
        else: 
            info['mcu'] = 'ESP32 family'

        try: 
            import esp32 
            info['flash_size'] = esp32.flash_size() 
        except Exception: 
            pass 

    elif 'nrf' in platform: 
        info['mcu'] = 'nRF52840' 

    elif platform == 'rp2':
        machine_upper = uname.machine.upper()
        if "RP2350" in machine_upper:
            info['mcu'] = "RP2350"
        elif "RP2040" in machine_upper:
            info['mcu'] = "RP2040"
        else:
            info['mcu'] = "Unknown Pi Pico/Pico2"

    elif platform == 'stm32': 
        info['mcu'] = 'STM32' 

    else: 
        info['mcu'] = platform 

    # CPU freq if available 
    try: 
        info['freq_mhz'] = machine.freq() // 1_000_000 
    except Exception: 
        pass 

    return info 

 
def print_info():
    info = get_info()
    Debug.log(f'{__name__}: ============================================================================')
    Debug.log(f'{__name__}: App Firmware version: {AppVersion.get_firmware_version_string()}')
    Debug.log(f'{__name__}: machine: {info["machine"]}')
    Debug.log(f'{__name__}: platform: {info["platform"]}')
    Debug.log(f'{__name__}: MCU: {info["mcu"]}')
    # Debug.log(f'{__name__}: unique_id: {info["unique_id"] if "unique_id" in info and info["unique_id"] is not None else "---"}')
    Debug.log(f'{__name__}: freq_mhz: {info["freq_mhz"] if "freq_mhz" in info and info["freq_mhz"] is not None else "---"}')
    Debug.log(f'{__name__}: version: {info["version"]}')
    Debug.log(f'{__name__}: ============================================================================')

    # for k, v in get_info().items(): 
    #     Debug.log(f"{__name__}: {k}: {v}") 
 

 