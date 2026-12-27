# This file is part of owo-dusk.
#
# Copyright (c) 2024-present EchoQuill
#
# Portions of this file are based on code by EchoQuill, licensed under the
# GNU General Public License v3.0 (GPL-3.0).
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.

import json
import logging
import os
import queue
import sqlite3
import sys
import threading
import time
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Literal, overload

from flask import (
    Flask,
    Response,
    jsonify,
    request,
    send_from_directory,
    stream_with_context,
)

from utils.runtime_handler import load_weekly_runtime
from utils.system.battery import get_battery_data
from utils.system.metrics import get_system_details
from utils.timestamp import get_weekday

DIST_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), "dist"))

app = Flask(__name__, static_folder=DIST_DIR, static_url_path="")
website_logs = []
config_updated = None

# We keep track of captchas here, a dict with userid and username fields
captcha_track = []


# These will be updated by `web_start` function.
password = ""
version = ""

# Stream Clients - Every tab has its own Queue for events
clients: set[queue.Queue] = set()
stream_lock = threading.Lock()
captcha_lock = threading.Lock()


"""
This is to ensure I don't mess up payload dict fields
And its nice to see how payload looks at once place.
"""


@dataclass(frozen=True, slots=True)
class CommandEvent:
    command: str
    count: int = 1


@dataclass(frozen=True, slots=True)
class CowoncyEvent:
    # NOTE: Value is directly set here, hence name `set_value`
    hour: int
    set_value: int


@dataclass(frozen=True, slots=True)
class GambleEvent:
    hour: int
    earned: int = 0
    lost: int = 0


@dataclass(frozen=True, slots=True)
class CaptchaEvent:
    # Will always be one
    count: int = 1


@dataclass(frozen=True, slots=True)
class LogEvent:
    # Will always be one
    command: str
    userid: str
    time: str


@dataclass(frozen=True, slots=True)
class SystemEvent:
    memory: int
    cpu: int
    battery: int


@dataclass(frozen=True, slots=True)
class CaptchaRequest:
    # Will always be one
    username: str
    userid: str

@dataclass(frozen=True, slots=True)
class CaptchaSolve:
    userid: str


EventPayload = CommandEvent | CowoncyEvent | GambleEvent | CaptchaEvent | LogEvent


@overload
def website_emit(event_type: Literal["command"], data: CommandEvent) -> None: ...
@overload
def website_emit(event_type: Literal["hourly_cowoncy"], data: CowoncyEvent) -> None: ...
@overload
def website_emit(event_type: Literal["gamble"], data: GambleEvent) -> None: ...
@overload
def website_emit(event_type: Literal["captcha"], data: CaptchaEvent) -> None: ...
@overload
def website_emit(event_type: Literal["logs"], data: LogEvent) -> None: ...
@overload
def website_emit(event_type: Literal["system_metrics"], data: SystemEvent) -> None: ...
@overload
def website_emit(
    event_type: Literal["captcha_solve_req"], data: CaptchaRequest
) -> None: ...
@overload
def website_emit(event_type: Literal["captcha_solve"], data: CaptchaSolve) -> None: ...
@overload
def website_emit(event_type: Literal["captcha_fail"], data: CaptchaSolve) -> None: ...

def website_emit(event_type: str, data: EventPayload) -> None:
    """
    Pushes payload to all queues.
    """
    payload = f"event: {event_type}\ndata: {json.dumps(data)}\n\n"

    with stream_lock:
        for client_q in list(clients):
            try:
                client_q.put_nowait(payload)
            except queue.Full:
                clients.discard(client_q)


@app.route("/api/stream", methods=["GET"])
def stream_updates():
    # Define global clients, we create a local client per tab
    # and push it to these set of clients
    global clients

    """req_password = request.headers.get("password")
    if not req_password or req_password != "password":
        return "Invalid Password", 401"""

    # Create a local queue and append it to `clients`
    # This queue will be pushed to from `website_emit()`
    # Which frontend can fetch
    cur_client: queue.Queue = queue.Queue(maxsize=256)
    with stream_lock:
        clients.add(cur_client)

    # This is the function that is passed to the frontend
    def event_generator():
        try:
            while True:
                try:
                    msg = cur_client.get(timeout=15)
                    yield msg
                except queue.Empty:
                    # To ensure stream doesn't die.
                    # Acts as a comment for stream, so this isn't parsed/handled in frontend
                    yield ": ping\n\n"
        finally:
            with stream_lock:
                clients.discard(cur_client)

    return Response(
        # https://flask.palletsprojects.com/en/stable/api/#flask.stream_with_context
        stream_with_context(event_generator()),
        mimetype="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )


def merge_dicts(main, small):
    """
    Merges sub-dict to main dict recursively.
    """
    for key, value in small.items():
        if key in main and isinstance(main[key], dict) and isinstance(value, dict):
            merge_dicts(main[key], value)
        else:
            main[key] = value


def get_from_db(command):
    """
    Gets result from database by executing `command`.
    Safe with read-only commands.
    """
    with sqlite3.connect("utils/data/db.sqlite") as conn:
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()

        cur.execute("PRAGMA journal_mode;")
        mode = cur.fetchone()[0]
        if mode.lower() != "wal":
            cur.execute("PRAGMA journal_mode=WAL;")

        cur.execute(command)

        item = cur.fetchall()
        return item


@app.route("/")
def home():
    return send_from_directory(DIST_DIR, "index.html")


@app.route("/api/console", methods=["GET"])
def get_console_logs():
    req_password = request.headers.get("password")
    if not req_password or req_password != password:
        return "Invalid Password", 401
    try:
        log_string = "\n".join(website_logs)
        return log_string
    except Exception as e:
        print(f"Error fetching logs: {e}")
        return jsonify(
            {"status": "error", "message": "An error occurred while fetching logs"}
        ), 500


@app.route("/api/initial_fetch", methods=["GET"])
def initial_fetch():
    """
    We need to populate our initial data to the dashboard.
    Once done we can stream small changes directly, making dashboard more responsive!
    """
    req_password = request.headers.get("password")
    if (
        not req_password or req_password != "password"
    ):  # NOTE TEMPORARY!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
        return "Invalid Password", 401

    try:
        cowoncy_data = fetch_cowoncy_data()
        cmd_data = fetch_cmd_data()
        gamble_data = fetch_gamble_data()
        runtime_info = get_runtime_data()
        user_data = fetch_user_data()

        return jsonify(
            {
                "status": "success",
                "overview": {
                    # "total_earned": cowoncy_data["total_cash"],
                    "commands_sent": cmd_data["total_commands"],
                    "captchas": cowoncy_data["total_captchas"],
                    "uptime": runtime_info["current_uptime"],
                },
                "cowoncyData": cowoncy_data["hourly_earnings"],
                "logs": website_logs,
                "commandData": cmd_data["command_stats"],
                "gamblingData": gamble_data,
                "runtimeData": runtime_info["runtime_data"],
                "userData": user_data,
                "systemData": fetch_system_metrics(),
            }
        ), 200
    except Exception as e:
        print(f"Error during initial fetch: {e}")
        return jsonify(
            {"status": "error", "message": "An error occurred during initial fetch"}
        ), 500


@app.route("/api/captcha_fetch", methods=["GET"])
def captcha_fetch():
    """
    Captcha details gets fetched from here.
    We pass `captcha_track`
    """
    req_password = request.headers.get("password")
    if (
        not req_password or req_password != "password"
    ):  # NOTE TEMPORARY!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
        return "Invalid Password", 401

    return jsonify({"status": "success", "captchas": captcha_track}), 200

@app.route("/api/captcha_submit", methods=["POST", "PUT"])
def captcha_submit():
    """
    Receives solved hCaptcha token for a specific userid from the frontend.
    """
    req_password = request.headers.get("password")
    if (
        not req_password or req_password != "password"
    ):  # NOTE TEMPORARY!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
        return "Invalid Password", 401

    data = request.get_json(silent=True) or {}
    userid = data.get("userid")
    token = data.get("token")

    if not userid or not token:
        return jsonify({"status": "error", "message": "Missing userid or token"}), 400

    # Find matching entry in captcha_track (or pass to your solver queue/event)
    target = next((item for item in captcha_track if item.get("userid") == userid), None)
    if not target:
        return jsonify({"status": "error", "message": "User ID not found in queue"}), 404

    with captcha_lock:
        for idx, item in enumerate(captcha_track):
            if item["userid"] == userid:
                print("updated")
                captcha_track[idx]["solution"] = token

    return jsonify({"status": "success"}), 200


def fetch_gamble_data():
    rows = get_from_db("SELECT hour, wins, losses FROM gamble_stats ORDER BY hour")

    return [
        {
            "hour": row["hour"],
            "earned": row["wins"],
            "lost": row["losses"],
        }
        for row in rows
    ]


def fetch_system_metrics():
    data = get_system_details()
    battery = get_battery_data()

    return {
        "memory": int(data["ram"]["system_percent"] or 0),
        "cpu": int(data["cpu"]["system_percent"] or 0),
        "battery": int(battery) if battery is not None else 0,
    }


def stream_system_metrics():
    def stream_metrics():
        while True:
            try:
                time.sleep(5)

                with stream_lock:
                    if not clients:
                        continue

                data = fetch_system_metrics()
                website_emit("system_metrics", data)

            except Exception as e:
                print(f"Error at streaming metrics, stopping. {e}")

    loop_thread = threading.Thread(target=stream_metrics, daemon=True)
    loop_thread.start()


def fetch_cowoncy_data():
    rows = get_from_db(
        "SELECT user_id, hour, earnings FROM cowoncy_earnings ORDER BY hour"
    )
    user_data = {}
    for row in rows:
        user_id = row["user_id"]
        hour = row["hour"]
        earnings = row["earnings"]

        if user_id not in user_data:
            # Create dummy data
            user_data[user_id] = {i: 0 for i in range(24)}
        # populate
        user_data[user_id][hour] = earnings

    # Base data
    hourly_earnings = [
        {
            "hour": i,
            "earnings": sum(hourly_data[i] for hourly_data in user_data.values()),
        }
        for i in range(24)
    ]

    rows = get_from_db("SELECT cowoncy, captchas FROM user_stats")
    total_cowoncy = sum(row["cowoncy"] for row in rows)
    # I understand this area is for cowoncy, but accessing thro here since lazy lol.
    total_captchas = sum(row["captchas"] for row in rows)

    return {
        "hourly_earnings": hourly_earnings,
        "total_cash": total_cowoncy,
        "total_captchas": total_captchas,
    }


def fetch_user_data():
    rows = get_from_db("SELECT user_id, username, avatar_url FROM user_stats")
    cleaned_rows = []

    for row in rows:
        cleaned_rows.append(
            {
                "userid": row["user_id"],
                "username": row["username"],
                "avatar": row["avatar_url"],
            }
        )

    return cleaned_rows


def fetch_cmd_data():
    rows = get_from_db("SELECT * FROM commands")

    filtered_rows = [row for row in rows if row["count"] != 0]

    command_stats = [
        {"command": row["name"], "count": row["count"]} for row in filtered_rows
    ]
    total_commands = sum(row["count"] for row in filtered_rows)

    # Return Data
    return {
        "command_stats": command_stats,
        "total_commands": total_commands,
    }


def get_runtime_data():
    try:
        data_dict = load_weekly_runtime("utils/data/weekly_runtime.json")
    except OSError as e:
        print(f"Weekly runtime read failed in get_runtime_data, using fallback: {e}")
        return {
            "runtime_data": [0.0] * 7,
            "current_uptime": 0,
        }

    runtime_data = [
        (val[1] - val[0]) / 60 for val in data_dict.values() if isinstance(val, list)
    ]

    cur_hour = get_weekday()
    print(data_dict[cur_hour][0] - data_dict[cur_hour][1], cur_hour)

    return {
        "runtime_data": runtime_data,
        "current_uptime": data_dict[cur_hour][1] - data_dict[cur_hour][0],
    }


def web_start(port, should_host, ver, paswd):
    """
    Launches webserver with Flask after setting version and password.
    """

    # Set global variables with respective values
    global password, version
    password = paswd
    version = ver

    # Start the webserver
    flask_log = logging.getLogger("werkzeug")
    flask_log.disabled = True
    cli = sys.modules["flask.cli"]
    setattr(cli, "show_server_banner", lambda *x: None)
    app.run(
        debug=False,
        use_reloader=False,
        port=port,
        host="0.0.0.0" if should_host else "127.0.0.1",
    )


def website_append(command: str, userid: int):
    """
    Appends log to website logs
    """
    global website_logs
    iso_time = datetime.now(timezone.utc).isoformat()
    website_logs.append({"command": command, "time": iso_time, "userid": str(userid)})

    website_emit("logs", {"command": command, "userid": str(userid), "time": iso_time})

    if len(website_logs) > 300:
        website_logs.pop(0)

def captcha_append(userid: str, username: str):
    """
    Appends new captcha detected to `captcha_track` list
    and emit the information to website.
    """

    global captcha_track

    with captcha_lock:
        for item in captcha_track:
            if item["userid"] == userid:
                # Do not append if already in list
                return
        captcha_track.append({"userid": userid, "username": username, "solution": None})

    website_emit("captcha_solve_req", {"userid": userid, "username": username})


def get_captcha_solution(userid: str):
    """
    Gets solve token if any. If none, returns False, None
    """

    with captcha_lock:
        for item in captcha_track:
            if item["solution"] and item["userid"] == userid:
                return True, item["solution"]

    return False, None


def used_captcha_solution(userid: str, worked: bool):
    userid = str(userid)
    with captcha_lock:
        for idx, item in enumerate(captcha_track):
            if str(item["userid"]) == userid:
                if worked:
                    captcha_track.pop(idx)
                else:
                    item["solution"] = None
                break

    website_emit("captcha_solve" if worked else "captcha_fail", {"userid": userid})


