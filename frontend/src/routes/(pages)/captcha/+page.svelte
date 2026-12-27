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

<!--
TASK:
1) Improve dialouge, its messed up in mobile, and text looks too compact.
2) In mobile the safety box takes up too much space
3) add a script to help with toggle for ip config
4) (potentially) route captcha solves through 1.1.1.1 to avoid local host file causing captcha to fail (won't work for mobile.)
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
    import { Button } from "$lib/components/ui/button";
    import * as Dialog from "$lib/components/ui/dialog/index.js";
    import * as Tabs from "$lib/components/ui/tabs/index.js";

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
                    caught botting/selfbotting. <span class="text-emerald-500">
                        But don't worry, If used correctly, this is completely
                        safe!
                    </span>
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
                <div class="flex flex-col gap-2">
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
                        <p>
                            Basically: It could be unsafe in future. So I am
                            warning you of this potential risk, which is pretty
                            easy to avoid!
                        </p>
                        <h2 class="text-3xl text-content-secondary">
                            What should I do?
                        </h2>

                        <Dialog.Root>
                            <Dialog.Trigger>
                                    <Button
                                        variant="default"
                                        size="sm"
                                        class="gap-2"
                                    >
                                        CLICK MEE!! :&gt;
                                    </Button>
                            </Dialog.Trigger>
                            <Dialog.Content
                                class="max-h-[85vh] w-full overflow-y-auto sm:max-w-2xl"
                            >
                                <Dialog.Header class="space-y-2 text-left">
                                    <Dialog.Title class="text-lg">
                                        Route owobot.com to Localhost
                                    </Dialog.Title>
                                    <Dialog.Description
                                        class="text-sm text-muted-foreground"
                                    >
                                        Follow the instructions for your
                                        operating system to redirect
                                        <code
                                            class="rounded bg-muted px-1.5 py-0.5 font-mono text-xs text-foreground"
                                        >
                                            owobot.com
                                        </code>
                                        to
                                        <code
                                            class="rounded bg-muted px-1.5 py-0.5 font-mono text-xs text-foreground"
                                        >
                                            {currentDomain}
                                        </code>.
                                    </Dialog.Description>
                                </Dialog.Header>

                                <div
                                    class="rounded-md border border-amber-500/30 bg-amber-500/10 px-3 py-2 text-xs text-amber-700 dark:text-amber-300"
                                >
                                    You must use a <span class="font-semibold">
                                        separate device
                                    </span> (mobile or PC) other than the one you
                                    are currently using, on the same Wi-Fi/LAN network.
                                </div>

                                <Tabs.Root value="mobile" class="w-full">
                                    <Tabs.List class="grid w-full grid-cols-4">
                                        <Tabs.Trigger value="mobile">
                                            Mobile
                                        </Tabs.Trigger>
                                        <Tabs.Trigger value="linux">
                                            Linux
                                        </Tabs.Trigger>
                                        <Tabs.Trigger value="windows">
                                            Windows
                                        </Tabs.Trigger>
                                        <Tabs.Trigger value="macos">
                                            macOS
                                        </Tabs.Trigger>
                                    </Tabs.List>

                                    <Tabs.Content
                                        value="mobile"
                                        class="mt-4 space-y-3 text-sm text-foreground"
                                    >
                                        <ol class="list-decimal space-y-2 pl-5">
                                            <li>
                                                Install the <span
                                                    class="font-medium"
                                                >
                                                    Virtual Hosts
                                                </span> app.
                                            </li>
                                            <li>
                                                Tap <span class="font-medium">
                                                    Select Hosts File
                                                </span>
                                                and navigate to
                                                <code
                                                    class="rounded bg-muted px-1.5 py-0.5 font-mono text-xs"
                                                >
                                                    Downloads/owo-dusk
                                                </code>.
                                            </li>
                                            <li>
                                                Select <code
                                                    class="rounded bg-muted px-1.5 py-0.5 font-mono text-xs"
                                                >
                                                    hosts.txt
                                                </code>.
                                            </li>
                                            <li>
                                                Toggle the switch on and approve
                                                the local VPN permission prompt.
                                            </li>
                                        </ol>
                                        <p
                                            class="text-xs text-muted-foreground"
                                        >
                                            Turn the toggle off when you are done using this feature!
                                        </p>
                                    </Tabs.Content>

                                    <Tabs.Content
                                        value="linux"
                                        class="mt-4 space-y-3 text-sm text-foreground"
                                    >
                                        <ol class="list-decimal space-y-2 pl-5">
                                            <li>
                                                <span>
                                                    Open a terminal and run:
                                                </span>
                                                <pre
                                                    class="mt-1.5 overflow-x-auto rounded-md border border-border bg-muted/60 px-3 py-2.5 font-mono text-xs text-foreground"><code
                                                        >printf '\n%s owobot.com\n' "{currentDomain}" | sudo tee -a /etc/hosts</code
                                                    ></pre>
                                            </li>
                                            <li>
                                                Enter your password when
                                                prompted
                                            </li>
                                            <li>
                                                <span>
                                                    If the old address is
                                                    cached, flush DNS (for <code
                                                        class="rounded bg-muted px-1 py-0.5 font-mono text-xs"
                                                    >
                                                        systemd-resolved
                                                    </code>):
                                                </span>
                                                <pre
                                                    class="mt-1.5 overflow-x-auto rounded-md border border-border bg-muted/60 px-3 py-2.5 font-mono text-xs text-foreground"><code
                                                        >sudo resolvectl flush-caches</code
                                                    ></pre>
                                            </li>
                                        </ol>
                                        <p
                                            class="text-xs text-muted-foreground"
                                        >
                                            To undo this later, remove the <code
                                                class="rounded bg-muted px-1 py-0.5 font-mono text-xs"
                                            >
                                                owobot.com
                                            </code>
                                            line from
                                            <code
                                                class="rounded bg-muted px-1 py-0.5 font-mono text-xs"
                                            >
                                                /etc/hosts
                                            </code>.
                                        </p>
                                    </Tabs.Content>

                                    <Tabs.Content
                                        value="windows"
                                        class="mt-4 space-y-3 text-sm text-foreground"
                                    >
                                        <ol class="list-decimal space-y-2 pl-5">
                                            <li>
                                                Open the Start menu, search for <span
                                                    class="font-medium"
                                                >
                                                    Command Prompt
                                                </span>, right-click it, and
                                                select
                                                <span class="font-medium">
                                                    Run as administrator
                                                </span>.
                                            </li>
                                            <li>
                                                <span>Run these commands:</span>
                                                <div
                                                    class="mt-1.5 overflow-x-auto rounded-md border border-border bg-muted/60 px-3 py-2.5 font-mono text-xs text-foreground"
                                                >
                                                    <code
                                                        class="block whitespace-nowrap"
                                                    >
                                                        echo.&gt;&gt;
                                                        C:\Windows\System32\drivers\etc\hosts
                                                    </code>
                                                    <code
                                                        class="block whitespace-nowrap"
                                                    >
                                                        echo {currentDomain} owobot.com&gt;&gt;
                                                        C:\Windows\System32\drivers\etc\hosts
                                                    </code>
                                                </div>
                                            </li>
                                            <li>
                                                <span>
                                                    Flush the DNS cache:
                                                </span>
                                                <pre
                                                    class="mt-1.5 overflow-x-auto rounded-md border border-border bg-muted/60 px-3 py-2.5 font-mono text-xs text-foreground"><code
                                                        >ipconfig /flushdns</code
                                                    ></pre>
                                            </li>
                                        </ol>
                                        <p
                                            class="text-xs text-muted-foreground"
                                        >
                                            To undo this later, open <code
                                                class="rounded bg-muted px-1 py-0.5 font-mono text-xs"
                                            >
                                                C:\Windows\System32\drivers\etc\hosts
                                            </code>
                                            in Notepad (as administrator) and
                                            delete the
                                            <code
                                                class="rounded bg-muted px-1 py-0.5 font-mono text-xs"
                                            >
                                                owobot.com
                                            </code> line.
                                        </p>
                                    </Tabs.Content>

                                    <Tabs.Content
                                        value="macos"
                                        class="mt-4 space-y-3 text-sm text-foreground"
                                    >
                                        <ol class="list-decimal space-y-2 pl-5">
                                            <li>
                                                <span>
                                                    Open <span
                                                        class="font-medium"
                                                    >
                                                        Terminal
                                                    </span> and run:
                                                </span>
                                                <pre
                                                    class="mt-1.5 overflow-x-auto rounded-md border border-border bg-muted/60 px-3 py-2.5 font-mono text-xs text-foreground"><code
                                                        >printf '\n%s owobot.com\n' "{currentDomain}" | sudo tee -a /etc/hosts</code
                                                    ></pre>
                                            </li>
                                            <li>
                                                Enter your Mac login password
                                                when prompted
                                            </li>
                                            <li>
                                                <span>
                                                    Flush the macOS DNS cache:
                                                </span>
                                                <pre
                                                    class="mt-1.5 overflow-x-auto rounded-md border border-border bg-muted/60 px-3 py-2.5 font-mono text-xs text-foreground"><code
                                                        >sudo dscacheutil -flushcache; sudo killall -HUP mDNSResponder</code
                                                    ></pre>
                                            </li>
                                        </ol>
                                        <p
                                            class="text-xs text-muted-foreground"
                                        >
                                            To undo this later, remove the <code
                                                class="rounded bg-muted px-1 py-0.5 font-mono text-xs"
                                            >
                                                owobot.com
                                            </code>
                                            line from
                                            <code
                                                class="rounded bg-muted px-1 py-0.5 font-mono text-xs"
                                            >
                                                /etc/hosts
                                            </code> and flush DNS again.
                                        </p>
                                    </Tabs.Content>
                                </Tabs.Root>
                                <Dialog.Footer class="justify-items-start">
                                    <p>Once done you can visit <a class="border border-b-pink-500 text-pink-400 hover:cursor-pointer" href="http://owobot.com:1200/#/captcha">http://owobot.com:1200/#/captcha</a> to solve captcha! :&gt;</p>
                                </Dialog.Footer>
                            </Dialog.Content>
                            
                        </Dialog.Root>
                    {:else if currentSafety === "not usable"}
                        <h2 class="text-3xl text-content-secondary">
                            Why is it unusable?
                        </h2>
                        <p>
                            Hcaptcha disables captcha from loading at
                            http://localhost or http://120.0.0.1.
                        </p>
                        <h2 class="text-3xl text-content-secondary">
                            What should I do?
                        </h2>
                        <p>
                            Step 1: Simply set <code
                                class="text-accent-foreground"
                            >
                                enableHost
                            </code>
                            setting in
                            <code class="text-accent-foreground">
                                global_settings.json
                            </code>
                            file to <code class="text-emerald-700">true</code> if
                            not already done.
                        </p>
                        <p>
                            After changed, restart OwO-Dusk. Visit the website
                            dashboard url it logs at start of the terminal/logs.
                            From here captcha solver will be useable, however we
                            still have some concerns to discuss which we can do
                            so from there!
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
