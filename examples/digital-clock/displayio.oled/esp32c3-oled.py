# SPDX-FileCopyrightText: 2026 Mike Doerr
# SPDX-License-Identifier: MIT
# Digital Clock (for ESP32-C3 with 0.42" OLED)

import os
import time
import rtc
import board
import digitalio

import wifi
import socketpool
import adafruit_ntp
import adafruit_requests

import tzinfo
import gc

###################

# define some global constants
from micropython import const
Scale = const(1)
H = const(40)
W = const(72)

# blue LED on IO8
LED_PIN = board.IO8
LED = digitalio.DigitalInOut(LED_PIN)
LED.switch_to_output(True)

###################

# Wifi details are in settings.toml file
WLAN_SSID = os.getenv('CIRCUITPY_WIFI_SSID')
WLAN_PASS = os.getenv('CIRCUITPY_WIFI_PASSWORD')

print("My MAC addr:", [hex(i) for i in wifi.radio.mac_address])
print("Connecting to %s"%WLAN_SSID)

try:
    wifi.radio.connect(WLAN_SSID, WLAN_PASS)
    pool = socketpool.SocketPool(wifi.radio)

    print("Connected to %s!"%WLAN_SSID)
    print("My IP address: ", wifi.radio.ipv4_address)

    ntp = adafruit_ntp.NTP(pool, server="de.pool.ntp.org", tz_offset=0)
    dtm = ntp.datetime
except:
    dtm = time.struct_time( (2026, 3, 14,   22, 44, 0,    5, 0, 0) )

###################

POSIX_TZ = os.getenv('POSIX_TZ')
if not POSIX_TZ:
    # Default is Central Europe
    POSIX_TZ = "CET-1CEST,M3.5.0,M10.5.0/3"
# initialize TZinfo cache
our_tz = tzinfo.TZInfo(POSIX_TZ)
print(POSIX_TZ)

print(dtm)
rtc.RTC().datetime = dtm

###################

import displayio
import terminalio
from adafruit_display_text import label

# use builtin DISPLAY and module displayio
# for drawing two lines of text to the OLED display
display = board.DISPLAY
grp = displayio.Group()
display.root_group = grp

# Add text labels
time_label = label.Label(terminalio.FONT, text="Time", color=0xFFFFFF, x=4, y=12)
date_label = label.Label(terminalio.FONT, text="Date", color=0xFFFFFF, x=10, y=26)

grp.append(time_label)
grp.append(date_label)

###################

weekdays = ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"]

last_min = -1
last_sec = -1
last_utc = -1

# Main loop
while True:
    utc = time.time()
    if utc != last_utc:
        last_utc = utc
        lt = our_tz.utc_to_local(utc)
        hour   = lt.tm_hour
        minute = lt.tm_min
        second = lt.tm_sec

    if last_min != minute:
        last_min = minute
        
        date_str = f"{lt.tm_year:4}-{lt.tm_mon:02}-{lt.tm_mday:02}"
        date_label.text = date_str
        wday = weekdays[lt.tm_wday] + " "
        print(gc.mem_free())

    if last_sec != second:
        last_sec = second
        # blink the blue LED with 2Hz
        LED.value = second & 1

        time_str = f"{hour:2}:{minute:02}:{second:02}"
        time_label.text = wday + time_str
        #print(time_str)
        #print(date_str)
        
    time.sleep(0.1)

