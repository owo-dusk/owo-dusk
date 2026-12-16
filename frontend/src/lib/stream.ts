/*
This file is part of owo-dusk.

Copyright (c) 2024-present EchoQuill

Portions of this file are based on code by EchoQuill, licensed under the
GNU General Public License v3.0 (GPL-3.0).

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.
*/

import { cnf } from "$lib/state.svelte";
import { captchaHandler } from "$lib/captcha.svelte";

export function start_stream() {
    /*
    Connects to Python Backend to recieve stream data updates.
    This helps us keep the site up-to-date. ==This will be paired with small frequency of full_updates
    when tabs are switched or stream dies==
    */

    // An EventSource instance opens a persistent connection to an HTTP server,
    // which sends events in text/event-stream format. The connection remains open until closed by calling
    const eventSource = new EventSource("/api/stream");

    // Handle Captcha Recieved Count
    eventSource.addEventListener("captcha", (e) => {
        const data: { count: number } = JSON.parse(e.data);
        cnf.overview.captchas += data.count;
    });

    eventSource.addEventListener("system_metrics", (e) => {
        const data: { memory: number; cpu: number; battery: number } =
            JSON.parse(e.data);
        cnf.systemData.battery = data.battery;
        cnf.systemData.cpu = data.cpu;
        cnf.systemData.memory = data.memory;
    });

    // Handle New logs
    eventSource.addEventListener("logs", (e) => {
        const data: { command: string; userid: string; time: string } =
            JSON.parse(e.data);
        cnf.logs.push({
            command: data.command,
            userid: data.userid,
            time: data.time,
        });
    });

    // Handle Hourly cowoncy earnings
    eventSource.addEventListener("hourly_cowoncy", (e) => {
        // Currently we only check total cowoncy earning per hour (of all accounts)
        // However we store cowoncy data per-account.
        // At a later date we will improve how this data is displayed!
        const data: { hour: number; set_value: number } = JSON.parse(e.data);
        for (const item of cnf.cowoncyData) {
            if (item.hour === data.hour) {
                item.earnings = data.set_value;
                break;
            }
        }
    });

    // Handle gamble earnings
    eventSource.addEventListener("gamble", (e) => {
        const data: { hour: number; earned: number; lost: number } = JSON.parse(
            e.data,
        );
        for (const item of cnf.gamblingData) {
            if (item.hour === data.hour) {
                item.earned += data.earned;
                item.lost += data.lost;
                break;
            }
        }
    });

    // Handle sending commands
    eventSource.addEventListener("command", (e) => {
        const data: { command: string; count: number } = JSON.parse(e.data);
        cnf.overview.commands_sent += data.count;
        for (const item of cnf.commandData) {
            if (item.command === data.command) {
                // I think it should almost always be one, however safer to
                // Implement it this way incase we need to group together.
                item.count += data.count;
            }
        }
    });

    // Handle new captchas
    eventSource.addEventListener("captcha_solve_req", (e) => {
        const data: { userid: string; username: string } = JSON.parse(e.data);
        captchaHandler.captchas.push({
            username: data.username,
            userid: data.userid,
            done: false,
        });
    });

    eventSource.addEventListener("captcha_solve", (e) => {
        // Got Solution, and succeeded in solving captcha
        // Or user solved manually
        const data: { userid: string } = JSON.parse(e.data);

        // We can remove the captcha element from list
        captchaHandler.captchas = captchaHandler.captchas.filter(
            (item) => item.userid !== data.userid,
        );
    });

    eventSource.addEventListener("captcha_fail", (e) => {
        // Got solution, however failed in solving captcha
        const data: { userid: string } = JSON.parse(e.data);

        // We will trigger a retry
        for (const item of captchaHandler.captchas) {
            if (item.userid == data.userid) {
                item.done = false;
            }
        }
    });

    return () => eventSource.close();
}
