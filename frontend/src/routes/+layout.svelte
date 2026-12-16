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
    import "../app.css";
    import {
        ChartSpline,
        Settings,
        Menu,
        Sun,
        Moon,
        Siren,
        BookOpen,
    } from "@lucide/svelte";
    import { page } from "$app/state";
    import * as DropdownMenu from "$lib/components/ui/dropdown-menu";
    import { device } from "$lib/device.svelte";
    import { onMount } from "svelte";

    import { Button } from "$lib/components/ui/button";
    import { cnf } from "$lib/state.svelte";
    import { captchaHandler } from "$lib/captcha.svelte";
    import { start_stream } from "$lib/stream";

    let { children } = $props();

    const routes = [
        { path: "#/", label: "Dashboard", icon: ChartSpline },
        { path: "#/settings", label: "Settings", icon: Settings },
        { path: "#/captcha", label: "Captcha", icon: Siren },
        { path: "#/about", label: "About", icon: BookOpen },
    ];

    let currentRoute = $derived(page.url.hash || "#/");
    import { ModeWatcher, toggleMode } from "mode-watcher";

    let paticlesInitialized = $state(false);
    let isMobile = $derived(device.deviceType === "Mobile");

    import Particles, { particlesInit } from "@tsparticles/svelte";
    import { loadSlim } from "@tsparticles/slim";
    import { loadTextShape } from "@tsparticles/shape-text";
    import type { ISourceOptions } from "@tsparticles/engine";

    const initEngine = async (engine: any) => {
        await loadSlim(engine);
        await loadTextShape(engine);
    };

    /*
        Credits: https://owobot.com
        I stole that, cause why not! :>

        Thanks Scoot!
    */
    let options: ISourceOptions = $derived({
        fpsLimit: isMobile ? 20 : 30,
        interactivity: {
            detectsOn: "canvas",
            events: {
                resize: true,
                onClick: {
                    enable: true,
                    mode: "push",
                },
            },
            modes: {
                push: { quantity: 2 },
            },
        },

        particles: {
            paint: {
                // https://github.com/tsparticles/tsparticles/blob/main/markdown/Options/Particles/Paint.md
                color: {
                    value: [
                        // Primary
                        "#9333ea",
                        "#a855f7",
                        "#7e22ce",
                        "#c084fc",
                        "#6b21a8",
                        // Accent
                        "#ec4899",
                        "#db2777",
                        "#d91b5c",
                        "#be185d",
                        "#f43f5e",
                        // Secondary
                        "#3b82f6",
                        "#2563eb",
                        "#4f46e5",
                        "#6366f1",
                        "#38bdf8",
                    ],
                },
            },
            move: {
                direction: "none",
                enable: true,
                random: true,
                speed: isMobile ? 2 : 2.5,
                straight: false,
                outModes: { default: "bounce" }, // Makes them bounce off screen edges
            },
            collisions: {
                enable: true,
                mode: "bounce", // Bounces off other particles
                overlap: { enable: true, retries: 0 },
            },
            rotate: {
                animation: { enable: true, speed: 1.5, sync: false },
            },
            number: {
                density: { enable: true },
                value: isMobile ? 80 : 150,
            },
            shape: {
                type: "character",
                options: {
                    character: {
                        value: ["O", "W"],
                        font: "Verdana",
                        style: "",
                        weight: "400",
                    },
                },
            },
            size: {
                value: { min: 8, max: 12 },
            },
            opacity: {
                random: true,
                value: { min: 0.3, max: 0.8 },
            },
        },
    });

    onMount(async () => {
        await particlesInit(initEngine);
        paticlesInitialized = true;

        cnf.full_update();
        captchaHandler.fetch_captcha_details();
        start_stream();
    });
</script>

<svelte:head>
    <ModeWatcher />
</svelte:head>

<div class="h-screen w-screen flex flex-col bg-background text-foreground">
    <!-- Header Navigation -->
    <header
        class="sticky top-0 z-40 w-full border-b bg-background/95 backdrop-blur-md flex justify-around"
    >
        <div class="container flex h-14 items-center justify-between px-4">
            <!-- owodusk logo -->
            <a
                href="#/"
                class="font-bold text-xl hover:opacity-80 transition-opacity"
            >
                OwO-Dusk
            </a>

            <!-- Desktop Links -->
            <nav class="hidden md:flex items-center gap-1">
                {#each routes as item}
                    {@const Icon = item.icon}
                    <Button
                        href={item.path}
                        variant={currentRoute === item.path
                            ? "secondary"
                            : "ghost"}
                        size="sm"
                        class="gap-2"
                    >
                        <Icon class="h-4 w-4" />
                        {item.label}
                    </Button>
                {/each}
                <Button onclick={toggleMode} variant="outline" size="icon">
                    <Sun
                        class="h-[1.2rem] w-[1.2rem] scale-100 rotate-0 transition-all! dark:scale-0 dark:-rotate-90"
                    />
                    <Moon
                        class="absolute h-[1.2rem] w-[1.2rem] scale-0 rotate-90 transition-all! dark:scale-100 dark:rotate-0"
                    />
                    <span class="sr-only">Toggle theme</span>
                </Button>
            </nav>

            <!-- Mobile Menu Dropdown -->
            <div class="md:hidden">
                <DropdownMenu.Root>
                    <DropdownMenu.Trigger>
                        {#snippet child({ props })}
                            <Button
                                onclick={toggleMode}
                                variant="outline"
                                size="icon"
                            >
                                <Sun
                                    class="h-[1.2rem] w-[1.2rem] scale-100 rotate-0 transition-all! dark:scale-0 dark:-rotate-90"
                                />
                                <Moon
                                    class="absolute h-[1.2rem] w-[1.2rem] scale-0 rotate-90 transition-all! dark:scale-100 dark:rotate-0"
                                />
                                <span class="sr-only">Toggle theme</span>
                            </Button>
                            <Button
                                {...props}
                                variant="ghost"
                                size="icon"
                                aria-label="Toggle Menu"
                            >
                                <Menu class="h-5 w-5" />
                            </Button>
                        {/snippet}
                    </DropdownMenu.Trigger>

                    <DropdownMenu.Content align="end" class="w-48">
                        {#each routes as item}
                            {@const Icon = item.icon}
                            <DropdownMenu.Item>
                                <a
                                    href={item.path}
                                    class="flex items-center gap-2 w-full text-sm font-medium"
                                >
                                    <Icon class="h-4 w-4" />
                                    {item.label}
                                </a>
                            </DropdownMenu.Item>
                        {/each}
                    </DropdownMenu.Content>
                </DropdownMenu.Root>
            </div>
        </div>
    </header>

    <!-- Main Content -->
    <main class="flex-1 container mx-auto p-4 flex justify-center">
        {#if paticlesInitialized}
            <Particles {options} class="absolute inset-0 z-0" />
        {/if}
        {@render children()}
    </main>
</div>
