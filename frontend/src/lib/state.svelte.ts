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

/*
SELF NOTES:

Currenly `GamblingData` is setup assuming win and loss count as earing/lose values as cowoncy.
The win/lose count per session isn't exactly the best overview since it does not account for multipliers
Hence backend will need to be edited inorder to make sense of this change in frontend

Similarly CowoncyData shows how much cowoncy is earned every hour in total (previous earnings carry over!!)
That also makes 0 sense. I have no idea what I thought when making that, anyways have to be fixed from backend.

*/

export interface Overview {
    commands_sent: number;
    captchas: number;
    uptime: number; // May need to change datatype
}

export interface CowoncyData {
    // Cowoncy hourly earnings list data element interface.
    hour: number;
    earnings: number;
}

export interface CommandData {
    // Commands send chart list data element interface.
    command: string;
    count: number;
}

export interface GamblingData {
    // Gampling P/L chart list data element interface.
    hour: number;
    earned: number;
    lost: number;
}

export interface Logs {
    // Logs, only command logs are shown on Frontend.
    command: string;
    time: string;
    userid: string;
}

export interface UserData {
    // Avatars and Usernames of accounts
    userid: string;
    username: string;
    avatar: string;
}

export interface SystemData {
    memory: number;
    cpu: number;
    battery: number;
}

export class ChartData {
    overview = $state<Overview>({
        commands_sent: 0,
        captchas: 0,
        uptime: 0,
    });
    status = $state("");
    logs = $state<Logs[]>([]);
    userData = $state<UserData[]>([]);

    cowoncyData = $state<CowoncyData[]>([]);
    totalEarned = $derived(
        this.cowoncyData.reduce((sum, item) => sum + item.earnings, 0),
    );
    commandData = $state<CommandData[]>([]);
    gamblingData = $state<GamblingData[]>([]);
    systemData = $state<SystemData>({
        memory: 0,
        cpu: 0,
        battery: 0,
    });
    runtimeData = $state(0);
    _updated = $state(false);

    constructor() {
        this.full_update();
    }

    private async fetch() {
        try {
            const res = await fetch("/api/initial_fetch", {
                method: "GET",
                headers: {
                    password: "password",
                },
            });
            return await res.json();
        } catch (e) {
            console.error("Fetch failed:", e);
        }
    }

    public update_time() {
        const interval = setInterval(() => {
            if (this.overview.uptime > 0) {
                this.overview.uptime += 1;
            }
        }, 1000);

        return () => clearInterval(interval);
    }

    public async full_update() {
        const fetched_data = await this.fetch();
        if (!fetched_data) {
            return;
        }

        if (fetched_data.status == "success") {
            console.log("fetch was a success!");
            Object.assign(this, fetched_data);
            console.log(this.overview.uptime);
            this._updated = true;
        } else {
            console.log("fetch failed");
        }
    }

    public get_user(userid: string) {
        for (const item of this.userData) {
            if (item.userid === userid) {
                return item.username;
            }
        }
    }

    public get_avatar(userid: string) {
        for (const item of this.userData) {
            if (item.userid === userid) {
                return item.avatar;
            }
        }
    }

    public async start_stream() {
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
            this.overview.captchas += data.count;
        });

        eventSource.addEventListener("system_metrics", (e) => {
            const data: { memory: number, cpu: number, battery: number } = JSON.parse(e.data);
            this.systemData.battery = data.battery;
            this.systemData.cpu = data.cpu;
            this.systemData.memory = data.memory
        });

        // Handle New logs
        eventSource.addEventListener("logs", (e) => {
            const data: { command: string; userid: string; time: string } =
                JSON.parse(e.data);
            this.logs.push({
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
            const data: { hour: number; set_value: number } = JSON.parse(
                e.data,
            );
            for (const item of this.cowoncyData) {
                if (item.hour === data.hour) {
                    item.earnings = data.set_value;
                    break;
                }
            }
        });

        // Handle gamble earnings
        eventSource.addEventListener("gamble", (e) => {
            const data: { hour: number; earned: number; lost: number } =
                JSON.parse(e.data);
            for (const item of this.gamblingData) {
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
            this.overview.commands_sent += data.count;
            for (const item of this.commandData) {
                if (item.command === data.command) {
                    // I think it should almost always be one, however safer to
                    // Implement it this way incase we need to group together.
                    item.count += data.count;
                }
            }
        });

        return () => eventSource.close();
    }
}
