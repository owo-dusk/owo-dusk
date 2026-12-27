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
}

export const cnf = $state(new ChartData());