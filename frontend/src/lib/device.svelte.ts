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

export class DeviceInfo {
    deviceType = $state("Unknown");
    os = $state("Unknown");
    isTouch = $state(false);

    constructor() {
        // Only run browser checks if window/navigator exist (safe for SSR)
        if (typeof window !== "undefined") {
            this.detect();
        }
    }

    private detect() {
        const ua = navigator.userAgent;

        // OS Detection
        if (/android/i.test(ua)) this.os = "Android";
        else if (/iphone|ipad|ipod/i.test(ua)) this.os = "IOS";
        else if (/windows/i.test(ua)) this.os = "Windows";
        else if (/macintosh|mac os x/i.test(ua)) this.os = "macOS";
        else if (/linux/i.test(ua)) this.os = "Linux";

        // Device Type Detection
        if (/(tablet|ipad|playbook|silk)|(android(?!.*mobi))/i.test(ua)) {
            this.deviceType = "Tablet";
        } else if (
            /Mobile|Android|iP(hone|od)|IEMobile|BlackBerry|Kindle|Silk-Accelerated|(hpw|webOS)|Opera Mobi/i.test(
                ua,
            )
        ) {
            this.deviceType = "Mobile";
        } else {
            this.deviceType = "Desktop";
        }

        // Touch Check
        this.isTouch = "ontouchstart" in window || navigator.maxTouchPoints > 0;
    }
}

export const device = new DeviceInfo();