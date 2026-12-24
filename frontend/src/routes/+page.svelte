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
        AreaChart,
        BarChart,
        defaultChartPadding,
        Arc,
        ArcChart,
        Group,
        LinearGradient,
    } from "layerchart";
    import {
        Wallet,
        MessageCircle,
        Hourglass,
        Siren,
        RotateCw,
        Battery,
        Cpu,
        MemoryStick,
    } from "@lucide/svelte";
    import { Skeleton } from "$lib/components/ui/skeleton";
    import { untrack } from "svelte";

    import Chat from "$lib/components/custom/chat.svelte";

    import { cnf } from "$lib/state.svelte";

    const dashboard = cnf;

    // We reuse this across the dashboard,
    const glassCard =
        "rounded-xl border border-border/80 bg-card/50 p-5 shadow-sm backdrop-blur-xs backdrop-saturate-300 transition-all duration-300 ease-out hover:-translate-y-0.5 hover:border-primary/40 hover:bg-card/65 hover:shadow-[0_8px_30px_-6px_rgba(147,51,234,0.22)]";

    function formatUptime(raw: number): string {
        const total = Math.max(0, Math.floor(raw || 0));
        const hrs = Math.floor(total / 3600);
        const mins = Math.floor((total % 3600) / 60);
        const secs = total % 60;

        if (hrs > 0) return `${hrs}h ${mins}m ${secs}s`;
        if (mins > 0) return `${mins}m ${secs}s`;
        return `${secs}s`;
    }

    let current_uptime = $derived(formatUptime(dashboard.overview.uptime));
    //console.log(dashboard.overview.uptime, current_uptime);

    const insights = $derived([
        {
            label: "Total Earned",
            value: dashboard.totalEarned,
            //increase: "+12.5%",
            icon: Wallet,
        },
        {
            label: "Commands Send",
            value: dashboard.overview.commands_sent,
            //increase: "+8.3%",
            icon: MessageCircle,
        },
        {
            label: "Runtime",
            value: current_uptime,
            increase: null,
            icon: Hourglass,
        },
        {
            label: "Captchas Recieved",
            value: dashboard.overview.captchas,
            increase: null,
            icon: Siren,
        },
    ]);

    interface ResourceMetric {
        label: string;
        icon: any;
        percent: number;
        display: string;
        gradient: string;
    }

    const resources = $derived<ResourceMetric[]>([
        {
            label: "Battery",
            icon: Battery,
            percent: dashboard.systemData.battery ?? 0,
            display:
                dashboard.systemData.battery != null
                    ? `${dashboard.systemData.battery}%`
                    : "N/A",
            gradient: "from-emerald-500 to-chart-2",
        },
        {
            label: "CPU",
            icon: Cpu,
            percent: dashboard.systemData.cpu ?? 0,
            // CPU load takes some time, will need to look for a good way to avoid this wait
            display:
                dashboard.systemData?.cpu == 0
                    ? "loading.."
                    : `${dashboard.systemData.cpu}%`,
            gradient: "from-secondary to-primary",
        },
        {
            label: "RAM",
            icon: MemoryStick,
            percent: dashboard.systemData.memory ?? 0,
            display: `${dashboard.systemData.memory ?? 0}%`,
            gradient: "from-chart-1 to-chart-3",
        },
    ]);

    const chartData = $derived(
        dashboard.cowoncyData.map((d) => ({
            ...d,
            label: `${String(d.hour).padStart(2, "0")}:00`,
            gain: d.earnings > 0 ? d.earnings : 0,
            loss: d.earnings < 0 ? d.earnings : 0,
        })),
    );

    const commandStats = $derived(
        [...dashboard.commandData]
            .sort((a, b) => b.count - a.count)
            .slice(0, 5),
    );

    /*function formatUptime(raw: number): string {
        if (!raw) return "0m";
        const seconds = raw;
        const hrs = Math.floor(seconds / 3600);
        const mins = Math.floor((seconds % 3600) / 60);
        return hrs > 0 ? `${hrs}h ${mins}m` : `${mins}m`;
    }*/

    $effect(() => {
        // technically we can put this on on_mount.
        if (!dashboard._updated) {
            dashboard.full_update();
        }

        // soo this uhh passes return of update_time to effect so that those return gets called
        // as cleanup of effect...? My brain still cannot understand why that happens
        // but if a simple return key is enough to ensure no duplicate counters stays, I suppose its fine.
        // or should I just not bother with this and use on_mount...? well both works lol!
        return dashboard.update_time();
    });


    let scrollContainer: HTMLDivElement | undefined = $state();
    let isAtBottom = $state(true);

    function handleScroll() {
        if (!scrollContainer) return;
        const { scrollTop, scrollHeight, clientHeight } = scrollContainer;
        isAtBottom = scrollHeight - scrollTop - clientHeight <= 50;
    }

    function scrollToBottom(behavior: ScrollBehavior = "smooth") {
        if (!scrollContainer) return;
        scrollContainer.scrollTo({
            top: scrollContainer.scrollHeight,
            behavior,
        });
    }

    $effect(() => {
        // Track messages array changes
        const count = dashboard.logs.length;

        // Use untrack so scrolling doesn't re-trigger this effect when isAtBottom changes
        untrack(() => {
            if (count > 0 && isAtBottom) {
                scrollToBottom("smooth");
            }
        });
    });
</script>

<!--
    Quick Grid in tailwind recall

    grid-cols-x -> Outer divs, Allocates `blocks`
    col-span-x -> Inner divs, x takes up allocated `blocks`
-->

<!--OVERVIEW (Row 1)-->
<div class="flex w-full flex-col gap-4 pb-8">
    <h1 class="text-center text-2xl font-semibold text-content-main">
        Overview
    </h1>

    <div class="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        {#each insights as insight}
            {@const Icon = insight.icon}
            <div class="{glassCard} flex items-center justify-between">
                <div class="flex items-center gap-3.5">
                    <div
                        class="flex size-10 shrink-0 items-center justify-center rounded-lg border border-primary/25 bg-primary/15 text-primary"
                    >
                        <Icon class="size-5" />
                    </div>
                    <div>
                        <div
                            class="text-2xl font-bold tracking-tight text-content-secondary"
                        >
                            {#if dashboard._updated}
                                {insight.value}
                            {:else}
                                <Skeleton class="h-7 flex-1 mb-2" />
                            {/if}
                        </div>
                        <div
                            class="text-[11px] font-semibold tracking-wider text-content-tertiary uppercase"
                        >
                            {insight.label}
                        </div>
                    </div>
                </div>
            </div>
        {/each}
    </div>

    <hr class="border-border/60" />

    <div class="grid grid-cols-1 gap-4 lg:grid-cols-12">
        <div class="{glassCard} flex flex-col lg:col-span-4">
            <div class="mb-4 flex items-center justify-between">
                <h2 class="text-base font-semibold text-foreground">
                    Command Send Activity
                </h2>
                <button
                    type="button"
                    class="text-muted-foreground transition-colors hover:text-foreground"
                    aria-label="Refresh Activity"
                >
                    <RotateCw
                        class="size-4 transition-transform duration-300 hover:rotate-180"
                    />
                </button>
            </div>

            <div
                class="flex flex-col h-66 overflow-y-auto"
                bind:this={scrollContainer}
                onscroll={handleScroll}
            >
                {#each dashboard.logs as log (log.time + log.userid + log.command)}
                    {@const username = dashboard.get_user(log.userid)}
                    {@const avatar = dashboard.get_avatar(log.userid)}
                    <Chat
                        pfp={avatar}
                        user={username}
                        text={log.command}
                        time={log.time}
                    />
                {:else}
                    <p class="text-sm text-muted-foreground">
                        No recent activity recorded.
                    </p>
                {/each}
            </div>
        </div>

        <div class="{glassCard} flex flex-col lg:col-span-5">
            <div class="mb-3 flex items-center justify-between">
                <h2 class="text-base font-semibold text-foreground">
                    Main Commands Sent
                </h2>
                <button
                    type="button"
                    class="text-muted-foreground transition-colors hover:text-foreground"
                    aria-label="Refresh Commands"
                >
                    <RotateCw
                        class="size-4 transition-transform duration-300 hover:rotate-180"
                    />
                </button>
            </div>

            <div class="h-64 w-full">
                {#if dashboard._updated}
                    <BarChart
                        data={commandStats}
                        x="count"
                        y="command"
                        orientation="horizontal"
                        series={[
                            {
                                key: "count",
                                label: "Share %",
                                color: "var(--chart-1)",
                            },
                        ]}
                        padding={defaultChartPadding({ left: 48, right: 16 })}
                    />
                {:else}
                    <Skeleton class="h-full w-full" />
                {/if}
            </div>
        </div>

        <!-- I have 0 Idea how this works, don't touch! lol -->
        <div class="{glassCard} flex flex-col lg:col-span-3">
            <div class="mb-4 flex items-center justify-between">
                <h2 class="text-base font-semibold text-foreground">
                    System Resources
                </h2>
                <button
                    type="button"
                    class="text-muted-foreground transition-colors hover:text-foreground"
                    aria-label="Refresh Resources"
                >
                    <RotateCw
                        class="size-4 transition-transform duration-300 hover:rotate-180"
                    />
                </button>
            </div>

            <div class="flex h-full w-full items-center justify-around">
                <div class="grid w-full grid-cols-3 gap-2">
                    {#each resources as res}
                        <div class="flex flex-col items-center gap-1.5">
                            <div
                                class="flex h-19.5 w-full items-center justify-center"
                            >
                                <ArcChart height={78}>
                                    {#snippet marks()}
                                        <LinearGradient class={res.gradient}>
                                            {#snippet children({ gradient })}
                                                <Group y={6}>
                                                    <Arc
                                                        value={res.percent}
                                                        domain={[0, 100]}
                                                        outerRadius={36}
                                                        innerRadius={-7}
                                                        cornerRadius={6}
                                                        range={[-120, 120]}
                                                        fill={gradient}
                                                        track={{
                                                            class: "fill-none stroke-muted",
                                                        }}
                                                    >
                                                        <res.icon
                                                            size="20"
                                                            x={-20 / 2}
                                                            y={-20 / 2 - 2}
                                                            class="text-foreground"
                                                        />
                                                    </Arc>
                                                </Group>
                                            {/snippet}
                                        </LinearGradient>
                                    {/snippet}
                                </ArcChart>
                            </div>
                            <span
                                class="font-mono text-xs font-semibold text-chart-2"
                            >
                                {res.display}
                            </span>
                            <span
                                class="text-[11px] font-medium text-muted-foreground"
                            >
                                {res.label}
                            </span>
                        </div>
                    {/each}
                </div>
            </div>
        </div>
    </div>

    <div class={glassCard}>
        <div class="mb-4 flex flex-wrap items-center justify-between gap-2">
            <div>
                <h2 class="text-base font-semibold text-foreground">
                    Gambling Earnings
                </h2>
                <p class="text-xs text-muted-foreground">
                    Gross earnings vs losses over time
                </p>
            </div>

            <div class="flex items-center gap-3 text-xs">
                <span class="flex items-center gap-1.5 text-muted-foreground">
                    <span class="size-2.5 rounded-sm bg-chart-1"></span>
                    Earning
                </span>
                <span class="flex items-center gap-1.5 text-muted-foreground">
                    <span class="size-2.5 rounded-sm bg-chart-2"></span>
                    Loss
                </span>
            </div>
        </div>

        <div class="h-72 w-full">
            {#if dashboard._updated}
                <AreaChart
                    data={dashboard.gamblingData}
                    x="hour"
                    series={[
                        {
                            key: "earned",
                            label: "Earned",
                            color: "var(--chart-1)",
                        },
                        { key: "lost", label: "Lost", color: "var(--chart-2)" },
                    ]}
                    seriesLayout="overlap"
                    padding={defaultChartPadding({ right: 10 })}
                    transform={{ mode: "domain", axis: "x" }}
                />
            {:else}
                <Skeleton class="h-full w-full" />
            {/if}
        </div>
    </div>

    <div class="{glassCard} flex flex-col">
        <div class="mb-4 flex items-center justify-between">
            <div>
                <h2 class="text-base font-semibold text-red-500">
                    Hourly Net Cowoncy (24h) BACKEND NEEDS TO BE EDITED
                </h2>
                <p class="text-xs text-muted-foreground">
                    Displays Cowoncy earned per hour for all accounts (00:00 -
                    23:00)
                </p>
            </div>

            <div class="flex items-center gap-3 text-xs">
                <span class="flex items-center gap-1.5 text-muted-foreground">
                    <span class="size-2.5 rounded-sm bg-chart-1"></span>
                    Gain
                </span>
                <span class="flex items-center gap-1.5 text-muted-foreground">
                    <span class="size-2.5 rounded-sm bg-chart-2"></span>
                    Loss
                </span>
            </div>
        </div>

        <div class="h-64 w-full">
            {#if dashboard._updated}
                <BarChart
                    data={chartData}
                    x="hour"
                    series={[
                        { key: "gain", label: "Gain", color: "var(--chart-1)" },
                        { key: "loss", label: "Loss", color: "var(--chart-2)" },
                    ]}
                    padding={defaultChartPadding({
                        left: 48,
                        right: 12,
                        bottom: 24,
                    })}
                    props={{
                        xAxis: {
                            format: (h: number) =>
                                `${String(h).padStart(2, "0")}h`,
                            ticks: [0, 3, 6, 9, 12, 15, 18, 21, 23],
                        },
                        yAxis: {
                            format: (v: number) =>
                                v === 0
                                    ? "0"
                                    : `${v > 0 ? "+" : ""}${(v / 1000).toFixed(1)}k`,
                        },
                        bars: {
                            radius: 4,
                        },
                    }}
                ></BarChart>
            {:else}
                <Skeleton class="h-full w-full" />
            {/if}
        </div>
    </div>
</div>
