# ba_meta require api 9
"""MarshMello_V8_Beta2 - Nexora Camera for BombSquad 1.7.37 and newer (API 9), tuned for 1.8.4.

1.8.x is still API 9, so the ba_meta line does not change. This build fixes
the things that changed under it: babase.print_exception was removed (errors
now go to the normal logging system), the UI scale is read with
babase.get_ui_scale(), and the window is shrunk to fit the virtual safe area
(small UI is now 1300x600, so the old fixed scale cut the window off on phones).
If something can not be installed, a red message tells you which part.

V8 BETA2 - Anti-theft send filter: the mod never sends 1 or 2, anything that
contains "gift", or the sell command (s / sell), for others or by itself.
What I type myself is not filtered.

V8 BETA1 - Bslife Party joins by itself again: an invite of your chosen Leader is
joined after 5 s while "Auto join" is ticked (on by default). A cancel line, a
Join you press yourself, a new Leader or unticking the box stops it.

MARSHMELLO (stage 1): the in-game pause menu now has a "Marshmello" button.
It opens the Marshmello main window, which holds two "folders" (big buttons):
  * Camera        - opens the Camera window exactly as before.
  * Relay network - opens the Relay window (switch + whitelist + status;
                    later stages add the sending and receiving).
The chat command /mc (any letter case) still opens the Camera window
directly, without going through the main window.

RELAY (stage 2): the Relay window now holds the Relay On switch, the
whitelist (add a player from the server, tap a name twice to remove it), a
status block and a Test button. Under it lies the Relay core: the encryption
and message formats ported from the API 7 main mod, and the API 9 helpers that
find the players, "me" and the sender of a chat line. Nothing is sent or read
yet (no chat command, no receiving).

RELAY (stage 3): the typed command /Marsh <target> <sender> <code> (any
letter case, server numbers) asks the player <sender> to send "%<code>
<client id of the target>" in the chat for you. It is never sent to the chat as typed. The
request is encrypted (same format as the API 7 main mod) and goes through the
ORIGINAL chat function. Every new chat line is also given to a Relay handler
(the scanner of Auto cm): a valid request for me is done only if Relay is On,
the asker is on my whitelist and the code is in the allowed-codes table
(config 'Marsh Relay Codes', see DEFAULT_RELAY_CODES); then an encrypted reply
(@ok / @no) goes back. Nothing about other players' Relay traffic is shown on
the screen. The Relay window has a Log tab with the last 10 relay events.

RELAY (stage 4): limits and automatic mode. The mod follows the chat: a line
"Sender: /sh 3" starts a limit (seconds from the codes table) for that sender;
my own codes (typed, or sent by the mod) start mine. /Marsh <target> <code>
(2 words) sends the code myself when I am free; when I am limited it asks the
friends of my whitelist one by one (first free one in list order; @no or 15 s
of silence moves on to the next; nobody left = nothing shown). A friend asked
for a code while HE is limited answers @no. The Relay window has a Codes tab
(add / change seconds / remove, 1-3600 s). The Log keeps the last 30 events.

MARSHMELLO AUTO-COUNTER (stage 2): when another player uses a code on ME
("Sender: %fr 154", 154 = my client id or my server number) and "Auto-Counter
On" (Relay window) is ticked, I answer with the paired code (default fr -> u,
config 'Marsh Counter Pairs'). Free on the reply code: I send it myself and
start my own limit. Limited: my friends are asked through the Relay (the first
free one sends "%u <my client id>" for me). The same sender and code is
answered at most once per the code's limit time. Every decision goes to the
Log only; nothing about other players is written on the screen.

MARSHMELLO FILTER (stage 3): the words that the ENCRYPTED text must not
contain are now a list saved in the config ('Marsh Relay Filter Words'), seeded
once with the five starter words (marker 'Marsh Relay Filter Seeded'). Words
are lower case, at least 3 letters, no duplicates, at most 200. The Relay window
has a Filter tab: add several words at once (space, comma or new line), tap a
word twice to remove it, Reset (tap twice) returns to the starter list. After 20
failed tries the last text is used and only the log is told.

MARSHMELLO MY-LINE RELAY (stage 4): when MY OWN line is "%fr 154" or ".fr 154"
(prefix % or . required, code in the codes table, 1-4 digit client id of the
target) and I was ALREADY limited on that code before the line, the same code
is handed to my friends through the Relay (the job of /Marsh <target> <code>,
my line is NOT sent again). Free = nothing happens. One function,
my_line_observe, sees the line from the typed hook and from the chat scan; the
same (code, number) is handled once per 3 s, lines the mod sends itself are
ignored for 8 s, and every decision goes to the Log only.

MARSH V5 BETA1 - ~s1~ (group burst of the Nexora mod), EXECUTE ONLY: when a
~s1~ line that opens with the Relay Key names my client id, and Relay is On,
I wait 5.5 s and then send "%<code> <client id of the target>" 3 times, 0.5 s
apart, also when I am limited on the code. A cancel line of the same asker
stops it. This mod never writes a ~s1~ line.

MARSH V5 BETA2 - Puppet (third folder of Marshmello): pick a boss from the
players in the server. Silence: after 30 s without a chat line of mine a line
about the boss is sent. Join / Leave: the boss coming or going is announced
(at most one announcement per 30 s). Defense: somebody "fr"s the boss and the
boss sends "u" within 5 s: a mocking line, at most once per 90 s. One master
switch and one switch per mode.

The Camera window is the Maps menu: one button per map (Rampage, Doom
shroom, Zombie Land (Hokey)).

Clicking a map button first RESETS the camera and then puts it on that map's
position (and re-applies it a few times, so a very zoomed server camera can
not leave it on a wrong point).

A fixed credit label sits above the Reset / Back buttons.

Under each map there are two checkboxes:
  * Auto - while ticked, any player who writes "cm" as the first word in the
    chat (cm, Cm, /cm, .cM, %cm ... optionally followed by a space and
    anything) moves YOUR camera to that map. Only one Auto box can be on, and
    it is kept in memory only (every game start has it off).
  * Always on this server - the map is remembered for the server you are in
    (saved in the game config, by the server name). Every time you join that
    server again, the camera is locked on that map by itself. Only one map
    per server. Untick it to forget the server.

The camera is local to your own screen.

API 9 note: the engine functions (set_camera_manual / set_camera_position /
set_camera_target, get_chat_messages, ...) moved between modules in the new
API. This file looks each one up by name in babase, bascenev1, bauiv1 and
their underscore twins, so it does not depend on one exact module. If a
function can not be found, the window says so instead of failing silently.
"""

from __future__ import annotations

import base64
import functools
import hashlib
import hmac
import importlib
import json
import socket
import ssl
import struct
import urllib.parse
import urllib.request
import logging
import os
import re
import threading
import time
import unicodedata
import weakref
import traceback
import zlib
from collections import OrderedDict, deque
from typing import Any, Dict, List, Optional, Tuple

import babase
import bauiv1 as bui
import bascenev1 as bs
from bauiv1lib.popup import PopupMenuWindow

MSG_NOT_AVAILABLE = 'Camera is not available here'
MSG_NO_SERVER = 'Join a server to use "Always"'

# Ready-made camera positions: (button label, camera position, camera target).
MAP_CAMERAS = (
    ('Rampage', (0.46, 20.50, 22.00), (0.39, 5.97, -4.03)),
    ('Doom shroom', (0.62, 26.50, 29.00), (0.72, 3.15, -2.26)),
    ('Zombie Land (Hokey)', (-0.11, 24.50, 32.00), (-0.08, 2.84, 2.69)),
)

CHAT_SCAN_INTERVAL = 0.3    # seconds between two reads of the chat
CHAT_BATCH_MAX = 20         # more new lines than this = history, ignored
CM_DEBOUNCE = 1.0           # seconds: cm lines closer than this are ignored
CM_PREFIXES = ('%', '/', '.')

SERVER_WATCH_INTERVAL = 0.5  # seconds between two checks of the server
CONFIG_KEY = 'Nexora Camera Always'

_ENGINE_CALLS = ('set_camera_position', 'set_camera_target',
                 'set_camera_manual')


_reported: set = set()


def _report(text: str) -> None:
    """Log the current exception once per text. Never raises.
    (babase.print_exception was removed in 1.7.39: use logging.)"""
    try:
        if text in _reported:
            return
        _reported.add(text)
        logging.getLogger('ba.nexora_camera').exception(text)
    except Exception:
        try:
            traceback.print_exc()
        except Exception:
            pass


def _local_message(text: str, color: Optional[tuple] = None) -> None:
    try:
        if color is None:
            babase.screenmessage(text)
        else:
            babase.screenmessage(text, color=color)
    except Exception:
        pass


# ---------------------------------------------------------------------------
# Finding engine functions (API 9 moved them between modules)
# ---------------------------------------------------------------------------

_MODULE_NAMES = ('babase', 'bascenev1', 'bauiv1',
                 '_babase', '_bascenev1', '_bauiv1')
_modules_cache: Optional[list] = None
_call_cache: dict = {}


def _modules() -> list:
    global _modules_cache
    if _modules_cache is None:
        found = []
        for name in _MODULE_NAMES:
            try:
                found.append(importlib.import_module(name))
            except Exception:
                pass
        _modules_cache = found
    return _modules_cache


def _find_call(name: str) -> Optional[Any]:
    """The first callable called `name` in the known modules, or None."""
    fn = _call_cache.get(name)
    if fn is not None:
        return fn
    for mod in _modules():
        candidate = getattr(mod, name, None)
        if callable(candidate):
            _call_cache[name] = candidate
            return candidate
    return None


def _timer(delay: float, call: Any) -> None:
    """Run call once after delay seconds (app time)."""
    babase.apptimer(delay, call)


# ---------------------------------------------------------------------------
# Fixed credit label (encoded + verified; rebuilt if removed or edited)
# ---------------------------------------------------------------------------

_Q_K1 = (7, 19, 3, 11, 29, 5, 23, 41)
_Q_K2 = (101, 37, 211, 59, 149, 13, 77, 181)
_Q_A = (
    '731354f538ca6f961e3264f8',
    '7dee77d54b1f59b030ea77c4',
    '5f00199a5ec7648c731342e3',
    '70c573c0521d10d174c47fcd',
    '501155',
)
_Q_B = (
    'eNpLTc5LzMzJcVTIz8lJzc0o',
    'Lkr0VSjKd+PSLErMSHTSUMjM',
    'La1MdEvNCHFQsKpMUkhNSfQF',
    'ANc9EYY=',
)
_Q_H = (
    '01eaa961daa6002b',
    '34e7c2ecd82c7614',
    '9c06c6901dc768f7',
    'cc97fc528355c128',
)


def _q0() -> bytes:
    return bytes(((a * 31 + b) & 255) for a, b in zip(_Q_K1, _Q_K2))


def _q1(data: bytes, key: bytes) -> bytes:
    return bytes(x ^ key[i % len(key)] for i, x in enumerate(data))


def _q4(text: str) -> bool:
    return hashlib.sha256(text.encode('utf-8')).hexdigest() == ''.join(_Q_H)


def _q3() -> Optional[str]:
    """The verified credit text, or None if both stored copies are broken."""
    try:
        a = _q1(bytes.fromhex(''.join(_Q_A)), _q0()).decode('utf-8')
        if _q4(a):
            return a
    except Exception:
        pass
    try:
        b = zlib.decompress(base64.b64decode(''.join(_Q_B)))
        b = b.decode('utf-8')[::-1]
        if _q4(b):
            return b
    except Exception:
        pass
    return None


def _q5() -> bool:
    return _q3() is not None


MSG_MODIFIED = 'Modified build: camera disabled (credit was edited)'


# ---------------------------------------------------------------------------
# Camera logic
# ---------------------------------------------------------------------------

def engine_camera_available() -> bool:
    """True if the engine camera calls were found."""
    try:
        return all(_find_call(n) is not None for n in _ENGINE_CALLS)
    except Exception:
        return False


def _set_manual(value: bool) -> None:
    _find_call('set_camera_manual')(value)


def _set_target(tgt: Tuple[float, float, float]) -> None:
    _find_call('set_camera_target')(tgt[0], tgt[1], tgt[2])


def _set_position(pos: Tuple[float, float, float]) -> None:
    _find_call('set_camera_position')(pos[0], pos[1], pos[2])


def camera_available() -> bool:
    return engine_camera_available()


# Every lock gets a request number. A newer lock (a click, a cm, a join) or a
# Reset makes the pending steps of the older one do nothing.
_camera_request = 0

RESET_GAP = 0.1                              # reset -> position pause
REAPPLY_DELAYS = (0.05, 0.15, 0.4, 0.8)      # after the first apply
JOIN_WAIT = 1.5                              # let the scene load first
JOIN_DELAYS = (0.5, 2.0, 4.0, 7.0, 11.0)


def _lock_step(request: int, pos: Tuple[float, float, float],
               tgt: Tuple[float, float, float], reset: bool) -> bool:
    """One step: reset the camera, or put it on pos / tgt (target first)."""
    try:
        if request != _camera_request:
            return True  # a newer request is in charge: do nothing
        if reset:
            _set_manual(False)
        else:
            _set_manual(True)
            _set_target(tgt)
            _set_position(pos)
        return True
    except Exception:
        _report('Camera: error moving the camera')
        return False


def _later(delay: float, request: int, pos: Tuple[float, float, float],
           tgt: Tuple[float, float, float], reset: bool) -> None:
    _timer(delay, functools.partial(_lock_step, request, pos, tgt, reset))


def lock_camera(pos: Tuple[float, float, float],
                tgt: Tuple[float, float, float],
                wait: float = 0.0,
                delays: Tuple[float, ...] = REAPPLY_DELAYS) -> bool:
    """Reset the camera, then put it at pos / tgt (manual mode) and re-apply
    it a few times. wait = seconds before the reset. Returns True if started,
    False if not possible (never raises)."""
    global _camera_request
    try:
        if not engine_camera_available() or not _q5():
            return False
        _camera_request += 1
        request = _camera_request
        if wait <= 0.0:
            if not _lock_step(request, pos, tgt, True):
                return False
        else:
            _later(wait, request, pos, tgt, True)
        first = wait + RESET_GAP
        _later(first, request, pos, tgt, False)
        for delay in delays:
            _later(first + delay, request, pos, tgt, False)
        return True
    except Exception:
        _report('Camera: error setting the map camera')
        return False


def reset_camera() -> bool:
    """Back to the normal game camera. Cancels any pending lock."""
    global _camera_request
    try:
        if not engine_camera_available():
            return False
        _camera_request += 1
        _set_manual(False)
        return True
    except Exception:
        _report('Camera: error resetting the camera')
        return False


# ---------------------------------------------------------------------------
# Always on this server (saved per server name)
# ---------------------------------------------------------------------------

def current_server_key() -> Optional[str]:
    """The name of the server I am a client in, or None."""
    try:
        getter = _find_call('get_connection_to_host_info_2')
        if getter is not None:
            info = getter()
            name = getattr(info, 'name', None)
            if isinstance(name, str) and name.strip():
                return name.strip()
        older = _find_call('get_connection_to_host_info')
        if older is not None:
            info = older()
            if isinstance(info, dict):
                name = info.get('name')
                if isinstance(name, str) and name.strip():
                    return name.strip()
        return None
    except Exception:
        return None


def _load_always() -> dict:
    try:
        data = babase.app.config.get(CONFIG_KEY, {})
        return dict(data) if isinstance(data, dict) else {}
    except Exception:
        return {}


def get_always_label(server: Optional[str]) -> Optional[str]:
    """The map label saved for this server, or None."""
    if not server:
        return None
    label = _load_always().get(server)
    return label if isinstance(label, str) else None


def set_always_label(server: str, label: Optional[str]) -> bool:
    """Save (label) or forget (None) the map of this server."""
    try:
        data = _load_always()
        if label is None:
            data.pop(server, None)
        else:
            data[server] = label
        babase.app.config[CONFIG_KEY] = data
        babase.app.config.commit()
        return True
    except Exception:
        _report('Camera: error saving the Always choice')
        return False


def _map_by_label(label: Optional[str]) -> Optional[int]:
    for i, entry in enumerate(MAP_CAMERAS):
        if entry[0] == label:
            return i
    return None


_last_server: Optional[str] = None
_server_timer: Optional[Any] = None


def _on_joined(server: str) -> None:
    index = _map_by_label(get_always_label(server))
    if index is None:
        return
    name, pos, tgt = MAP_CAMERAS[index]
    if lock_camera(pos, tgt, wait=JOIN_WAIT, delays=JOIN_DELAYS):
        _local_message('Always on this server: ' + name)


def _server_tick() -> None:
    global _last_server
    try:
        key = current_server_key()
        if key == _last_server:
            return
        _last_server = key
        if key is not None:
            _on_joined(key)
    except Exception:
        _report('Camera: error watching the server')


def install_server_watch() -> None:
    global _server_timer
    if _server_timer is not None:
        return
    _server_timer = babase.AppTimer(SERVER_WATCH_INTERVAL, _server_tick,
                                    repeat=True)


# ---------------------------------------------------------------------------
# Auto mode: "cm" in the chat moves the camera to the ticked map
# ---------------------------------------------------------------------------

_auto_index: Optional[int] = None   # index in MAP_CAMERAS, None = off
_last_apply = 0.0
_chat_seen: Optional[list] = None
_scan_timer: Optional[Any] = None


def is_cm_trigger(text: Any) -> bool:
    """True if the first word of the text is cm (any letter case, one optional
    leading %, / or .), alone or followed by whitespace and anything."""
    try:
        words = str(text).split()
        if not words:
            return False
        word = words[0]
        if word[:1] in CM_PREFIXES:
            word = word[1:]
        return word.lower() == 'cm'
    except Exception:
        return False


def get_auto_index() -> Optional[int]:
    return _auto_index


def set_auto_index(index: Optional[int]) -> None:
    """Turn Auto mode on for a map (index) or off (None). Never raises."""
    global _auto_index
    try:
        if index is not None and not _q5():
            _local_message(MSG_MODIFIED, color=(1.0, 0.3, 0.2))
            return
        _auto_index = index
        if index is None:
            _local_message('Auto mode off')
        else:
            _local_message('Auto mode set: ' + MAP_CAMERAS[index][0])
    except Exception:
        _report('Camera: error changing the Auto mode')


def apply_auto_camera() -> bool:
    """Move my camera to the Auto map (used by the chat trigger)."""
    global _last_apply
    try:
        index = _auto_index
        if index is None or not engine_camera_available():
            return False
        now = time.time()
        if now - _last_apply < CM_DEBOUNCE:
            return False
        _name, pos, tgt = MAP_CAMERAS[index]
        ok = lock_camera(pos, tgt)
        if ok:
            _last_apply = now
        return ok
    except Exception:
        _report('Camera: error applying the Auto camera')
        return False


def _new_chat_messages(old: list, new: list) -> list:
    """The lines of `new` that are not in `old` (the chat is a rolling list)."""
    for shift in range(len(old) + 1):
        tail = old[shift:]
        if new[:len(tail)] == tail:
            return list(new[len(tail):])
    return list(new)


def _scan_auto(fresh: list) -> None:
    """Auto cm: the first new line whose text is a cm trigger moves the
    camera (exactly as before; does nothing while Auto is off)."""
    if _auto_index is None:
        return
    for line in fresh:
        if ': ' not in line:
            continue
        text = line.split(': ', 1)[1]
        if is_cm_trigger(text):
            apply_auto_camera()
            break


def _scan_relay(fresh: list) -> None:
    """Give every new chat line to the Relay handler (own try/except per
    line, so one bad line never stops the others)."""
    for line in fresh:
        try:
            if S1_PREFIX in line and ': ' in line:
                sender_text, text = line.split(': ', 1)
                # in a private chat Nexora puts a "." in front
                if text.startswith('.' + S1_PREFIX):
                    text = text[1:]
                if text.startswith(S1_PREFIX):
                    s1_check_line(sender_text, text)
                continue
            if RELAY_PREFIX not in line:
                continue
            if ': ' not in line:
                relay_log_add('relay line dropped: no "Name: " in front')
                continue
            sender_text, text = line.split(': ', 1)
            if text.startswith('.' + RELAY_PREFIX):
                text = text[1:]
            if not text.startswith(RELAY_PREFIX):
                relay_log_add(f'relay line from "{sender_text}" dropped: '
                              'prefix is not at the start of the text')
                continue
            relay_check_line(sender_text, text)
        except Exception:
            _report('Relay: error handling a chat line')


def _scan_chat() -> None:
    global _chat_seen
    getter = _find_call('get_chat_messages')
    if getter is None:
        raise RuntimeError('get_chat_messages was not found')
    raw = getter()
    if _chat_seen is not None and raw == _chat_seen:
        return  # nothing new (almost every call)
    messages = [m for m in raw if isinstance(m, str)]
    if _chat_seen is None:
        _chat_seen = messages  # first read: history, trigger nothing
        return
    fresh = _new_chat_messages(_chat_seen, messages)
    _chat_seen = messages
    if not fresh:
        return
    if len(fresh) > CHAT_BATCH_MAX:
        lost = sum(1 for m in fresh
                   if RELAY_PREFIX in m or S1_PREFIX in m)
        if lost:
            relay_log_add(f'chat burst: {len(fresh)} lines skipped, '
                          f'{lost} Relay line(s) NOT read')
        return
    try:
        _scan_auto(fresh)
    except Exception:
        _report('Camera: error reading the chat')
    try:
        _scan_my_lines(fresh)
    except Exception:
        _report('Relay: error reading the chat for my own lines')
    try:
        _scan_counter(fresh)
    except Exception:
        _report('Relay: error reading the chat for the Auto-Counter')
    try:
        _scan_limits(fresh)
    except Exception:
        _report('Relay: error reading the chat for limits')
    try:
        _scan_puppet(fresh)
    except Exception:
        _report('Puppet: error reading the chat')
    _scan_relay(fresh)


def _scan_my_lines(fresh: list) -> None:
    """Every new line whose sender is ME and that looks like \"%fr 154\" goes
    to my_line_observe (own try/except per line). Runs before the limits and
    the counter scan, so the limit of the line is not registered yet."""
    for line in fresh:
        try:
            if ': ' not in line:
                continue
            sender_text, text = line.split(': ', 1)
            if myline_parse(text, relay_codes()) is None:
                continue                       # cheap check before the roster
            players = without_host(roster())
            own = own_entry(players)
            sender = sender_entry(sender_text, players)
            if own is None or sender is None:
                continue
            if target_key(sender) != target_key(own):
                continue                       # not my line
            my_line_observe(text, 'scan')
        except Exception:
            _report('Relay: error handling a chat line of mine')


def _scan_limits(fresh: list) -> None:
    """Every new line "Sender: /sh 3" may start a limit for that sender
    (own try/except per line)."""
    for line in fresh:
        try:
            if ': ' not in line:
                continue
            sender_text, text = line.split(': ', 1)
            limits_check_line(sender_text, text)
        except Exception:
            _report('Relay: error handling a chat line for limits')


def _scan_counter(fresh: list) -> None:
    """Auto-Counter: every new line \"Sender: %fr 154\" may need an answer
    (own try/except per line)."""
    for line in fresh:
        try:
            if ': ' not in line:
                continue
            sender_text, text = line.split(': ', 1)
            counter_handle_line(sender_text, text)
        except Exception:
            _report('Relay: error handling a chat line for the Auto-Counter')


def _chat_tick() -> None:
    try:
        limits_prune()
    except Exception:
        _report('Relay: error pruning the limits')
    try:
        _scan_chat()
    except Exception:
        _report('Camera: error reading the chat')


def install_chat_scan() -> None:
    global _scan_timer
    if _scan_timer is not None:
        return
    _scan_timer = babase.AppTimer(CHAT_SCAN_INTERVAL, _chat_tick,
                                  repeat=True)


# ---------------------------------------------------------------------------
# Window (the Maps menu IS the Camera menu)
# ---------------------------------------------------------------------------

def _ui_scale(small: float, medium: float, large: float) -> float:
    try:
        getter = _find_call('get_ui_scale')
        uiscale = getter() if getter is not None else bui.app.ui_v1.uiscale
        if uiscale is bui.UIScale.SMALL:
            return small
        if uiscale is bui.UIScale.MEDIUM:
            return medium
        return large
    except Exception:
        try:
            uiscale = bui.app.ui_v1.uiscale
            if uiscale is bui.UIScale.SMALL:
                return small
            if uiscale is bui.UIScale.MEDIUM:
                return medium
            return large
        except Exception:
            return medium


def _fit_scale(width: float, height: float, desired: float) -> float:
    """Shrink `desired` so the window fits the virtual safe area (1.8.x)."""
    try:
        getter = _find_call('get_virtual_safe_area_size')
        if getter is None:
            return desired
        safe_w, safe_h = getter()
        fit = min(safe_w * 0.95 / width, safe_h * 0.85 / height)
        return max(0.5, min(desired, fit))
    except Exception:
        return desired


GREEN = (0.0, 1.0, 0.0)
ORANGE = (0.95, 0.65, 0.0)


class CameraWindow:
    """One block per map: a button (reset + move the camera there) and two
    checkboxes under it: Auto (cm in the chat) and Always on this server."""

    def __init__(self) -> None:
        self._root_widget: Optional[Any] = None
        self._status: Optional[Any] = None
        self._auto_boxes: list = [None] * len(MAP_CAMERAS)
        self._always_boxes: list = [None] * len(MAP_CAMERAS)
        self._busy = False  # True while we change the boxes ourselves
        self._cl: list = [None, None]  # fixed credit lines
        try:
            self._build()
        except Exception:
            _report('Camera: error building the window')

    def _build(self) -> None:
        width = 380.0
        block = 80.0
        height = 161.0 + block * len(MAP_CAMERAS)
        self._root_widget = bui.containerwidget(
            parent=bui.get_special_widget('overlay_stack'),
            size=(width, height),
            transition='in_scale',
            scale=_fit_scale(width, height, _ui_scale(2.0, 1.5, 1.1)))
        # Title, X and Back first: the way out always exists, even if one of
        # the blocks below fails.
        try:
            bui.textwidget(parent=self._root_widget,
                          text='Camera',
                          scale=1.0,
                          color=(1, 1, 1),
                          size=(0, 0),
                          position=(width / 2, height - 22),
                          h_align='center',
                          v_align='center')
            self._status = bui.textwidget(parent=self._root_widget,
                                         text='',
                                         scale=0.6,
                                         color=(1, 0.6, 0.2),
                                         size=(0, 0),
                                         maxwidth=width - 90,
                                         position=(width / 2, height - 46),
                                         h_align='center',
                                         v_align='center')
        except Exception:
            _report('Camera: error building the title')
        try:
            bui.buttonwidget(parent=self._root_widget,
                            size=(30, 30),
                            position=(width - 38, height - 38),
                            label='X',
                            button_type='square',
                            color=(0.7, 0.2, 0.2),
                            textcolor=(1, 1, 1),
                            autoselect=True,
                            on_activate_call=self._close)
        except Exception:
            _report('Camera: error building the X button')
        try:
            half = (width - 50) / 2
            bui.buttonwidget(parent=self._root_widget,
                            size=(half, 35),
                            label='Reset camera',
                            button_type='square',
                            autoselect=True,
                            position=(20, 20),
                            on_activate_call=self._reset)
            back = bui.buttonwidget(parent=self._root_widget,
                                   size=(half, 35),
                                   label='Back',
                                   button_type='square',
                                   autoselect=True,
                                   position=(30 + half, 20),
                                   on_activate_call=self._close)
            bui.containerwidget(edit=self._root_widget, cancel_button=back)
        except Exception:
            _report('Camera: error building the bottom buttons')

        try:
            self._q_sync()
            _timer(1.0, self._q_tick)
        except Exception:
            _report('Camera: error building the credit label')

        auto_now = get_auto_index()
        always_label = get_always_label(current_server_key())
        for i, (name, pos, tgt) in enumerate(MAP_CAMERAS):
            top = height - 55.0 - i * block
            try:
                bui.buttonwidget(parent=self._root_widget,
                                size=(width - 40, 36),
                                label=name,
                                button_type='square',
                                autoselect=True,
                                position=(20, top - 36),
                                on_activate_call=functools.partial(self._go, pos, tgt))
            except Exception:
                _report('Camera: error building a map button')
            try:
                on = (auto_now == i)
                self._auto_boxes[i] = bui.checkboxwidget(
                    parent=self._root_widget,
                    position=(20, top - 70),
                    size=(110, 30),
                    maxwidth=100,
                    text='Auto',
                    textcolor=GREEN if on else ORANGE,
                    value=on,
                    scale=0.9,
                    autoselect=True,
                    on_value_change_call=functools.partial(self._on_auto, i))
            except Exception:
                _report('Camera: error building an Auto checkbox')
            try:
                on = (always_label == name)
                self._always_boxes[i] = bui.checkboxwidget(
                    parent=self._root_widget,
                    position=(145, top - 70),
                    size=(215, 30),
                    maxwidth=170,
                    text='Always on this server',
                    textcolor=GREEN if on else ORANGE,
                    value=on,
                    scale=0.9,
                    autoselect=True,
                    on_value_change_call=functools.partial(self._on_always, i))
            except Exception:
                _report('Camera: error building an Always checkbox')
        if not engine_camera_available():
            missing = [n for n in _ENGINE_CALLS if _find_call(n) is None]
            self._set_status(MSG_NOT_AVAILABLE + ': ' + ', '.join(missing))

    def _q_sync(self) -> bool:
        """Make sure both credit lines exist and show the verified text."""
        text = _q3()
        if not self._root_widget or not self._root_widget.exists():
            return False
        if text is None:
            self._set_status(MSG_MODIFIED)
            return False
        width = 380.0
        for i, line in enumerate(text.split('\n')[:2]):
            w = self._cl[i]
            good = False
            try:
                good = bool(w) and w.exists() and \
                    bui.textwidget(query=w) == line
            except Exception:
                good = False
            if good:
                continue
            try:
                if w and w.exists():
                    w.delete()
            except Exception:
                pass
            self._cl[i] = bui.textwidget(
                parent=self._root_widget,
                text=line,
                scale=0.7,
                color=(0.75, 0.85, 1.0),
                size=(0, 0),
                maxwidth=width - 40,
                position=(width / 2, 92 - 18 * i),
                h_align='center',
                v_align='center')
        return True

    def _q_tick(self) -> None:
        try:
            if self._root_widget and self._root_widget.exists():
                self._q_sync()
                _timer(1.0, self._q_tick)
        except Exception:
            _report('Camera: error in the credit check')

    def _set_status(self, text: str) -> None:
        try:
            if self._status:
                bui.textwidget(edit=self._status, text=text)
        except Exception:
            _report('Camera: error showing the status')

    @staticmethod
    def _paint(box: Any, value: bool) -> None:
        if box:
            bui.checkboxwidget(edit=box,
                              value=value,
                              textcolor=GREEN if value else ORANGE)

    def _only(self, boxes: list, index: int, value: bool) -> None:
        """Paint boxes so that only `index` can be on (value)."""
        self._busy = True
        try:
            for j in range(len(boxes)):
                if j != index:
                    self._paint(boxes[j], False)
            self._paint(boxes[index], value)
        finally:
            self._busy = False

    def _on_auto(self, index: int, value: Any) -> None:
        """An Auto box changed: only one can be on at a time."""
        if self._busy:
            return
        try:
            self._q_sync()
            self._only(self._auto_boxes, index, bool(value))
            if value:
                set_auto_index(index)
            elif get_auto_index() == index:
                set_auto_index(None)
        except Exception:
            _report('Camera: error in the Auto checkbox')

    def _on_always(self, index: int, value: Any) -> None:
        """An Always box changed: one map per server."""
        if self._busy:
            return
        try:
            server = current_server_key()
            if server is None:
                self._only(self._always_boxes, index, False)
                self._set_status(MSG_NO_SERVER)
                return
            name, pos, tgt = MAP_CAMERAS[index]
            self._only(self._always_boxes, index, bool(value))
            if value:
                if set_always_label(server, name):
                    _local_message('Always on this server: ' + name)
                    self._set_status(
                        '' if lock_camera(pos, tgt) else MSG_NOT_AVAILABLE)
            elif get_always_label(server) == name:
                set_always_label(server, None)
                _local_message('Always on this server: off')
        except Exception:
            _report('Camera: error in the Always checkbox')

    def _go(self, pos: Tuple[float, float, float],
            tgt: Tuple[float, float, float]) -> None:
        try:
            self._q_sync()
            # lock_camera: first resets the camera, then selects the position
            ok = lock_camera(pos, tgt)
            self._set_status('' if ok else MSG_NOT_AVAILABLE)
        except Exception:
            _report('Camera: error in the map button')

    def _reset(self) -> None:
        try:
            self._q_sync()
            self._set_status('' if reset_camera() else MSG_NOT_AVAILABLE)
        except Exception:
            _report('Camera: error in the Reset button')

    def _close(self) -> None:
        try:
            if self._root_widget:
                bui.containerwidget(edit=self._root_widget,
                                   transition='out_scale')
        except Exception:
            _report('Camera: error closing the window')


def _open_camera_window() -> None:
    try:
        CameraWindow()
    except Exception:
        _report('Camera: error opening the window')


# ---------------------------------------------------------------------------
# Relay core (stage 2): constants, encryption, message formats
# ---------------------------------------------------------------------------
# Ported from the API 7 main mod (ref_relay_core.py). English alphabet only.
# The message format must stay byte-for-byte compatible with that mod, so the
# constants below are copied from the reference line by line. The key text
# (RELAY_SECRET) is never printed, logged or shown anywhere.

CRYPT_PREFIX = '~e1~'        # marks an encrypted message (English alphabet)
CRYPT_VERSION = b'\x01'      # signed together with the message
CRYPT_VERSION_PART = b'\x02'  # signed version of a message written in pieces
CRYPT_NONCE_LEN = 8          # random bytes added to every message
CRYPT_TAG_LEN = 8            # bytes of signature kept (HMAC-SHA256, cut)
CRYPT_ITERATIONS = 100000    # PBKDF2 rounds (done once, in the background)
RELAY_PREFIX = '~r1~'        # marks a Relay message; "1" is the version
S1_PREFIX = '~s1~'           # group burst of Nexora (received only)
S1_FIRST_DELAY = 5.5         # seconds: the asker's 5 s countdown + 0.5 s
S1_STEP = 0.5                # seconds between two sends
S1_SHOTS = 3
RELAY_SALT = b'Nexus/relay/v1'
RELAY_SECRET = 'f20a101d77ba414241aed8a8a80f8d50caecbebe16441c34'  # internal key text: never shown
CFG_RELAY_KEY = 'Marsh Relay Key'              # the key typed by the player
RELAY_KEY_SALT = b'Nexus/relay/key/v1'         # same as Nexora's typed key
RELAY_EPOCH = 1700000000     # the time inside a message counts from here
ENCRYPT_FILTER_TRIES = 20
_ENCRYPT_FILTER_STARTER = ('cos', 'kir', 'koon', 'madar', 'jende', 'kos')
ENCRYPT_FILTER_MIN_LEN = 3       # shorter words are ignored
ENCRYPT_FILTER_MAX_WORDS = 200   # longest filter list
CFG_RELAY_FILTER_WORDS = 'Marsh Relay Filter Words'      # list of strings
CFG_RELAY_FILTER_SEEDED = 'Marsh Relay Filter Seeded'    # int, 1 = seeded

CFG_RELAY_ON = 'Marsh Relay On'
CFG_RELAY_WHITELIST = 'Marsh Relay Whitelist'
CFG_RELAY_CODES = 'Marsh Relay Codes'    # dict: code -> limit in seconds
CFG_LINK_CODES = 'Marsh Link Codes'      # list of {'code', 'display'}
CFG_LINK_NOASK = 'Marsh Link No Ask'     # list of codes sent without asking
CFG_RELAY_PENDING = 'Marsh Relay Pending'  # codes a friend added, need a time
CFG_RELAY_ACCEPT_NEW = 'Marsh Relay Accept New'  # bool, default True
LINK_DISPLAY_MAX = 20        # longest display text of a link code
LINK_CODES_MAX = 30          # most link codes
RELAY_PENDING_MAX = 20       # most codes a friend may add that need a time
# New defaults (seconds). A user who never saved codes gets these at once;
# a user with a saved dict gets the missing ones ONCE (relay_codes_migrate).
DEFAULT_RELAY_CODES = {'cu': 50, 'fr': 50, 'sl': 40, 'hug': 45, 'fl': 30,
                       'sh': 40, 're': 2, 'pun': 2, 'u': 2}
# Codes the one-time migration may add to a saved dict. 'sh' is NOT here: a
# saved dict without it means the user deleted it.
MIGRATE_CODES = ('cu', 'fr', 'sl', 'hug', 'fl', 're', 'pun', 'u')
CFG_RELAY_CODES_MIGRATED = 'Marsh Relay Codes Migrated'   # int, 1 = done
# What stands before the code in the plain code line Marshmello sends:
# "%fr 154" (code + client id of the target).
CODE_SEND_PREFIX = '%'
RELAY_MAX_LEN = 60           # longest encrypted message that is sent
RELAY_MAX_AGE = 120          # seconds a Relay message stays valid
RELAY_SEEN_MAX = 200         # Relay message ids remembered to refuse replays
RELAY_REQUEST_WAIT = 15.0    # seconds I wait for the answer of a friend
RELAY_LOG_MAX = 150          # relay events kept in memory for the Log tab
RELAY_CODE_MAX = 12          # longest code


def _relay_warn(text: str) -> None:
    """Log a warning once per text (no screen message). Never raises."""
    try:
        if ('warn:' + text) in _reported:
            return
        _reported.add('warn:' + text)
        logging.getLogger('ba.nexora_camera').warning(text)
    except Exception:
        pass


def _pbkdf2(password: bytes, salt: bytes, iterations: int, dklen: int) -> bytes:
    """PBKDF2-HMAC-SHA256. Uses hashlib's fast one when it exists, else a
    plain version that rests a moment now and then so it can not freeze the
    game."""
    fast = getattr(hashlib, 'pbkdf2_hmac', None)
    if fast is not None:
        return fast('sha256', password, salt, iterations, dklen)
    base = hmac.new(password, digestmod=hashlib.sha256)
    out = b''
    block = 1
    while len(out) < dklen:
        h = base.copy()
        h.update(salt + block.to_bytes(4, 'big'))
        u = h.digest()
        t = int.from_bytes(u, 'big')
        for n in range(1, iterations):
            h = base.copy()
            h.update(u)
            u = h.digest()
            t ^= int.from_bytes(u, 'big')
            if n % 1000 == 0:
                time.sleep(0.001)
        out += t.to_bytes(32, 'big')
        block += 1
    return out[:dklen]


# Copied verbatim from the main mod (Nexora_V8_G2.py, _stream_xor): HMAC-SHA256
# in counter mode, 32 bytes per block, 4-byte big-endian counter.
def _stream_xor(enc_key: bytes, nonce: bytes, data: bytes) -> bytes:
    out = bytearray(len(data))
    for counter, pos in enumerate(range(0, len(data), 32)):
        block = hmac.new(enc_key, nonce + counter.to_bytes(4, 'big'),
                         hashlib.sha256).digest()
        for i, byte in enumerate(data[pos:pos + 32]):
            out[pos + i] = byte ^ block[i]
    return bytes(out)


def _crypt_tag(mac_key: bytes, nonce: bytes, encrypted: bytes,
               version: bytes = CRYPT_VERSION) -> bytes:
    return hmac.new(mac_key, version + nonce + encrypted,
                    hashlib.sha256).digest()[:CRYPT_TAG_LEN]


# ---- the words the English encrypted text must not contain ---------------
# Inline starter list (the main mod reads a file; here no file is used).

def filter_clean_words(items: Any, limit: int = ENCRYPT_FILTER_MAX_WORDS
                       ) -> List[str]:
    """PURE. A list of anything -> the clean word list: strings only, stripped,
    lower case, at least ENCRYPT_FILTER_MIN_LEN long, no duplicates (first one
    stays), at most `limit` words. Anything else is dropped."""
    out: List[str] = []
    try:
        seen: set = set()
        for item in items:
            if not isinstance(item, str):
                continue
            word = item.strip().lower()
            if len(word) < ENCRYPT_FILTER_MIN_LEN or word in seen:
                continue
            if len(out) >= limit:
                break
            seen.add(word)
            out.append(word)
    except Exception:
        return out
    return out


def filter_merge(current: Any, text: Any,
                 limit: int = ENCRYPT_FILTER_MAX_WORDS
                 ) -> Tuple[List[str], int, int]:
    """PURE. Add the words of `text` (separated by space, comma or new line)
    to the clean list `current`. Returns (new list, added, ignored). A piece is
    ignored when it is too short, already there, or the list is full."""
    words = filter_clean_words(current, limit)
    if not isinstance(text, str):
        return words, 0, 0
    have = set(words)
    added = 0
    ignored = 0
    for piece in re.split(r'[\s,]+', text):
        if not piece:
            continue
        word = piece.strip().lower()
        if (len(word) < ENCRYPT_FILTER_MIN_LEN or word in have
                or len(words) >= limit):
            ignored += 1
            continue
        have.add(word)
        words.append(word)
        added += 1
    return words, added, ignored


def _encrypt_filter_words() -> List[str]:
    """The words the encrypted text must not contain: the config list, cleaned.
    A bad value or an empty result gives the starter list. Never writes."""
    try:
        value = babase.app.config.get(CFG_RELAY_FILTER_WORDS)
        if isinstance(value, (list, tuple)):
            words = filter_clean_words(value)
            if words:
                return words
    except Exception:
        pass
    return list(_ENCRYPT_FILTER_STARTER)


def filter_words_save(words: List[str]) -> bool:
    try:
        babase.app.config[CFG_RELAY_FILTER_WORDS] = list(
            filter_clean_words(words))
    except Exception:
        _report('Relay: error setting the filter words')
        return False
    return _config_commit()


def filter_add(text: Any) -> Tuple[bool, int, int]:
    """Add words typed by me. (saved, added, ignored)."""
    words, added, ignored = filter_merge(_encrypt_filter_words(), text)
    if not added:
        return True, 0, ignored
    return filter_words_save(words), added, ignored


def filter_remove(word: str) -> bool:
    words = [w for w in _encrypt_filter_words() if w != str(word)]
    return filter_words_save(words)


def filter_reset() -> bool:
    return filter_words_save(list(_ENCRYPT_FILTER_STARTER))


CFG_RELAY_FILTER_KOS = 'Marsh Relay Filter Kos Added'   # int, 1 = done


def filter_add_kos_once() -> None:
    """One-time: add 'kos' to a filter list that already exists (the Filter
    window is gone, so this is the only way it gets there). Never raises."""
    try:
        done = babase.app.config.get(CFG_RELAY_FILTER_KOS, 0)
        if isinstance(done, int) and not isinstance(done, bool) and done == 1:
            return
        words = _encrypt_filter_words()
        if 'kos' not in words:
            if not filter_words_save(words + ['kos']):
                return
        babase.app.config[CFG_RELAY_FILTER_KOS] = 1
        _config_commit()
    except Exception:
        _report('Relay: error adding kos to the filter')


def filter_seed_once() -> Optional[int]:
    """One-time seeding of the filter list. Returns 1 when the list was
    written, 0 when a value was already there (only the marker is written), -1
    when it could not finish (no marker, tried again at the next start), or
    None when it was already done (marker 1: nothing is touched). The marker is
    written only after the commit worked. An existing value is never
    overwritten. Never raises."""
    try:
        done = babase.app.config.get(CFG_RELAY_FILTER_SEEDED, 0)
        if isinstance(done, int) and not isinstance(done, bool) and done == 1:
            return None
        wrote = 0
        if babase.app.config.get(CFG_RELAY_FILTER_WORDS) is None:
            babase.app.config[CFG_RELAY_FILTER_WORDS] = list(
                _ENCRYPT_FILTER_STARTER)
            if not _config_commit():
                babase.app.config.pop(CFG_RELAY_FILTER_WORDS, None)  # undo
                return -1
            wrote = 1
        babase.app.config[CFG_RELAY_FILTER_SEEDED] = 1
        if not _config_commit():
            babase.app.config.pop(CFG_RELAY_FILTER_SEEDED, None)  # no marker
            return -1
        return wrote
    except Exception:
        _report('Relay: error seeding the filter words')
        return -1


def _encrypt_text_blocked(text: str, words: List[str]) -> bool:
    """True if the text (after the prefix) contains one of the words. Exact
    words only, any case; also with the '-' and '_' taken out (they could
    look like a separator). No guessing of similar words."""
    payload = text[len(CRYPT_PREFIX):] if text.startswith(CRYPT_PREFIX) else text
    payload = payload.lower()
    joined = payload.replace('-', '').replace('_', '')
    return any(word in payload or word in joined for word in words)


# ---- seal / encrypt / open / decrypt (English alphabet only) --------------

def _crypt_seal_once(enc_key: bytes, mac_key: bytes, body: bytes,
                     version: bytes) -> str:
    nonce = os.urandom(CRYPT_NONCE_LEN)
    encrypted = _stream_xor(enc_key, nonce, body)
    raw = nonce + _crypt_tag(mac_key, nonce, encrypted, version) + encrypted
    return CRYPT_PREFIX + base64.urlsafe_b64encode(raw).rstrip(b'=').decode('ascii')


def _crypt_seal(keys: Tuple[bytes, bytes], body: bytes, version: bytes) -> str:
    """Encrypt and sign `body`; return the chat text (prefix + payload).
    The text is letters and digits, so by chance it can contain a word that
    the server's filter blocks. A new random nonce gives another text: try
    again (the message opens the same way), at most ENCRYPT_FILTER_TRIES
    times, then use the last one."""
    enc_key, mac_key = keys
    words = _encrypt_filter_words()
    text = ''
    for _ in range(ENCRYPT_FILTER_TRIES):
        text = _crypt_seal_once(enc_key, mac_key, body, version)
        if not _encrypt_text_blocked(text, words):
            return text
    _relay_warn('Relay: encrypted text may contain a word the server filters')
    return text


def crypt_encrypt(keys: Tuple[bytes, bytes], text: str) -> str:
    """One whole message -> one chat message (version 1, no header)."""
    return _crypt_seal(keys, text.encode('utf-8'), CRYPT_VERSION)


def _crypt_unpack(payload: str) -> Optional[bytes]:
    """The part after the prefix -> the raw bytes (nonce + tag + data)."""
    try:
        return base64.urlsafe_b64decode(payload + '=' * (-len(payload) % 4))
    except Exception:
        return None


def crypt_open(keys: Tuple[bytes, bytes], payload: str
               ) -> Optional[Tuple[bytes, bytes, bytes]]:
    """The part after the prefix -> (plain bytes, format version, id) where
    id = nonce + tag. Both versions are tried; None if the signature is wrong."""
    raw = _crypt_unpack(payload)
    if raw is None or len(raw) <= CRYPT_NONCE_LEN + CRYPT_TAG_LEN:
        return None
    enc_key, mac_key = keys
    nonce = raw[:CRYPT_NONCE_LEN]
    tag = raw[CRYPT_NONCE_LEN:CRYPT_NONCE_LEN + CRYPT_TAG_LEN]
    encrypted = raw[CRYPT_NONCE_LEN + CRYPT_TAG_LEN:]
    for version in (CRYPT_VERSION, CRYPT_VERSION_PART):
        if hmac.compare_digest(tag, _crypt_tag(mac_key, nonce, encrypted, version)):
            return _stream_xor(enc_key, nonce, encrypted), version, nonce + tag
    return None


def crypt_decrypt(keys: Tuple[bytes, bytes], payload: str
                  ) -> Optional[Tuple[str, bytes]]:
    """Whole messages only (version 1; Relay uses this). -> (text, id) or None."""
    opened = crypt_open(keys, payload)
    if opened is None or opened[1] != CRYPT_VERSION:
        return None
    try:
        return opened[0].decode('utf-8'), opened[2]
    except UnicodeDecodeError:
        return None


# ---- the Relay key: derived ONCE in a background thread -------------------
# It lives only in this file (RELAY_SECRET): nothing ever shows it. The slow
# part is done once, in a thread, so the game never freezes.

_relay_crypt_lock = threading.Lock()
_relay_crypt_state: Dict[str, Any] = {'enc': None, 'mac': None, 'status': 'idle',
                                       'src': None}


def relay_key_status() -> str:
    """'idle', 'busy', 'ready' or 'error'."""
    with _relay_crypt_lock:
        return str(_relay_crypt_state['status'])


def relay_key_text() -> str:
    """The key the player typed in the Relay Key window ('' when none)."""
    try:
        value = babase.app.config.get(CFG_RELAY_KEY, '')
        return value.strip() if isinstance(value, str) else ''
    except Exception:
        return ''


def _relay_crypt_source() -> Tuple[str, bytes]:
    """(text, salt) the Relay keys are made from: the typed key, or the
    built-in key when none is typed (the old behaviour)."""
    typed = relay_key_text()
    if typed:
        return typed, RELAY_KEY_SALT
    return RELAY_SECRET, RELAY_SALT


def relay_key_prepare() -> None:
    """Start the derivation for the current key (typed or built-in). Safe to
    call many times: it does nothing while busy or ready for that same key
    (a changed key starts a new derivation)."""
    source = _relay_crypt_source()
    with _relay_crypt_lock:
        if _relay_crypt_state.get('src') != source:
            _relay_crypt_state.update(enc=None, mac=None, status='idle',
                                      src=source)
        if _relay_crypt_state['status'] in ('busy', 'ready'):
            return
        _relay_crypt_state['status'] = 'busy'
    relay_log_add('key: derivation started ('
                  + ('typed key' if source[1] == RELAY_KEY_SALT
                     else 'built-in key') + ')')

    def _work() -> None:
        started = time.time()
        try:
            material = _pbkdf2(source[0].encode('utf-8'), source[1],
                               CRYPT_ITERATIONS, 64)
            result: Tuple[Any, Any, str] = (material[:32], material[32:], 'ready')
        except Exception:
            _report('Relay: key derivation failed')
            result = (None, None, 'error')
        with _relay_crypt_lock:
            if _relay_crypt_state.get('src') != source:
                return                  # the key was changed meanwhile
            _relay_crypt_state.update(enc=result[0], mac=result[1],
                                      status=result[2])
        relay_log_add(f'key: {result[2]} after '
                      f'{time.time() - started:.1f} s')

    try:
        threading.Thread(target=_work, daemon=True).start()
    except Exception:
        _report('Relay: could not start the key thread')
        with _relay_crypt_lock:
            _relay_crypt_state['status'] = 'error'


def relay_keys() -> Optional[Tuple[bytes, bytes]]:
    """(enc key, mac key) when ready for the current key, else None (and the
    derivation is started if it was not running)."""
    source = _relay_crypt_source()
    with _relay_crypt_lock:
        if (_relay_crypt_state['status'] == 'ready'
                and _relay_crypt_state.get('src') == source):
            return _relay_crypt_state['enc'], _relay_crypt_state['mac']
    relay_key_prepare()
    return None


# ---- Relay message helpers -------------------------------------------------

def _relay_encrypt(keys: Tuple[bytes, bytes], text: str) -> str:
    """Same format as the chat encryption, with its own prefix."""
    return RELAY_PREFIX + crypt_encrypt(keys, text)[len(CRYPT_PREFIX):]


def relay_open(keys: Tuple[bytes, bytes], text: str) -> Optional[Tuple[str, bytes]]:
    """A chat text that starts with ~r1~ -> (plain text, message id), or None
    when it is not a Relay message or does not open with the key."""
    try:
        if not isinstance(text, str) or not text.startswith(RELAY_PREFIX):
            return None
        return crypt_decrypt(keys, text[len(RELAY_PREFIX):])
    except Exception:
        _report('Relay: error opening a Relay message')
        return None


def _b36(value: int) -> str:
    digits = '0123456789abcdefghijklmnopqrstuvwxyz'
    value = max(0, int(value))
    out = ''
    while True:
        value, rest = divmod(value, 36)
        out = digits[rest] + out
        if not value:
            return out


def _relay_build(code: str, target_cid: int, recipient_cid: int,
                 sender_cid: int, stamp: float) -> str:
    """code | target | who must act | who asks | time (base 36, short)."""
    return (f'{code}|{target_cid}|{recipient_cid}|{sender_cid}|'
            f'{_b36(int(stamp) - RELAY_EPOCH)}')


def _relay_parse(text: str) -> Optional[Tuple[str, int, int, int, int]]:
    parts = (text or '').rsplit('|', 4)
    if len(parts) != 5 or not parts[0]:
        return None
    try:
        return (parts[0], int(parts[1]), int(parts[2]), int(parts[3]),
                int(parts[4], 36) + RELAY_EPOCH)
    except ValueError:
        return None


def _relay_reply_build(ok: bool, code: str, requester_cid: int,
                       replier_cid: int, stamp: float) -> str:
    """The answer of a friend: @ok|code|who asked|who answers|time."""
    return (f"@{'ok' if ok else 'no'}|{code}|{requester_cid}|{replier_cid}|"
            f'{_b36(int(stamp) - RELAY_EPOCH)}')


def _relay_reply_parse(text: str) -> Optional[Tuple[bool, str, int, int, int]]:
    if not (text.startswith('@ok|') or text.startswith('@no|')):
        return None
    parts = (text or '').rsplit('|', 3)
    if len(parts) != 4 or len(parts[0]) < 5:
        return None
    try:
        return (parts[0].startswith('@ok|'), parts[0][4:], int(parts[1]),
                int(parts[2]), int(parts[3], 36) + RELAY_EPOCH)
    except ValueError:
        return None


# ---------------------------------------------------------------------------
# Relay config (saved in babase.app.config)
# ---------------------------------------------------------------------------

def _config_commit() -> bool:
    try:
        babase.app.config.commit()
        return True
    except Exception:
        _report('Relay: error saving the config')
        return False


def relay_enabled() -> bool:
    try:
        return bool(babase.app.config.get(CFG_RELAY_ON, False))
    except Exception:
        return False


def relay_set_enabled(value: bool) -> bool:
    """Save the Relay On switch. False if it could not be saved."""
    try:
        babase.app.config[CFG_RELAY_ON] = bool(value)
    except Exception:
        _report('Relay: error setting the Relay On value')
        return False
    return _config_commit()


def relay_whitelist() -> Dict[str, str]:
    """The whitelist: player key (target_key) -> name shown."""
    try:
        value = babase.app.config.get(CFG_RELAY_WHITELIST)
        if not isinstance(value, dict):
            return {}
        return {str(key): str(name) for key, name in value.items()}
    except Exception:
        return {}


def relay_save_whitelist(data: Dict[str, str]) -> bool:
    try:
        babase.app.config[CFG_RELAY_WHITELIST] = dict(data)
    except Exception:
        _report('Relay: error setting the whitelist')
        return False
    return _config_commit()


def relay_whitelist_add(key: str, name: str) -> bool:
    data = relay_whitelist()
    data[str(key)] = str(name)
    return relay_save_whitelist(data)


def relay_whitelist_remove(key: str) -> bool:
    data = relay_whitelist()
    data.pop(str(key), None)
    return relay_save_whitelist(data)


# ---- V6: executor only + blacklist ----------------------------------------
# This build never asks anybody to send a command; it only does the orders of
# others. Players on the blacklist are refused, even with the right key.
CFG_RELAY_BLACKLIST = 'Marsh Relay Blacklist'   # player key -> name


def relay_blacklist() -> Dict[str, str]:
    try:
        value = babase.app.config.get(CFG_RELAY_BLACKLIST)
        if not isinstance(value, dict):
            return {}
        return {str(key): str(name) for key, name in value.items()}
    except Exception:
        return {}


def relay_blacklist_toggle(key: str, name: str) -> bool:
    """Add or remove one player. Returns True when he is now blocked."""
    data = relay_blacklist()
    blocked = data.pop(str(key), None) is None
    if blocked:
        data[str(key)] = str(name)
    babase.app.config[CFG_RELAY_BLACKLIST] = data
    _config_commit()
    return blocked


def _bl_blocked(sender_text: str, claimed_cid: int,
                players: List[Dict[str, Any]]) -> bool:
    """True = refuse. Both the real chat sender and the client id written
    inside the message are checked. While the list is not empty, a sender
    who can not be identified is refused too."""
    black = relay_blacklist()
    if not black:
        return False
    sender = sender_entry(sender_text, players)
    if sender is None or target_key(sender) in black:
        return True
    return any(e.get('client_id') == claimed_cid and target_key(e) in black
               for e in players)


def relay_code_valid(code: Any) -> bool:
    """Letters and digits only, 1 to RELAY_CODE_MAX characters, no spaces."""
    try:
        return (isinstance(code, str) and 1 <= len(code) <= RELAY_CODE_MAX
                and re.fullmatch(r'[A-Za-z0-9]+', code) is not None)
    except Exception:
        return False


def relay_codes() -> Dict[str, int]:
    """The allowed codes: code (lower case) -> limit in seconds. The config
    value 'Marsh Relay Codes' if it is a dict, else the default. Bad entries
    are dropped. Nothing is written here."""
    try:
        value = babase.app.config.get(CFG_RELAY_CODES)
        if not isinstance(value, dict):
            return dict(DEFAULT_RELAY_CODES)
        codes: Dict[str, int] = {}
        for key, limit in value.items():
            if (not relay_code_valid(key) or isinstance(limit, bool)
                    or not isinstance(limit, (int, float)) or limit < 0):
                continue
            codes[key.lower()] = int(limit)
        return codes
    except Exception:
        return dict(DEFAULT_RELAY_CODES)


CODE_SECONDS_MAX = 3600      # longest limit the codes editor accepts
CODE_PREFIXES_LIMIT = ('/', '.', '%')   # what may stand before a code


def relay_codes_save(data: Dict[str, int]) -> bool:
    try:
        babase.app.config[CFG_RELAY_CODES] = {k: int(v)
                                              for k, v in data.items()}
    except Exception:
        _report('Relay: error setting the codes')
        return False
    return _config_commit()


def relay_codes_migrate() -> Optional[int]:
    """One-time migration of a SAVED codes dict. Returns how many codes were
    added, -1 if it could not finish (no marker is written then, so it is
    tried again at the next start), or None if it was already done (marker
    1: nothing is touched or logged). Never raises.

    * marker 'Marsh Relay Codes Migrated' == 1 -> do nothing, ever.
    * saved value not a dict, or an empty dict -> add nothing (marker only).
    * non-empty dict -> add ONLY the MIGRATE_CODES that are missing, with the
      new seconds. 'sh' is never added, an existing entry is never changed.
    * the marker is written only after the codes were saved (commit ok)."""
    try:
        done = babase.app.config.get(CFG_RELAY_CODES_MIGRATED, 0)
        if isinstance(done, int) and done == 1:
            return None
        saved = babase.app.config.get(CFG_RELAY_CODES)
        added = 0
        if isinstance(saved, dict) and saved:
            have = {str(key).lower() for key in saved}
            merged = dict(saved)
            for code in MIGRATE_CODES:
                if code not in have:
                    merged[code] = DEFAULT_RELAY_CODES[code]
                    added += 1
            if added:
                babase.app.config[CFG_RELAY_CODES] = merged
                if not _config_commit():
                    babase.app.config[CFG_RELAY_CODES] = saved   # undo
                    return -1
        babase.app.config[CFG_RELAY_CODES_MIGRATED] = 1
        if not _config_commit():
            babase.app.config.pop(CFG_RELAY_CODES_MIGRATED, None)  # no marker
            return -1
        return added
    except Exception:
        _report('Relay: error migrating the codes')
        return -1


def code_line(code: str, client_id: int) -> str:
    """The plain code line Marshmello sends: "%fr 154"."""
    return CODE_SEND_PREFIX + code + ' ' + str(client_id)


def relay_code_set(code: Any, seconds: Any) -> Tuple[bool, str]:
    """Add a code or change its seconds. (ok, problem)."""
    if not relay_code_valid(code):
        return False, 'Bad code (letters and digits, 1-12)'
    if (isinstance(seconds, bool) or not isinstance(seconds, int)
            or not 1 <= seconds <= CODE_SECONDS_MAX):
        return False, f'Seconds: 1 to {CODE_SECONDS_MAX}'
    data = relay_codes()
    data[code.lower()] = seconds
    babase.app.config[CFG_RELAY_PENDING] = [
        c for c in relay_pending() if c != code.lower()]
    if not relay_codes_save(data):
        return False, 'Could not save the codes'
    return True, ''


def relay_code_remove(code: str) -> bool:
    """Remove a code; its running limits are dropped too."""
    data = relay_codes()
    data.pop(str(code).lower(), None)
    babase.app.config[CFG_RELAY_PENDING] = [
        c for c in relay_pending() if c != str(code).lower()]
    if not relay_codes_save(data):
        return False
    limits_forget_code(str(code).lower())
    return True


# ---------------------------------------------------------------------------
# Link codes, no-ask list, pending codes and the Accept-new switch
# ---------------------------------------------------------------------------

def _list_save(key: str, items: List[Any]) -> bool:
    try:
        babase.app.config[key] = items
    except Exception:
        _report('Link: error setting a list')
        return False
    return _config_commit()


def _clean_code(code: Any) -> Optional[str]:
    """A valid code in lower case, or None."""
    if isinstance(code, str) and relay_code_valid(code):
        return code.lower()
    return None


def link_codes() -> List[Dict[str, str]]:
    """The link codes: [{'code', 'display'}]. Bad or duplicate entries are
    dropped silently. Nothing is written here."""
    try:
        value = babase.app.config.get(CFG_LINK_CODES)
        if not isinstance(value, list):
            return []
        out: List[Dict[str, str]] = []
        seen: set = set()
        for item in value:
            if not isinstance(item, dict):
                continue
            code = _clean_code(item.get('code'))
            if code is None or code in seen:
                continue
            display = item.get('display', '')
            display = (display.strip()[:LINK_DISPLAY_MAX]
                       if isinstance(display, str) else '')
            seen.add(code)
            out.append({'code': code, 'display': display})
        return out
    except Exception:
        return []


def link_code_add(code: Any, display: Any) -> Tuple[bool, str]:
    """Add a link code. (ok, problem). The display may be empty."""
    if not relay_code_valid(code):
        return False, 'Bad code (letters and digits, 1-12)'
    code = code.lower()
    items = link_codes()
    if any(i['code'] == code for i in items):
        return False, 'That code is already in the list'
    if len(items) >= LINK_CODES_MAX:
        return False, f'The list is full ({LINK_CODES_MAX})'
    text = display.strip()[:LINK_DISPLAY_MAX] if isinstance(display, str) else ''
    items.append({'code': code, 'display': text})
    if not _list_save(CFG_LINK_CODES, items):
        return False, 'Could not save the list'
    return True, ''


def link_code_remove(code: Any) -> bool:
    key = str(code).lower()
    items = [i for i in link_codes() if i['code'] != key]
    return _list_save(CFG_LINK_CODES, items)


def link_codes_move(code: Any, delta: int) -> bool:
    """Swap a code with its neighbour. At the ends nothing changes (True)."""
    key = str(code).lower()
    items = link_codes()
    index = next((n for n, i in enumerate(items) if i['code'] == key), None)
    if index is None:
        return False
    new = index + int(delta)
    if new < 0 or new >= len(items):
        return True
    items[index], items[new] = items[new], items[index]
    return _list_save(CFG_LINK_CODES, items)


def link_code_label(item: Any, target_cid: Any) -> str:
    """The button text: the display if set, else the plain code line."""
    if not isinstance(item, dict):
        return ''
    display = item.get('display', '')
    if isinstance(display, str) and display:
        return display
    code = str(item.get('code', ''))
    if _is_cid(target_cid):
        return code_line(code, target_cid)
    return CODE_SEND_PREFIX + code


def _noask_list() -> List[str]:
    try:
        value = babase.app.config.get(CFG_LINK_NOASK)
        if not isinstance(value, list):
            return []
        out: List[str] = []
        for item in value:
            code = _clean_code(item)
            if code is not None and code not in out:
                out.append(code)
        return out
    except Exception:
        return []


def link_noask_has(code: Any) -> bool:
    key = _clean_code(code)
    return key is not None and key in _noask_list()


def link_noask_add(code: Any) -> bool:
    key = _clean_code(code)
    if key is None:
        return False
    items = _noask_list()
    if key not in items:
        items.append(key)
    return _list_save(CFG_LINK_NOASK, items)


def relay_pending() -> List[str]:
    """Codes a friend added to my table that still need a time (seconds 0)."""
    try:
        value = babase.app.config.get(CFG_RELAY_PENDING)
        if not isinstance(value, list):
            return []
        out: List[str] = []
        for item in value:
            code = _clean_code(item)
            if code is not None and code not in out:
                out.append(code)
        return out
    except Exception:
        return []


def relay_pending_clear(code: Any) -> bool:
    key = _clean_code(code)
    if key is None:
        return False
    return _list_save(CFG_RELAY_PENDING,
                      [c for c in relay_pending() if c != key])


def relay_accept_new() -> bool:
    """The Accept-new-codes switch. Default True; a non-bool value = True."""
    try:
        value = babase.app.config.get(CFG_RELAY_ACCEPT_NEW, True)
        return value if isinstance(value, bool) else True
    except Exception:
        return True


def relay_set_accept_new(value: bool) -> bool:
    try:
        babase.app.config[CFG_RELAY_ACCEPT_NEW] = bool(value)
    except Exception:
        _report('Relay: error setting the Accept new codes value')
        return False
    return _config_commit()


# ---------------------------------------------------------------------------
# API 9 identity helpers (NOT verified in API 9: every lookup is defensive)
# ---------------------------------------------------------------------------

def roster_read() -> Tuple[List[Dict[str, Any]], str]:
    """(entries, problem). problem is '' when the roster was read, else a
    short reason: 'get_game_roster not found', 'get_game_roster failed' or
    'unexpected roster result'."""
    getter = _find_call('get_game_roster')
    if getter is None:
        return [], 'get_game_roster not found'
    try:
        data = getter()
    except Exception:
        _report('Relay: get_game_roster failed')
        return [], 'get_game_roster failed'
    if not isinstance(data, (list, tuple)):
        return [], 'unexpected roster result'
    return [e for e in data if isinstance(e, dict)], ''


def roster() -> List[Dict[str, Any]]:
    """The players in the server (list of dicts), [] when not available."""
    return roster_read()[0]


def without_host(entries: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """The roster without the server itself (it is not a target)."""
    if entries and all(e.get('client_id') is None for e in entries):
        return list(entries[1:])   # older versions: the first entry is the host
    return [e for e in entries if e.get('client_id') != -1]


def _roster_name(entry: Dict[str, Any]) -> str:
    """Name shown for a roster entry (same rule the party window uses)."""
    try:
        players = entry['players']
        if len(players) == 1:
            return players[0]['name_full']
        if players:
            name = '/'.join(p['name'] for p in players)
            return name[:25] + '...' if len(name) > 25 else name
    except Exception:
        pass
    return entry.get('display_string') or '???'


def clean_name(entry: Dict[str, Any]) -> str:
    """The shown name without the server number in front."""
    try:
        name = re.sub(r'^\s*\d+\s*', '', str(_roster_name(entry))).strip()
        return name or '???'
    except Exception:
        return '???'


def server_id(entry: Dict[str, Any]) -> int:
    """The number the server puts in front of a player's name ("7 Player" -> 7).
    If no name starts with a number, the client id is used."""
    texts: List[str] = []
    for player in entry.get('players') or []:
        texts.append(player.get('name_full') or '')
        texts.append(player.get('name') or '')
    texts.append(entry.get('display_string') or '')
    for text in texts:
        match = re.match(r'\s*(\d+)\b', text)
        if match:
            return int(match.group(1))
    cid = entry.get('client_id')
    return cid if isinstance(cid, int) else 0


def target_key(entry: Dict[str, Any]) -> str:
    """Identity of a player (the account, not the client id)."""
    return str(entry.get('account_id') or entry.get('display_string')
               or entry.get('client_id'))


def _plain(text: str) -> str:
    """A name reduced to its letters and digits, without the number in front."""
    text = re.sub(r'^\s*\d+\b', '', text or '')
    return ''.join(ch for ch in text.lower() if ch.isalnum())


def _entry_names(entry: Dict[str, Any]) -> List[str]:
    names = [str(entry.get('display_string') or '')]
    for player in entry.get('players') or []:
        names.append(str(player.get('name_full') or ''))
        names.append(str(player.get('name') or ''))
    return [n for n in names if n]


def _unique(entries: List[Dict[str, Any]], test: Any
            ) -> Tuple[str, Optional[Dict[str, Any]]]:
    found = [e for e in entries if test(e)]
    if len(found) == 1:
        return 'ok', found[0]
    return ('no match' if not found else 'ambiguous'), None


def _plus_call(name: str) -> Optional[Any]:
    plus = getattr(babase.app, 'plus', None)
    fn = getattr(plus, name, None) if plus is not None else None
    return fn if callable(fn) else None


def _way_plus_id(entries: List[Dict[str, Any]]):
    getter = _plus_call('get_v1_account_misc_read_val_2')
    if getter is None:
        return 'missing', None
    own_id = getter('resolvedAccountID', '')
    if not own_id:
        return 'no value', None
    return _unique(entries, lambda e: e.get('account_id') == own_id)


def _way_plus_display(entries: List[Dict[str, Any]]):
    getter = _plus_call('get_v1_account_display_string')
    if getter is None:
        return 'missing', None
    own_name = getter()
    if not own_name:
        return 'no value', None
    return _unique(entries, lambda e: e.get('display_string') == own_name)


def _way_plus_name(entries: List[Dict[str, Any]]):
    getter = _plus_call('get_v1_account_name')
    if getter is None:
        return 'missing', None
    own_name = _plain(str(getter() or ''))
    if not own_name:
        return 'no value', None
    return _unique(entries, lambda e: own_name in
                   {_plain(n) for n in _entry_names(e)})


def _way_module_id(entries: List[Dict[str, Any]]):
    getter = _find_call('get_v1_account_misc_read_val_2')
    if getter is None:
        return 'missing', None
    own_id = getter('resolvedAccountID', '')
    if not own_id:
        return 'no value', None
    return _unique(entries, lambda e: e.get('account_id') == own_id)


def _way_module_display(entries: List[Dict[str, Any]]):
    getter = _find_call('get_v1_account_display_string')
    if getter is None:
        return 'missing', None
    own_name = getter()
    if not own_name:
        return 'no value', None
    return _unique(entries, lambda e: e.get('display_string') == own_name)


# Tried in this order; the first that finds exactly one entry wins.
_OWN_WAYS = (
    ('plus.resolvedAccountID', _way_plus_id),
    ('plus.display_string', _way_plus_display),
    ('plus.account_name', _way_plus_name),
    ('module.resolvedAccountID', _way_module_id),
    ('module.display_string', _way_module_display),
)


def own_entry_way(entries: List[Dict[str, Any]]
                  ) -> Tuple[Optional[Dict[str, Any]], str, List[Tuple[str, str]]]:
    """(my entry or None, the way that found it or '', [(way, outcome), ...]).
    `entries` should already be without the host."""
    tries: List[Tuple[str, str]] = []
    for way, fn in _OWN_WAYS:
        try:
            outcome, entry = fn(entries)
        except Exception:
            _report('Relay: error in own_entry way ' + way)
            tries.append((way, 'error'))
            continue
        tries.append((way, outcome))
        if entry is not None:
            return entry, way, tries
    return None, '', tries


def own_entry(entries: List[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    """The roster entry of the account that is playing (me), if it is there."""
    return own_entry_way(entries)[0]


def sender_entry(sender_text: str,
                 entries: Optional[List[Dict[str, Any]]] = None
                 ) -> Optional[Dict[str, Any]]:
    """The player a chat line came from (sender_text = the sender name part,
    "2 [PlayerX]" -> the player 2).

    First the number in front of the name, then the exact name, then the
    name without the number, brackets and symbols. Only a single match counts.
    """
    sender = (sender_text or '').strip()
    if not sender:
        return None
    if entries is None:
        entries = without_host(roster())
    match = re.match(r'\s*(\d{1,4})\b', sender)
    if match:
        number = int(match.group(1))
        found = [e for e in entries if server_id(e) == number]
        if len(found) == 1:
            return found[0]
    found = [e for e in entries if sender in _entry_names(e)]
    if len(found) == 1:
        return found[0]
    plain = _plain(sender)
    if plain:
        found = [e for e in entries
                 if plain in {_plain(n) for n in _entry_names(e)}]
        if len(found) == 1:
            return found[0]
    return None


def identity_snapshot() -> Dict[str, Any]:
    """Everything the Relay window shows, read in one go. Never raises."""
    snap: Dict[str, Any] = {'problem': '', 'total': 0, 'players': [],
                            'me': None, 'way': '', 'tries': [],
                            'plus': getattr(babase.app, 'plus', None) is not None}
    try:
        entries, problem = roster_read()
        snap['problem'] = problem
        snap['total'] = len(entries)
        players = without_host(entries)
        snap['players'] = players
        me, way, tries = own_entry_way(players)
        snap.update(me=me, way=way, tries=tries)
    except Exception:
        _report('Relay: error reading the identity')
        snap['problem'] = 'identity read failed'
    return snap


# ---------------------------------------------------------------------------
# Relay traffic (stage 3): the typed /Marsh command, sending, receiving, log
# ---------------------------------------------------------------------------
# Nothing here shows a screen message about the traffic of other players.
# The only local messages answer a command the player typed himself.

_relay_log: deque = deque(maxlen=RELAY_LOG_MAX)
_relay_log_version = [0]
_relay_seen: 'OrderedDict[bytes, bool]' = OrderedDict()
# (friend client id, code) -> time until which I wait for his answer
_relay_waits: Dict[Tuple[int, str], float] = {}
# (friend client id, code) -> (ok, time): the last answer (stage 4 uses it)
_relay_answers: Dict[Tuple[int, str], Tuple[bool, float]] = {}


def relay_log_add(text: str) -> None:
    """Remember one relay event (only the last RELAY_LOG_MAX are kept)."""
    try:
        _relay_log.append(time.strftime('%H:%M:%S') + ' ' + str(text))
        _relay_log_version[0] += 1
    except Exception:
        _report('Relay: error writing the log')


def relay_log_lines() -> List[str]:
    """The log, newest first."""
    try:
        return list(reversed(list(_relay_log)))
    except Exception:
        return []


def chat_blocked(message: Any) -> bool:
    """True = the mod must never send this line itself or for others: a bare 1 or 2,
    anything that contains "gift", or the sell command (s / sell), in any
    letter case, with any prefix, spacing or punctuation."""
    try:
        text = unicodedata.normalize('NFKC', str(message))
        # invisible characters (zero width, direction marks) are dropped
        text = ''.join(c for c in text
                       if unicodedata.category(c) != 'Cf').lower().strip()
        if text.startswith('~'):
            return False      # sealed mod traffic, not a server command
        words = re.findall(r'[^\W_]+', text)
        if not words:
            return False
        joined = ''.join(words)
        if joined.isdecimal() and int(joined) in (1, 2):
            return True       # also Persian / Arabic digits
        if 'gift' in joined:
            return True
        return words[0] in ('s', 'sell')
    except Exception:
        return True           # cannot check = do not send


def _relay_say(text: str) -> bool:
    """Send a chat line through the ORIGINAL chat function (never the hook)."""
    try:
        if chat_blocked(text):
            relay_log_add('blocked by the anti-theft filter')
            return False
        fn = _orig_chatmessage
        if not callable(fn):
            fn = _find_call('chatmessage')
        if not callable(fn):
            return False
        fn(text)
        puppet_touch()
        return True
    except Exception:
        _report('Relay: error sending a chat line')
        return False


def _is_cid(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _who(entry: Optional[Dict[str, Any]]) -> str:
    """Short 'number name' of a player for the log."""
    if not entry:
        return '?'
    return _short_text(f'{server_id(entry)} {clean_name(entry)}', 16)


def _relay_prune_waits(now: float) -> None:
    for key, until in list(_relay_waits.items()):
        if until + 5.0 <= now:
            del _relay_waits[key]


# ---------------------------------------------------------------------------
# Limits (stage 4): who cannot use a code again, followed from the chat
# ---------------------------------------------------------------------------
# (player key, code) -> {'expires': time, ...}. Memory only.

RELAY_PENDING_SECONDS = 3.0   # a friend just asked is not asked again for this long
_limits: Dict[Tuple[str, str], Dict[str, Any]] = {}
_limit_unknown: set = set()   # sender names already reported as not found


def limit_normalize(word: str) -> str:
    """'Sh', '/sh', '.SH', '%sh' -> 'sh' (one optional leading prefix)."""
    word = (word or '').strip()
    if word and word[0] in CODE_PREFIXES_LIMIT:
        word = word[1:]
    return word.lower()


def limit_parse(text: Any) -> Optional[Tuple[str, int]]:
    """A chat text like "/sh 3" -> (code, seconds), or None. Only codes of the
    table with seconds > 0 count. A bare word ("sh" inside a sentence) counts
    only if a player number follows it."""
    words = str(text or '').split()
    if not words:
        return None
    first = words[0]
    code = limit_normalize(first)
    seconds = relay_codes().get(code)
    if not isinstance(seconds, int) or seconds <= 0:
        return None
    has_prefix = first[:1] in CODE_PREFIXES_LIMIT
    has_number = (len(words) > 1
                  and re.fullmatch(r'[0-9]{1,4}', words[1]) is not None)
    if not (has_prefix or has_number):
        return None
    return code, seconds


def limit_start(entry: Dict[str, Any], code: str, seconds: int,
                source: str) -> bool:
    """Start the limit of a code on a player. A repeat while it runs does not
    restart it. True if a new limit began."""
    now = time.time()
    tkey = target_key(entry)
    old = _limits.get((tkey, code))
    if old is not None and old['expires'] > now:
        return False
    _limits[(tkey, code)] = {'expires': now + seconds, 'code': code,
                             'seconds': seconds}
    relay_log_add(f'limit {code} {seconds}s on {_who(entry)} ({source})')
    return True


def limit_active(tkey: str, code: str, now: Optional[float] = None) -> bool:
    if now is None:
        now = time.time()
    limit = _limits.get((tkey, code))
    return limit is not None and limit['expires'] > now


def own_limited(code: str, own_key: Optional[str]) -> bool:
    """True if I am limited on this code right now."""
    return own_key is not None and limit_active(own_key, code)


def limits_prune() -> None:
    """Forget the limits that have run out."""
    now = time.time()
    for key, limit in list(_limits.items()):
        if limit['expires'] <= now:
            del _limits[key]


def limits_forget_code(code: str) -> None:
    """A code was removed from the table: drop its running limits."""
    for key in [k for k in _limits if k[1] == code]:
        del _limits[key]


def limits_check_line(sender_text: str, text: str) -> None:
    """A chat line "Sender: text": start the limit of its code (if any) for
    the sender. Never shows anything on the screen."""
    parsed = limit_parse((text or '').strip())
    if parsed is None:
        return
    code, seconds = parsed
    players = without_host(roster())
    entry = sender_entry(sender_text, players)
    if entry is None:
        name = _short_text(sender_text.strip(), 20)
        if name not in _limit_unknown and len(_limit_unknown) < 20:
            _limit_unknown.add(name)
            relay_log_add(f'limit {code}: sender "{name}" not found')
        return
    limit_start(entry, code, seconds, 'chat')


def limits_note_typed(message: Any) -> None:
    """A chat line I typed myself: if it is a code, start MY limit."""
    parsed = limit_parse(str(message).strip())
    if parsed is None:
        return
    own = own_entry(without_host(roster()))
    if own is not None:
        limit_start(own, parsed[0], parsed[1], 'me')


# ---------------------------------------------------------------------------
# My own code line (Marshmello stage 4): hand the code to my friends when I
# was already limited on it
# ---------------------------------------------------------------------------
# One function, my_line_observe(text, route), is called by the typed hook
# (route 'typed') and by the chat scan for lines of my own sender (route
# 'scan'). It runs BEFORE the limit of the line is registered. Decisions are
# pure (myline_parse, myline_gate, myline_decide). Log only, never the screen.

MYLINE_PREFIXES = ('%', '.')       # what must stand before the code
MYLINE_DEDUPE_SECONDS = 3.0        # the same (code, number) is handled once
MYLINE_SELF_SECONDS = 8.0          # lines the mod sent itself are ignored

# (code, number) -> time handled (either route)
_myline_handled: Dict[Tuple[str, int], float] = {}
# (code, number) -> time the mod sent that line itself
_myline_self: Dict[Tuple[str, int], float] = {}


def myline_parse(text: Any, codes: Dict[str, int]
                 ) -> Optional[Tuple[str, int]]:
    """\"%fr 154\" or \".fr 154\" -> ('fr', 154), else None. Exactly two words,
    the prefix is required (% or .), the code is in the table, the number has
    1-4 digits. '/Marsh ...', '/mc', '~r1~...' and a bare reply never match."""
    words = str(text or '').split()
    if len(words) != 2:
        return None
    first, second = words
    if first[:1] not in MYLINE_PREFIXES:
        return None
    code = first[1:].lower()
    if not code or code not in codes:
        return None
    if re.fullmatch(r'[0-9]{1,4}', second) is None:
        return None
    return code, int(second)


def myline_gate(code: str, number: int, route: str, now: float,
                handled: Dict[Tuple[str, int], float],
                selfsent: Dict[Tuple[str, int], float]) -> str:
    """Pure state step (the two dicts are changed). Returns 'dedupe' (handled
    in the last 3 s by either route), 'self' (a line the mod sent itself;
    only the scan route consumes it) or 'go' (and the line is marked as
    handled). Old entries are pruned."""
    for key, when in list(handled.items()):
        if now - when >= MYLINE_DEDUPE_SECONDS:
            del handled[key]
    for key, when in list(selfsent.items()):
        if now - when >= MYLINE_SELF_SECONDS:
            del selfsent[key]
    key = (code, number)
    if key in handled:
        return 'dedupe'
    if route == 'scan' and key in selfsent:
        del selfsent[key]
        return 'self'
    handled[key] = now
    return 'go'


def myline_decide(relay_on: bool, keys_ready: bool, me_known: bool,
                  target_known: bool, target_is_me: bool,
                  was_limited: bool) -> Tuple[str, str]:
    """Pure decision. ('relay', '') or ('none', reason). Anything unknown =
    nothing (fail open)."""
    if not relay_on:
        return ('none', 'relay off')
    if not me_known:
        return ('none', 'me unknown')
    if not target_known:
        return ('none', 'target not found')
    if target_is_me:
        return ('none', 'target is me')
    if not was_limited:
        return ('none', 'free')
    if not keys_ready:
        return ('none', 'key not ready')
    return ('relay', '')


def myline_self_note(text: Any) -> None:
    """Call right BEFORE the mod sends a code line itself, so the scan does
    not take it for a line of mine. Never raises."""
    try:
        parsed = myline_parse(text, relay_codes())
        if parsed is not None:
            _myline_self[parsed] = time.time()
    except Exception:
        _report('Relay: error noting a line sent by the mod')


def myline_self_forget(text: Any) -> None:
    """The send failed: drop the note made by myline_self_note."""
    try:
        parsed = myline_parse(text, relay_codes())
        if parsed is not None:
            _myline_self.pop(parsed, None)
    except Exception:
        _report('Relay: error dropping a line note')


def my_line_observe(text: Any, route: str) -> None:
    """My own line (route 'typed' or 'scan'). Never raises, never writes to
    the screen (auto_start may show its normal 'Asked ...' message for the
    friend job). Must be called BEFORE the limit of the line is registered."""
    try:
        _my_line_observe(text, route)
    except Exception:
        _report('Relay: error in my own line')


def _my_line_observe(text: Any, route: str) -> None:
    return          # executor only

# ---------------------------------------------------------------------------
# Auto-Counter (Marshmello stage 2): answer a code used on ME with its pair
# ---------------------------------------------------------------------------
# "Sender: %fr 154" (154 = my client id or my server number) -> I send the
# paired reply ("u"), or, if I am limited on it, my friends send it for me.
# Decisions are pure (counter_decide); counter_handle_line does the work.
# Only the Log is written here, never the screen.

CFG_COUNTER_ON = 'Marsh Counter On'
CFG_COUNTER_PAIRS = 'Marsh Counter Pairs'   # dict: code -> reply text
DEFAULT_COUNTER_PAIRS = {'fr': 'u', 'cu': 'h'}   # the ONLY codes answered
# Anti-spam (always on, no switch): the same player using the same code again
# before its time ran out gets no answer and is blocked for that code.
COUNTER_BLOCK_SECONDS = 60
_counter_blocked: Dict[Tuple[str, str], float] = {}   # (sender, code) -> until
COUNTER_REPLY_MAX = 40              # longest reply text
COUNTER_ANSWERED_KEEP = 3600.0      # seconds an "answered" time is kept
COUNTER_UNKNOWN_LOG_GAP = 30.0      # "me unknown" is logged at most this often

# (sender key, code) -> time I answered (memory only)
_counter_answered: Dict[Tuple[str, str], float] = {}
_counter_unknown_logged = [0.0]


def counter_enabled() -> bool:
    """The Auto-Counter switch. A saved value that is not a bool = off."""
    try:
        value = babase.app.config.get(CFG_COUNTER_ON, False)
        return value if isinstance(value, bool) else False
    except Exception:
        return False


def counter_set_enabled(value: bool) -> bool:
    """Save the Auto-Counter switch. False if it could not be saved."""
    try:
        babase.app.config[CFG_COUNTER_ON] = bool(value)
    except Exception:
        _report('Relay: error setting the Auto-Counter value')
        return False
    return _config_commit()


def counter_reply_code(reply: Any) -> str:
    """The code a reply text sends: its first word, normalized ('' if none)."""
    try:
        words = str(reply or '').split()
        return limit_normalize(words[0]) if words else ''
    except Exception:
        return ''


def counter_reply_valid(reply: Any, codes: Dict[str, int]) -> bool:
    """One line, 1-COUNTER_REPLY_MAX chars, no control chars, no '~', and its
    first word is a code of the table."""
    try:
        if (not isinstance(reply, str)
                or not 1 <= len(reply) <= COUNTER_REPLY_MAX
                or '~' in reply):
            return False
        for ch in reply:
            if ch < ' ' or '\x7f' <= ch <= '\x9f' or ch in '\u2028\u2029':
                return False
        return counter_reply_code(reply) in codes
    except Exception:
        return False


def counter_pairs() -> Dict[str, str]:
    """Always exactly Fr and Cu (Fl and others are dropped). A reply saved
    by the player for one of them is kept."""
    pairs = dict(DEFAULT_COUNTER_PAIRS)
    try:
        value = babase.app.config.get(CFG_COUNTER_PAIRS)
        if isinstance(value, dict):
            codes = dict(relay_codes())
            codes.setdefault('h', 0)
            for code in pairs:
                if counter_reply_valid(value.get(code), codes):
                    pairs[code] = value[code]
    except Exception:
        _report('Relay: error reading the counter pairs')
    return pairs

def counter_pair_set(code: Any, reply: Any) -> bool:
    """Add or change a pair. False (nothing saved) if code or reply is bad
    or the config could not be saved."""
    try:
        code = str(code).strip().lower()
        codes = dict(relay_codes())
        codes.setdefault('h', 0)
        if (code not in DEFAULT_COUNTER_PAIRS
                or not counter_reply_valid(reply, codes)):
            return False
        pairs = counter_pairs()
        pairs[code] = reply
        babase.app.config[CFG_COUNTER_PAIRS] = dict(pairs)
    except Exception:
        _report('Relay: error setting a counter pair')
        return False
    return _config_commit()


def counter_pair_remove(code: Any) -> bool:
    """Remove a pair. False if the config could not be saved."""
    try:
        code = str(code).strip().lower()
        pairs = counter_pairs()
        pairs.pop(code, None)
        babase.app.config[CFG_COUNTER_PAIRS] = dict(pairs)
    except Exception:
        _report('Relay: error removing a counter pair')
        return False
    return _config_commit()


def counter_parse(text: Any, codes: Dict[str, int]
                  ) -> Optional[Tuple[str, int]]:
    """Same rule as limit_parse, but with the codes table given (pure)."""
    words = str(text or '').split()
    if not words:
        return None
    first = words[0]
    code = limit_normalize(first)
    seconds = codes.get(code)
    if not isinstance(seconds, int) or isinstance(seconds, bool) \
            or seconds <= 0:
        return None
    has_prefix = first[:1] in CODE_PREFIXES_LIMIT
    has_number = (len(words) > 1
                  and re.fullmatch(r'[0-9]{1,4}', words[1]) is not None)
    if not (has_prefix or has_number):
        return None
    return code, seconds


def counter_number(text: Any) -> Optional[int]:
    """The player number right after the code word ("%fr 7" -> 7), or None."""
    words = str(text or '').split()
    if len(words) > 1 and re.fullmatch(r'[0-9]{1,4}', words[1]):
        return int(words[1])
    return None


def counter_decide(text: Any, sender_key: Optional[str],
                   sender_cid: Optional[int], own_key: Optional[str],
                   own_cid: Optional[int], own_sid: Optional[int],
                   pairs: Dict[str, str], codes: Dict[str, int],
                   now: float, answered: Dict[Tuple[str, str], float],
                   limited_on_reply: bool, relay_on: bool) -> Tuple:
    """Pure decision. Returns ('none', reason), ('send', reply, reply_code)
    or ('relay', reply_code). Rules in order: a) a code line, b) aimed at my
    client id or server number, c) not from me, d) the code has a pair,
    e) not answered to this sender for this code within its limit time,
    f) limited on the reply code: relay (if on), g) else send.
    The reasons 'not a code' and 'not for me' are not logged by the caller.
    Unknown me / unknown sender (not in the spec's list) give 'me unknown' /
    'sender unknown'."""
    parsed = counter_parse(text, codes)                         # a
    if parsed is None:
        return ('none', 'not a code')
    code, seconds = parsed
    number = counter_number(text)
    if number is None:
        return ('none', 'not for me')
    if own_cid is None and own_sid is None:
        return ('none', 'me unknown')
    if number != own_cid and number != own_sid:                 # b
        return ('none', 'not for me')
    if sender_key is None:                                      # c
        return ('none', 'sender unknown')
    if sender_key == own_key or (sender_cid is not None
                                 and sender_cid == own_cid):
        return ('none', 'sender is me')
    reply = pairs.get(code)                                     # d
    if not isinstance(reply, str) or not reply:
        return ('none', 'no pair')
    reply_code = counter_reply_code(reply)
    if reply_code not in codes:
        return ('none', 'bad pair')
    last = answered.get((sender_key, code))                     # e
    if last is not None and now - last < seconds:
        return ('none', 'repeat')
    if limited_on_reply:                                        # f
        if relay_on:
            return ('relay', reply_code)
        return ('none', 'limited, relay off')
    return ('send', reply, reply_code)                          # g


def _counter_relay_start(code: str, target_cid: int, target_sid: int) -> None:
    """Start the friend search (the same job as auto_start) but WITHOUT the
    'Asked ...' screen message: this traffic is not something I typed."""
    _auto_counter[0] += 1
    job = {'id': _auto_counter[0], 'code': code, 'target_cid': target_cid,
           'target_sid': target_sid, 'tried': set(), 'token': 0,
           'waiting': None, 'announced': True}
    _auto_jobs[job['id']] = job
    relay_log_add(f'auto {code}: I am limited, looking for a friend '
                  f'(target {target_sid})')
    _auto_next(job)


def counter_handle_line(sender_text: str, text: str) -> None:
    """A chat line "Sender: text": answer it if it is a code used on me.
    Reads the roster once. Never raises, never writes to the screen."""
    try:
        _counter_handle_line(sender_text, text)
    except Exception:
        _report('Relay: error in the Auto-Counter')


def _counter_handle_line(sender_text: str, text: str) -> None:
    if not counter_enabled():
        return
    codes = dict(relay_codes())
    codes.setdefault('h', 0)             # the reply to Cu (0 = no limit)
    parsed = counter_parse(text, codes)
    if parsed is None or counter_number(text) is None:
        return                           # not a code line aimed at a player
    code = parsed[0]
    now = time.time()
    for key, when in list(_counter_answered.items()):
        if now - when > COUNTER_ANSWERED_KEEP:
            del _counter_answered[key]
    entries, problem = roster_read()
    players = without_host(entries)
    own = None if problem else own_entry(players)
    own_cid = own.get('client_id') if own is not None else None
    if not _is_cid(own_cid):
        own, own_cid = None, None
    own_key = target_key(own) if own is not None else None
    own_sid = server_id(own) if own is not None else None
    sender = None if problem else sender_entry(sender_text, players)
    sender_key = target_key(sender) if sender is not None else None
    sender_cid = sender.get('client_id') if sender is not None else None
    pairs = counter_pairs()
    reply_code = counter_reply_code(pairs.get(code))
    limited = bool(own_key is not None and reply_code
                   and own_limited(reply_code, own_key))
    decision = counter_decide(text, sender_key, sender_cid, own_key, own_cid,
                              own_sid, pairs, codes, now, _counter_answered,
                              limited, relay_enabled())
    who = _who(sender) if sender is not None else _short_text(
        (sender_text or '').strip(), 16)
    spam_key = (sender_key, code)
    if decision[0] != 'none' or decision[1] == 'repeat':
        if _counter_blocked.get(spam_key, 0.0) > now:
            relay_log_add(f'anti-spam: {who} is blocked for {code}')
            return
        if decision[0] == 'none':        # repeated too early
            _counter_blocked[spam_key] = now + COUNTER_BLOCK_SECONDS
            relay_log_add(f'anti-spam: {who} blocked for {code}')
            return
    if decision[0] == 'none':
        reason = decision[1]
        if reason in ('not a code', 'not for me'):
            return
        if reason == 'me unknown':
            if now - _counter_unknown_logged[0] < COUNTER_UNKNOWN_LOG_GAP:
                return
            _counter_unknown_logged[0] = now
        relay_log_add(f'counter {code} from {who}: skipped ({reason})')
        return
    if decision[0] == 'send':
        reply, rcode = decision[1], decision[2]
        myline_self_note(reply)
        if not _relay_say(reply):
            myline_self_forget(reply)
            relay_log_add(f'counter {code} from {who}: chat function failed')
            return
        _counter_answered[(sender_key, code)] = now
        seconds = codes.get(rcode, 0)
        if seconds > 0 and own is not None:
            limit_start(own, rcode, seconds, 'counter')
        relay_log_add(f'counter {code} from {who}: sent '
                      f'"{_short_text(reply, 20)}"')
        return
    # limited on my reply: executor only, nobody is asked
    relay_log_add(f'counter {code} from {who}: skipped (I am limited)')


# ---------------------------------------------------------------------------
# Automatic mode (stage 4): /Marsh <target> <code>
# ---------------------------------------------------------------------------
# One "job" per typed command. It asks one friend at a time; @no or silence
# for RELAY_REQUEST_WAIT seconds moves on to the next friend.

# (friend key, code) -> time until which he is not asked again
_relay_pending: Dict[Tuple[str, str], float] = {}
_auto_jobs: Dict[int, Dict[str, Any]] = {}
# (friend client id, code) -> job id that waits for his answer
_auto_waiting: Dict[Tuple[int, str], int] = {}
_auto_counter = [0]


def relay_pick_friend(code: str, own: Dict[str, Any], target: Dict[str, Any],
                      players: List[Dict[str, Any]], tried: set,
                      now: Optional[float] = None) -> Optional[Dict[str, Any]]:
    """The first friend of my whitelist (list order) who is in the server, is
    not me, is not the target, is not limited on the code, was not asked in
    the last RELAY_PENDING_SECONDS and is not in `tried` (already asked for
    this command). None if nobody is left."""
    if now is None:
        now = time.time()
    own_key = target_key(own)
    target_k = target_key(target)
    present: Dict[str, Dict[str, Any]] = {}
    for entry in players:
        present.setdefault(target_key(entry), entry)
    for key, until in list(_relay_pending.items()):
        if until <= now:
            del _relay_pending[key]
    for tkey in relay_whitelist():
        friend = present.get(tkey)
        if friend is None or not _is_cid(friend.get('client_id')):
            continue
        if tkey == own_key or tkey == target_k:
            continue
        if friend.get('client_id') == target.get('client_id'):
            continue
        if tkey in tried:
            continue
        if limit_active(tkey, code, now):
            continue
        if _relay_pending.get((tkey, code), 0.0) > now:
            continue
        return friend
    return None


def _auto_finish(job: Dict[str, Any]) -> None:
    waiting = job.get('waiting')
    if waiting is not None and _auto_waiting.get(waiting) == job['id']:
        del _auto_waiting[waiting]
    job['waiting'] = None
    _auto_jobs.pop(job['id'], None)


def _auto_ask(job: Dict[str, Any], keys: Tuple[bytes, bytes],
              own: Dict[str, Any], target: Dict[str, Any],
              friend: Dict[str, Any]) -> bool:
    return False    # executor only: nothing is ever asked

def _auto_step(job: Dict[str, Any]) -> None:
    """Ask the next friend. Nobody left (or nothing possible): stop quietly."""
    if _auto_jobs.get(job['id']) is not job:
        return
    code = job['code']
    keys = relay_keys()
    if keys is None:
        relay_log_add(f'auto {code}: stopped (key not ready)')
        _auto_finish(job)
        return
    entries, problem = roster_read()
    players = without_host(entries)
    own = own_entry(players)
    if problem or own is None or not _is_cid(own.get('client_id')):
        relay_log_add(f'auto {code}: stopped (players or me not found)')
        _auto_finish(job)
        return
    target = next((e for e in players
                   if e.get('client_id') == job['target_cid']), None)
    if target is None:
        relay_log_add(f'auto {code}: stopped (target left)')
        _auto_finish(job)
        return
    while True:
        friend = relay_pick_friend(code, own, target, players, job['tried'])
        if friend is None:
            relay_log_add(f'auto {code}: nobody left')
            _auto_finish(job)
            return
        job['tried'].add(target_key(friend))
        if _auto_ask(job, keys, own, target, friend):
            return


def _auto_next(job: Dict[str, Any]) -> None:
    try:
        _auto_step(job)
    except Exception:
        _report('Relay: error asking the next friend')
        _auto_finish(job)


def _auto_timeout(job_id: int, token: int) -> None:
    """RELAY_REQUEST_WAIT seconds passed: if the friend is still silent, ask
    the next one."""
    try:
        job = _auto_jobs.get(job_id)
        if job is None or job['token'] != token or job['waiting'] is None:
            return                              # answered, or finished
        waiting = job['waiting']
        job['waiting'] = None
        if _auto_waiting.get(waiting) == job_id:
            del _auto_waiting[waiting]
        _relay_waits.pop(waiting, None)
        relay_log_add(f'auto {job["code"]}: no answer in '
                      f'{int(RELAY_REQUEST_WAIT)}s, asking the next')
        _auto_next(job)
    except Exception:
        _report('Relay: error in the auto timeout')


def auto_reply(replier_cid: int, code: str, ok: bool,
               entry: Optional[Dict[str, Any]]) -> None:
    """A valid answer of a friend (already matched to my request by the
    stage-3 checks). If an automatic job waits for it: @ok ends the job,
    @no asks the next friend."""
    job_id = _auto_waiting.pop((replier_cid, code), None)
    job = _auto_jobs.get(job_id) if job_id is not None else None
    if job is None or job['waiting'] != (replier_cid, code):
        return                                  # a manual request: no job
    job['waiting'] = None
    job['token'] += 1                           # cancels the timeout
    if ok:
        relay_log_add(f'auto {code}: done by {_who(entry)}')
        _auto_finish(job)
        return
    relay_log_add(f'auto {code}: {_who(entry)} said no, asking the next')
    _auto_next(job)


def auto_start(code: str, target_cid: int, target_sid: int) -> None:
    """Start the friend search for one command."""
    _auto_counter[0] += 1
    job = {'id': _auto_counter[0], 'code': code, 'target_cid': target_cid,
           'target_sid': target_sid, 'tried': set(), 'token': 0,
           'waiting': None, 'announced': False}
    _auto_jobs[job['id']] = job
    relay_log_add(f'auto {code}: I am limited, looking for a friend '
                  f'(target {target_sid})')
    _auto_next(job)


def _relay_send_code(code: str, target_entry: Any,
                     unknown_ok: bool) -> Tuple[str, str]:
    return 'fail', 'This version only executes commands'

def relay_send_code(code: Any, target_entry: Any,
                    unknown_ok: bool = False) -> Tuple[str, str]:
    """Send one code to one player. Returns (status, text):
    'sent' (I sent it), 'asked' (my friends are asked), 'unknown' (code not
    in the table and unknown_ok is False: nothing sent) or 'fail' (text says
    why). Never raises."""
    try:
        return _relay_send_code(code, target_entry, unknown_ok)
    except Exception:
        _report('Relay: error sending a code')
        return 'fail', 'Relay: error (see the log)'


def _auto_command(words: List[str]) -> None:
    """/Marsh <target> <code>: if I am free, send it myself; if not, ask my
    friends one by one. A thin wrapper over relay_send_code."""
    if not relay_enabled():
        _local_message('Relay is off')
        return
    if re.fullmatch(r'[0-9]{1,4}', words[0]) is None:
        _local_message('Numbers only: /Marsh target code')
        return
    code_text = words[1]
    if not relay_code_valid(code_text):
        _local_message('Bad code (letters and digits, 1-12)')
        return
    code = code_text.lower()
    if relay_codes().get(code) is None:
        _local_message(f'Code {code} is not allowed')
        return
    entries, problem = roster_read()
    players = without_host(entries)
    if problem or not players:
        _local_message('Players not found')
        return
    match = [e for e in players if server_id(e) == int(words[0])]
    if len(match) != 1:
        _local_message(f'Player {int(words[0])} not found')
        return
    status, text = relay_send_code(code, match[0])
    if status != 'asked':
        _local_message(text)


def relay_command(words: List[str]) -> None:
    """The typed command /Marsh <words>. Shows ONE short local message when
    a check fails. Never raises."""
    try:
        _relay_command(words)
    except Exception:
        _report('Relay: error in the /Marsh command')
        _local_message('Relay: error (see the log)')


def _relay_command(words: List[str]) -> None:
    _local_message('This version only executes commands')

def _relay_send_reply(keys: Tuple[bytes, bytes], ok: bool, code: str,
                      requester_cid: int, own_cid: int) -> bool:
    """Tell the one who asked: done (@ok) or refused (@no)."""
    try:
        plain_reply = _relay_reply_build(
            ok, code, requester_cid, own_cid, time.time())
        message = _relay_encrypt(keys, plain_reply)
        if len(message) > RELAY_MAX_LEN:
            relay_log_add(f'reply not sent: too long ({len(message)})')
            return False
        said = _relay_say(message)
        relay_log_add(f'SENT reply: {plain_reply}' if said
                      else 'reply not sent: chat function failed')
        return said
    except Exception:
        _report('Relay: error answering a request')
        return False


def _relay_accept_new_code(code: str, asker: Dict[str, Any]) -> bool:
    """Friend side: a whitelisted friend asks for a code I do not know. If
    Accept-new is on and fewer than RELAY_PENDING_MAX codes are pending, the
    code is added with 0 seconds and marked pending. True if added."""
    try:
        if not relay_accept_new() or not relay_code_valid(code):
            return False
        key = code.lower()
        pending = relay_pending()
        if key not in pending and len(pending) >= RELAY_PENDING_MAX:
            return False
        data = relay_codes()
        data[key] = 0
        babase.app.config[CFG_RELAY_PENDING] = (
            pending if key in pending else pending + [key])
        if not relay_codes_save(data):
            return False
        relay_log_add(f'added {key} from {_who(asker)} (needs a time)')
        _local_message(_short_text(
            f'{clean_name(asker)} added code {key}. '
            'Set a time in Relay > Codes', 90))
        return True
    except Exception:
        _report('Relay: error accepting a new code')
        return False


def _relay_perform(code: str, target_cid: int, asker: Dict[str, Any],
                   players: List[Dict[str, Any]],
                   own: Dict[str, Any]) -> Tuple[bool, str]:
    """Do what a friend asked if every rule allows it: (True, '') or
    (False, reason). Reasons include 'limited' (I am limited on the code)."""
    if not relay_enabled():
        return False, 'relay is off'
    # No whitelist check: whoever opened the message with the Relay Key may
    # ask (the key is the permission).
    seconds = relay_codes().get(code)
    if seconds is None:
        if not _relay_accept_new_code(code, asker):
            return False, 'code not allowed'
        seconds = 0
    limits_prune()
    if own_limited(code, target_key(own)):
        return False, 'limited'
    target = next((e for e in players if e.get('client_id') == target_cid),
                  None)
    if target is None:
        return False, 'target not in the server'
    if target.get('client_id') == own.get('client_id'):
        return False, 'target is me'
    if not _is_cid(target.get('client_id')):
        _local_message('Relay: bad client id, nothing sent')
        return False, 'target has no client id'
    myline_self_note(code_line(code, target['client_id']))
    if not _relay_say(code_line(code, target['client_id'])):
        myline_self_forget(code_line(code, target['client_id']))
        return False, 'chat function failed'
    if seconds > 0:
        limit_start(own, code, seconds, 'me')   # my own limit starts now
    return True, ''


def relay_handle_reply(reply: Tuple[bool, str, int, int, int],
                       sender_text: str, players: List[Dict[str, Any]],
                       own: Dict[str, Any]) -> None:
    """The answer of a friend to a request of mine. Stage 3: only recorded
    (in memory and in the log); stage 4 will use `_relay_answers`."""
    ok, code, requester_cid, replier_cid, stamp = reply
    code = code.lower()
    now = time.time()
    if own.get('client_id') != requester_cid:
        if replier_cid != own.get('client_id'):
            relay_log_add(f'reply {code} not for me (for client '
                          f'{requester_cid}, I am {own.get("client_id")})')
        return                                  # an answer for someone else
    if abs(now - stamp) > RELAY_MAX_AGE:
        relay_log_add(f'reply ignored: too old by {int(abs(now - stamp))} s '
                      '(check both clocks)')
        return
    entry = sender_entry(sender_text, players)
    if entry is None or entry.get('client_id') != replier_cid:
        # only a friend I asked can have a request waiting: use the client
        # id inside the message when the chat name does not match
        entry = next((e for e in players
                      if e.get('client_id') == replier_cid), None)
        if entry is None:
            relay_log_add(f'reply ignored: client {replier_cid} is not in '
                          'the server')
            return
    until = _relay_waits.pop((replier_cid, code), None)
    if until is None or until <= now:
        relay_log_add(f'reply ignored: not waiting for {code} from '
                      f'{_who(entry)}')
        return
    _relay_answers[(replier_cid, code)] = (ok, now)
    relay_log_add(f"got @{'ok' if ok else 'no'} {code} from {_who(entry)}")
    try:
        auto_reply(replier_cid, code, ok, entry)   # stage 4: automatic mode
    except Exception:
        _report('Relay: error handling an answer in automatic mode')


def _line_is_mine(sender_text: str) -> bool:
    """True when the chat line was written by me (for the log only)."""
    try:
        players = without_host(roster())
        own = own_entry(players)
        sender = sender_entry(sender_text, players)
        return (own is not None and sender is not None
                and target_key(sender) == target_key(own))
    except Exception:
        return False


def _fa_trusted(sender_text: str, players: List[Dict[str, Any]]) -> bool:
    """True only when the real chat sender is on my friends list."""
    entry = sender_entry(sender_text, players)
    return entry is not None and target_key(entry) in relay_whitelist()


# ---- Nexora "+" / assigned-player orders (executor only) ----------------------
# Plain text of the Relay line:
#   "+<asker cid>|<cid.cid>|<time base 36>|<command>"
# The exact command is sent only if Relay is on, the asker is in MY whitelist,
# my client id is listed, the line is fresh and the command is allowed.
ORDER_BLOCKED_WORDS = ('gift',)       # never sent for somebody else
ORDER_MAX_LEN = 60


def _order_parse(text: str) -> Optional[Tuple[int, List[int], int, str]]:
    if not (text or '').startswith('+'):
        return None
    parts = text[1:].split('|', 3)
    if len(parts) != 4:
        return None
    try:
        return (int(parts[0]), [int(c) for c in parts[1].split('.')],
                int(parts[2], 36) + RELAY_EPOCH, parts[3])
    except ValueError:
        return None


def _order_word(command: str) -> str:
    return command.split()[0][1:].lower()


def _order_safe(command: str) -> bool:
    command_ok = (len(command) > 1 and len(command) <= ORDER_MAX_LEN
                  and command[0] in CM_PREFIXES and command[1].isalpha())
    return (command_ok and '~' not in command
            and not any(ord(c) < 32 for c in command)
            and _order_word(command) not in ORDER_BLOCKED_WORDS
            and not chat_blocked(command))


def _order_handle(plain: str, sender_text: str,
                  players: List[Dict[str, Any]],
                  own: Dict[str, Any]) -> bool:
    """True = the line was an order (done or refused; see the Log tab)."""
    parsed = _order_parse(plain)
    if parsed is None:
        return False
    asker_cid, recipients, stamp, command = parsed
    if own.get('client_id') not in recipients:
        return True
    asker = sender_entry(sender_text, players)
    if asker is None or asker.get('client_id') != asker_cid:
        asker = next((e for e in players
                      if e.get('client_id') == asker_cid), None)
    reason = ''
    if not relay_enabled():
        reason = 'relay is off'
    elif asker is None:
        reason = 'asker not in the server'
    elif target_key(asker) not in relay_whitelist():
        reason = 'asker is not in my whitelist'
    elif abs(time.time() - stamp) > RELAY_MAX_AGE:
        reason = 'too old (check both clocks)'
    elif not _order_safe(command):
        reason = 'command not allowed'
    else:
        limits_prune()
        if own_limited(limit_normalize(command.split()[0]), target_key(own)):
            reason = 'I am limited'
    if reason:
        relay_log_add(f'order from "{sender_text}" refused: {reason}')
        return True
    myline_self_note(command)     # not a line of mine to relay again
    if not _relay_say(command):
        myline_self_forget(command)
        relay_log_add('order: chat function failed')
        return True
    limits_note_typed(command)    # my own limit starts now
    relay_log_add(f'did order of {_who(asker)}: {command}')
    return True


def relay_check_line(sender_text: str, text: str) -> None:
    """A chat line that may be a Relay message (request or answer). Anything
    not valid is ignored without a word and without any screen message."""
    if not isinstance(text, str) or not text.startswith(RELAY_PREFIX):
        return
    keys = relay_keys()
    if keys is None:
        relay_log_add(f'line from "{sender_text}" dropped: key not ready '
                      f'({relay_key_status()})')
        return                                  # key not ready
    opened = relay_open(keys, text)
    if opened is None:
        if _line_is_mine(sender_text):
            relay_log_add(f'MY OWN line came back unreadable (len '
                          f'{len(text)}): the chat/server changed it?')
        else:
            relay_log_add(f'line from "{sender_text}" dropped: cannot open '
                          f'(other version/secret, or text changed), '
                          f'len {len(text)}')
        return
    plain, ident = opened
    if ident in _relay_seen:
        relay_log_add(f'line from "{sender_text}" dropped: replay')
        return                                  # a replay
    _relay_seen[ident] = True
    while len(_relay_seen) > RELAY_SEEN_MAX:
        _relay_seen.popitem(last=False)
    players = without_host(roster())
    own = own_entry(players)
    if own is None or not _is_cid(own.get('client_id')):
        relay_log_add(f'line from "{sender_text}" dropped: I could not find '
                      'myself (see Relay > Test)')
        return
    mine = False
    try:
        who_entry = sender_entry(sender_text, players)
        mine = (who_entry is not None
                and target_key(who_entry) == target_key(own))
    except Exception:
        pass
    if mine:
        relay_log_add('echo: my own line came back readable')
    else:
        relay_log_add(f'RECV "{sender_text}": {plain}')
    order = _order_parse(plain)
    request = None if order else _relay_parse(plain)
    claimed = order[0] if order else request[3] if request else None
    if claimed is not None and not mine and _bl_blocked(
            sender_text, claimed, players):
        relay_log_add(f'blacklist: refused "{sender_text}"')
        return
    if (not mine and _relay_reply_parse(plain) is None
            and not _fa_trusted(sender_text, players)):
        relay_log_add(f'refused: "{sender_text}" is not my friend')
        return
    if _order_handle(plain, sender_text, players, own):
        return
    reply = _relay_reply_parse(plain)
    if reply is not None:
        relay_handle_reply(reply, sender_text, players, own)
        return
    parsed = _relay_parse(plain)
    if parsed is None:
        relay_log_add(f'line from "{sender_text}" dropped: bad format')
        return
    code, target_cid, recipient_cid, asker_cid, stamp = parsed
    code = code.lower()
    age = int(time.time() - stamp)
    if abs(time.time() - stamp) > RELAY_MAX_AGE:
        relay_log_add(f'request {code} from "{sender_text}" dropped: too old '
                      f'by {age} s (check both clocks)')
        return                                  # too old
    if own.get('client_id') != recipient_cid:
        if not mine:
            relay_log_add(f'request {code} not for me (meant for client '
                          f'{recipient_cid}, I am {own.get("client_id")})')
        return                                  # not for me
    asker = sender_entry(sender_text, players)
    if asker is None or asker.get('client_id') != asker_cid:
        # The key already proved who may ask: use the client id that is
        # inside the message when the chat name does not match.
        asker = next((e for e in players
                      if e.get('client_id') == asker_cid), None)
        if asker is None:
            relay_log_add(f'request {code} dropped: client {asker_cid} is '
                          'not in the server')
            return
        relay_log_add(f'request {code}: chat name "{sender_text}" did not '
                      'match, used the client id in the message')
    relay_log_add(f'request {code} from {_who(asker)} (age {age} s)')
    if not relay_code_valid(code):
        done, reason = False, 'bad code'
    else:
        done, reason = _relay_perform(code, target_cid, asker, players, own)
    if done:
        relay_log_add(f'did {code} for {_who(asker)} '
                      f'(target {target_cid})')
    else:
        relay_log_add(f'refused {code} from {_who(asker)}: {reason}')
    _relay_send_reply(keys, done, code, asker_cid, own['client_id'])


# ---------------------------------------------------------------------------
# ~s1~ group burst (received only; this mod never asks for one)
# ---------------------------------------------------------------------------
# (asker client id, code, target client id) -> the running job
_s1_jobs: Dict[Tuple[int, str, int], Dict[str, Any]] = {}


def _s1_parse(text: str) -> Optional[Tuple[str, str, int, int, List[int], int]]:
    """kind|code|target|asker|helper.helper|time (kind S = start, X = cancel)"""
    parts = (text or '').split('|')
    if len(parts) != 6 or parts[0] not in ('S', 'X') or not parts[1]:
        return None
    try:
        return (parts[0], parts[1].lower(), int(parts[2]), int(parts[3]),
                [int(n) for n in parts[4].split('.') if n],
                int(parts[5], 36) + RELAY_EPOCH)
    except ValueError:
        return None


def s1_check_line(sender_text: str, text: str) -> None:
    """A ~s1~ chat line. Nothing is shown on the screen (Log only)."""
    keys = relay_keys()
    if keys is None:
        relay_log_add('s1 dropped: key not ready')
        return
    opened = crypt_decrypt(keys, text[len(S1_PREFIX):])
    if opened is None or opened[1] in _relay_seen:
        return                              # other key, damaged or replay
    _relay_seen[opened[1]] = True
    while len(_relay_seen) > RELAY_SEEN_MAX:
        _relay_seen.popitem(last=False)
    parsed = _s1_parse(opened[0])
    if parsed is None:
        relay_log_add('s1 dropped: bad format')
        return
    kind, code, target_cid, asker_cid, helpers, stamp = parsed
    if abs(time.time() - stamp) > RELAY_MAX_AGE:
        relay_log_add(f's1 {code} dropped: too old (check both clocks)')
        return
    players = without_host(roster())
    own = own_entry(players)
    if own is None or own.get('client_id') == asker_cid:
        return
    if not _fa_trusted(sender_text, players):
        relay_log_add(f's1 refused: "{sender_text}" is not my friend')
        return
    if _bl_blocked(sender_text, asker_cid, players):
        relay_log_add(f'blacklist: refused "{sender_text}"')
        return
    key = (asker_cid, code, target_cid)
    if kind == 'X':
        if _s1_jobs.pop(key, None) is not None:
            relay_log_add(f's1 {code} cancelled')
        return
    if own.get('client_id') not in helpers or key in _s1_jobs:
        return
    asker = next((e for e in players
                  if e.get('client_id') == asker_cid), None)
    target = next((e for e in players
                   if e.get('client_id') == target_cid), None)
    if not relay_enabled():
        reason = 'relay is off'
    elif not relay_code_valid(code) or code not in relay_codes():
        reason = 'code not in Codes'
    elif asker is None or target is None:
        reason = 'player not in the server'
    elif target_cid == own.get('client_id'):
        reason = 'target is me'
    else:
        reason = ''
    if reason:
        relay_log_add(f's1 {code} refused: {reason}')
        return
    job = {'target': target_key(target), 'shots': 0}
    _s1_jobs[key] = job
    relay_log_add(f's1 {code} x{S1_SHOTS} from {_who(asker)}')
    _timer(S1_FIRST_DELAY, functools.partial(_s1_shoot, key, job))


def _s1_shoot(key: Tuple[int, str, int], job: Dict[str, Any]) -> None:
    if _s1_jobs.get(key) is not job:
        return                              # cancelled
    try:
        _asker_cid, code, target_cid = key
        players = without_host(roster())
        own = own_entry(players)
        target = next((e for e in players
                       if e.get('client_id') == target_cid), None)
        if (not relay_enabled() or own is None or target is None
                or any(e.get('client_id') == _asker_cid
                       and target_key(e) in relay_blacklist()
                       for e in players)
                or target_key(target) != job['target']):
            del _s1_jobs[key]
            relay_log_add(f's1 {code} stopped')
            return
        line = code_line(code, target_cid)
        myline_self_note(line)      # my own echo must not be relayed again
        if not _relay_say(line):
            myline_self_forget(line)
            del _s1_jobs[key]
            return
        seconds = relay_codes().get(code, 0)
        if seconds > 0:
            limit_start(own, code, seconds, 'me')
        job['shots'] += 1
        if job['shots'] >= S1_SHOTS:
            del _s1_jobs[key]
        else:
            _timer(S1_STEP, functools.partial(_s1_shoot, key, job))
    except Exception:
        _s1_jobs.pop(key, None)
        _report('Relay: error in the s1 burst')


# ---------------------------------------------------------------------------
# Puppet (V5 Beta2): lines about a chosen boss
# ---------------------------------------------------------------------------
CFG_PUPPET = 'Marsh Puppet'
PUPPET_SILENCE = 30.0       # seconds without a line of mine
PUPPET_JOIN_GAP = 30.0      # least time between two join / leave lines
PUPPET_LEAVE_CONFIRM = 2.0  # the boss must be missing this long
PUPPET_SETTLE = 5.0         # after joining a server the roster may be partial
PUPPET_FR_WINDOW = 5.0      # "u" must follow "fr" within this time
PUPPET_MOCK_GAP = 90.0      # least time between two mocking lines
PUPPET_NAME_MAX = 16
PUPPET_DEFAULTS = {'on': False, 'mode': 'boss', 'silence': True, 'join': True,
                   'defense': True, 'boss_key': '', 'boss_name': ''}

PUPPET_LINES = {
'ally': (
    'Marshmello stands together!',
    'One Marshmello, one family.',
    'Soft outside, unbreakable together.',
    'Touch one Marshmello, meet us all.',
    'Marshmello never leaves a friend behind.',
    'Together we are Marshmello!',
    'Sweet to friends, tough to enemies.',
    'Marshmello: many players, one heart.',
    'Your back is safe with Marshmello.',
    'We rise together, we fall together.',
    'No one fights alone in Marshmello.',
    'Marshmello is more than a name.',
    'Loyalty is the Marshmello way.',
    'United we bounce back!',
    'A friend in Marshmello is a friend forever.',
    'Marshmello power comes from unity.',
    'Stronger side by side. Marshmello!',
    'Marshmello helps, Marshmello wins.',
    "You can't melt our bond.",
    'Proud to be Marshmello.',
    'One calls, Marshmello answers.',
    'Small sweets, big alliance.',
    'Respect and trust: that is Marshmello.',
    'The Marshmello alliance never breaks.',
    'Join us in peace, stand with us in battle.',
),
'silence': (
    'My boss is the strongest person',
    '{boss} will kill you',
    'Just run, because my boss will come for you!',
    'Name of the boss = {boss}',
    'All hail {boss}!',
    'Nobody beats {boss}. Nobody.',
    'Respect {boss} or leave',
    '{boss} is watching you...',
    'I work for {boss}. Be nice.',
    'You are lucky {boss} is in a good mood',
    'Legends say {boss} never loses',
    '{boss} does not dodge. Bombs dodge {boss}',
    'Fear the name: {boss}',
    'My boss is built different',
    'One punch from {boss} and you are gone',
    'Think twice before touching my boss',
    '{boss} is the king of this map',
    'Bow down, {boss} rules here',
    'Friendly reminder: {boss} is the best',
    'You can hide, but not from {boss}',
    'My boss eats bombs for breakfast',
    '{boss} plays with one hand and still wins',
    'The strongest? Easy. {boss}',
    'Keep calm and fear {boss}',
    'I am small, but my boss is {boss}',
    'Messing with me = messing with {boss}',
    '{boss} has no rivals, only victims',
    'Watch your back, {boss} is coming',
    'Even the bombs are scared of {boss}',
    'My boss never misses',
    '{boss}: unbeatable since day one',
    'Want to live? Do not challenge {boss}',
    'The floor is lava, {boss} does not care',
    'Game rule number 1: {boss} wins',
    'Everyone practices. {boss} just wins.',
    'I would run if I were you. Love, {boss} fan',
    '{boss} is not a player, {boss} is a boss',
    'My boss can freeze you with one look',
    'Careful, {boss} remembers every hit',
    'Top 1 is taken. By {boss}.',
),
'join': (
    'ThE BoSs joined the game!',
    'ThE BoSs {boss} joined the game!',
    'Attention! {boss} has arrived',
    'The king is here. Welcome {boss}!',
    'Run! {boss} just joined',
    'Stand up, my boss is here',
    '-= {boss} is online =-',
    'Game over for you, {boss} is here',
    'Welcome back, boss!',
    'Red carpet for {boss}, please',
    'The legend {boss} has entered',
    'Now the real game begins. Hi {boss}!',
    'Warning: boss level unlocked',
    'My boss is back!',
    'Everybody behave, {boss} is here',
    '*** {boss} HAS ARRIVED ***',
    'Finally! I missed you, boss',
    'Hide your flags, {boss} is in',
    'The strongest just joined: {boss}',
    'At your service, boss',
),
'leave': (
    '-= Searching for my boss =-',
    'Boss? Where did you go?',
    'My boss left. You got lucky.',
    'Come back, {boss}!',
    'The server feels empty without {boss}',
    '{boss} left. Too easy for a boss',
    'Waiting for my boss...',
    'Do not celebrate, {boss} will return',
    'Boss went to rest. Kings need sleep',
    'Goodbye boss, see you soon',
    '-= Boss offline =-',
    'Has anyone seen {boss}?',
    'I will guard the place until {boss} is back',
    'You survived... for now',
    '{boss} got bored of winning',
    'Missing: one boss. Name: {boss}',
    'Enjoy the peace while it lasts',
    'My boss has left the building',
    'Loading boss... please wait',
    'Without {boss} I feel so alone',
),
'defense': (
    'My boss never stays frozen!',
    'Nice try, you cannot freeze my boss',
    'Ice? My boss is too hot for that',
    'Did you really try to freeze {boss}?',
    'LOL, that freeze did nothing',
    '{boss} broke your ice in one second',
    'Freeze failed. Please try again never',
    'Cute ice cube. Too bad.',
    'My boss laughs at your fr',
    'Error 404: frozen boss not found',
    'You freeze, {boss} unfreezes. Easy.',
    'Was that your best move?',
    'Save your fr, it does not work here',
    '{boss} is unfreezable!',
    'Too slow, my friend',
    'Your ice melts before it touches {boss}',
    'Winter is over, try something else',
    '{boss} said: no thanks, not cold today',
    'That was adorable. {boss} is free',
    'Freeze the boss? Dream on',
    'Ha! {boss} saw that coming',
    'Your fr went straight to the trash',
    'My boss has a heater inside',
    'Nice ice. {boss} will keep it for a drink',
    'Instant counter! That is my boss',
    'You tried. {boss} did not even notice',
    'Frozen for 0 seconds. Great job',
    'Better luck in your next life',
    '{boss} is faster than your fingers',
    'Ouch, that must be embarrassing',
    'No ice can hold the boss',
    'The boss does not do "frozen"',
    'Freeze attempt rejected',
    'Keep trying, it is funny',
    '{boss}: 1, your ice: 0',
    'You need more than fr to stop {boss}',
    'My boss is fire, your ice is water',
    'Counter master: {boss}',
    'Is that all? {boss} is still moving',
    'Never freeze a king',
),
}

_pp_bags: Dict[str, list] = {}
_pp_timer: Optional[Any] = None
_pp_state: Dict[str, Any] = {
    'last_sent': 0.0, 'server': None, 'since': 0.0, 'present': None,
    'missing': 0.0, 'announced': 0.0, 'fr': 0.0, 'mocked': 0.0}


def puppet_get() -> Dict[str, Any]:
    data = dict(PUPPET_DEFAULTS)
    try:
        saved = babase.app.config.get(CFG_PUPPET)
        if isinstance(saved, dict):
            data.update(saved)
    except Exception:
        _report('Puppet: error reading the settings')
    return data


def puppet_set(**changes: Any) -> None:
    try:
        data = puppet_get()
        data.update(changes)
        babase.app.config[CFG_PUPPET] = data
        _config_commit()
    except Exception:
        _report('Puppet: error saving the settings')


def puppet_touch() -> None:
    """A chat line of mine went out: the silence timer starts again."""
    _pp_state['last_sent'] = time.time()


def puppet_reset() -> None:
    """Forget what was seen of the boss and start the silence timer."""
    _pp_state.update(server=None, present=None, missing=0.0, fr=0.0)
    puppet_touch()


def _pp_send(kind: str, data: Dict[str, Any]) -> None:
    import random
    bag = _pp_bags.get(kind)
    if not bag:                     # every line once before any repeats
        bag = list(PUPPET_LINES[kind])
        random.shuffle(bag)
        _pp_bags[kind] = bag
    name = str(data.get('boss_name') or 'my boss')[:PUPPET_NAME_MAX]
    _relay_say(bag.pop().replace('{boss}', name))


def _pp_tick() -> None:
    try:
        data = puppet_get()
        ally = data['mode'] == 'ally'
        if not data['on'] or not (ally or data['boss_key']):
            puppet_reset()
            return
        server = current_server_key()
        if server is None:
            puppet_reset()
            return
        now = time.time()
        if server != _pp_state['server']:
            puppet_reset()
            _pp_state.update(server=server, since=now)
            return
        if now - _pp_state['since'] < PUPPET_SETTLE:
            return
        if ally:        # only the silence lines; no boss is needed
            if now - _pp_state['last_sent'] >= PUPPET_SILENCE:
                puppet_touch()
                _pp_send('ally', data)
            return
        entries, problem = roster_read()
        if not problem and entries:
            _pp_watch_boss(data, without_host(entries), now)
        if data['silence'] and now - _pp_state['last_sent'] >= PUPPET_SILENCE:
            puppet_touch()          # also after a failed send: no flooding
            _pp_send('silence', data)
    except Exception:
        _report('Puppet: error in the timer')


def _pp_watch_boss(data: Dict[str, Any], players: list, now: float) -> None:
    present = any(target_key(e) == data['boss_key'] for e in players)
    was = _pp_state['present']
    if was is None:                 # first look: nothing to announce
        _pp_state['present'] = present
        return
    if present:
        _pp_state['missing'] = 0.0
    elif was:
        if not _pp_state['missing']:
            _pp_state['missing'] = now
        if now - _pp_state['missing'] < PUPPET_LEAVE_CONFIRM:
            return
    if present == was:
        return
    _pp_state.update(present=present, missing=0.0)
    if data['join'] and now - _pp_state['announced'] >= PUPPET_JOIN_GAP:
        _pp_state['announced'] = now
        _pp_send('join' if present else 'leave', data)


def _pp_is_u(words: List[str]) -> bool:
    if not words or limit_normalize(words[0]) != 'u':
        return False
    # "u are bad" is a sentence, not the code
    return (len(words) == 1 or words[0][:1] in CODE_PREFIXES_LIMIT
            or words[1].isdigit())


def _scan_puppet(fresh: list) -> None:
    """Own lines restart the silence timer; fr on the boss + his u = mock."""
    data = puppet_get()
    ally = data['mode'] == 'ally'
    if not data['on'] or not (ally or data['boss_key']):
        return
    players = without_host(roster())
    own = own_entry(players)
    own_key = target_key(own) if own is not None else None
    boss = None if ally else next(
        (e for e in players if target_key(e) == data['boss_key']), None)
    for line in fresh:
        if ': ' not in line:
            continue
        sender_text, text = line.split(': ', 1)
        sender = sender_entry(sender_text, players)
        if sender is None:
            continue
        key = target_key(sender)
        if key == own_key:
            puppet_touch()
        if boss is None or not data['defense']:
            continue
        words = text.split()
        now = time.time()
        if key == data['boss_key']:
            if _pp_is_u(words) and now - _pp_state['fr'] <= PUPPET_FR_WINDOW:
                _pp_state['fr'] = 0.0
                if now - _pp_state['mocked'] >= PUPPET_MOCK_GAP:
                    _pp_state['mocked'] = now
                    _timer(1.0, functools.partial(_pp_send, 'defense', data))
        elif (key != own_key and len(words) > 1
                and limit_normalize(words[0]) == 'fr'
                and words[1].isdigit()
                and int(words[1]) in (boss.get('client_id'), server_id(boss))):
            _pp_state['fr'] = now


def install_puppet() -> None:
    global _pp_timer
    if _pp_timer is not None:
        return
    puppet_reset()
    _pp_timer = babase.AppTimer(0.5, _pp_tick, repeat=True)


class PuppetWindow:
    """Switches and the list of players to pick the boss from."""

    WIDTH = 380.0
    HEIGHT = 510.0

    def __init__(self) -> None:
        self._root_widget: Optional[Any] = None
        self._boss_text: Optional[Any] = None
        self._scroll: Optional[Any] = None
        try:
            self._build()
        except Exception:
            _report('Puppet: error building the window')

    def _build(self) -> None:
        w, h = self.WIDTH, self.HEIGHT
        self._root_widget = bui.containerwidget(
            parent=bui.get_special_widget('overlay_stack'), size=(w, h),
            transition='in_scale',
            scale=_fit_scale(w, h, _ui_scale(2.0, 1.5, 1.1)))
        back = bui.buttonwidget(
            parent=self._root_widget, size=(w / 2 - 30, 35), label='Back',
            button_type='square', autoselect=True,
            position=(w / 2 + 10, 20), on_activate_call=self._close)
        bui.containerwidget(edit=self._root_widget, cancel_button=back)
        bui.buttonwidget(
            parent=self._root_widget, size=(w / 2 - 30, 35), label='Refresh',
            button_type='square', autoselect=True, position=(20, 20),
            on_activate_call=self._refresh)
        bui.textwidget(
            parent=self._root_widget, text='Puppet', size=(0, 0),
            position=(w / 2, h - 22), h_align='center', v_align='center')
        data = puppet_get()
        self._mode_button = bui.buttonwidget(
            parent=self._root_widget, size=(w - 40, 34), position=(20, h - 80),
            label=self._mode_label(data), button_type='square',
            autoselect=True, on_activate_call=self._switch_mode)
        boxes = (('on', 'Puppet On'), ('silence', 'Silence (30 s)'),
                 ('join', 'Join / Leave'), ('defense', 'Defense (fr + u)'))
        for i, (key, label) in enumerate(boxes):
            bui.checkboxwidget(
                parent=self._root_widget, position=(20, h - 115 - 34 * i),
                size=(w - 40, 30), maxwidth=w - 80, text=label,
                value=bool(data[key]), autoselect=True,
                textcolor=GREEN if data[key] else ORANGE,
                on_value_change_call=functools.partial(self._on_box, key))
        self._boss_text = bui.textwidget(
            parent=self._root_widget, text='', size=(0, 0), scale=0.8,
            maxwidth=w - 40, position=(w / 2, h - 265),
            h_align='center', v_align='center')
        self._refresh()

    def _mode_label(self, data: Dict[str, Any]) -> str:
        return 'Mode: Ally' if data['mode'] == 'ally' else 'Mode: Boss'

    def _switch_mode(self) -> None:
        mode = 'boss' if puppet_get()['mode'] == 'ally' else 'ally'
        puppet_set(mode=mode)
        puppet_reset()
        bui.buttonwidget(edit=self._mode_button,
                         label=self._mode_label(puppet_get()))
        self._refresh()

    def _on_box(self, key: str, value: Any) -> None:
        puppet_set(**{key: bool(value)})
        if key == 'on':
            puppet_reset()
        elif key == 'silence':
            puppet_touch()

    def _refresh(self) -> None:
        try:
            data = puppet_get()
            boss = data['boss_name'] or 'not chosen'
            bui.textwidget(edit=self._boss_text,
                           text=('Ally: Puppet On is enough'
                                 if data['mode'] == 'ally'
                                 else 'Boss: ' + _short_text(boss, 24)))
            if self._scroll is not None and self._scroll.exists():
                self._scroll.delete()
            players = without_host(roster())
            own = own_entry(players)
            own_key = target_key(own) if own is not None else None
            players = [e for e in players if target_key(e) != own_key]
            self._scroll = bui.scrollwidget(
                parent=self._root_widget, size=(340, 160), position=(20, 65))
            inner_h = max(160, 34 * len(players) + 8)
            inner = bui.containerwidget(
                parent=self._scroll, size=(310, inner_h), background=False)
            if not players:
                bui.textwidget(
                    parent=inner, text='No other players in the server.',
                    size=(0, 0), scale=0.65, position=(8, inner_h - 20),
                    v_align='center')
            for i, entry in enumerate(players):
                key, name = target_key(entry), clean_name(entry)
                chosen = key == data['boss_key']
                bui.buttonwidget(
                    parent=inner, size=(300, 30),
                    position=(5, inner_h - 34 * (i + 1) + 2),
                    label=f'{server_id(entry)}: {_short_text(name, 30)}',
                    button_type='square', autoselect=True, text_scale=0.8,
                    color=(0.2, 0.5, 0.25) if chosen else (0.25, 0.35, 0.5),
                    on_activate_call=functools.partial(self._pick, key, name))
        except Exception:
            _report('Puppet: error showing the players')

    def _pick(self, key: str, name: str) -> None:
        puppet_set(boss_key=key, boss_name=name)
        puppet_reset()
        # not inside the callback of a button that gets deleted
        _timer(0.05, self._refresh_if_open)

    def _refresh_if_open(self) -> None:
        if self._root_widget and self._root_widget.exists():
            self._refresh()

    def _close(self) -> None:
        if self._root_widget and self._root_widget.exists():
            bui.containerwidget(edit=self._root_widget,
                                transition='out_scale')


# ---------------------------------------------------------------------------
# Marshmello main window (two "folders") and the Relay window
# ---------------------------------------------------------------------------

MARSH_TITLE = 'Marshmello'
MARSH_BUTTON_WIDTH = 110.0
RELAY_TITLE = 'Relay network'


class MarshmelloWindow:
    """Main window: two big buttons (folders), Camera and Relay network."""

    def __init__(self) -> None:
        self._root_widget: Optional[Any] = None
        self._status: Optional[Any] = None
        try:
            self._build()
        except Exception:
            _report('Marshmello: error building the window')

    def _build(self) -> None:
        width = 380.0
        height = 365.0
        self._root_widget = bui.containerwidget(
            parent=bui.get_special_widget('overlay_stack'),
            size=(width, height),
            transition='in_scale',
            scale=_fit_scale(width, height, _ui_scale(2.0, 1.5, 1.1)))
        # Title, X and Back first: the way out always exists.
        try:
            bui.textwidget(parent=self._root_widget,
                          text=MARSH_TITLE,
                          scale=1.0,
                          color=(1, 1, 1),
                          size=(0, 0),
                          maxwidth=width - 90,
                          position=(width / 2, height - 22),
                          h_align='center',
                          v_align='center')
            self._status = bui.textwidget(parent=self._root_widget,
                                         text='',
                                         scale=0.6,
                                         color=(1, 0.6, 0.2),
                                         size=(0, 0),
                                         maxwidth=width - 90,
                                         position=(width / 2, height - 46),
                                         h_align='center',
                                         v_align='center')
        except Exception:
            _report('Marshmello: error building the title')
        try:
            bui.buttonwidget(parent=self._root_widget,
                            size=(30, 30),
                            position=(width - 38, height - 38),
                            label='X',
                            button_type='square',
                            color=(0.7, 0.2, 0.2),
                            textcolor=(1, 1, 1),
                            autoselect=True,
                            on_activate_call=self._close)
        except Exception:
            _report('Marshmello: error building the X button')
        try:
            back = bui.buttonwidget(parent=self._root_widget,
                                   size=(width - 40, 35),
                                   label='Back',
                                   button_type='square',
                                   autoselect=True,
                                   position=(20, 20),
                                   on_activate_call=self._close)
            bui.containerwidget(edit=self._root_widget, cancel_button=back)
        except Exception:
            _report('Marshmello: error building the Back button')
        # The two folders.
        try:
            bui.buttonwidget(parent=self._root_widget,
                            size=(width - 40, 55),
                            label='Camera',
                            text_scale=1.2,
                            button_type='square',
                            autoselect=True,
                            position=(20, 255),
                            on_activate_call=self._open_camera)
        except Exception:
            _report('Marshmello: error building the Camera folder button')
        try:
            bui.buttonwidget(parent=self._root_widget,
                            size=(width - 40, 55),
                            label=RELAY_TITLE,
                            text_scale=1.2,
                            button_type='square',
                            autoselect=True,
                            position=(20, 190),
                            on_activate_call=self._open_relay)
        except Exception:
            _report('Marshmello: error building the Relay folder button')
        try:
            bui.buttonwidget(parent=self._root_widget,
                             size=(width - 40, 55),
                             label='Puppet',
                             text_scale=1.2,
                             button_type='square',
                             autoselect=True,
                             position=(20, 125),
                             on_activate_call=self._open_puppet)
        except Exception:
            _report('Marshmello: error building the Puppet folder button')
        try:
            bui.buttonwidget(parent=self._root_widget,
                             size=(width - 40, 55),
                             label='Bslife Server',
                             text_scale=1.2,
                             button_type='square',
                             autoselect=True,
                             position=(20, 60),
                             on_activate_call=self._open_bslife)
        except Exception:
            _report('Marshmello: error building the Bslife button')

    def _open_bslife(self) -> None:
        try:
            self._close()
            BslServerWindow()
        except Exception:
            _report('Marshmello: error opening Bslife Server')

    def _open_puppet(self) -> None:
        try:
            self._close()
            PuppetWindow()
        except Exception:
            _report('Marshmello: error opening the Puppet folder')

    def _open_camera(self) -> None:
        try:
            self._close()
            _open_camera_window()
        except Exception:
            _report('Marshmello: error opening the Camera folder')

    def _open_relay(self) -> None:
        try:
            self._close()
            _open_relay_window()
        except Exception:
            _report('Marshmello: error opening the Relay folder')

    def _set_status(self, text: str) -> None:
        try:
            if self._status:
                bui.textwidget(edit=self._status, text=text)
        except Exception:
            _report('Marshmello: error showing the status')

    def _close(self) -> None:
        try:
            if self._root_widget and self._root_widget.exists():
                bui.containerwidget(edit=self._root_widget,
                                   transition='out_scale')
        except Exception:
            _report('Marshmello: error closing the window')


def _short_text(text: str, limit: int) -> str:
    text = str(text)
    return text if len(text) <= limit else text[:limit - 1] + '...'


class RelayKeyWindow:
    """Type the Relay Key. Every friend who uses Relay types the same one."""

    WIDTH = 380.0
    HEIGHT = 300.0

    def __init__(self, on_done: Any = None) -> None:
        self._on_done = on_done
        self._field: Optional[Any] = None
        try:
            self._build()
        except Exception:
            _report('Relay: error building the Relay Key window')

    def _build(self) -> None:
        w, h = self.WIDTH, self.HEIGHT
        self._root_widget = bui.containerwidget(
            parent=bui.get_special_widget('overlay_stack'),
            size=(w, h),
            transition='in_scale',
            scale=_fit_scale(w, h, _ui_scale(2.0, 1.5, 1.1)))
        bui.textwidget(parent=self._root_widget, text='Relay Key',
                       scale=1.0, color=(1, 1, 1), size=(0, 0),
                       position=(w / 2, h - 22), h_align='center',
                       v_align='center')
        bui.textwidget(parent=self._root_widget,
                       text='Relay key (every friend needs the same one)',
                       scale=0.5, color=(0.9, 0.9, 0.9), size=(0, 0),
                       maxwidth=w - 40, position=(20, h - 60),
                       h_align='left', v_align='center')
        self._field = bui.textwidget(
            parent=self._root_widget, editable=True, size=(w - 40, 40),
            position=(20, h - 110), text=relay_key_text(), max_chars=200,
            maxwidth=w - 60, autoselect=True, v_align='center',
            h_align='left', corner_scale=0.7)
        notes = ['Empty = the built-in key (old behaviour).',
                 'Saved as plain text in the config file.',
                 'Changing it stops Relay until your friends change it too.']
        for i, line in enumerate(notes):
            bui.textwidget(parent=self._root_widget, text=line, scale=0.42,
                           color=(1.0, 0.75, 0.2), size=(0, 0),
                           maxwidth=w - 40, position=(20, h - 140 - i * 20),
                           h_align='left', v_align='center')
        bui.buttonwidget(parent=self._root_widget, size=(160, 35),
                         label='Save', button_type='square', autoselect=True,
                         position=(20, 60), on_activate_call=self._save)
        bui.buttonwidget(parent=self._root_widget, size=(160, 35),
                         label='Clear', button_type='square', autoselect=True,
                         position=(w - 180, 60), on_activate_call=self._clear)
        back = bui.buttonwidget(parent=self._root_widget, size=(w - 40, 30),
                                label='Close', button_type='square',
                                autoselect=True, position=(20, 15),
                                on_activate_call=self._close)
        bui.containerwidget(edit=self._root_widget, cancel_button=back)

    def _store(self, value: str) -> None:
        babase.app.config[CFG_RELAY_KEY] = value
        babase.app.config.commit()
        if self._on_done is not None:
            self._on_done()

    def _save(self) -> None:
        value = (bui.textwidget(query=self._field) or '').strip()
        if not value:
            _local_message('Type a key, or use Clear', (1, 0.7, 0))
            return
        self._store(value)
        _local_message('Relay key saved', (0, 1, 0))
        self._close()

    def _clear(self) -> None:
        bui.textwidget(edit=self._field, text='')
        self._store('')
        _local_message('Relay key cleared: built-in key used', (1, 0.7, 0))
        self._close()

    def _close(self) -> None:
        try:
            bui.containerwidget(edit=self._root_widget, transition='out_scale')
        except Exception:
            _report('Relay: error closing the Relay Key window')


class RelayWindow:
    """Relay network window: the Relay On switch, the whitelist, a status
    block, a Test button and (stage 3) a Log button with the last relay events.

    Sections (each in its own method, each in its own try/except, so one
    failing section never removes the title, X or Back):
    header, close buttons, switch, status, tabs, list, engine check.
    The list area has four modes: whitelist, add player, test, log.
    """

    WIDTH = 380.0
    HEIGHT = 500.0
    LIST_X = 20.0
    LIST_Y = 65.0
    LIST_W = 340.0
    LIST_H = 201.0
    INNER_W = 310.0
    ROW_H = 34.0
    MODE_LIST = 'whitelist'
    MODE_ADD = 'add'
    MODE_TEST = 'test'
    MODE_LOG = 'log'
    MODE_CODES = 'codes'
    MODE_FILTER = 'filter'
    FILTER_RESET_KEY = ' reset '   # confirm key of Reset (a word never has spaces)
    TEST_MAX_PLAYERS = 8
    TAB_ON = (0.3, 0.5, 0.8)
    TAB_OFF = (0.35, 0.35, 0.4)
    ROW_COLOR = (0.25, 0.35, 0.5)
    ROW_ADD = (0.2, 0.5, 0.25)
    ROW_CONFIRM = (0.75, 0.2, 0.2)

    def __init__(self) -> None:
        self._root_widget: Optional[Any] = None
        self._switch: Optional[Any] = None
        self._counter_switch: Optional[Any] = None
        self._accept_switch: Optional[Any] = None
        self._status_lines: list = []
        self._tab_buttons: Dict[str, Any] = {}
        self._scroll: Optional[Any] = None
        self._mode = self.MODE_LIST
        self._confirm_key: Optional[str] = None
        self._note = ''
        self._missing: List[str] = []
        self._log_seen = -1  # log version shown in the Log tab
        self._code_field: Optional[Any] = None   # Codes tab: code text box
        self._secs_field: Optional[Any] = None   # Codes tab: seconds text box
        self._code_text = ''                     # kept while the list is redrawn
        self._secs_text = ''
        self._filter_field: Optional[Any] = None  # Filter tab: words box
        self._filter_text = ''
        self._busy = False  # True while we change the switch ourselves
        self._key_button: Optional[Any] = None
        try:
            self._build()
        except Exception:
            _report('Relay: error building the window')

    # -- build: one clearly separated section per method --------------------

    def _build(self) -> None:
        self._root_widget = bui.containerwidget(
            parent=bui.get_special_widget('overlay_stack'),
            size=(self.WIDTH, self.HEIGHT),
            transition='in_scale',
            scale=_fit_scale(self.WIDTH, self.HEIGHT,
                             _ui_scale(2.0, 1.5, 1.1)))
        # Section 1: the way out (always first).
        self._build_header()
        self._build_close_buttons()
        self._build_key_button()
        # Section 2: what the engine can do here (fills self._missing).
        self._check_engine()
        # Section 3: content.
        self._build_switch()
        self._build_counter_switch()
        self._build_accept_switch()
        self._build_status()
        self._build_tabs()
        self._rebuild_list()
        self._refresh_status()
        try:
            _timer(2.0, self._tick)
        except Exception:
            _report('Relay: could not start the status timer')

    def _build_header(self) -> None:
        try:
            bui.textwidget(parent=self._root_widget,
                          text=RELAY_TITLE,
                          scale=1.0,
                          color=(1, 1, 1),
                          size=(0, 0),
                          maxwidth=self.WIDTH - 90,
                          position=(self.WIDTH / 2, self.HEIGHT - 22),
                          h_align='center',
                          v_align='center')
        except Exception:
            _report('Relay: error building the title')

    def _build_close_buttons(self) -> None:
        try:
            bui.buttonwidget(parent=self._root_widget,
                            size=(30, 30),
                            position=(self.WIDTH - 38, self.HEIGHT - 38),
                            label='X',
                            button_type='square',
                            color=(0.7, 0.2, 0.2),
                            textcolor=(1, 1, 1),
                            autoselect=True,
                            on_activate_call=self._close)
        except Exception:
            _report('Relay: error building the X button')
        try:
            back = bui.buttonwidget(parent=self._root_widget,
                                   size=(self.WIDTH / 2 - 30, 35),
                                   label='Back',
                                   button_type='square',
                                   autoselect=True,
                                   position=(self.WIDTH / 2 + 10, 20),
                                   on_activate_call=self._close)
            bui.containerwidget(edit=self._root_widget, cancel_button=back)
        except Exception:
            _report('Relay: error building the Back button')

    def _build_key_button(self) -> None:
        try:
            self._key_button = bui.buttonwidget(
                parent=self._root_widget,
                size=(self.WIDTH / 2 - 30, 35),
                label=self._key_label(),
                button_type='square',
                autoselect=True,
                position=(20, 20),
                on_activate_call=self._open_key)
        except Exception:
            _report('Relay: error building the Relay Key button')

    @staticmethod
    def _key_label() -> str:
        return 'Key: set' if relay_key_text() else 'Key: built-in'

    def _open_key(self) -> None:
        RelayKeyWindow(on_done=self._refresh_key_button)

    def _refresh_key_button(self) -> None:
        try:
            bui.buttonwidget(edit=self._key_button, label=self._key_label())
        except Exception:
            pass

    def _check_engine(self) -> None:
        """Remember which engine parts are missing; the status shows them."""
        try:
            missing: List[str] = []
            if _find_call('get_game_roster') is None:
                missing.append('get_game_roster')
            if getattr(babase.app, 'plus', None) is None:
                missing.append('babase.app.plus')
            self._missing = missing
        except Exception:
            _report('Relay: error checking the engine calls')

    def _build_switch(self) -> None:
        try:
            on = relay_enabled()
            self._switch = bui.checkboxwidget(
                parent=self._root_widget,
                position=(20, self.HEIGHT - 72),
                size=(self.WIDTH - 40, 30),
                maxwidth=self.WIDTH - 80,
                text='Relay On',
                textcolor=GREEN if on else ORANGE,
                value=on,
                scale=0.9,
                autoselect=True,
                on_value_change_call=self._on_switch)
        except Exception:
            _report('Relay: error building the Relay On switch')

    def _build_counter_switch(self) -> None:
        try:
            on = counter_enabled()
            self._counter_switch = bui.checkboxwidget(
                parent=self._root_widget,
                position=(20, self.HEIGHT - 102),
                size=(self.WIDTH / 2 - 26, 30),
                maxwidth=self.WIDTH / 2 - 40,
                text='Auto-Counter On',
                textcolor=GREEN if on else ORANGE,
                value=on,
                scale=0.9,
                autoselect=True,
                on_value_change_call=self._on_counter_switch)
        except Exception:
            _report('Relay: error building the Auto-Counter switch')

    def _build_status(self) -> None:
        self._status_lines = []
        for i in range(4):
            try:
                self._status_lines.append(bui.textwidget(
                    parent=self._root_widget,
                    text='',
                    scale=0.6,
                    color=(0.75, 0.85, 1.0),
                    size=(0, 0),
                    maxwidth=self.WIDTH - 40,
                    position=(self.WIDTH / 2, self.HEIGHT - 128 - 17 * i),
                    h_align='center',
                    v_align='center'))
            except Exception:
                self._status_lines.append(None)
                _report('Relay: error building a status line')

    def _build_tabs(self) -> None:
        tabs = ((self.MODE_LIST, 'Whitelist', self._tab_list),
                (self.MODE_ADD, 'Add player', self._tab_add),
                (self.MODE_TEST, 'Test', self._tab_test),
                (self.MODE_CODES, 'Codes', self._tab_codes),
                (self.MODE_LOG, 'Log', self._tab_log))
        width = (self.WIDTH - 40 - 4 * (len(tabs) - 1)) / len(tabs)
        for i, (mode, label, call) in enumerate(tabs):
            try:
                self._tab_buttons[mode] = bui.buttonwidget(
                    parent=self._root_widget,
                    size=(width, 32),
                    label=label,
                    text_scale=0.45,
                    button_type='square',
                    color=self.TAB_ON if mode == self._mode else self.TAB_OFF,
                    autoselect=True,
                    position=(20 + i * (width + 4), self.HEIGHT - 226),
                    on_activate_call=call)
            except Exception:
                _report('Relay: error building a tab button')

    # -- list area ------------------------------------------------------------

    def _rows(self) -> list:
        """Rows of the current mode: (kind, label, callback, color)."""
        try:
            if self._mode == self.MODE_ADD:
                return self._rows_add()
            if self._mode == self.MODE_TEST:
                return self._rows_test()
            if self._mode == self.MODE_LOG:
                return self._rows_log()
            if self._mode == self.MODE_CODES:
                return self._rows_codes()
            if self._mode == self.MODE_FILTER:
                return self._rows_filter()
            return self._rows_whitelist()
        except Exception:
            _report('Relay: error preparing the list')
            return [('text', 'Error (see the log)', None, None)]

    def _rows_whitelist(self) -> list:
        data = relay_whitelist()
        if not data:
            return [('text', 'No players yet. Tap "Add player".', None, None)]
        rows = []
        for key, name in data.items():
            if key == self._confirm_key:
                rows.append(('button',
                             'Tap again to remove: ' + _short_text(name, 22),
                             functools.partial(self._on_wl_tap, key),
                             self.ROW_CONFIRM))
            else:
                rows.append(('button', _short_text(name, 36),
                             functools.partial(self._on_wl_tap, key),
                             self.ROW_COLOR))
        return rows

    def _rows_add(self) -> list:
        snap = identity_snapshot()
        if snap['problem']:
            return [('text', 'Players: ' + snap['problem'], None, None)]
        me_key = target_key(snap['me']) if snap['me'] is not None else None
        listed = relay_whitelist()
        rows = []
        for entry in snap['players']:
            key = target_key(entry)
            if key == me_key or key in listed:
                continue
            name = clean_name(entry)
            label = f'{server_id(entry)}: {_short_text(name, 30)}'
            rows.append(('button', label,
                         functools.partial(self._on_pick, key, name),
                         self.ROW_ADD))
        if not rows:
            return [('text', 'No other players to add.', None, None)]
        return rows

    def _rows_codes(self) -> list:
        """The codes editor: one editor row, then one row per code."""
        rows: list = [('editor', '', self._on_code_set, None)]
        data = relay_codes()
        pending = relay_pending()
        if not data:
            rows.append(('text', 'No codes. Add one above.', None, None))
        for code, seconds in data.items():
            confirm = (self._confirm_key == code)
            label = (f'{code}: not set - needs a time' if code in pending
                     else f'{code}: {seconds} s')
            rows.append(('coderow', label,
                         (functools.partial(self._on_code_load, code, seconds),
                          functools.partial(self._on_code_remove, code),
                          confirm), None))
        return rows

    def _rows_filter(self) -> list:
        """The Filter tab: words box + Add, Reset, a count, then the words."""
        words = _encrypt_filter_words()
        reset_ask = (self._confirm_key == self.FILTER_RESET_KEY)
        rows: list = [
            ('filteredit', '', self._on_filter_add, None),
            ('button',
             'Tap again to reset to the starter list' if reset_ask
             else 'Reset to the starter list',
             self._on_filter_reset,
             self.ROW_CONFIRM if reset_ask else self.TAB_OFF),
            ('text', f'Words: {len(words)} / {ENCRYPT_FILTER_MAX_WORDS} '
                     '(tap a word twice to remove it)', None, None)]
        for word in words:
            if word == self._confirm_key:
                rows.append(('button',
                             'Tap again to remove: ' + _short_text(word, 22),
                             functools.partial(self._on_filter_tap, word),
                             self.ROW_CONFIRM))
            else:
                rows.append(('button', _short_text(word, 36),
                             functools.partial(self._on_filter_tap, word),
                             self.ROW_COLOR))
        return rows

    def _rows_log(self) -> list:
        """The last relay events, newest first (read-only text lines)."""
        self._log_seen = _relay_log_version[0]
        lines = relay_log_lines()
        if not lines:
            return [('text', '(no relay events yet)', None, None)]
        return [('text', line, None, None) for line in lines]

    def _rows_test(self) -> list:
        snap = identity_snapshot()
        rows = []
        players = snap['players']
        me = snap['me']
        if not players:
            rows.append(('text', '(no players found)', None, None))
        for entry in players[:self.TEST_MAX_PLAYERS]:
            mark = ' (me)' if entry is me else ''
            rows.append(('text', f'{server_id(entry)}: {clean_name(entry)}{mark}',
                         None, None))
        if len(players) > self.TEST_MAX_PLAYERS:
            rows.append(('text', f'... {len(players) - self.TEST_MAX_PLAYERS} more',
                         None, None))
        if snap['problem']:
            rows.append(('text', 'Roster: ' + snap['problem'], None, None))
        with_account = sum(1 for e in players if e.get('account_id'))
        rows.append(('text', f"Entries: {snap['total']} "
                             f"(without host: {len(players)})", None, None))
        rows.append(('text', f'account_id present: {with_account}/{len(players)}',
                     None, None))
        rows.append(('text', 'Me: ' + (('yes (' + snap['way'] + ')') if me
                                        else 'no'), None, None))
        if me is None:
            for way, outcome in snap['tries']:
                rows.append(('text', f'try {way}: {outcome}', None, None))
        return rows

    def _stash_fields(self) -> None:
        """Keep what is typed in the Codes boxes while the list is redrawn."""
        try:
            if self._code_field is not None and self._code_field.exists():
                self._code_text = str(bui.textwidget(query=self._code_field))
            if self._secs_field is not None and self._secs_field.exists():
                self._secs_text = str(bui.textwidget(query=self._secs_field))
            if self._filter_field is not None and self._filter_field.exists():
                self._filter_text = str(
                    bui.textwidget(query=self._filter_field))
        except Exception:
            _report('Relay: error reading the Codes boxes')

    def _rebuild_list(self) -> None:
        self._stash_fields()
        self._code_field = None
        self._secs_field = None
        self._filter_field = None
        try:
            if self._scroll is not None and self._scroll.exists():
                self._scroll.delete()
        except Exception:
            _report('Relay: error removing the old list')
        self._scroll = None
        try:
            rows = self._rows()
            inner_h = max(self.LIST_H, self.ROW_H * len(rows) + 8)
            scroll = bui.scrollwidget(parent=self._root_widget,
                                     size=(self.LIST_W, self.LIST_H),
                                     position=(self.LIST_X, self.LIST_Y))
            inner = bui.containerwidget(parent=scroll,
                                       size=(self.INNER_W, inner_h),
                                       background=False)
            self._scroll = scroll
        except Exception:
            _report('Relay: error building the list area')
            return
        for i, (kind, label, call, color) in enumerate(rows):
            y = inner_h - self.ROW_H * (i + 1)
            try:
                if kind == 'button':
                    bui.buttonwidget(parent=inner,
                                    size=(self.INNER_W - 10, 30),
                                    position=(5, y + 2),
                                    label=label,
                                    text_scale=0.8,
                                    button_type='square',
                                    color=color,
                                    autoselect=True,
                                    on_activate_call=call)
                elif kind == 'editor':
                    self._build_editor_row(inner, y, call)
                elif kind == 'filteredit':
                    self._build_filter_row(inner, y, call)
                elif kind == 'coderow':
                    self._build_code_row(inner, y, label, call)
                else:
                    bui.textwidget(parent=inner,
                                  text=label,
                                  scale=0.65,
                                  color=(0.85, 0.9, 1.0),
                                  size=(0, 0),
                                  maxwidth=self.INNER_W - 16,
                                  position=(8, y + 17),
                                  h_align='left',
                                  v_align='center')
            except Exception:
                _report('Relay: error building a list row')

    def _build_editor_row(self, inner: Any, y: float, set_call: Any) -> None:
        """code box | seconds box | Set button."""
        self._code_field = bui.textwidget(
            parent=inner, position=(5, y + 2), size=(110, 30),
            text=self._code_text, editable=True, max_chars=RELAY_CODE_MAX,
            description='Code', h_align='left', v_align='center',
            scale=0.8, maxwidth=100, color=(1, 1, 1), autoselect=True)
        self._secs_field = bui.textwidget(
            parent=inner, position=(120, y + 2), size=(70, 30),
            text=self._secs_text, editable=True, max_chars=4,
            description='Seconds', h_align='left', v_align='center',
            scale=0.8, maxwidth=60, color=(1, 1, 1), autoselect=True)
        bui.buttonwidget(parent=inner, size=(110, 30), position=(195, y + 2),
                        label='Add / change', text_scale=0.7,
                        button_type='square', color=self.ROW_ADD,
                        autoselect=True, on_activate_call=set_call)

    def _build_filter_row(self, inner: Any, y: float, add_call: Any) -> None:
        """words box | Add button."""
        self._filter_field = bui.textwidget(
            parent=inner, position=(5, y + 2), size=(195, 30),
            text=self._filter_text, editable=True, max_chars=200,
            description='Words', h_align='left', v_align='center',
            scale=0.8, maxwidth=185, color=(1, 1, 1), autoselect=True)
        bui.buttonwidget(parent=inner, size=(100, 30), position=(205, y + 2),
                        label='Add words', text_scale=0.7,
                        button_type='square', color=self.ROW_ADD,
                        autoselect=True, on_activate_call=add_call)

    def _build_code_row(self, inner: Any, y: float, label: str,
                        calls: Any) -> None:
        """A code with its seconds (tap: load it into the boxes) and a
        remove button (tap twice)."""
        load_call, remove_call, confirm = calls
        bui.buttonwidget(parent=inner, size=(self.INNER_W - 100, 30),
                        position=(5, y + 2), label=label, text_scale=0.8,
                        button_type='square', color=self.ROW_COLOR,
                        autoselect=True, on_activate_call=load_call)
        bui.buttonwidget(parent=inner, size=(85, 30),
                        position=(self.INNER_W - 90, y + 2),
                        label='Sure?' if confirm else 'Remove',
                        text_scale=0.7, button_type='square',
                        color=self.ROW_CONFIRM if confirm else self.TAB_OFF,
                        autoselect=True, on_activate_call=remove_call)

    # -- status ---------------------------------------------------------------

    def _line(self, index: int, text: str,
              color: Tuple[float, float, float]) -> None:
        try:
            widget = (self._status_lines[index]
                      if index < len(self._status_lines) else None)
            if widget:
                bui.textwidget(edit=widget, text=text, color=color)
        except Exception:
            _report('Relay: error showing a status line')

    def _refresh_status(self) -> None:
        try:
            snap = identity_snapshot()
            key = relay_key_status()
            key_color = {'ready': GREEN, 'error': (1.0, 0.3, 0.2)}.get(
                key, ORANGE)
            self._line(0, 'Key: ' + key, key_color)
            if snap['problem']:
                self._line(1, 'Players found: 0 (' + snap['problem'] + ')',
                           ORANGE)
            else:
                self._line(1, f"Players found: {len(snap['players'])} "
                              '(host not counted)', (0.75, 0.85, 1.0))
            if snap['me'] is not None:
                self._line(2, 'Me found: yes (' + snap['way'] + ')', GREEN)
            else:
                self._line(2, 'Me found: no', ORANGE)
            if self._note:
                self._line(3, self._note, (1.0, 0.8, 0.4))
            elif self._missing:
                self._line(3, 'Missing: ' + ', '.join(self._missing),
                           (1.0, 0.3, 0.2))
            else:
                self._line(3, '', (1, 1, 1))
        except Exception:
            _report('Relay: error refreshing the status')

    def _tick(self) -> None:
        try:
            if self._root_widget and self._root_widget.exists():
                self._refresh_status()
                if (self._mode == self.MODE_LOG
                        and self._log_seen != _relay_log_version[0]):
                    self._rebuild_list()    # new events: draw the log again
                _timer(2.0, self._tick)
        except Exception:
            _report('Relay: error in the status timer')

    # -- callbacks ------------------------------------------------------------

    def _set_mode(self, mode: str) -> None:
        self._mode = mode
        self._confirm_key = None
        self._note = ''
        for name, button in self._tab_buttons.items():
            try:
                bui.buttonwidget(edit=button,
                                color=self.TAB_ON if name == mode
                                else self.TAB_OFF)
            except Exception:
                _report('Relay: error painting a tab')
        self._rebuild_list()
        self._refresh_status()

    def _tab_list(self) -> None:
        try:
            self._set_mode(self.MODE_LIST)
        except Exception:
            _report('Relay: error in the Whitelist tab')

    def _tab_add(self) -> None:
        try:
            self._set_mode(self.MODE_ADD)
        except Exception:
            _report('Relay: error in the Add player tab')

    def _tab_test(self) -> None:
        try:
            relay_key_prepare()  # also retries after an error
            self._set_mode(self.MODE_TEST)
        except Exception:
            _report('Relay: error in the Test button')

    def _tab_log(self) -> None:
        try:
            self._set_mode(self.MODE_LOG)
        except Exception:
            _report('Relay: error in the Log tab')

    def _put_fields(self, code: str, seconds: str) -> None:
        """Set the text of the two Codes boxes (the boxes themselves and the
        copy kept for the next redraw)."""
        self._code_text = code
        self._secs_text = seconds
        try:
            if self._code_field is not None and self._code_field.exists():
                bui.textwidget(edit=self._code_field, text=code)
            if self._secs_field is not None and self._secs_field.exists():
                bui.textwidget(edit=self._secs_field, text=seconds)
        except Exception:
            _report('Relay: error setting the Codes boxes')

    def _tab_codes(self) -> None:
        try:
            self._put_fields('', '')
            self._set_mode(self.MODE_CODES)
        except Exception:
            _report('Relay: error in the Codes tab')

    def _on_code_set(self) -> None:
        """Add a code or change its seconds from the two boxes."""
        try:
            self._stash_fields()
            code = self._code_text.strip()
            try:
                seconds: Any = int(self._secs_text.strip())
            except ValueError:
                seconds = None
            ok, problem = relay_code_set(code, seconds)
            if ok:
                self._note = f'Saved: {code.lower()} = {seconds} s'
                self._put_fields('', '')
                self._confirm_key = None
                self._rebuild_list()
            else:
                self._note = problem
            self._refresh_status()
        except Exception:
            _report('Relay: error saving a code')

    def _on_code_load(self, code: str, seconds: int) -> None:
        """Put a code and its seconds into the boxes (to change them)."""
        try:
            self._put_fields(code, str(seconds))
            self._confirm_key = None
            self._note = 'Change the seconds, then tap Add / change'
            self._rebuild_list()
            self._refresh_status()
        except Exception:
            _report('Relay: error loading a code')

    def _on_code_remove(self, code: str) -> None:
        """First tap asks for confirmation, the second tap removes."""
        try:
            if self._confirm_key == code:
                self._confirm_key = None
                self._note = ('Removed: ' + code if relay_code_remove(code)
                              else 'Could not save the codes')
            else:
                self._confirm_key = code
                self._note = 'Tap Sure? to remove ' + code
            self._rebuild_list()
            self._refresh_status()
        except Exception:
            _report('Relay: error removing a code')


    def _on_filter_add(self) -> None:
        """Add the words of the box (space, comma or new line)."""
        try:
            self._stash_fields()
            saved, added, ignored = filter_add(self._filter_text)
            if saved:
                self._filter_text = ''
                try:
                    if (self._filter_field is not None
                            and self._filter_field.exists()):
                        bui.textwidget(edit=self._filter_field, text='')
                except Exception:
                    _report('Relay: error clearing the Filter box')
                self._confirm_key = None
                _local_message(f'Filter: {added} added, {ignored} ignored')
                self._rebuild_list()
            else:
                self._note = 'Could not save the filter words'
            self._refresh_status()
        except Exception:
            _report('Relay: error adding filter words')

    def _on_filter_tap(self, word: str) -> None:
        """First tap asks for confirmation, the second tap removes."""
        try:
            if self._confirm_key == word:
                self._confirm_key = None
                self._note = ('Removed: ' + _short_text(word, 30)
                              if filter_remove(word)
                              else 'Could not save the filter words')
            else:
                self._confirm_key = word
                self._note = 'Tap the same word again to remove it'
            self._rebuild_list()
            self._refresh_status()
        except Exception:
            _report('Relay: error removing a filter word')

    def _on_filter_reset(self) -> None:
        """First tap asks for confirmation, the second tap resets."""
        try:
            if self._confirm_key == self.FILTER_RESET_KEY:
                self._confirm_key = None
                self._note = ('Filter list reset' if filter_reset()
                              else 'Could not save the filter words')
            else:
                self._confirm_key = self.FILTER_RESET_KEY
                self._note = 'Tap Reset again to restore the starter list'
            self._rebuild_list()
            self._refresh_status()
        except Exception:
            _report('Relay: error resetting the filter words')


    def _on_switch(self, value: Any) -> None:
        if self._busy:
            return
        try:
            value = bool(value)
            if relay_set_enabled(value):
                self._note = ''
            else:
                self._note = 'Could not save the Relay On setting'
                self._busy = True
                try:
                    bui.checkboxwidget(edit=self._switch, value=not value)
                finally:
                    self._busy = False
                value = not value
            bui.checkboxwidget(edit=self._switch,
                              textcolor=GREEN if value else ORANGE)
            self._refresh_status()
        except Exception:
            _report('Relay: error in the Relay On switch')

    def _on_counter_switch(self, value: Any) -> None:
        if self._busy:
            return
        try:
            value = bool(value)
            if counter_set_enabled(value):
                self._note = ''
            else:
                self._note = 'Could not save the Auto-Counter setting'
                self._busy = True
                try:
                    bui.checkboxwidget(edit=self._counter_switch,
                                      value=not value)
                finally:
                    self._busy = False
                value = not value
            bui.checkboxwidget(edit=self._counter_switch,
                              textcolor=GREEN if value else ORANGE)
            self._refresh_status()
        except Exception:
            _report('Relay: error in the Auto-Counter switch')

    def _build_accept_switch(self) -> None:
        try:
            on = relay_accept_new()
            self._accept_switch = bui.checkboxwidget(
                parent=self._root_widget,
                position=(self.WIDTH / 2 + 6, self.HEIGHT - 102),
                size=(self.WIDTH / 2 - 26, 30),
                maxwidth=self.WIDTH / 2 - 40,
                text='Accept new codes',
                textcolor=GREEN if on else ORANGE,
                value=on,
                scale=0.9,
                autoselect=True,
                on_value_change_call=self._on_accept_switch)
        except Exception:
            _report('Relay: error building the Accept new codes switch')

    def _on_accept_switch(self, value: Any) -> None:
        if self._busy:
            return
        try:
            value = bool(value)
            if relay_set_accept_new(value):
                self._note = ''
            else:
                self._note = 'Could not save the Accept new codes setting'
                self._busy = True
                try:
                    bui.checkboxwidget(edit=self._accept_switch,
                                      value=not value)
                finally:
                    self._busy = False
                value = not value
            bui.checkboxwidget(edit=self._accept_switch,
                              textcolor=GREEN if value else ORANGE)
            self._refresh_status()
        except Exception:
            _report('Relay: error in the Accept new codes switch')

    def _on_pick(self, key: str, name: str) -> None:
        try:
            if relay_whitelist_add(key, name):
                self._set_mode(self.MODE_LIST)
                self._note = 'Added: ' + _short_text(name, 30)
            else:
                self._note = 'Could not save the whitelist'
            self._refresh_status()
        except Exception:
            _report('Relay: error adding a player')

    def _on_wl_tap(self, key: str) -> None:
        """First tap asks for confirmation, the second tap removes."""
        try:
            if self._confirm_key == key:
                name = relay_whitelist().get(key, '?')
                self._confirm_key = None
                if relay_whitelist_remove(key):
                    self._note = 'Removed: ' + _short_text(name, 30)
                else:
                    self._note = 'Could not save the whitelist'
            else:
                self._confirm_key = key
                self._note = 'Tap the same name again to remove it'
            self._rebuild_list()
            self._refresh_status()
        except Exception:
            _report('Relay: error in the whitelist')

    def _close(self) -> None:
        try:
            if self._root_widget and self._root_widget.exists():
                bui.containerwidget(edit=self._root_widget,
                                   transition='out_scale')
        except Exception:
            _report('Relay: error closing the window')


def _open_marshmello_window() -> None:
    try:
        MarshmelloWindow()
    except Exception:
        _report('Marshmello: error opening the window')


def _open_relay_window() -> None:
    try:
        RelayWindow()
    except Exception:
        _report('Relay: error opening the window')


# ---------------------------------------------------------------------------
# Pause-menu button
# ---------------------------------------------------------------------------

_orig_menu_init: Optional[Any] = None
_menu_class: Optional[Any] = None
_menu_needs_in_game_flag = False

# (module, class): the in-game pause menu differs between 1.7.x builds.
_MENU_CLASSES = (
    ('bauiv1lib.ingamemenu', 'InGameMenuWindow', False),
    ('bauiv1lib.mainmenu', 'MainMenuWindow', True),
)


def _add_button(window: Any) -> None:
    """Add a 'Marshmello' button next to a freshly built in-game menu.
    Existing buttons are not touched. Works online too (no host map is
    needed). The button opens the Marshmello main window."""
    if _menu_needs_in_game_flag and getattr(window, '_in_game', None) is not True:
        return
    if not camera_available():
        return
    if getattr(window, '_nexora_camera_button', None) is not None:
        return
    root = getattr(window, '_root_widget', None)
    if root is None:
        root = window.get_root_widget()
    width = getattr(window, '_width', None)
    if not isinstance(width, (int, float)) or width < 100:
        width = 250.0
    # To the right of the menu panel, so no existing button is covered.
    # The label is longer than 'Camera': the button is wider (110 instead of
    # 70) and the text is smaller. It still starts at the same place, so it
    # grows to the right, away from the existing buttons.
    window._nexora_camera_button = bui.buttonwidget(
        parent=root,
        size=(MARSH_BUTTON_WIDTH, 50),
        label=MARSH_TITLE,
        text_scale=0.75,
        button_type='square',
        autoselect=True,
        position=(width + 40, 105),
        on_activate_call=_open_marshmello_window)


def _menu_init_hook(self: Any, *args: Any, **kwargs: Any) -> None:
    _orig_menu_init(self, *args, **kwargs)
    try:
        _add_button(self)
    except Exception:
        _report('Camera: error adding the Marshmello button')


def install_pause_button() -> None:
    global _orig_menu_init, _menu_class, _menu_needs_in_game_flag
    if _orig_menu_init is not None:
        return
    for modname, clsname, needs_flag in _MENU_CLASSES:
        try:
            cls = getattr(importlib.import_module(modname), clsname, None)
        except Exception:
            cls = None
        if cls is not None:
            _menu_class = cls
            _menu_needs_in_game_flag = needs_flag
            _orig_menu_init = cls.__init__
            cls.__init__ = _menu_init_hook
            return
    raise RuntimeError('in-game menu class not found')


# ---------------------------------------------------------------------------
# Link menu (Part 2 UI + Part 3 confirm). Built on the Part 1 storage.
# ---------------------------------------------------------------------------

LINK_BUTTON_LABEL = '\U0001F517'   # change it if your font shows a box
LINK_BUTTON_SIZE = 44.0            # the button is a square (was 30)
LINK_BUTTON_GAP = 6.0              # empty space between "..." and the button
# What the chat window does with the "..." button (PartyWindow of 1.7.x):
# (distance from the right edge, distance from the top, size, scale).
# Used only to place the new button; the real numbers are logged once.
LINK_MENU_GUESS = (60.0, 47.0, 50.0, 0.7)
LINK_FALLBACK_SIZE = (500.0, 365.0)   # used if _width/_height can not be read
LINK_PARTY_CLASSES = (('bauiv1lib.party', 'PartyWindow'),)
LINK_POPUP_BG = (0.3, 0.35, 0.5)
LINK_POPUP_SHIFT = 25.0            # popup starts this far right of the anchor
LINK_ROW_H = 34.0
LINK_ROW_COLOR = (0.25, 0.35, 0.5)
LINK_ROW_CONFIRM = (0.75, 0.2, 0.2)
LINK_ROW_ADD = (0.2, 0.5, 0.25)
LINK_TAB_ON = (0.3, 0.5, 0.8)
LINK_TAB_OFF = (0.35, 0.35, 0.4)
LINK_WATCH_SECONDS = 0.5           # how often a popup checks the chat window
LINK_PLAYERS_VISIBLE = 6           # rows shown before the list scrolls
LINK_CODES_VISIBLE = 5

_orig_party_init: Optional[Any] = None
_link_party_class: Optional[Any] = None
# weak reference to the newest chat window with a button: a strong reference
# would keep the closed window alive, so the game never sees it closed and
# refuses to open the chat again
_link_party: Optional[Any] = None
_link_logged: set = set()
_link_popups: list = []                 # popups that are open now
_link_real_classes: dict = {}
_link_base_cache: list = []


def _link_log(key: str, text: str) -> None:
    """Log an info line once per key (log file + the Relay Log tab)."""
    try:
        if key in _link_logged:
            return
        _link_logged.add(key)
        logging.getLogger('ba.nexora_camera').info(text)
        relay_log_add(text)
    except Exception:
        pass


def _link_msg(text: Any) -> str:
    """Short, never-empty text for a local message (max 60 characters)."""
    try:
        value = str(text or '').strip() or 'Done'
    except Exception:
        value = 'Done'
    return value if len(value) <= 60 else value[:57] + '...'


def _link_root_of(window: Any) -> Optional[Any]:
    root = getattr(window, '_root_widget', None)
    if root is None:
        getter = getattr(window, 'get_root_widget', None)
        if callable(getter):
            root = getter()
    return root


def _link_party_alive() -> bool:
    """False only when I know the chat window is gone."""
    try:
        ref = _link_party
        window = ref() if ref is not None else None
        if window is None:
            return ref is None
        root = _link_root_of(window)
        return root is not None and bool(root.exists())
    except Exception:
        return True


def _link_anchor_pos(anchor: Any) -> Tuple[float, float]:
    try:
        pos = anchor.get_screen_space_center()
        return float(pos[0]), float(pos[1])
    except Exception:
        _report('Link: could not read the anchor position')
        return 0.0, 0.0


def _link_popup_base() -> Optional[Any]:
    """bauiv1lib.popup.PopupWindow, or None (then a plain container with
    outside-click close is used)."""
    if not _link_base_cache:
        try:
            from bauiv1lib.popup import PopupWindow
            _link_base_cache.append(PopupWindow)
        except Exception:
            _report('Link: bauiv1lib.popup.PopupWindow not available')
            _link_base_cache.append(None)
    return _link_base_cache[0]


# -- chat window hook ---------------------------------------------------------

def _link_find_party_class() -> Optional[Any]:
    """bauiv1lib.party.PartyWindow, else any bauiv1lib class whose name has
    'party' or 'chat' and whose __init__ builds a _menu_button."""
    for modname, clsname in LINK_PARTY_CLASSES:
        try:
            cls = getattr(importlib.import_module(modname), clsname, None)
        except Exception:
            cls = None
        if cls is not None:
            return cls
    try:
        sys_mod = importlib.import_module('sys')
        inspect = importlib.import_module('inspect')
        for name, mod in list(sys_mod.modules.items()):
            if not name.startswith('bauiv1lib.') or mod is None:
                continue
            for cname, cls in list(vars(mod).items()):
                if not inspect.isclass(cls) or cls.__module__ != name:
                    continue
                low = cname.lower()
                if 'party' not in low and 'chat' not in low:
                    continue
                try:
                    source = inspect.getsource(cls.__init__)
                except Exception:
                    continue
                if '_menu_button' in source:
                    return cls
    except Exception:
        _report('Link: error searching the chat window class')
    return None


def _link_inspect(window: Any) -> str:
    """One text line about the chat window (logged once)."""
    parts = [f'chat window {type(window).__name__}']
    parts.append(f'_width={getattr(window, "_width", None)}')
    parts.append(f'_height={getattr(window, "_height", None)}')
    menu = getattr(window, '_menu_button', None)
    parts.append(f'_menu_button={"yes" if menu is not None else "NO"}')
    try:
        if menu is not None:
            parts.append(f'menu_center={menu.get_screen_space_center()}')
        root = _link_root_of(window)
        if root is not None:
            parts.append(f'root_center={root.get_screen_space_center()}')
    except Exception:
        parts.append('centers=unreadable')
    try:
        widget_type = getattr(bui, 'Widget', None)
        names = []
        if widget_type is not None:
            for name, value in list(vars(window).items()):
                if isinstance(value, widget_type):
                    names.append(name)
        parts.append('widgets=' + ','.join(names))
    except Exception:
        pass
    return ' | '.join(parts)


def _link_position(window: Any) -> Tuple[float, float, str]:
    """Where the new button goes (x, y of its lower left corner inside the
    chat window) and a note on how it was found.

    The "..." button sits at (_width - 60, _height - 47), size 50, scale 0.7
    in PartyWindow. Its screen position and the window's are compared with
    that formula; if they agree the formula is confirmed. The new button is
    centred under the "..." button, LINK_BUTTON_GAP below its lower edge.
    Fallback: if _width/_height can not be read, 500 x 365 is used; if the
    "..." button can not be read the formula is used without confirmation."""
    notes: List[str] = []
    width = getattr(window, '_width', None)
    height = getattr(window, '_height', None)
    if (not isinstance(width, (int, float)) or width < 100
            or not isinstance(height, (int, float)) or height < 100):
        width, height = LINK_FALLBACK_SIZE
        notes.append('size unreadable: fallback %dx%d' % (width, height))
    inset_x, inset_y, msize, mscale = LINK_MENU_GUESS
    cx = width - inset_x + msize / 2.0
    cy = height - inset_y + msize / 2.0
    half = msize * mscale / 2.0
    try:
        menu = getattr(window, '_menu_button', None)
        root = _link_root_of(window)
        if menu is None or root is None or not menu.exists():
            notes.append('"..." button not readable: formula only')
        else:
            mx, my = menu.get_screen_space_center()
            rx, ry = root.get_screen_space_center()
            dx = cx - width / 2.0
            dy = cy - height / 2.0
            sx = (mx - rx) / dx if abs(dx) > 1e-6 else 0.0
            sy = (my - ry) / dy if abs(dy) > 1e-6 else 0.0
            if (sx > 0 and sy > 0
                    and abs(sx - sy) / max(sx, sy) < 0.15):
                notes.append('formula confirmed (screen scale %.2f)' % sx)
            else:
                notes.append('formula NOT confirmed (sx=%.2f sy=%.2f)'
                             % (sx, sy))
    except Exception:
        notes.append('"..." button check failed: formula only')
    size = LINK_BUTTON_SIZE
    x = cx - size / 2.0
    y = max(4.0, cy - half - LINK_BUTTON_GAP - size)
    return x, y, '; '.join(notes)


def _link_button_pressed(window_ref: Any) -> None:
    try:
        window = window_ref() if window_ref is not None else None
        if window is None:
            return
        button = getattr(window, '_nexora_link_button', None)
        _link_spawn(_BlacklistPopup, button)
    except Exception:
        _report('Link: error pressing the chat button')


def _add_link_button(window: Any) -> None:
    """Add the link button under the "..." button of a chat window, once."""
    global _link_party
    old = getattr(window, '_nexora_link_button', None)
    try:
        if old is not None and old.exists():
            return                          # never twice
    except Exception:
        pass
    root = _link_root_of(window)
    if root is None:
        return
    _link_log('inspect', _link_inspect(window))
    x, y, note = _link_position(window)
    _link_log('position', f'link button at ({x:.0f}, {y:.0f}): {note}')
    window._nexora_link_button = bui.buttonwidget(
        parent=root,
        size=(LINK_BUTTON_SIZE, LINK_BUTTON_SIZE),
        position=(x, y),
        label=LINK_BUTTON_LABEL,
        text_scale=1.3,
        button_type='square',
        color=(0.25, 0.45, 0.6),
        textcolor=(1, 1, 1),
        autoselect=True,
        on_activate_call=functools.partial(_link_button_pressed,
                                           weakref.ref(window)))
    _link_party = weakref.ref(window)


def _party_init_hook(self: Any, *args: Any, **kwargs: Any) -> None:
    _orig_party_init(self, *args, **kwargs)
    try:
        _add_link_button(self)
    except Exception:
        _report('Link: error adding the chat button')


def install_chat_link_button() -> None:
    global _orig_party_init, _link_party_class
    if _orig_party_init is not None:
        return
    cls = _link_find_party_class()
    if cls is None:
        raise RuntimeError('chat window class not found')
    _link_party_class = cls
    _orig_party_init = cls.__init__
    cls.__init__ = _party_init_hook


# -- popups -------------------------------------------------------------------

class _LinkPopup:
    """Shared part of the three popups. The real class is made by
    _link_spawn: it also inherits bauiv1lib.popup.PopupWindow when that
    exists (the popup then behaves like the "..." popup); otherwise a plain
    container with outside-click close is used."""

    BG = LINK_POPUP_BG

    def _link_setup(self, anchor: Any, size: Tuple[float, float]) -> None:
        self._link_root: Optional[Any] = None
        self._link_closed = False
        self._link_anchor = anchor
        self._link_scale = _ui_scale(0.62, 0.8, 1.0)
        # PopupWindow multiplies the scale by 2.3 / 1.65 / 1.23.
        eff = self._link_scale * _ui_scale(2.3, 1.65, 1.23)
        position = _link_anchor_pos(anchor)
        offset = (size[0] * eff * 0.5 + LINK_POPUP_SHIFT, 0.0)
        root = None
        base = _link_popup_base()
        if base is not None and isinstance(self, base):
            try:
                base.__init__(self, position=position, size=size,
                              scale=self._link_scale, offset=offset,
                              bg_color=self.BG)
                root = (getattr(self, 'root_widget', None)
                        or getattr(self, '_root_widget', None))
            except Exception:
                _report('Link: PopupWindow could not be used')
                root = None
        if root is None:
            root = bui.containerwidget(
                parent=bui.get_special_widget('overlay_stack'),
                size=size, scale=eff, color=self.BG,
                transition='in_scale',
                scale_origin_stack_offset=position,
                stack_offset=(position[0] + offset[0],
                              position[1] + offset[1]),
                on_outside_click_call=self.on_popup_cancel)
        self._link_root = root

    def _link_title(self, text: str, width: float, height: float) -> None:
        bui.textwidget(parent=self._link_root, text=text, scale=0.9,
                       color=(1, 1, 1), size=(0, 0),
                       maxwidth=width - 20,
                       position=(width / 2.0, height - 18),
                       h_align='center', v_align='center')

    def _link_scroll(self, x: float, y: float, width: float, height: float,
                     rows: int) -> Tuple[Any, Any, float, float]:
        """A scroll area; returns (scroll, inner, inner_w, inner_h)."""
        inner_w = width - 30.0
        inner_h = max(height, LINK_ROW_H * rows + 8.0)
        scroll = bui.scrollwidget(parent=self._link_root,
                                  size=(width, height), position=(x, y))
        inner = bui.containerwidget(parent=scroll,
                                    size=(inner_w, inner_h),
                                    background=False)
        return scroll, inner, inner_w, inner_h

    def _link_alive(self) -> bool:
        try:
            return (not self._link_closed and self._link_root is not None
                    and bool(self._link_root.exists()))
        except Exception:
            return False

    def _watch_start(self) -> None:
        try:
            _timer(LINK_WATCH_SECONDS, self._watch)
        except Exception:
            _report('Link: could not start the popup watcher')

    def _watch(self) -> None:
        """Close the popup when the chat window closes."""
        try:
            if not self._link_alive():
                return
            if not _link_party_alive():
                self.close()
                return
            _timer(LINK_WATCH_SECONDS, self._watch)
        except Exception:
            _report('Link: error in the popup watcher')

    def close(self) -> None:
        try:
            if self._link_closed:
                return
            self._link_closed = True
            if self in _link_popups:
                _link_popups.remove(self)
            base = _link_popup_base()
            if (base is not None and isinstance(self, base)
                    and hasattr(self, '_transition_out')):
                try:
                    self._transition_out()
                    return
                except Exception:
                    _report('Link: PopupWindow close failed')
            root = self._link_root
            if root is not None and root.exists():
                bui.containerwidget(edit=root, transition='out_scale')
        except Exception:
            _report('Link: error closing a popup')

    def on_popup_cancel(self) -> None:
        """Outside click (called by PopupWindow or by the container)."""
        self.close()


def _link_spawn(cls: Any, *args: Any) -> Optional[Any]:
    """Make a popup of class cls. None if it could not be built."""
    try:
        real = _link_real_classes.get(cls)
        if real is None:
            base = _link_popup_base()
            real = (type(cls.__name__ + 'Window', (cls, base), {})
                    if base is not None else cls)
            _link_real_classes[cls] = real
        popup = real(*args)
        if popup._link_root is None:
            return None
        _link_popups.append(popup)
        popup._watch_start()
        return popup
    except Exception:
        _report('Link: error building a popup')
        return None


def _link_close_kind(kind: Any) -> None:
    for popup in list(_link_popups):
        try:
            if isinstance(popup, kind):
                popup.close()
        except Exception:
            _report('Link: error closing an old popup')


class _LinkPlayersPopup(_LinkPopup):
    """The list of players (rebuilt on every open)."""

    WIDTH = 230.0

    def __init__(self, anchor: Any) -> None:
        self._entries: List[Dict[str, Any]] = []
        self._buttons: List[Any] = []
        self._own_cid: Any = None
        self._read_players()
        rows = len(self._entries)
        list_h = LINK_ROW_H * max(1, min(rows, LINK_PLAYERS_VISIBLE)) + 8.0
        height = list_h + 52.0
        self._link_setup(anchor, (self.WIDTH, height))
        self._link_title('Players', self.WIDTH, height)
        _scroll, inner, inner_w, inner_h = self._link_scroll(
            10.0, 10.0, self.WIDTH - 20.0, list_h, max(1, rows))
        if not self._entries:
            bui.textwidget(parent=inner, text='No players', scale=0.8,
                           color=(0.85, 0.9, 1.0), size=(0, 0),
                           maxwidth=inner_w - 10,
                           position=(inner_w / 2.0, inner_h - 17),
                           h_align='center', v_align='center')
            return
        for i, entry in enumerate(self._entries):
            y = inner_h - LINK_ROW_H * (i + 1)
            is_me = (self._own_cid is not None
                     and entry.get('client_id') == self._own_cid)
            label = '%d: %s%s' % (server_id(entry),
                                  _short_text(clean_name(entry), 18),
                                  ' (me)' if is_me else '')
            button = bui.buttonwidget(
                parent=inner, size=(inner_w - 6, 30), position=(3, y + 2),
                label=label, text_scale=0.8, button_type='square',
                color=LINK_ROW_COLOR, autoselect=True,
                on_activate_call=functools.partial(self._on_pick, i))
            self._buttons.append(button)

    def _read_players(self) -> None:
        try:
            entries, problem = roster_read()
            players = without_host(entries) if not problem else []
            own = own_entry(players) if players else None
            self._own_cid = own.get('client_id') if own is not None else None
            self._entries = [e for e in players
                             if _is_cid(e.get('client_id'))]
        except Exception:
            _report('Link: error reading the players')
            self._entries = []

    def _on_pick(self, index: int) -> None:
        try:
            entry = self._entries[index]
            button = self._buttons[index]
            if open_link_codes(button, entry) is not None:
                self.close()
        except Exception:
            _report('Link: error picking a player')


class _BlacklistPopup(_LinkPopup):
    """Players of the server and the blocked ones. Tap = block / unblock."""

    WIDTH = 250.0

    def __init__(self, anchor: Any) -> None:
        black = relay_blacklist()
        names: Dict[str, str] = {}
        try:
            entries, problem = roster_read()
            players = without_host(entries) if not problem else []
            own = own_entry(players) if players else None
            own_key = target_key(own) if own is not None else None
            for entry in players:
                if target_key(entry) != own_key:
                    names[target_key(entry)] = clean_name(entry)
        except Exception:
            _report('Blacklist: error reading the players')
        for key, name in black.items():
            names.setdefault(key, name)
        self._names = names
        self._buttons: Dict[str, Any] = {}
        rows = len(names)
        list_h = LINK_ROW_H * max(1, min(rows, LINK_PLAYERS_VISIBLE)) + 8.0
        height = list_h + 52.0
        self._link_setup(anchor, (self.WIDTH, height))
        self._link_title('Blacklist (tap)', self.WIDTH, height)
        _scroll, inner, inner_w, inner_h = self._link_scroll(
            10.0, 10.0, self.WIDTH - 20.0, list_h, max(1, rows))
        if not names:
            bui.textwidget(parent=inner, text='No players', scale=0.8,
                           size=(0, 0), maxwidth=inner_w - 10,
                           position=(inner_w / 2.0, inner_h - 17),
                           h_align='center', v_align='center')
        for i, key in enumerate(names):
            self._buttons[key] = bui.buttonwidget(
                parent=inner, size=(inner_w - 6, 30),
                position=(3, inner_h - LINK_ROW_H * (i + 1) + 2),
                label='', text_scale=0.8, button_type='square',
                autoselect=True,
                on_activate_call=functools.partial(self._toggle, key))
            self._paint(key, key in black)

    def _paint(self, key: str, blocked: bool) -> None:
        label = _short_text(self._names[key], 18)
        bui.buttonwidget(
            edit=self._buttons[key],
            label=('BLOCKED: ' + label) if blocked else label,
            color=(0.75, 0.2, 0.2) if blocked else LINK_ROW_COLOR)

    def _toggle(self, key: str) -> None:
        try:
            self._paint(key, relay_blacklist_toggle(key, self._names[key]))
        except Exception:
            _report('Blacklist: error saving')


class _LinkCodesPopup(_LinkPopup):
    """The link codes for one target player."""

    WIDTH = 260.0
    MODE_NORMAL = 'normal'
    MODE_REORDER = 'reorder'
    MODE_REMOVE = 'remove'

    def __init__(self, anchor: Any, target: Dict[str, Any]) -> None:
        self._target = target
        self._mode = self.MODE_NORMAL
        self._confirm: Optional[str] = None
        self._scroll: Optional[Any] = None
        self._row_buttons: Dict[str, Any] = {}
        self._mode_buttons: Dict[str, Any] = {}
        self._status: Optional[Any] = None
        self._list_h = LINK_ROW_H * LINK_CODES_VISIBLE + 8.0
        height = self._list_h + 68.0 + 34.0
        self._height = height
        self._link_setup(anchor, (self.WIDTH, height))
        self._link_title(_short_text(clean_name(target), 22),
                         self.WIDTH, height)
        self._status = bui.textwidget(
            parent=self._link_root, text='', scale=0.7,
            color=(1.0, 0.7, 0.5), size=(0, 0),
            maxwidth=self.WIDTH - 20, position=(self.WIDTH / 2.0, 54),
            h_align='center', v_align='center')
        button_w = (self.WIDTH - 20.0 - 8.0) / 3.0
        for i, (mode, label) in enumerate((('add', 'Add'),
                                           (self.MODE_REORDER, 'Re order'),
                                           (self.MODE_REMOVE, 'Remove'))):
            call = (self._on_add if mode == 'add'
                    else functools.partial(self._set_mode, mode))
            self._mode_buttons[mode] = bui.buttonwidget(
                parent=self._link_root, size=(button_w, 28),
                position=(10 + i * (button_w + 4), 10), label=label,
                text_scale=0.7, button_type='square',
                color=LINK_ROW_ADD if mode == 'add' else LINK_TAB_OFF,
                autoselect=True, on_activate_call=call)
        self._rebuild()

    # -- drawing --

    def _say(self, text: str) -> None:
        try:
            if self._status is not None and self._status.exists():
                bui.textwidget(edit=self._status, text=text)
        except Exception:
            _report('Link: error writing the status line')

    def _update_modes(self) -> None:
        for mode in (self.MODE_REORDER, self.MODE_REMOVE):
            try:
                bui.buttonwidget(
                    edit=self._mode_buttons[mode],
                    color=LINK_TAB_ON if self._mode == mode
                    else LINK_TAB_OFF)
            except Exception:
                _report('Link: error colouring a mode button')

    def _rebuild(self) -> None:
        try:
            if self._scroll is not None and self._scroll.exists():
                self._scroll.delete()
        except Exception:
            _report('Link: error removing the old codes list')
        self._scroll = None
        self._row_buttons = {}
        try:
            items = link_codes()
            self._scroll, inner, inner_w, inner_h = self._link_scroll(
                10.0, 68.0, self.WIDTH - 20.0, self._list_h,
                max(1, len(items)))
        except Exception:
            _report('Link: error building the codes list area')
            return
        if not items:
            bui.textwidget(parent=inner, text='No codes. Tap Add.',
                           scale=0.75, color=(0.85, 0.9, 1.0),
                           size=(0, 0), maxwidth=inner_w - 10,
                           position=(inner_w / 2.0, inner_h - 17),
                           h_align='center', v_align='center')
            return
        cid = self._target.get('client_id')
        for i, item in enumerate(items):
            y = inner_h - LINK_ROW_H * (i + 1)
            try:
                self._build_row(inner, inner_w, y, item, cid)
            except Exception:
                _report('Link: error building a codes row')

    def _build_row(self, inner: Any, inner_w: float, y: float,
                   item: Dict[str, str], cid: Any) -> None:
        code = str(item.get('code', ''))
        if not code:
            return
        label = link_code_label(item, cid) or code
        if self._mode == self.MODE_REORDER:
            bui.textwidget(parent=inner, text=_short_text(label, 16),
                           scale=0.75, color=(1, 1, 1), size=(0, 0),
                           maxwidth=inner_w - 96, position=(6, y + 17),
                           h_align='left', v_align='center')
            for k, (text, delta) in enumerate((('Up', -1), ('Dn', 1))):
                bui.buttonwidget(
                    parent=inner, size=(38, 28),
                    position=(inner_w - 84 + k * 42, y + 3), label=text,
                    text_scale=0.7, button_type='square',
                    color=LINK_ROW_COLOR, autoselect=True,
                    on_activate_call=functools.partial(
                        self._on_move, code, delta))
            return
        if self._mode == self.MODE_REMOVE and self._confirm == code:
            text = 'Tap again to remove: ' + _short_text(label, 14)
            color = LINK_ROW_CONFIRM
        else:
            text = _short_text(label, 30)
            color = LINK_ROW_COLOR
        call = (functools.partial(self._on_remove_tap, code)
                if self._mode == self.MODE_REMOVE
                else functools.partial(self._on_code, code))
        self._row_buttons[code] = bui.buttonwidget(
            parent=inner, size=(inner_w - 6, 30), position=(3, y + 2),
            label=text, text_scale=0.8, button_type='square', color=color,
            autoselect=True, on_activate_call=call)

    # -- actions --

    def _set_mode(self, mode: str) -> None:
        try:
            self._mode = (self.MODE_NORMAL if self._mode == mode else mode)
            self._confirm = None
            self._say('')
            self._update_modes()
            self._rebuild()
        except Exception:
            _report('Link: error changing the codes mode')

    def _on_add(self) -> None:
        """Add: back to the normal mode, then the add dialog."""
        try:
            self._mode = self.MODE_NORMAL
            self._confirm = None
            self._say('')
            self._update_modes()
            self._rebuild()
            open_link_add(self._mode_buttons.get('add'), self._after_add)
        except Exception:
            _report('Link: error opening the add dialog')

    def _after_add(self) -> None:
        try:
            if self._link_alive():
                self._rebuild()
        except Exception:
            _report('Link: error refreshing after Add')

    def _on_move(self, code: str, delta: int) -> None:
        try:
            if not link_codes_move(code, delta):
                self._say('Could not save the list')
            self._rebuild()
        except Exception:
            _report('Link: error moving a code')

    def _on_remove_tap(self, code: str) -> None:
        """First tap asks, the second tap removes (like the whitelist)."""
        try:
            if self._confirm == code:
                self._confirm = None
                if not link_code_remove(code):
                    self._say('Could not save the list')
            else:
                self._confirm = code
                self._say('Tap the same code again to remove it')
            self._rebuild()
        except Exception:
            _report('Link: error removing a code')

    def _finish(self, status: str, text: str) -> bool:
        """True if the popup was closed (sent / asked)."""
        if status in ('sent', 'asked'):
            _local_message(_link_msg(text))
            self.close()
            return True
        self._say(text)
        return False

    def _on_code(self, code: str) -> None:
        try:
            status, text = relay_send_code(code, self._target)
            if status == 'unknown':
                if link_noask_has(code):
                    status, text = relay_send_code(
                        code, self._target, unknown_ok=True)
                else:
                    confirm = globals().get('open_link_confirm')
                    if callable(confirm):
                        btn = self._row_buttons.get(code)
                        confirm(btn if btn is not None else self._link_anchor,
                                code, self._target)
                    else:
                        self._say('The confirm dialog is not available')
                    return
            self._finish(status, text)
        except Exception:
            _report('Link: error sending a code')
            self._say('Error (see the log)')


class _LinkAddPopup(_LinkPopup):
    """Two text boxes (Display, Code) with OK and Cancel."""

    WIDTH = 250.0
    HEIGHT = 180.0

    def __init__(self, anchor: Any, on_done: Any) -> None:
        self._on_done = on_done
        self._display_field: Optional[Any] = None
        self._code_field: Optional[Any] = None
        self._status: Optional[Any] = None
        width, height = self.WIDTH, self.HEIGHT
        self._link_setup(anchor, (width, height))
        self._link_title('Add code', width, height)
        for text, y in (('Display', height - 60), ('Code', height - 98)):
            bui.textwidget(parent=self._link_root, text=text, scale=0.75,
                           color=(1, 1, 1), size=(0, 0), maxwidth=62,
                           position=(14, y), h_align='left',
                           v_align='center')
        self._display_field = bui.textwidget(
            parent=self._link_root, position=(80, height - 74),
            size=(155, 28), text='', editable=True,
            max_chars=LINK_DISPLAY_MAX, description='Display',
            h_align='left', v_align='center', scale=0.8, maxwidth=145,
            color=(1, 1, 1), autoselect=True)
        self._code_field = bui.textwidget(
            parent=self._link_root, position=(80, height - 112),
            size=(155, 28), text='', editable=True,
            max_chars=RELAY_CODE_MAX, description='Code',
            h_align='left', v_align='center', scale=0.8, maxwidth=145,
            color=(1, 1, 1), autoselect=True,
            on_return_press_call=self._on_ok)
        self._status = bui.textwidget(
            parent=self._link_root, text='', scale=0.7,
            color=(1.0, 0.7, 0.5), size=(0, 0), maxwidth=width - 20,
            position=(width / 2.0, 50), h_align='center',
            v_align='center')
        bui.buttonwidget(parent=self._link_root, size=(105, 28),
                         position=(14, 10), label='OK', text_scale=0.8,
                         button_type='square', color=LINK_ROW_ADD,
                         autoselect=True, on_activate_call=self._on_ok)
        bui.buttonwidget(parent=self._link_root, size=(105, 28),
                         position=(width - 119, 10), label='Cancel',
                         text_scale=0.8, button_type='square',
                         color=LINK_TAB_OFF, autoselect=True,
                         on_activate_call=self.close)

    def _say(self, text: str) -> None:
        try:
            if self._status is not None and self._status.exists():
                bui.textwidget(edit=self._status, text=text)
        except Exception:
            _report('Link: error writing the add dialog status')

    def _read(self, field: Any) -> str:
        try:
            value = bui.textwidget(query=field)
            return value if isinstance(value, str) else ''
        except Exception:
            return ''

    def _on_ok(self) -> None:
        try:
            display = self._read(self._display_field)
            code = self._read(self._code_field).strip().lstrip(
                ''.join(CODE_PREFIXES_LIMIT) + ' ').strip()
            ok, problem = link_code_add(code, display)
            if not ok:
                self._say(problem or 'Could not add the code')
                return
            self.close()
            if callable(self._on_done):
                try:
                    self._on_done()
                except Exception:
                    _report('Link: error in the add dialog on_done')
        except Exception:
            _report('Link: error in the add dialog')
            self._say('Error (see the log)')


# -- public entry points ------------------------------------------------------

def open_link_players(anchor: Any, party_window: Any) -> Optional[Any]:
    """Open the players popup out of `anchor` (the chat link button).
    Never raises; returns the popup or None."""
    global _link_party
    try:
        if party_window is not None:
            _link_party = weakref.ref(party_window)
        _link_close_kind(_LinkPopup)
        return _link_spawn(_LinkPlayersPopup, anchor)
    except Exception:
        _report('Link: error opening the players popup')
        return None


def open_link_codes(anchor: Any, target: Any) -> Optional[Any]:
    """Open the codes popup for the player `target` (a roster entry)."""
    try:
        if not isinstance(target, dict):
            return None
        _link_close_kind(_LinkCodesPopup)
        return _link_spawn(_LinkCodesPopup, anchor, target)
    except Exception:
        _report('Link: error opening the codes popup')
        return None


def open_link_add(anchor: Any, on_done: Any) -> Optional[Any]:
    """Open the add dialog. on_done() is called after a successful add."""
    try:
        _link_close_kind(_LinkAddPopup)
        return _link_spawn(_LinkAddPopup, anchor, on_done)
    except Exception:
        _report('Link: error opening the add dialog')
        return None

# ------------------------------ PART 3 (confirm dialog) ------------------------------

class _LinkConfirmPopup(_LinkPopup):
    """Asks whether to send a code that is not in the codes list.

    Send: if 'Dont show again for this code' is ticked, the code is saved
    to the no-ask list first; then the relay request is sent.
    Cancel: nothing is sent and nothing is saved."""

    WIDTH = 270.0
    HEIGHT = 190.0

    def __init__(self, anchor: Any, code: str, target: Any) -> None:
        self._code = str(code)
        self._target = target
        self._skip_again = False
        self._sending = False
        self._status: Optional[Any] = None
        width, height = self.WIDTH, self.HEIGHT
        self._link_setup(anchor, (width, height))
        self._link_title('Ask your friends?', width, height)

        try:
            name = _short_text(clean_name(target), 22)
        except Exception:
            name = 'this player'
        message = ("Code '%s' is not in your codes list. "
                   "Ask your friends to send it to %s?"
                   % (_short_text(self._code, 20), name))
        bui.textwidget(parent=self._link_root, text=message, scale=0.7,
                       color=(1, 1, 1), size=(0, 0),
                       maxwidth=width - 24,
                       position=(width / 2.0, height - 62),
                       h_align='center', v_align='center')

        try:
            bui.checkboxwidget(
                parent=self._link_root, position=(14, height - 118),
                size=(width - 28, 26), text='Dont show again for this code',
                value=False, autoselect=True, scale=0.7,
                on_value_change_call=self._on_check)
        except Exception:
            _report('Link: could not build the confirm checkbox')

        self._status = bui.textwidget(
            parent=self._link_root, text='', scale=0.7,
            color=(1.0, 0.7, 0.5), size=(0, 0), maxwidth=width - 20,
            position=(width / 2.0, 56), h_align='center', v_align='center')

        button_w = (width - 28.0 - 8.0) / 2.0
        bui.buttonwidget(parent=self._link_root, size=(button_w, 28),
                         position=(14, 12), label='Cancel', text_scale=0.8,
                         button_type='square', color=LINK_TAB_OFF,
                         autoselect=True, on_activate_call=self.close)
        bui.buttonwidget(parent=self._link_root, size=(button_w, 28),
                         position=(14 + button_w + 8.0, 12), label='Send',
                         text_scale=0.8, button_type='square',
                         color=LINK_ROW_ADD, autoselect=True,
                         on_activate_call=self._on_send)

    def _on_check(self, value: Any) -> None:
        self._skip_again = bool(value)

    def _say(self, text: str) -> None:
        try:
            if self._status is not None and self._status.exists():
                bui.textwidget(edit=self._status, text=text)
        except Exception:
            _report('Link: error writing the confirm status')

    def _on_send(self) -> None:
        if self._sending or not self._link_alive():
            return
        self._sending = True
        try:
            code = self._code
            if self._skip_again:
                try:
                    link_noask_add(code)
                except Exception:
                    _report('Link: could not save the no-ask code')
            status, text = relay_send_code(code, self._target,
                                           unknown_ok=True)
            if status == 'asked':
                _local_message('Asking your friends...')
            elif status == 'sent':
                _local_message(_short_text(text or 'Sent', 60))
            else:
                _local_message(_short_text(text or 'Could not send', 60))
            self.close()
        except Exception:
            _report('Link: error sending from the confirm dialog')
            self._sending = False
            self._say('Error (see the log)')


def open_link_confirm(anchor: Any, code: str, target: Any) -> Optional[Any]:
    """Ask before sending a code that is not in the codes list.
    Never raises; returns the popup or None."""
    try:
        if not isinstance(target, dict):
            return None
        _link_close_kind(_LinkConfirmPopup)
        return _link_spawn(_LinkConfirmPopup, anchor, code, target)
    except Exception:
        _report('Link: error opening the confirm dialog')
        return None


# ---------------------------------------------------------------------------
# Chat command: /mc (any letter case) opens the camera window
# ---------------------------------------------------------------------------

CHAT_COMMAND = '/mc'
MARSH_COMMAND = '/marsh'
_orig_chatmessage: Optional[Any] = None


def is_camera_command(message: Any) -> bool:
    """True for '/mc', '/MC', '/Mc', ' /mC ' and so on."""
    try:
        return str(message).strip().lower() == CHAT_COMMAND
    except Exception:
        return False


def marsh_command_words(message: Any) -> Optional[List[str]]:
    """The words after the command when the first word is /marsh (any letter
    case, no other prefix), else None."""
    try:
        words = str(message).split()
        if words and words[0].lower() == MARSH_COMMAND:
            return words[1:]
    except Exception:
        pass
    return None


def _chatmessage_hook(message: Any, *args: Any, **kwargs: Any) -> Any:
    """Replacement for bascenev1.chatmessage. /mc opens the window and is not
    sent to other players; /Marsh is handled by the Relay and is NEVER sent
    as typed. Everything else goes to the normal chat."""
    try:
        if is_camera_command(message):
            _open_camera_window()
            return None
    except Exception:
        _report('Camera: error in the chat command')
    puppet_touch()
    words = marsh_command_words(message)
    if words is not None:
        relay_command(words)    # never raises
        return None
    try:
        my_line_observe(message, 'typed')   # BEFORE my limit is registered
    except Exception:
        _report('Relay: error in my own line hook')
    try:
        limits_note_typed(message)   # a code I type starts MY limit
    except Exception:
        _report('Relay: error noting my own code')
    return _orig_chatmessage(message, *args, **kwargs)


def install_chat_command() -> None:
    global _orig_chatmessage
    if _orig_chatmessage is not None:
        return
    original = getattr(bs, 'chatmessage', None)
    if not callable(original):
        raise RuntimeError('chatmessage was not found')
    _orig_chatmessage = original
    bs.chatmessage = _chatmessage_hook


def _startup_notice(failed: list, missing: list) -> None:
    """Only shown when something is wrong, so a silent start means all OK."""
    parts = []
    if failed:
        parts.append('not installed: ' + ', '.join(failed))
    if missing:
        parts.append('engine calls not found: ' + ', '.join(missing))
    if parts:
        _local_message('Nexora Camera - ' + ' | '.join(parts),
                       color=(1.0, 0.3, 0.2))


# ---------------------------------------------------------------------------
# Bslife Server (from Bsl_V2_Beta4): server list and Party. Opened only from
# the Marshmello window. Its names start with Bsl / _bsl / BSL_.
# ---------------------------------------------------------------------------
BSL_LIST_URL = 'http://bslife.ir/mod.php'
BSL_STATS_URL = 'https://api.bslife.ir/mod/stats'
BSL_LIKED_KEY = 'Bslife Liked'
BSL_LIST_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         'bslife_servers.json')

_bsl_groups: List[str] = []
_bsl_servers: List[Dict[str, Any]] = []     # name, group, ip, port
_bsl_stats: Dict[tuple, tuple] = {}         # (ip, port) -> (players, maximum)
_bsl_online_label: Any = None
_bsl_window: Any = None

# ---- Party -----------------------------------------------------------------
BSL_PARTY_PREFIX = '~p1~'
BSL_PARTY_KEY = 'Bslife Party Key'
BSL_LEADER_KEY = 'Bslife Party Leader'     # saved [leader, shown name]
BSL_AUTO_JOIN_KEY = 'Bslife Auto Join'    # saved, on by default
BSL_PARTY_SALT = b'BslifeServers/party-crypt/v1'
BSL_PARTY_ITERATIONS = 100000
BSL_PARTY_SECONDS = 5           # countdown on the Join button
BSL_PARTY_GAP = 3.0             # least seconds between two invites (anti-spam)
BSL_PARTY_MAX_AGE = 120         # seconds a message stays valid
BSL_PARTY_LIST_AGE = 600        # seconds an invite stays in the Party menu
BSL_PARTY_UNKNOWN = 255         # player count not known
BSL_PARTY_FILTER_TRIES = 20
BSL_PARTY_FILTER_STARTER = ('cos', 'kir', 'koon', 'madar', 'jende')

_bsl_crypt_lock = threading.Lock()
_bsl_crypt: Dict[str, Any] = {'pass': '', 'keys': None}
_bsl_countdown: Any = None
# '' = OFF, LEADER_ME = me, else the account name of the chosen player
BSL_LEADER_ME = '*me*'
_bsl_leader = ''
_bsl_leader_name = ''           # name shown on the button
_bsl_last_invite = 0.0
_bsl_chat_seen: Any = None
_bsl_seen_ids: List[bytes] = []
_bsl_invites: Dict[tuple, Dict[str, Any]] = {}     # (sender, party id) -> invite
_bsl_party_menu: Any = None
_bsl_scan_timer: Any = None


def _bsl_connect(ip: str, port: int) -> None:
    """1.8.7+ takes a list of addresses; older builds take one string."""
    try:
        bs.connect_to_party([ip], port=port)
    except (TypeError, ValueError):
        bs.connect_to_party(ip, port=port)


def _bsl_host_name() -> str:
    """Name of the server we are connected to, or ''."""
    info = bs.get_connection_to_host_info_2()
    return info.name if info is not None else ''


def _bsl_ssl_context() -> Any:
    """Verified TLS; uses the game's bundled certificates if present."""
    try:
        import certifi
        return ssl.create_default_context(cafile=certifi.where())
    except (ImportError, OSError):
        return ssl.create_default_context()


def _bsl_pbkdf2(password: bytes, salt: bytes) -> bytes:
    """PBKDF2-HMAC-SHA256, 64 bytes. Uses hashlib's when it exists, else a
    plain version that rests now and then so it can not freeze the game."""
    fast = getattr(hashlib, 'pbkdf2_hmac', None)
    if fast is not None:
        return fast('sha256', password, salt, BSL_PARTY_ITERATIONS, 64)
    base = hmac.new(password, digestmod=hashlib.sha256)
    out = b''
    for block in (1, 2):
        h = base.copy()
        h.update(salt + block.to_bytes(4, 'big'))
        u = h.digest()
        t = int.from_bytes(u, 'big')
        for n in range(1, BSL_PARTY_ITERATIONS):
            h = base.copy()
            h.update(u)
            u = h.digest()
            t ^= int.from_bytes(u, 'big')
            if n % 1000 == 0:
                time.sleep(0.001)
        out += t.to_bytes(32, 'big')
    return out


def _bsl_crypt_worker(passphrase: str) -> None:
    """Runs in a thread: makes the keys, no game calls."""
    try:
        material = _bsl_pbkdf2(passphrase.encode('utf-8'), BSL_PARTY_SALT)
    except Exception as exc:
        print('BSLIFE party key error:', exc)
        return
    with _bsl_crypt_lock:
        if _bsl_crypt['pass'] == passphrase:
            _bsl_crypt['keys'] = (material[:32], material[32:])


def _bsl_crypt_prepare() -> None:
    """Make the keys of the saved passphrase (in the background)."""
    passphrase = _bsl_passphrase()
    with _bsl_crypt_lock:
        if _bsl_crypt['pass'] == passphrase:
            return
        _bsl_crypt.update({'pass': passphrase, 'keys': None})
    if passphrase:
        threading.Thread(target=_bsl_crypt_worker, args=(passphrase,)).start()


def _bsl_passphrase() -> str:
    return str(bui.app.config.get(BSL_PARTY_KEY, ''))


def _bsl_keys() -> Any:
    with _bsl_crypt_lock:
        return _bsl_crypt['keys']


def _bsl_stream_xor(key: bytes, nonce: bytes, data: bytes) -> bytes:
    out = bytearray()
    for counter, pos in enumerate(range(0, len(data), 32)):
        block = hmac.new(key, nonce + counter.to_bytes(4, 'big'),
                         hashlib.sha256).digest()
        out += bytes(a ^ b for a, b in zip(data[pos:pos + 32], block))
    return bytes(out)


def _bsl_tag(key: bytes, nonce: bytes, encrypted: bytes) -> bytes:
    return hmac.new(key, b'\x01' + nonce + encrypted,
                    hashlib.sha256).digest()[:8]


def _bsl_filter_words() -> List[str]:
    """Words the server filters. Also reads the Party Window mod's list, if
    that mod is installed."""
    words = list(BSL_PARTY_FILTER_STARTER)
    try:
        path = os.path.join(str(bui.app.env.python_directory_user),
                            'UltraPartyWindowFiles',
                            'encrypt_filter_words.txt')
        with open(path, 'rb') as handle:
            text = handle.read(65536).decode('utf-8', errors='replace')
        for line in text.replace('\ufeff', '').splitlines():
            word = line.strip().lower()
            if len(word) >= 3 and not word.startswith('#'):
                words.append(word)
    except OSError:
        pass
    return words


def _bsl_blocked(payload: str, words: List[str]) -> bool:
    payload = payload.lower()
    joined = payload.replace('-', '').replace('_', '')
    return any(word in payload or word in joined for word in words)


def _bsl_seal(keys: tuple, body: bytes) -> str:
    """Encrypt and sign; a new nonce is tried while the text holds a word the
    server filters."""
    words = _bsl_filter_words()
    for _ in range(BSL_PARTY_FILTER_TRIES):
        nonce = os.urandom(8)
        encrypted = _bsl_stream_xor(keys[0], nonce, body)
        tag = _bsl_tag(keys[1], nonce, encrypted)
        payload = base64.urlsafe_b64encode(
            nonce + tag + encrypted).rstrip(b'=').decode('ascii')
        if not _bsl_blocked(payload, words):
            break
    _bsl_remember(nonce + tag)      # so our own line is not read back
    return BSL_PARTY_PREFIX + payload


def _bsl_open(keys: tuple, payload: str) -> Any:
    """-> (plain bytes, id), or None if it is not signed with our key."""
    try:
        raw = base64.urlsafe_b64decode(payload + '=' * (-len(payload) % 4))
    except ValueError:
        return None
    nonce, tag, encrypted = raw[:8], raw[8:16], raw[16:]
    if not encrypted or not hmac.compare_digest(
            tag, _bsl_tag(keys[1], nonce, encrypted)):
        return None
    return _bsl_stream_xor(keys[0], nonce, encrypted), nonce + tag


def _bsl_remember(ident: bytes) -> None:
    _bsl_seen_ids.append(ident)
    del _bsl_seen_ids[:-500]


# Inside the encryption: kind (0 invite, 1 cancel), time, party id; an invite
# then has players, maximum, port, address kind (4, 6 or 0 = name), address.
def _bsl_pack_head(kind: int, party: int) -> bytes:
    return struct.pack('>BIH', kind, int(time.time()), party)


def _bsl_pack_invite(party: int, ip: str, port: int, count: Any) -> bytes:
    players, maximum = count or (BSL_PARTY_UNKNOWN, BSL_PARTY_UNKNOWN)
    family, address = 0, ip.encode('ascii', errors='ignore')[:60]
    for number, af in ((4, socket.AF_INET), (6, socket.AF_INET6)):
        try:
            family, address = number, socket.inet_pton(af, ip)
            break
        except (OSError, ValueError):
            pass
    return _bsl_pack_head(0, party) + struct.pack(
        '>BBHB', max(0, min(players, 255)), max(0, min(maximum, 255)),
        port, family) + address


def _bsl_unpack(body: bytes) -> Any:
    """Check a message; it is only ever used as data."""
    try:
        kind, sent, party = struct.unpack('>BIH', body[:7])
        if abs(time.time() - sent) > BSL_PARTY_MAX_AGE:
            return None
        if kind == 1:
            return {'kind': 1, 'party': party}
        if kind != 0:
            return None
        players, maximum, port, family = struct.unpack('>BBHB', body[7:12])
        address = body[12:]
        if family == 4:
            ip = socket.inet_ntop(socket.AF_INET, address)
        elif family == 6:
            ip = socket.inet_ntop(socket.AF_INET6, address)
        else:
            ip = address.decode('ascii')
            if not re.fullmatch(r'[A-Za-z0-9.-]{1,60}', ip):
                return None
        if not port:
            return None
        count = (None if BSL_PARTY_UNKNOWN in (players, maximum)
                 else (players, maximum))
        return {'kind': 0, 'party': party, 'ip': ip, 'port': port,
                'count': count}
    except (struct.error, ValueError, OSError):
        return None


def _bsl_server_name(ip: str, port: int) -> str:
    if not _bsl_servers:
        _bsl_load_list()
    for server in _bsl_servers:
        if server['ip'] == ip and server['port'] == port:
            return server['name']
    return '%s:%d' % (ip, port)


def _bsl_count_text(count: Any) -> str:
    return '%d/%d' % count if count else '-/-'


_bsl_own_parties: set = set()    # ids of invites sent from this device


_bsl_pending: Dict[tuple, Any] = {}  # (sender, party id) -> auto-join timer


def _bsl_auto_join_on() -> bool:
    return bool(bui.app.config.get(BSL_AUTO_JOIN_KEY, True))


def _bsl_on_server(ip: str, port: int) -> bool:
    """Are we already on that server? Address first, then the name."""
    info = bs.get_connection_to_host_info_2()
    if info is None:
        return False
    if (getattr(info, 'address', None) == ip
            and getattr(info, 'port', None) == port):
        return True
    return info.name == _bsl_server_name(ip, port)


def _bsl_auto_join(ident: tuple) -> None:
    """Join a received invite once its countdown has finished."""
    _bsl_pending.pop(ident, None)
    invite = _bsl_invites.get(ident)
    if (invite is None or not _bsl_party_active() or _bsl_countdown is not None
            or _bsl_leader == BSL_LEADER_ME or not _bsl_auto_join_on()
            or _bsl_on_server(invite['ip'], invite['port'])):
        return
    _bsl_connect(invite['ip'], invite['port'])


def _bsl_read_line(keys: tuple, line: str) -> None:
    head, mark, tail = line.partition(BSL_PARTY_PREFIX)
    found = re.match(r'[A-Za-z0-9_-]{1,160}', tail) if mark else None
    if found is None:
        return
    opened = _bsl_open(keys, found.group(0))
    if opened is None or opened[1] in _bsl_seen_ids:
        return
    _bsl_remember(opened[1])
    message = _bsl_unpack(opened[0])
    if message is None:
        return
    sender = head.strip().rstrip('.').strip().rstrip(':')[:40] or '?'
    ident = (sender, message['party'])
    if message['kind'] == 1:
        _bsl_pending.pop(ident, None)   # dropping the timer stops the join
        invite = _bsl_invites.pop(ident, None)
        if invite is None:
            return
        bui.screenmessage('%s دعوت گروهی را لغو کرد: %s' % (
            sender, _bsl_server_name(invite['ip'], invite['port'])),
            color=(1.0, 0.5, 0.2))
    elif (_bsl_leader and message['party'] not in _bsl_own_parties
          and not _bsl_from_leader(sender)):
        # we are the commander ourselves: ignore the request silently
        if _bsl_leader != BSL_LEADER_ME:
            bui.screenmessage(
                'درخواست رد شد، سرگروه شما نیست\n%s'
                % _bsl_server_name(message['ip'], message['port']),
                color=(0.8, 0.5, 1.0))
            bui.getsound('error').play()
        return
    else:
        message.update(sender=sender, time=time.time())
        _bsl_invites[ident] = message
        bui.screenmessage('دعوت گروهی\n%s -> %s  %s\n%s : %d' % (
            sender, _bsl_server_name(message['ip'], message['port']),
            _bsl_count_text(message['count']), message['ip'], message['port']),
            color=(0.3, 1.0, 1.0))
        bui.getsound('ding').play()
        if (message['party'] not in _bsl_own_parties and _bsl_party_active()
                and _bsl_leader != BSL_LEADER_ME and _bsl_auto_join_on()):
            _bsl_pending.clear()        # only the newest invite counts
            _bsl_pending[ident] = bui.AppTimer(
                BSL_PARTY_SECONDS, babase.CallStrict(_bsl_auto_join, ident))
            bui.screenmessage('تا چند ثانیه دیگر وارد می‌شوی',
                             color=(0.3, 1.0, 1.0))
    menu = _bsl_party_menu() if _bsl_party_menu is not None else None
    if menu is not None and menu.root.exists():
        menu.draw()


def _bsl_scan_chat() -> None:
    """Runs on a timer, also with every window closed."""
    global _bsl_chat_seen
    try:
        lines = [m for m in bs.get_chat_messages() if isinstance(m, str)]
        old, _bsl_chat_seen = _bsl_chat_seen, lines
        if old is None or old == lines:
            return
        keys = _bsl_keys()
        if keys is None:
            return
        fresh = lines
        for shift in range(len(old) + 1):
            tail = old[shift:]
            if lines[:len(tail)] == tail:
                fresh = lines[len(tail):]
                break
        for line in fresh:
            _bsl_read_line(keys, line)
    except Exception:
        logging.exception('BSLIFE party scan error')


def _bsl_load_leader() -> None:
    global _bsl_leader, _bsl_leader_name
    saved = bui.app.config.get(BSL_LEADER_KEY)
    if (isinstance(saved, (list, tuple)) and len(saved) == 2
            and all(isinstance(v, str) for v in saved)):
        _bsl_leader, _bsl_leader_name = saved


def _bsl_save_leader() -> None:
    cfg = bui.app.config
    cfg[BSL_LEADER_KEY] = [_bsl_leader, _bsl_leader_name]
    cfg.apply_and_commit()


def _bsl_party_active() -> bool:
    return bool(_bsl_leader and _bsl_passphrase())


def _bsl_own_display() -> str:
    try:
        return bui.app.plus.get_v1_account_display_string() or ''
    except Exception:
        logging.exception('BSLIFE account name error')
        return ''


def _bsl_players() -> List[Dict[str, Any]]:
    """The players of the server (without the host)."""
    return [e for e in bs.get_game_roster() if e.get('client_id') != -1]


def _bsl_entry_names(entry: Dict[str, Any]) -> set:
    players = entry.get('players') or []
    names = {entry.get('display_string')}
    for player in players:
        names.update((player.get('name'), player.get('name_full')))
    names.add('/'.join(p.get('name', '') for p in players))
    return {n for n in names if n}


def _bsl_plain(name: str) -> str:
    """Letters and digits only (drops account icons and brackets)."""
    return ''.join(c for c in name.lower() if c.isalnum())


def _bsl_from_leader(sender: str) -> bool:
    """Is this chat name the chosen player? Only a single match counts."""
    if not _bsl_leader or _bsl_leader == BSL_LEADER_ME:
        return False
    roster = _bsl_players()
    found = [e for e in roster if sender in _bsl_entry_names(e)]
    if not found and _bsl_plain(sender):
        found = [e for e in roster
                 if _bsl_plain(sender) in {_bsl_plain(n) for n in _bsl_entry_names(e)}]
    return len(found) == 1 and found[0].get('display_string') == _bsl_leader


class BslCountdown:
    """One running invite: shown on the Join button of its server."""

    def __init__(self, window: Any, server: Dict[str, Any],
                 party: int) -> None:
        self.window = window
        self.key = (server['ip'], server['port'])
        self.server = server
        self.party = party
        self.left = BSL_PARTY_SECONDS
        self.timer = bui.AppTimer(1.0, self.tick, repeat=True)

    def tick(self) -> None:
        global _bsl_countdown
        if not self.window.root.exists():
            self.cancel()
            return
        self.left -= 1
        if self.left > 0:
            self.window.show_countdown(self.key)
            return
        self.timer = None
        _bsl_countdown = None
        self.window.show_countdown(self.key)
        self.window.connect(self.server)

    def cancel(self) -> None:
        global _bsl_countdown
        self.timer = None
        _bsl_countdown = None
        keys = _bsl_keys()
        if keys is not None:
            bs.chatmessage(_bsl_seal(keys, _bsl_pack_head(1, self.party)))
        bui.screenmessage('دعوت لغو شد', color=(1.0, 0.5, 0.2))
        self.window.show_countdown(self.key)


class BslPartyMenu:
    """The key field, Save, and the invites received."""

    def __init__(self) -> None:
        global _bsl_party_menu
        _bsl_party_menu = weakref.ref(self)
        small = bui.app.ui_v1.uiscale is bui.UIScale.SMALL
        self.root = bui.containerwidget(
            size=(600, 420), transition='in_scale',
            parent=bui.get_special_widget('overlay_stack'),
            scale=1.4 if small else 1.1, color=(0.115, 0.178, 0.309))
        close = bui.buttonwidget(
            parent=self.root, position=(25, 360), size=(45, 45), label='X',
            color=(0.6, 0.2, 0.2), autoselect=True,
            on_activate_call=self._close)
        bui.containerwidget(edit=self.root, cancel_button=close)
        bui.textwidget(parent=self.root, position=(300, 385), size=(0, 0),
                      text='PARTY', color=(1, 0.8, 0.2), h_align='center',
                      v_align='center')
        bui.textwidget(parent=self.root, position=(40, 320), size=(0, 0),
                      text='Encryption code (the same for everyone)',
                      scale=0.7, maxwidth=500, h_align='left',
                      v_align='center')
        self._field = bui.textwidget(
            parent=self.root, position=(40, 250), size=(390, 50),
            text=_bsl_passphrase(), editable=True, max_chars=64,
            h_align='left', v_align='center', autoselect=True,
            description='Encryption code')
        bui.buttonwidget(parent=self.root, position=(450, 250), size=(115, 50),
                        label='Save', autoselect=True, color=(0.1, 0.55, 0.2),
                        textcolor=(1, 1, 1), on_activate_call=self._save)
        self._status = bui.textwidget(
            parent=self.root, position=(40, 225), size=(0, 0), scale=0.7,
            text='', h_align='left', v_align='center')
        self._scroll = bui.scrollwidget(parent=self.root, position=(30, 30),
                                       size=(540, 170))
        self._list: Any = None
        self.draw()

    def draw(self) -> None:
        saved = bool(_bsl_passphrase())
        bui.textwidget(edit=self._status,
                      text='Party is active' if saved else 'No code saved',
                      color=(0, 1, 0) if saved else (1, 0.5, 0.2))
        if self._list is not None and self._list.exists():
            self._list.delete()
        now = time.time()
        for ident in [k for k, v in _bsl_invites.items()
                      if now - v['time'] > BSL_PARTY_LIST_AGE]:
            del _bsl_invites[ident]
        shown = sorted(_bsl_invites.values(), key=lambda v: -v['time'])
        height = max(46, len(shown) * 46)
        self._list = bui.containerwidget(parent=self._scroll,
                                        size=(515, height), background=False)
        if not shown:
            bui.textwidget(parent=self._list, position=(255, 23), size=(0, 0),
                          text='(no invites yet)', scale=0.7,
                          h_align='center', v_align='center')
        for i, invite in enumerate(shown):
            y = height - (i + 1) * 46
            bui.textwidget(
                parent=self._list, position=(10, y + 22), size=(0, 0),
                text='%s -> %s  (%s)' % (
                    invite['sender'],
                    _bsl_server_name(invite['ip'], invite['port']),
                    _bsl_count_text(invite['count'])),
                scale=0.7, maxwidth=390, h_align='left', v_align='center')
            bui.buttonwidget(
                parent=self._list, position=(415, y + 4), size=(90, 36),
                label='Join', autoselect=True, color=(0.15, 0.4, 0.75),
                on_activate_call=babase.CallStrict(self._join_invite,
                                                 invite['ip'], invite['port']))

    def _join_invite(self, ip: str, port: int) -> None:
        _bsl_pending.clear()    # your own choice wins over an auto-join
        _bsl_connect(ip, port)

    def _save(self) -> None:
        code = bui.textwidget(query=self._field).strip()
        cfg = bui.app.config
        if code != _bsl_passphrase():
            _bsl_invites.clear()
            _bsl_pending.clear()
        cfg[BSL_PARTY_KEY] = code
        cfg.apply_and_commit()
        _bsl_crypt_prepare()
        bui.screenmessage('Code saved' if code else 'Code removed',
                         color=(0.3, 1.0, 0.3))
        self.draw()

    def _close(self) -> None:
        bui.containerwidget(edit=self.root, transition='out_scale')


def _bsl_download(url: str, fields: List[tuple]) -> bytes:
    data = urllib.parse.urlencode(fields).encode('utf-8')
    with urllib.request.urlopen(url, data=data, timeout=10,
                                context=_bsl_ssl_context()) as reply:
        return reply.read(1000000)


def _bsl_set_list(data: Dict[str, Any]) -> None:
    """Check a list ({'groups': [...], 'servers': [...]}) and use it."""
    global _bsl_groups, _bsl_servers
    groups = [str(g).upper() for g in data['groups']]
    servers = []
    for item in data['servers']:
        port, group = int(item['port']), int(item['group'])
        if 0 < port < 65536 and 0 <= group < len(groups):
            servers.append({'name': str(item['name'])[:60], 'group': group,
                            'ip': str(item['ip']), 'port': port})
    if not servers:
        raise ValueError('empty list')
    _bsl_groups, _bsl_servers = groups, servers


def _bsl_load_list() -> None:
    """Read the saved list; no internet needed."""
    if not os.path.exists(BSL_LIST_FILE):
        return
    try:
        with open(BSL_LIST_FILE, encoding='utf-8') as handle:
            _bsl_set_list(json.load(handle))
    except Exception as exc:
        print('BSLIFE saved list error:', exc)


def _bsl_update_list(version: str) -> None:
    """Runs in a thread: download the list and save it."""
    try:
        answer = json.loads(_bsl_download(
            BSL_LIST_URL, [('v', 3.13), ('bv', version), ('sv', 0), ('cv', 0)]))
        # only the server list ('s') is read from the answer
        data = json.loads(base64.b64decode(answer['s']))
        _bsl_set_list({'groups': data['c'], 'servers': [
            {'name': name, 'group': info['c'], 'port': info['p'],
             'ip': data['i'][str(info['i'])]}
            for name, info in data['s'].items()]})
        # the old file stays if writing the new one fails
        with open(BSL_LIST_FILE + '.tmp', 'w', encoding='utf-8') as handle:
            json.dump({'groups': _bsl_groups, 'servers': _bsl_servers}, handle,
                      ensure_ascii=False, indent=1)
        os.replace(BSL_LIST_FILE + '.tmp', BSL_LIST_FILE)
        message, color = 'لیست سرورها ذخیره شد', (0.3, 1.0, 0.3)
    except Exception as exc:
        print('BSLIFE update error:', exc)
        message, color = 'دریافت لیست ناموفق بود', (1.0, 0.3, 0.3)
    babase.pushcall(babase.CallStrict(_bsl_updated, message, color), from_other_thread=True)


def _bsl_updated(message: str, color: tuple) -> None:
    bui.screenmessage(message, color=color)
    _bsl_fetched()


def _bsl_start_update() -> None:
    bui.screenmessage('در حال دریافت...')
    threading.Thread(target=_bsl_update_list, args=(bui.app.env.engine_version,)).start()
    _bsl_refresh_data()


def _bsl_fetch_stats() -> None:
    """Runs in a thread: only the player counts."""
    global _bsl_stats
    try:
        entries = json.loads(base64.b64decode(_bsl_download(BSL_STATS_URL, [])))
        _bsl_stats = {(str(e[0]), int(e[1])): (int(e[3]), int(e[2]))
                  for e in entries}
    except Exception as exc:
        print('BSLIFE stats error:', exc)
    babase.pushcall(_bsl_fetched, from_other_thread=True)


def _bsl_refresh_data() -> None:
    threading.Thread(target=_bsl_fetch_stats).start()


def _bsl_online_text() -> str:
    total = str(sum(v[0] for v in _bsl_stats.values())) if _bsl_stats else ''
    return 'Online: ' + total


def _bsl_fetched() -> None:
    if _bsl_online_label is not None and _bsl_online_label.exists():
        bui.textwidget(edit=_bsl_online_label, text=_bsl_online_text())
    window = _bsl_window() if _bsl_window is not None else None
    if window is not None and window.root.exists():
        window.draw()


def _bsl_ping(servers: List[Dict[str, Any]], labels: List[Any]) -> None:
    """Runs in a thread."""
    for server, label in zip(servers, labels):
        result = None
        try:
            kind = (socket.AF_INET6 if ':' in server['ip']
                    else socket.AF_INET)
            with socket.socket(kind, socket.SOCK_DGRAM) as sock:
                sock.settimeout(0.7)
                sock.connect((server['ip'], server['port']))
                start = time.time()
                sock.send(b'\x0b')
                if sock.recv(10) == b'\x0c':
                    result = int((time.time() - start) * 1000)
        except Exception:
            pass
        babase.pushcall(babase.CallStrict(_bsl_show_ping, label, result), from_other_thread=True)


def _bsl_show_ping(label: Any, ping: Any) -> None:
    if label.exists():
        bui.textwidget(edit=label,
                      text='ping: X' if ping is None else 'ping: %d' % ping)


class BslServerWindow:

    def __init__(self) -> None:
        global _bsl_window
        _bsl_window = weakref.ref(self)
        self._group = 0
        self._retry_timer: Any = None
        small = bui.app.ui_v1.uiscale is bui.UIScale.SMALL
        self.root = bui.containerwidget(
            size=(800, 460), transition='in_right',
            parent=bui.get_special_widget('overlay_stack'),
            scale=_fit_scale(800, 460, 1.4 if small else 1.1),
            color=(0.115, 0.178, 0.309))
        close = bui.buttonwidget(
            parent=self.root, position=(25, 400), size=(45, 45), label='X',
            color=(0.6, 0.2, 0.2), autoselect=True,
            on_activate_call=self._close)
        bui.containerwidget(edit=self.root, cancel_button=close)
        bui.textwidget(parent=self.root, position=(212, 425), size=(0, 0),
                      text='BSLIFE SERVERS', maxwidth=265,
                      color=(1, 0.8, 0.2),
                      h_align='center', v_align='center')
        bui.buttonwidget(parent=self.root, position=(355, 400),
                        size=(125, 45), label='Code', autoselect=True,
                        color=(0.45, 0.2, 0.65), textcolor=(1, 1, 1),
                        on_activate_call=BslPartyMenu)
        bui.buttonwidget(parent=self.root, position=(490, 400),
                        size=(135, 45), label='Refresh', autoselect=True,
                        on_activate_call=_bsl_refresh_data)
        bui.buttonwidget(parent=self.root, position=(640, 400),
                        size=(135, 45), label='UPDATE', autoselect=True,
                        color=(0.1, 0.55, 0.2), textcolor=(1, 1, 1),
                        on_activate_call=_bsl_start_update)
        self._retry_box = bui.checkboxwidget(
                          parent=self.root, position=(190, 20),
                          size=(135, 30), maxwidth=95, text='AutoRetry',
                          value=True, autoselect=True,
                          on_value_change_call=self._set_retry)
        bui.checkboxwidget(parent=self.root, position=(330, 20),
                          size=(135, 30), maxwidth=95, text='Auto join',
                          value=_bsl_auto_join_on(), autoselect=True,
                          on_value_change_call=self._set_auto_join)
        self._leader_button = bui.buttonwidget(
            parent=self.root, position=(470, 15), size=(290, 40),
            autoselect=True, color=(0.45, 0.2, 0.65), textcolor=(1, 1, 1),
            label=self._leader_label(), on_activate_call=self._pick_leader)
        self._leader_choices: Dict[str, str] = {}
        self._join_buttons: Dict[tuple, Any] = {}
        self._scroll = bui.scrollwidget(parent=self.root, position=(190, 65),
                                       size=(585, 320))
        self._tabs: List[Any] = []
        self._list: Any = None
        _bsl_load_list()
        self.draw()
        _bsl_refresh_data()

    def _set_retry(self, value: bool) -> None:
        # AutoRetry is always on: tick the box again if it gets unticked
        if not value and self._retry_box.exists():
            bui.checkboxwidget(edit=self._retry_box, value=True)

    def _set_auto_join(self, value: bool) -> None:
        cfg = bui.app.config
        cfg[BSL_AUTO_JOIN_KEY] = bool(value)
        cfg.apply_and_commit()
        if not value:
            _bsl_pending.clear()    # stops a running auto-join

    def _leader_label(self) -> Any:
        name = {'': 'OFF', BSL_LEADER_ME: 'Me'}.get(_bsl_leader, _bsl_leader_name)
        return babase.Lstr(value='Leader: ' + name)

    def _pick_leader(self) -> None:
        """A scrollable list like Quick Reply: OFF, me, the players."""
        names = {'': 'OFF', BSL_LEADER_ME: 'Me (%s)' % (_bsl_own_display() or '?')}
        own = _bsl_own_display()
        for entry in _bsl_players():
            account = entry.get('display_string')
            if not account or account == own:
                continue
            playing = '/'.join(p.get('name_full', '')
                               for p in entry.get('players') or [])
            names[account] = playing or account
        # the chosen player stays in the list while away
        if _bsl_leader and _bsl_leader not in names:
            names[_bsl_leader] = _bsl_leader_name + ' (away)'
        self._leader_choices = names
        uiscale = bui.app.ui_v1.uiscale
        PopupMenuWindow(
            position=self._leader_button.get_screen_space_center(),
            scale=(2.4 if uiscale is bui.UIScale.SMALL else
                   1.5 if uiscale is bui.UIScale.MEDIUM else 1.0),
            choices=list(names),
            choices_display=[babase.Lstr(value=n) for n in names.values()],
            current_choice=_bsl_leader,
            delegate=self)

    def popup_menu_selected_choice(self, popup: Any, choice: str) -> None:
        global _bsl_leader, _bsl_leader_name
        if choice == _bsl_leader:
            return
        _bsl_pending.clear()    # an invite of the old leader is dropped
        if _bsl_countdown is not None:
            _bsl_countdown.cancel()
        _bsl_leader_name = self._leader_choices.get(choice, choice).replace(
            ' (away)', '')
        _bsl_leader = choice
        _bsl_save_leader()
        if self._leader_button.exists():
            bui.buttonwidget(edit=self._leader_button,
                             label=self._leader_label())
        if choice and not _bsl_passphrase():
            bui.screenmessage('Save a code first (Code button)',
                              color=(1.0, 0.5, 0.2))

    def popup_menu_closing(self, popup: Any) -> None:
        pass

    def _select(self, group: int) -> None:
        self._group = group
        self.draw()

    def draw(self) -> None:
        for widget in self._tabs + [self._list]:
            if widget is not None and widget.exists():
                widget.delete()
        names = _bsl_groups + ['LIKED']
        self._group = min(self._group, len(names) - 1)
        step = min(48, 320 // len(names))
        self._tabs = [bui.buttonwidget(
            parent=self.root, position=(25, 385 - (i + 1) * step),
            size=(150, step - 4), label=name, autoselect=True,
            color=(0, 0.35, 0) if i == self._group else (0.215, 0.278, 0.509),
            on_activate_call=babase.CallStrict(self._select, i))
            for i, name in enumerate(names)]
        liked = bui.app.config.get(BSL_LIKED_KEY, [])
        shown = sorted(
            (s for s in _bsl_servers
             if (s['name'] in liked if self._group == len(_bsl_groups)
                 else s['group'] == self._group)),
            key=lambda s: s['name'])
        height = max(46, len(shown) * 46)
        self._list = bui.containerwidget(parent=self._scroll,
                                        size=(560, height), background=False)
        if not shown:
            bui.textwidget(parent=self._list, position=(280, 23), size=(0, 0),
                          text='(nothing here)' if _bsl_servers else 'Press UPDATE',
                          h_align='center', v_align='center')
        pings = []
        self._join_buttons = {}
        for i, server in enumerate(shown):
            y = height - (i + 1) * 46
            bui.buttonwidget(
                parent=self._list, position=(5, y + 4), size=(36, 36),
                label=bui.SpecialChar.TROPHY3.value, autoselect=True,
                color=((0.9, 0.7, 0.1) if server['name'] in liked
                       else (0.35, 0.35, 0.4)),
                on_activate_call=babase.CallStrict(self._like, server['name']))
            bui.textwidget(parent=self._list, position=(50, y + 22),
                          size=(0, 0), text=server['name'], maxwidth=230,
                          scale=0.8, h_align='left', v_align='center')
            count = _bsl_stats.get((server['ip'], server['port']))
            bui.textwidget(
                parent=self._list, position=(315, y + 22), size=(0, 0),
                text='%d/%d' % count if count else '-/-', scale=0.8,
                color=((1, 0.2, 0) if count and count[0] >= count[1]
                       else (0, 1, 0)), h_align='center', v_align='center')
            pings.append(bui.textwidget(
                parent=self._list, position=(400, y + 22), size=(0, 0),
                text='ping: ...', scale=0.6, h_align='center',
                v_align='center'))
            key = (server['ip'], server['port'])
            self._join_buttons[key] = bui.buttonwidget(
                parent=self._list, position=(455, y + 4), size=(90, 36),
                label='Join', autoselect=True, color=(0.15, 0.4, 0.75),
                on_activate_call=babase.CallStrict(self._join, server))
            self.show_countdown(key)
        threading.Thread(target=_bsl_ping, args=(shown, pings)).start()

    def _like(self, name: str) -> None:
        cfg = bui.app.config
        liked = list(cfg.get(BSL_LIKED_KEY, []))
        if name in liked:
            liked.remove(name)
        else:
            liked.append(name)
        cfg[BSL_LIKED_KEY] = liked
        cfg.apply_and_commit()
        self.draw()

    def show_countdown(self, key: tuple) -> None:
        button = self._join_buttons.get(key)
        if button is None or not button.exists():
            return
        running = _bsl_countdown
        if running is not None and running.key == key:
            bui.buttonwidget(edit=button, label=str(running.left),
                            color=(0.8, 0.25, 0.15))
        else:
            bui.buttonwidget(edit=button, label='Join', color=(0.15, 0.4, 0.75))

    def _join(self, server: Dict[str, Any]) -> None:
        global _bsl_countdown, _bsl_last_invite
        key = (server['ip'], server['port'])
        _bsl_pending.clear()    # pressing Join yourself stops an auto-join
        if _bsl_countdown is not None:
            if _bsl_countdown.key == key:
                _bsl_countdown.cancel()
            else:
                bui.screenmessage('اول شمارش قبلی را لغو کن')
            return
        if not (_bsl_party_active() and _bsl_leader == BSL_LEADER_ME):
            self.connect(server)
            return
        _bsl_crypt_prepare()
        keys = _bsl_keys()
        if keys is None:
            bui.screenmessage('رمز هنوز آماده نیست، دوباره بزن')
            return
        # the chat only reaches others inside a server or a party
        if not (_bsl_host_name() or bs.get_game_roster()):
            bui.screenmessage('در سرور نیستی، دعوت ارسال نشد',
                             color=(1.0, 0.5, 0.2))
            self.connect(server)
            return
        if time.time() - _bsl_last_invite < BSL_PARTY_GAP:
            bui.screenmessage('کمی صبر کن')
            return
        _bsl_last_invite = time.time()
        party = int.from_bytes(os.urandom(2), 'big')
        _bsl_own_parties.add(party)
        bs.chatmessage(_bsl_seal(keys, _bsl_pack_invite(
            party, server['ip'], server['port'], _bsl_stats.get(key))))
        _bsl_countdown = BslCountdown(self, server, party)
        self.show_countdown(key)

    def connect(self, server: Dict[str, Any]) -> None:
        _bsl_connect(server['ip'], server['port'])
        self._retry_timer = bui.AppTimer(
            1.5, babase.CallStrict(self._try_again, server), repeat=True)

    def _try_again(self, server: Dict[str, Any]) -> None:
        if _bsl_host_name() or not self.root.exists():
            self._retry_timer = None
            return
        _bsl_connect(server['ip'], server['port'])

    def _close(self) -> None:
        self._retry_timer = None
        if _bsl_countdown is not None and _bsl_countdown.window is self:
            _bsl_countdown.cancel()
        bui.containerwidget(edit=self.root, transition='out_right')


def _bsl_start() -> None:
    """Start the server list part: saved leader, key and the chat reader."""
    global _bsl_scan_timer
    _bsl_load_leader()
    _bsl_crypt_prepare()
    _bsl_scan_timer = bui.AppTimer(0.3, _bsl_scan_chat, repeat=True)


# ba_meta export babase.Plugin
class NexoraCameraPlugin(babase.Plugin):
    def on_app_running(self) -> None:
        # Each install is separate: if one fails, the others still work.
        failed: list = []
        for label, install in (
                ('/mc command', install_chat_command),
                ('pause-menu button', install_pause_button),
                ('chat link button', install_chat_link_button),
                ('Auto chat reader', install_chat_scan),
                ('server watcher', install_server_watch),
                ('Puppet', install_puppet),
                ('Relay key', relay_key_prepare),
                ('Bslife Server', _bsl_start)):
            try:
                install()
            except Exception:
                failed.append(label)
                _report('Camera: could not install ' + label)
        try:
            missing = [n for n in _ENGINE_CALLS + ('get_chat_messages',)
                       if _find_call(n) is None]
        except Exception:
            missing = []
        try:
            _timer(3.0, functools.partial(_startup_notice, failed, missing))
        except Exception:
            _report('Camera: could not schedule the startup notice')
        # One-time codes migration (after the setup; never stops the camera).
        try:
            added = relay_codes_migrate()
            if added is None:
                pass                            # already done: silent
            elif added >= 0:
                relay_log_add(f'codes migration: {added} added')
            else:
                relay_log_add('codes migration failed, retry next start')
        except Exception:
            _report('Relay: error in the codes migration')
        # One-time filter seeding (after the setup; never stops the camera).
        try:
            seeded = filter_seed_once()
            if seeded is None:
                pass                            # already done: silent
            elif seeded >= 0:
                relay_log_add(f'filter words seeded ({seeded} list written)')
            else:
                relay_log_add('filter seeding failed, retry next start')
        except Exception:
            _report('Relay: error in the filter seeding')
        filter_add_kos_once()
        try:
            relay_log_add(
                f"start: Relay {'On' if relay_enabled() else 'Off'}, "
                f'friends {len(relay_whitelist())}, '
                f'codes {len(relay_codes())}, '
                f'counter {"On" if counter_enabled() else "Off"}')
        except Exception:
            _report('Relay: error writing the start line')


# ===========================================================================
# رابط کاربری فارسی و ساده
# این بخش پنجره‌های انگلیسی بالا را جایگزین می‌کند.
# ===========================================================================

MARSH_TITLE = 'مارشملو'

FA_GREEN = (0.15, 0.55, 0.25)
FA_RED = (0.65, 0.22, 0.22)
FA_BLUE = (0.22, 0.38, 0.65)
FA_GRAY = (0.36, 0.36, 0.42)
FA_PURPLE = (0.45, 0.25, 0.6)
FA_WHITE = (1.0, 1.0, 1.0)
FA_YELLOW = (1.0, 0.85, 0.35)
FA_MAPS = ('رمپیج', 'دووم شروم', 'زامبی لند')


def _fa_num(value: Any) -> str:
    return str(value).translate(str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹'))


def _fa_latin_num(value: str) -> str:
    return str(value).translate(str.maketrans('۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩',
                                              '01234567890123456789'))


class FaScreen:
    """یک پنجره ساده: عنوان، یک خط توضیح، دکمه برگشت و فهرست دکمه‌ها."""

    TITLE = ''
    HINT = ''
    BACK: Any = None          # پنجره قبلی
    WIDTH = 600.0
    HEIGHT = 470.0
    ROW = 52.0

    def __init__(self) -> None:
        self.root: Optional[Any] = None
        self._scroll: Optional[Any] = None
        self._fields: Dict[str, Any] = {}
        try:
            self._build()
        except Exception:
            _report('Farsi UI: error building ' + type(self).__name__)

    def _build(self) -> None:
        w, h = self.WIDTH, self.HEIGHT
        self.root = bui.containerwidget(
            parent=bui.get_special_widget('overlay_stack'), size=(w, h),
            transition='in_scale',
            scale=_fit_scale(w, h, _ui_scale(1.7, 1.3, 1.0)))
        back = bui.buttonwidget(
            parent=self.root, position=(25, h - 62), size=(110, 42),
            label='برگشت' if self.BACK else 'بستن', button_type='square',
            color=FA_RED, textcolor=FA_WHITE, autoselect=True,
            on_activate_call=self._back)
        bui.containerwidget(edit=self.root, cancel_button=back)
        bui.textwidget(
            parent=self.root, position=(w / 2, h - 40), size=(0, 0),
            text=self.TITLE, scale=1.25, color=FA_YELLOW, maxwidth=w - 300,
            h_align='center', v_align='center')
        bui.textwidget(
            parent=self.root, position=(w / 2, h - 82), size=(0, 0),
            text=self.HINT, scale=0.75, color=(0.85, 0.9, 1.0),
            maxwidth=w - 50, h_align='center', v_align='center')
        self._scroll = bui.scrollwidget(
            parent=self.root, position=(20, 20), size=(w - 40, h - 125))
        self._inner: Any = None
        self.draw()

    def rows(self) -> list:
        return []

    def draw(self) -> None:
        if self.root is None or not self.root.exists():
            return
        rows = self.rows()
        if self._inner is not None and self._inner.exists():
            self._inner.delete()
        self._fields = {}
        inner_w = self.WIDTH - 70
        inner_h = max(self.HEIGHT - 135, self.ROW * len(rows) + 8)
        self._inner = bui.containerwidget(
            parent=self._scroll, size=(inner_w, inner_h), background=False)
        for i, row in enumerate(rows):
            try:
                self._row(self._inner, inner_w, inner_h - self.ROW * (i + 1),
                          row)
            except Exception:
                _report('Farsi UI: error building a row')

    def _button(self, parent: Any, x: float, y: float, width: float,
                label: str, call: Any, color: Any) -> Any:
        return bui.buttonwidget(
            parent=parent, position=(x, y + 4), size=(width, 44),
            label=label, button_type='square', color=color,
            textcolor=FA_WHITE, autoselect=True, on_activate_call=call)

    def _text(self, parent: Any, x: float, y: float, width: float,
              text: str, color: Any = FA_WHITE, scale: float = 0.8) -> Any:
        return bui.textwidget(
            parent=parent, position=(x, y + self.ROW / 2), size=(0, 0),
            text=text, color=color, scale=scale, maxwidth=width,
            h_align='center', v_align='center')

    def _row(self, parent: Any, width: float, y: float, row: tuple) -> None:
        kind = row[0]
        if kind == 'btn':             # (btn, label, call, color)
            self._button(parent, 8, y, width - 16, row[1], row[2], row[3])
        elif kind == 'toggle':        # (toggle, label, value, call)
            _k, label, value, call = row
            self._button(
                parent, 8, y, width - 16,
                label + ' : ' + ('روشن' if value else 'خاموش'),
                functools.partial(call, not value),
                FA_GREEN if value else FA_GRAY)
        elif kind == 'two':           # (two, (label, call, color), (...))
            half = (width - 24) / 2
            for k, (label, call, color) in enumerate(row[1:]):
                self._button(parent, 8 + k * (half + 8), y, half, label, call,
                             color)
        elif kind == 'text':          # (text, text, color)
            self._text(parent, width / 2, y, width - 20, row[1], row[2])
        elif kind == 'input':         # (input, name, value, save_call)
            _k, name, value, call = row
            self._fields[name] = bui.textwidget(
                parent=parent, position=(8, y + 6), size=(width - 140, 40),
                text=value, editable=True, max_chars=200,
                maxwidth=width - 170, h_align='left', v_align='center',
                autoselect=True)
            self._button(parent, width - 122, y, 114, 'ذخیره', call, FA_GREEN)

    def read(self, name: str) -> str:
        field = self._fields.get(name)
        if field is None or not field.exists():
            return ''
        return str(bui.textwidget(query=field) or '').strip()

    def refresh(self) -> None:
        # not inside the callback of a button that gets deleted
        _timer(0.05, self.draw)

    def close(self) -> None:
        if self.root is not None and self.root.exists():
            bui.containerwidget(edit=self.root, transition='out_scale')

    def go(self, screen: Any) -> None:
        self.close()
        screen()

    def _back(self) -> None:
        self.close()
        if self.BACK is not None:
            self.BACK()


# -- صفحه اصلی ---------------------------------------------------------------

class FaHome(FaScreen):
    TITLE = 'مارشملو'
    HINT = 'هر کاری می‌خواهی، روی دکمه آن بزن'

    def rows(self) -> list:
        return [
            ('btn', 'دوربین بازی', lambda: self.go(FaCamera), FA_BLUE),
            ('btn', 'ورود به سرورها', lambda: self.go(FaServers), FA_GREEN),
            ('btn', 'پاسخ خودکار و دوستان', lambda: self.go(FaHelper),
             FA_PURPLE),
            ('btn', 'پیام خودکار درباره رئیس', lambda: self.go(FaPuppet),
             FA_GRAY),
            ('btn', 'راهنما', lambda: self.go(FaHelp), FA_GRAY),
        ]


class FaHelp(FaScreen):
    TITLE = 'راهنما'
    HINT = 'خلاصه کار هر بخش'
    BACK = FaHome
    ROW = 40.0

    def rows(self) -> list:
        lines = (
            ('دوربین بازی', 'اسم نقشه را بزن تا دوربین جابه‌جا شود'),
            ('ورود به سرورها', 'اول دریافت لیست، بعد روی اسم سرور بزن'),
            ('پاسخ خودکار', 'وقتی کسی رویت دستور زد، خودش جواب می‌دهد'),
            ('دوستان', 'می‌توانند از طرف تو در چت دستور بفرستند'),
            ('پیام رئیس', 'خودش در چت درباره بازیکن منتخب پیام می‌دهد'),
        )
        rows: list = []
        for head, body in lines:
            rows.append(('text', head, FA_YELLOW))
            rows.append(('text', body, FA_WHITE))
        return rows


# -- دوربین ------------------------------------------------------------------

class FaCamera(FaScreen):
    TITLE = 'دوربین بازی'
    HINT = 'فقط روی صفحه خودت اثر دارد'
    BACK = FaHome

    def rows(self) -> list:
        always = get_always_label(current_server_key())
        auto = get_auto_index()
        rows: list = []
        for i, (name, pos, tgt) in enumerate(MAP_CAMERAS):
            rows.append(('btn', FA_MAPS[i], functools.partial(self._go, i),
                         FA_BLUE))
            rows.append(('two',
                         ('حرکت با چت' if auto != i
                          else 'حرکت با چت روشن است',
                          functools.partial(self._auto, i),
                          FA_GREEN if auto == i else FA_GRAY),
                         ('همیشه در این سرور' if always != name
                          else 'همیشه روشن است',
                          functools.partial(self._always, i),
                          FA_GREEN if always == name else FA_GRAY)))
        rows.append(('btn', 'دوربین عادی', self._reset, FA_RED))
        rows.append(('text', 'حرکت با چت: هر کس این را بنویسد', FA_YELLOW))
        rows.append(('text', 'cm', FA_WHITE))
        credit = _q3()
        for line in (credit or MSG_MODIFIED).split('\n'):
            rows.append(('text', line, (0.65, 0.75, 0.9)))
        return rows

    def _go(self, i: int) -> None:
        if not lock_camera(MAP_CAMERAS[i][1], MAP_CAMERAS[i][2]):
            _local_message(MSG_NOT_AVAILABLE)

    def _auto(self, i: int) -> None:
        set_auto_index(None if get_auto_index() == i else i)
        self.refresh()

    def _always(self, i: int) -> None:
        server = current_server_key()
        if server is None:
            _local_message(MSG_NO_SERVER)
            return
        name = MAP_CAMERAS[i][0]
        if get_always_label(server) == name:
            set_always_label(server, None)
        elif set_always_label(server, name):
            self._go(i)
        self.refresh()

    def _reset(self) -> None:
        if not reset_camera():
            _local_message(MSG_NOT_AVAILABLE)


# -- پاسخ خودکار و دوستان -----------------------------------------------------

class FaHelper(FaScreen):
    TITLE = 'پاسخ خودکار و دوستان'
    HINT = 'اگر نمی‌دانی چیست، خاموش بماند'
    BACK = FaHome

    def rows(self) -> list:
        friends = len(relay_whitelist())
        return [
            ('toggle', 'پاسخ خودکار', counter_enabled(), self._counter),
            ('text', 'وقتی کسی رویت دستور زد، جوابش را می‌فرستد', FA_WHITE),
            ('toggle', 'اجازه دستور به دوستان', relay_enabled(), self._relay),
            ('text', 'فقط به کسی اجازه بده که کاملا به او اعتماد داری',
             FA_YELLOW),
            ('btn', 'دوستان من : ' + _fa_num(friends),
             lambda: self.go(FaFriends), FA_BLUE),
            ('btn', 'تنظیمات پیشرفته', lambda: self.go(FaAdvanced), FA_GRAY),
        ]

    def _counter(self, value: bool) -> None:
        counter_set_enabled(value)
        self.refresh()

    def _relay(self, value: bool) -> None:
        if value:
            relay_key_prepare()
        relay_set_enabled(value)
        self.refresh()


class FaFriends(FaScreen):
    TITLE = 'دوستان من'
    HINT = 'بزن روی اسم تا اضافه یا حذف شود'
    BACK = FaHelper

    def rows(self) -> list:
        friends = relay_whitelist()
        rows: list = [('text', 'دوستان فعلی  -  برای حذف بزن', FA_YELLOW)]
        if not friends:
            rows.append(('text', 'هنوز دوستی اضافه نکرده‌ای', FA_WHITE))
        for key, name in friends.items():
            rows.append(('btn', name, functools.partial(self._remove, key),
                         FA_GREEN))
        rows.append(('text', 'بازیکنان این سرور  -  برای اضافه کردن بزن',
                     FA_YELLOW))
        players = without_host(roster())
        own = own_entry(players)
        me = target_key(own) if own is not None else None
        others = [e for e in players
                  if target_key(e) != me and target_key(e) not in friends]
        if not others:
            rows.append(('text', 'کسی پیدا نشد', FA_WHITE))
        for entry in others:
            key, name = target_key(entry), clean_name(entry)
            rows.append(('btn', name, functools.partial(self._add, key, name),
                         FA_BLUE))
        rows.append(('btn', 'تازه کردن', self.refresh, FA_GRAY))
        return rows

    def _add(self, key: str, name: str) -> None:
        relay_whitelist_add(key, name)
        self.refresh()

    def _remove(self, key: str) -> None:
        relay_whitelist_remove(key)
        self.refresh()


class FaAdvanced(FaScreen):
    TITLE = 'تنظیمات پیشرفته'
    HINT = 'لازم نیست به این‌ها دست بزنی'
    BACK = FaHelper

    def rows(self) -> list:
        status = {'ready': 'آماده', 'busy': 'در حال آماده‌سازی',
                  'error': 'خطا'}.get(relay_key_status(), 'خاموش')
        rows: list = [
            ('text', 'رمز مشترک تو و دوستانت  -  وضعیت : ' + status,
             FA_YELLOW),
            ('input', 'key', relay_key_text(), self._save_key),
            ('text', 'خالی یعنی رمز عمومی خود مود', FA_WHITE),
            ('toggle', 'دوستان کد جدید اضافه کنند', relay_accept_new(),
             self._accept),
            ('text', 'زمان انتظار هر کد به ثانیه', FA_YELLOW),
        ]
        for code, seconds in relay_codes().items():
            rows.append(('two',
                         (code, functools.partial(self._edit, code), FA_BLUE),
                         (_fa_num(seconds) + ' ثانیه',
                          functools.partial(self._edit, code), FA_GRAY)))
        return rows

    def _save_key(self) -> None:
        babase.app.config[CFG_RELAY_KEY] = self.read('key')
        babase.app.config.commit()
        relay_key_prepare()
        _local_message('Relay key saved')
        self.refresh()

    def _accept(self, value: bool) -> None:
        relay_set_accept_new(value)
        self.refresh()

    def _edit(self, code: str) -> None:
        self.close()
        FaCodeTime(code)


class FaCodeTime(FaScreen):
    TITLE = 'تغییر زمان کد'
    HINT = 'عدد ثانیه را بنویس و ذخیره کن'
    BACK = FaAdvanced

    def __init__(self, code: str) -> None:
        self._code = code
        super().__init__()

    def rows(self) -> list:
        return [
            ('text', self._code, FA_YELLOW),
            ('input', 'secs', str(relay_codes().get(self._code, '')),
             self._save),
        ]

    def _save(self) -> None:
        try:
            seconds = int(_fa_latin_num(self.read('secs')))
        except ValueError:
            seconds = 0
        ok, _problem = relay_code_set(self._code, seconds)
        if ok:
            self._back()
        else:
            _local_message('Seconds: 1 to 3600')


# -- پیام خودکار درباره رئیس --------------------------------------------------

class FaPuppet(FaScreen):
    TITLE = 'پیام خودکار درباره رئیس'
    HINT = 'پیام‌ها انگلیسی است و همه در چت می‌بینند'
    BACK = FaHome

    def rows(self) -> list:
        data = puppet_get()
        ally = data['mode'] == 'ally'
        rows: list = [
            ('toggle', 'پیام خودکار', bool(data['on']),
             functools.partial(self._set, 'on')),
            ('btn', 'حالت : ' + ('گروهی' if ally else 'رئیس'), self._mode,
             FA_PURPLE),
        ]
        if ally:
            return rows
        for key, label in (('silence', 'بعد از سی ثانیه سکوت'),
                           ('join', 'وقتی رئیس می‌آید یا می‌رود'),
                           ('defense', 'وقتی رئیس از یخ آزاد می‌شود')):
            rows.append(('toggle', label, bool(data[key]),
                         functools.partial(self._set, key)))
        rows.append(('text', 'رئیس را انتخاب کن', FA_YELLOW))
        players = without_host(roster())
        own = own_entry(players)
        me = target_key(own) if own is not None else None
        others = [e for e in players if target_key(e) != me]
        if not others:
            rows.append(('text', 'کسی پیدا نشد', FA_WHITE))
        for entry in others:
            key, name = target_key(entry), clean_name(entry)
            rows.append(('btn', name, functools.partial(self._pick, key, name),
                         FA_GREEN if key == data['boss_key'] else FA_BLUE))
        return rows

    def _set(self, key: str, value: bool) -> None:
        puppet_set(**{key: value})
        if key == 'on':
            puppet_reset()
        elif key == 'silence':
            puppet_touch()
        self.refresh()

    def _mode(self) -> None:
        puppet_set(mode='boss' if puppet_get()['mode'] == 'ally' else 'ally')
        puppet_reset()
        self.refresh()

    def _pick(self, key: str, name: str) -> None:
        puppet_set(boss_key=key, boss_name=name)
        puppet_reset()
        self.refresh()


# -- سرورها ------------------------------------------------------------------

class FaServers(FaScreen):
    TITLE = 'ورود به سرورها'
    HINT = 'برای ورود روی اسم سرور بزن'
    BACK = FaHome

    # همان روش اتصال و دعوت گروهی نسخه اصلی
    connect = BslServerWindow.connect
    _try_again = BslServerWindow._try_again
    _join = BslServerWindow._join

    def __init__(self) -> None:
        global _bsl_window
        _bsl_window = weakref.ref(self)
        self._group = 0
        self._retry_timer: Any = None
        self._join_buttons: Dict[tuple, Any] = {}
        self._names: Dict[tuple, str] = {}
        _bsl_load_list()
        super().__init__()
        _bsl_refresh_data()

    def rows(self) -> list:
        self._shown: list = []
        rows: list = [
            ('two', ('دریافت لیست سرورها', _bsl_start_update, FA_GREEN),
             ('تازه کردن تعداد', _bsl_refresh_data, FA_BLUE)),
            ('btn', 'بازی گروهی', lambda: self.go(FaParty), FA_PURPLE),
        ]
        if not _bsl_servers:
            rows.append(('text', 'اول دکمه دریافت لیست را بزن', FA_YELLOW))
            return rows
        names = _bsl_groups + ['__liked__']
        self._group = min(self._group, len(names) - 1)
        name = names[self._group]
        rows.append(('btn', 'دسته : ' + ('مورد علاقه‌ها' if name == '__liked__'
                                         else name), self._next_group,
                     FA_GRAY))
        liked = bui.app.config.get(BSL_LIKED_KEY, [])
        shown = sorted(
            (s for s in _bsl_servers
             if (s['name'] in liked if name == '__liked__'
                 else s['group'] == self._group)),
            key=lambda s: s['name'])
        if not shown:
            rows.append(('text', 'این دسته خالی است', FA_WHITE))
        for server in shown:
            rows.append(('server', server, server['name'] in liked))
        return rows

    def draw(self) -> None:
        self._join_buttons = {}
        super().draw()
        for key in list(self._join_buttons):
            self.show_countdown(key)

    def _row(self, parent: Any, width: float, y: float, row: tuple) -> None:
        if row[0] != 'server':
            super()._row(parent, width, y, row)
            return
        _k, server, liked = row
        key = (server['ip'], server['port'])
        self._names[key] = server['name']
        self._join_buttons[key] = self._button(
            parent, 8, y, width - 240, server['name'],
            functools.partial(self._join, server), FA_BLUE)
        count = _bsl_stats.get(key)
        self._text(parent, width - 178, y, 100,
                   _fa_num('%d از %d' % count) if count else '-')
        self._button(parent, width - 118, y, 110,
                     'حذف' if liked else 'علاقه‌مندی',
                     functools.partial(self._like, server['name']),
                     FA_GREEN if liked else FA_GRAY)

    def show_countdown(self, key: tuple) -> None:
        button = self._join_buttons.get(key)
        if button is None or not button.exists():
            return
        running = _bsl_countdown
        if running is not None and running.key == key:
            bui.buttonwidget(
                edit=button, color=FA_RED,
                label=_fa_num(running.left) + ' - برای لغو بزن')
        else:
            bui.buttonwidget(edit=button, label=self._names[key],
                             color=FA_BLUE)

    def _next_group(self) -> None:
        self._group = (self._group + 1) % (len(_bsl_groups) + 1)
        self.refresh()

    def _like(self, name: str) -> None:
        cfg = bui.app.config
        liked = list(cfg.get(BSL_LIKED_KEY, []))
        if name in liked:
            liked.remove(name)
        else:
            liked.append(name)
        cfg[BSL_LIKED_KEY] = liked
        cfg.apply_and_commit()
        self.refresh()

    def close(self) -> None:
        self._retry_timer = None
        if _bsl_countdown is not None and _bsl_countdown.window is self:
            _bsl_countdown.cancel()
        super().close()


class FaParty(FaScreen):
    TITLE = 'بازی گروهی'
    HINT = 'همه رمز یکسان بنویسند و یک نفر سرگروه شود'
    BACK = FaServers

    def __init__(self) -> None:
        global _bsl_party_menu
        _bsl_party_menu = weakref.ref(self)
        super().__init__()

    def rows(self) -> list:
        leader = ('هیچ‌کس' if not _bsl_leader
                  else 'خودم' if _bsl_leader == BSL_LEADER_ME
                  else _bsl_leader_name)
        rows: list = [
            ('text', 'رمز گروه', FA_YELLOW),
            ('input', 'code', _bsl_passphrase(), self._save),
            ('text', 'سرگروه فعلی', FA_YELLOW),
            ('btn', leader, lambda: self.go(FaLeader), FA_PURPLE),
            ('toggle', 'ورود خودکار دنبال سرگروه', _bsl_auto_join_on(),
             self._auto),
            ('text', 'دعوت‌ها', FA_YELLOW),
        ]
        invites = sorted(
            (v for v in _bsl_invites.values()
             if time.time() - v['time'] <= BSL_PARTY_LIST_AGE),
            key=lambda v: -v['time'])
        if not invites:
            rows.append(('text', 'هنوز دعوتی نرسیده', FA_WHITE))
        for invite in invites:
            rows.append(('btn', '%s -> %s' % (
                invite['sender'],
                _bsl_server_name(invite['ip'], invite['port'])),
                functools.partial(self._accept, invite['ip'],
                                  invite['port']), FA_BLUE))
        return rows

    def _save(self) -> None:
        code = self.read('code')
        cfg = bui.app.config
        if code != _bsl_passphrase():
            _bsl_invites.clear()
            _bsl_pending.clear()
        cfg[BSL_PARTY_KEY] = code
        cfg.apply_and_commit()
        _bsl_crypt_prepare()
        _local_message('Code saved' if code else 'Code removed')
        self.refresh()

    def _auto(self, value: bool) -> None:
        cfg = bui.app.config
        cfg[BSL_AUTO_JOIN_KEY] = value
        cfg.apply_and_commit()
        if not value:
            _bsl_pending.clear()
        self.refresh()

    def _accept(self, ip: str, port: int) -> None:
        _bsl_pending.clear()
        _bsl_connect(ip, port)


class FaLeader(FaScreen):
    TITLE = 'انتخاب سرگروه'
    HINT = 'روی یک اسم بزن'
    BACK = FaParty

    def rows(self) -> list:
        rows: list = [
            ('btn', 'هیچ‌کس', functools.partial(self._pick, '', ''), FA_GRAY),
            ('btn', 'خودم', functools.partial(self._pick, BSL_LEADER_ME, ''),
             FA_GREEN),
        ]
        own = _bsl_own_display()
        for entry in _bsl_players():
            account = entry.get('display_string')
            if not account or account == own:
                continue
            playing = '/'.join(p.get('name_full', '')
                               for p in entry.get('players') or [])
            name = playing or account
            rows.append(('btn', name,
                         functools.partial(self._pick, account, name),
                         FA_BLUE))
        return rows

    def _pick(self, leader: str, name: str) -> None:
        global _bsl_leader, _bsl_leader_name
        if leader != _bsl_leader:
            _bsl_pending.clear()
            if _bsl_countdown is not None:
                _bsl_countdown.cancel()
            _bsl_leader, _bsl_leader_name = leader, name
            _bsl_save_leader()
            if leader and not _bsl_passphrase():
                _local_message('Save a code first')
        self._back()


# -- ورودی‌ها: دکمه منو، دکمه چت و دستور /mc ----------------------------------

def _open_marshmello_window() -> None:
    FaHome()


def _open_camera_window() -> None:
    FaCamera()


def _link_button_pressed(window_ref: Any) -> None:
    FaHome()


# -- پیام‌های روی صفحه ---------------------------------------------------------

_FA_MESSAGES = {
    MSG_NOT_AVAILABLE: 'دوربین اینجا کار نمی‌کند',
    MSG_NO_SERVER: 'اول وارد یک سرور شو',
    MSG_MODIFIED: 'نام سازنده تغییر کرده و دوربین غیرفعال شد',
    'Auto mode off': 'دوربین خودکار خاموش شد',
    'Relay is off': 'اجازه دستور خاموش است',
    'This version only executes commands':
        'این نسخه فقط دستور دوستان را اجرا می‌کند',
    'Relay key saved': 'رمز ذخیره شد',
    'Seconds: 1 to 3600': 'عددی بین ۱ تا ۳۶۰۰ بنویس',
    'Code saved': 'رمز گروه ذخیره شد',
    'Code removed': 'رمز گروه پاک شد',
    'Save a code first': 'اول رمز گروه را ذخیره کن',
}


def _fa_translate(text: str) -> str:
    if text in _FA_MESSAGES:
        return _FA_MESSAGES[text]
    if text.startswith('Auto mode set: '):
        return 'حرکت دوربین با چت روشن شد'
    if ' added code ' in text:
        return 'یک دوست کد جدید اضافه کرد. زمانش را در تنظیمات پیشرفته بده'
    return text


def _local_message(text: str, color: Optional[tuple] = None) -> None:
    try:
        text = _fa_translate(str(text))
        if color is None:
            babase.screenmessage(text)
        else:
            babase.screenmessage(text, color=color)
    except Exception:
        pass
