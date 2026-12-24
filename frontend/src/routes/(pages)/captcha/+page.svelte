<!--
This file is part of owo-dusk.

Copyright (c) 2024-present EchoQuill

Portions of this file are based on code by EchoQuill, licensed under the
GNU General Public License v3.0 (GPL-3.0).

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.
-->

<script lang="ts">
    import { onMount } from "svelte";
    import {
        CoffeeIcon,
        ShieldQuestionMark,
        ShieldExclamationPoint,
        ShieldX,
        ShieldCheck,
    } from "@lucide/svelte";
    import * as Avatar from "$lib/components/ui/avatar";
    import { cnf } from "$lib/state.svelte";
    import { captchaHandler } from "$lib/captcha.svelte";

    const temp = false;

    let pendingCaptchas = $derived(
        captchaHandler.captchas.filter((item) => !item.done),
    );
    let currentCaptcha = $derived(pendingCaptchas[0]);

    let currentSafety: "unsafe" | "safe" | "not usable" = $derived(
        captchaHandler.safety_rating(),
    );
    let currentDomain = $derived(captchaHandler.get_current_hostname());
    let SafetyIcon = $derived(
        currentSafety === "safe"
            ? ShieldCheck
            : currentSafety === "unsafe"
              ? ShieldExclamationPoint
              : ShieldX,
    );

    let captchaContainer: HTMLDivElement | undefined = $state();
    let captchaToken = $state("");
    let scriptLoaded = $state(false);
    let widgetId: string | number | undefined;

    function get_quote(user: string) {
        const quotes = [
            "Have you been cheating {user}..? ;>",
            "How was your day {user}?",
            "Hey there {user}!",
            "Back so soon {user}?",
        ];
        const randomQuote = quotes[Math.floor(Math.random() * quotes.length)];
        return randomQuote.replace("{user}", user);
    }

    onMount(() => {
        if (window.hcaptcha) {
            scriptLoaded = true;
        } else {
            window.onHcaptchaLoad = () => {
                scriptLoaded = true;
            };
        }
    });

    $effect(() => {
        // Wait until loaded
        if (!captchaContainer || !scriptLoaded || !window.hcaptcha) return;

        // Guard against rendering twice into the same container
        if (captchaContainer.hasChildNodes()) return;

        widgetId = window.hcaptcha.render(captchaContainer, {
            sitekey: "a6a1d5ce-612d-472d-8e37-7601408fbc09",
            theme: "dark",
            callback: async (token: string) => {
                captchaToken = token;
                const solvedUser = currentCaptcha;
                if (!solvedUser) return;

                console.log("Solved! Token:", token);
                let solved = await captchaHandler.submit_captcha_token(
                    solvedUser.userid,
                    token,
                );

                if (solvedUser && solved) {
                    solvedUser.done = true;
                }

                // If more unsolved users remain, reset the existing widget in place
                if (pendingCaptchas.length > 0 && widgetId !== undefined) {
                    window.hcaptcha.reset(widgetId);
                }
            },
            "expired-callback": () => {
                captchaToken = "";
                console.log("Token expired, user needs to solve again.");
            },
            "error-callback": (err: unknown) => {
                console.error("hCaptcha error:", err);
            },
        });

        return () => {
            if (widgetId !== undefined && window.hcaptcha) {
                try {
                    window.hcaptcha.remove(widgetId);
                } catch {}
                widgetId = undefined;
            }
        };
    });
</script>

<svelte:head>
    <!-- Load Hcaptcha script. -->
    <script
        src="https://js.hcaptcha.com/1/api.js?onload=onHcaptchaLoad&render=explicit"
        async
        defer
    ></script>
</svelte:head>

<div class="flex w-full flex-row gap-4 pb-8 justify-center items-center">
    <div class="grid w-full grid-cols-1 gap-4 md:grid-cols-2">
        <div
            class="rounded-xl border border-border/80 bg-card/50 p-5 shadow-sm backdrop-blur-xs backdrop-saturate-300 transition-all duration-300 ease-out hover:-translate-y-0.5 hover:border-primary/40 hover:bg-card/65 hover:shadow-[0_8px_30px_-6px_rgba(147,51,234,0.22)] flex flex-col"
        >
            <div class="flex flex-col gap-3">
                <h1 class="flex items-center gap-2 text-4xl text-[#996363]">
                    <ShieldQuestionMark class="size-9 shrink-0" />
                    <span>Captcha Solving Safety</span>
                </h1>
                <p>
                    This feature if used wrongly can make it easier to get
                    caught botting/selfbotting. For that reason, it is necessary
                    to take some steps to ensure you are completely safe!
                </p>
                <div class="flex items-center gap-2">
                    Current Safety:
                    <span
                        class="flex items-center gap-2 {currentSafety === 'safe'
                            ? 'text-emerald-500'
                            : 'text-red-500'}"
                    >
                        {currentSafety}
                        <SafetyIcon />
                    </span>
                </div>
                <div>
                    {#if currentSafety === "unsafe"}
                        <h2 class="text-3xl text-content-secondary">
                            Why is it unsafe?
                        </h2>
                        <p>
                            When you solve a captcha, hCaptcha records the
                            domain as <code>{currentDomain}</code> instead of
                            <code>owobot.com</code>. Right now this isn't
                            checked, but if Scoot (the developer of owobot) adds
                            a hostname check later, anyone solving from a
                            different domain could be automatically banned.
                        </p>
                    {:else if currentSafety === "not usable"}
                        <h2 class="text-3xl text-content-secondary">
                            Why is it unusable?
                        </h2>
                        <p>
                            Hcaptcha disables captcha from loading at http://localhost or http://120.0.0.1. 
                        </p>
                    {/if}
                </div>
            </div>
        </div>
        <div
            class="rounded-xl border border-border/80 bg-card/50 p-5 shadow-sm backdrop-blur-xs backdrop-saturate-300 transition-all duration-300 ease-out hover:-translate-y-0.5 hover:border-primary/40 hover:bg-card/65 hover:shadow-[0_8px_30px_-6px_rgba(147,51,234,0.22)] flex items-center justify-between"
        >
            {#if temp}
                Nou! Thou shalt not solve captchas
            {:else if currentCaptcha}
                <div class="flex flex-col items-center gap-3">
                    <div
                        class="relative mt-10 w-full max-w-md rounded-md border-2 border-[#76b9e0] bg-[#1e1e1e]/50 px-6 pb-4 pt-12 text-center text-white"
                    >
                        <div
                            class="absolute left-1/2 top-0 h-20 w-20 -translate-x-1/2 -translate-y-1/2 overflow-hidden rounded-full border-2 border-[#76e076] bg-[#1e1e1e]"
                        >
                            <Avatar.Root class="h-full w-full">
                                <Avatar.Image
                                    src={cnf.get_avatar(currentCaptcha.userid)}
                                    alt={currentCaptcha.username}
                                    class="h-full w-full object-cover"
                                />
                                <Avatar.Fallback
                                    class="flex h-full w-full items-center justify-center text-lg font-semibold"
                                >
                                    {currentCaptcha.username
                                        .slice(0, 2)
                                        .toUpperCase()}
                                </Avatar.Fallback>
                            </Avatar.Root>
                        </div>

                        <!-- Card Content -->
                        <h2 class="text-xl font-normal">
                            {get_quote(currentCaptcha.username)}
                        </h2>
                        <p class="mt-2 text-sm text-gray-300">
                            Please click the button below to verify that you're
                            a human.
                        </p>

                        <!-- Centered hCaptcha Container -->
                        <div
                            class="mt-6 flex min-h-19.5 w-full items-center justify-center"
                        >
                            <div bind:this={captchaContainer}></div>
                        </div>

                        <!-- Footer -->
                        <div class="mt-4 text-right text-[11px] text-gray-500">
                            time left: UPDATE THIS!!
                        </div>
                    </div>
                </div>
            {:else}
                <div class="flex items-center gap-2">
                    No captchas to solve, sit back and relax! <CoffeeIcon />
                </div>
            {/if}
        </div>
    </div>
</div>
