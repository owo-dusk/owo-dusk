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


export interface Captchas {
    username: string;
    userid: string;

    // Not in resp dict
    done: boolean;
}

export class CaptchaHandler {
    // This class deals with handling data related to captcha page.
    captchas = $state<Captchas[]>([]);

    constructor() {
        this.fetch_captcha_details()
    }

    public get_current_hostname(): string {
        /*
        Fetches current window hostname. We can only serve Hcaptcha for non-localhost hostnames.
        This is because Hcaptcha blocks captcha from being solvable at localhost.

        For this reason even in hcaptcha documentation, it is recommended to edit local `hosts` file
        to change localhost to point towards some other domain, in our case https://owobot.com.

        however this doesn't mean we have to stick to owobot.com, in an oversight by Scoot he didn't check domain for solves.
        What this means is that solves from any domain are allowed (other than localhost which is blocked). So if we were to enable
        hostMode for website in global_settings, and visit that url (ones with numbers like 192.34.543.193) we can technically get it to work!
        */
        return window.location.hostname;
    }

    public safety_rating(): "unsafe" | "safe" | "not usable" {
        let host = this.get_current_hostname()

        if (host==="owobot.com") {
            return "safe"
        } else if (host==="localhost" || host==="127.0.0.1") {
            return "not usable"
        }
        return "unsafe"
    }

    public async submit_captcha_token(userid: string, token: string): Promise<boolean> {
        try {
            const res = await fetch("/api/captcha_submit", {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                    password: "password",
                },
                body: JSON.stringify({ userid, token }),
            });
            const data = await res.json();
            return res.ok && data.status === "success";
        } catch (e) {
            console.error("Submit failed [captcha]:", e);
            return false;
        }
    }

    private async fetch() {
        try {
            const res = await fetch("/api/captcha_fetch", {
                method: "GET",
                headers: {
                    password: "password",
                },
            });
            return await res.json();
        } catch (e) {
            console.error("Fetch failed [captcha]:", e);
        }
    }

    public async fetch_captcha_details() {
        const fetched_data = await this.fetch();
        if (!fetched_data) {
            return;
        }

        if (fetched_data.status == "success") {
            Object.assign(this, fetched_data);
        } else {
            console.log("captcha fetch failed");
        }
    }
}


export const captchaHandler = $state(new CaptchaHandler());