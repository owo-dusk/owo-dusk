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
    import {
        Card,
        CardContent,
        CardDescription,
        CardHeader,
        CardTitle,
    } from "$lib/components/ui/card";
    import * as Avatar from "$lib/components/ui/avatar";
    import { Backlight } from "$lib/components/magic/backlight";
    import { Milestone, Pickaxe, HandCoins, Check, Copy } from "@lucide/svelte";
    import owodusk_logo from "$lib/assets/logo2.png";
	import {device} from "$lib/device.svelte";
	import { Button } from "$lib/components/ui/button";

    interface Contributor {
        username: string;
        profileUrl: string;
        avatarUrl: string;
    }

    async function fetchContributors(): Promise<Contributor[]> {
        const endpoint = `https://api.github.com/repos/owo-dusk/owo-dusk/contributors?per_page=30`;

        const response = await fetch(endpoint, {
            headers: {
                Accept: "application/vnd.github+json",
            },
        });

        if (!response.ok) {
            throw new Error(
                `GitHub API error: ${response.status} ${response.statusText}`,
            );
        }

        const data: Array<{
            login: string;
            html_url: string;
            avatar_url: string;
            type: string;
        }> = await response.json();

        return data
            .filter(
                ({ type, login }) =>
                    /* We do not want any bot users showing up, that includes user bots like "openhands-agent" */
                    /* Selfbot for github..? :O */
                    type === "User" &&
                    !login.endsWith("[bot]") &&
                    login !== "openhands-agent",
            )
            .map(({ login, html_url, avatar_url }) => ({
                username: login,
                profileUrl: html_url,
                avatarUrl: avatar_url,
            }));
    }

    const fallback: Contributor[] = [
        {
            username: "EchoQuill",
            profileUrl: "https://github.com/EchoQuill",
            avatarUrl: "https://avatars.githubusercontent.com/u/92152439?v=4",
        },
        {
            username: "nil-san",
            profileUrl: "https://github.com/nil-san",
            avatarUrl: "https://avatars.githubusercontent.com/u/150668371?v=4",
        },
        {
            username: "zelamus",
            profileUrl: "https://github.com/zelamus",
            avatarUrl: "https://avatars.githubusercontent.com/u/176021598?v=4",
        },
        {
            username: "FeeNiiX",
            profileUrl: "https://github.com/FeeNiiX",
            avatarUrl: "https://avatars.githubusercontent.com/u/75505222?v=4",
        },
        {
            username: "Chillbytefire",
            profileUrl: "https://github.com/Chillbytefire",
            avatarUrl: "https://avatars.githubusercontent.com/u/189008608?v=4",
        },
        {
            username: "getlies",
            profileUrl: "https://github.com/getlies",
            avatarUrl: "https://avatars.githubusercontent.com/u/211760917?v=4",
        },
    ];

	let copied = $state(false);
	const donation_address = "5DeBoaojcodJ8cNDAatTJLvajBPg5k9hCGXBFcUPmVCW"

    async function copyToClipboard() {
        try {
            if (navigator.clipboard && navigator.clipboard.writeText) {
                await navigator.clipboard.writeText(donation_address);
                copied = true;
            } 
            // Fallback for older mobile browsers
            else {
                // Create a temporary textarea
                const textarea = document.createElement('textarea');
                textarea.value = donation_address;
                textarea.style.position = 'fixed';
                textarea.style.opacity = '0';
                textarea.style.left = '-9999px';
                textarea.style.top = '-9999px';
                document.body.appendChild(textarea);
                
                // Select and copy
                textarea.select();
                textarea.setSelectionRange(0, 99999); // For mobile
                
                try {
                    // execCommand is deprecated but some older browsers need this fallback.
                    const success = document.execCommand('copy');
                    if (success) {
                        copied = true;
                    } else {
                        alert("Please copy the command manually:");
                    }
                } catch (err) {
                    alert("Please copy the command manually:");
                }
                
                document.body.removeChild(textarea);
            }
        } catch (err) {
            console.error("Copy failed:", err);
            alert("Please copy the command manually:");
        }

        setTimeout(() => (copied = false), 2000);
    }

</script>

{#snippet avatarStack(list: Contributor[], showMoreFallback = false)}
    {@const visible = list.slice(0, device.deviceType === "Mobile"? 4: 10)}
    {@const extraCount = list.length - visible.length}

    <div class="flex items-center -space-x-2">
        {#each visible as c}
            <a
                href={c.profileUrl}
                target="_blank"
                rel="noopener noreferrer"
                aria-label={c.username}
                class="group relative rounded-full transition-transform hover:z-10 hover:-translate-y-0.5 focus-visible:z-10 focus-visible:outline-none"
            >
                <Avatar.Root class="size-7 border-2 border-accent">
                    <Avatar.Image src={c.avatarUrl} alt={c.username} />
                    <Avatar.Fallback class="text-[10px] font-medium">
                        {c.username.slice(0, 2).toUpperCase()}
                    </Avatar.Fallback>
                </Avatar.Root>

                <span
                    class="pointer-events-none absolute -top-8 left-1/2 -translate-x-1/2 whitespace-nowrap rounded-md border bg-popover px-2 py-0.5 text-xs font-medium text-popover-foreground opacity-0 shadow-md transition-opacity group-hover:opacity-100 group-focus-visible:opacity-100"
                >
                    {c.username}
                </span>
            </a>
        {/each}

        {#if extraCount > 0 || showMoreFallback}
            <a
                href="https://github.com/owo-dusk/owo-dusk/graphs/contributors"
                target="_blank"
                rel="noopener noreferrer"
                aria-label="View all contributors on GitHub"
                class="group relative rounded-full transition-transform hover:z-10 hover:-translate-y-0.5 focus-visible:z-10 focus-visible:outline-none"
            >
                <Avatar.Root class="size-7 border-2 border-accent">
                    <Avatar.Fallback
                        class="bg-muted text-[10px] font-medium text-muted-foreground"
                    >
                        {extraCount > 0 ? `+${extraCount}` : "+"}
                    </Avatar.Fallback>
                </Avatar.Root>

                <span
                    class="pointer-events-none absolute -top-8 left-1/2 -translate-x-1/2 whitespace-nowrap rounded-md border bg-popover px-2 py-0.5 text-xs font-medium text-popover-foreground opacity-0 shadow-md transition-opacity group-hover:opacity-100 group-focus-visible:opacity-100"
                >
                    View all
                </span>
            </a>
        {/if}
    </div>
{/snippet}

<div
    class="flex min-h-[calc(100vh-3.5rem)] w-full flex-col items-center justify-center p-4"
>
    <Card class="w-full max-w-3xl">
        <CardHeader
            class="flex flex-col items-center gap-5 text-center sm:flex-row sm:text-left"
        >
            <Backlight blur={15}>
                <img
                    src={owodusk_logo}
                    alt="OwO-Dusk logo"
                    class="size-16 rounded-xl object-contain sm:size-20"
                />
            </Backlight>

            <div class="flex min-w-0 flex-1 flex-col gap-1.5">
                <div
                    class="flex flex-wrap items-center justify-center gap-2 sm:justify-between"
                >
                    <CardTitle class="text-2xl font-bold tracking-tight">
                        About OwO-Dusk
                    </CardTitle>

                </div>
                <CardDescription class="text-sm text-content-secondary">
                    OwO-Dusk is a project that aims to automate OwO Bot.
                </CardDescription>
            </div>
        </CardHeader>

        <CardContent class="flex flex-col gap-3">
            <div
                class="flex h-10 items-center justify-between rounded-md hover:scale-101 transition-all bg-accent/50 px-4"
            >
                <div class="flex items-center gap-3">
                    <Milestone class="size-4" />
                    <h3 class="text-sm font-medium text-content-primary">
                        Version:
                    </h3>
                </div>
                <span
                    class="text-sm tabular-nums text-content-secondary"
                >
                    v2.7.0
                </span>
            </div>

            <div
                class="flex h-10 items-center justify-between rounded-md hover:scale-101 transition-all bg-accent/50 px-4"
            >
                <div class="flex items-center gap-3">
                    <Pickaxe class="size-4" />
                    <h3 class="text-sm font-medium text-content-primary">
                        Contributors:
                    </h3>
                </div>

                {#await fetchContributors()}
                    <span class="text-xs text-content-secondary">
                        Loading...
                    </span>
                {:then contributors}
                    {@render avatarStack(contributors)}
                {:catch}
                    {@render avatarStack(fallback, true)}
                {/await}
            </div>
			<div
                class="flex flex-col rounded-md hover:scale-101 transition-all bg-accent/50 p-3 gap-2"
            >
                <div class="flex items-center gap-3">
                    <HandCoins class="size-4" />
                    <h3 class="text-sm font-medium text-content-primary">
                        Donate:
                    </h3>
                </div>
                <span
                    class="text-sm tabular-nums text-content-secondary"
                >
                    Your donation helps OwO-Dusk grow! While we have no cost (currently) to maintain OwO-Dusk, it can be a fun surprise!
                </span>
				<span
                    class="text-sm tabular-nums text-content-secondary"
                >
                    Crypto: Solana, USDC, USDT and all SPL tokens :
                </span>
				<div class="flex p-2 items-center justify-between gap-4 mt-2 bg-muted-foreground/40 border rounded-sm">
                        <code class="text-foreground break-all whitespace-pre-wrap">
                            {donation_address}
                        </code>
                        
                        <Button
                            variant="ghost"
                            size="icon"
                            class="shrink-0 h-8 w-8"
                            onclick={copyToClipboard}
                            aria-label="Copy to clipboard"
                        >
                            {#if copied}
                                <Check size={16} class="text-green-500" />
                            {:else}
                                <Copy size={16} />
                            {/if}
                        </Button>
                    </div>
            </div>
        </CardContent>
    </Card>
</div>
