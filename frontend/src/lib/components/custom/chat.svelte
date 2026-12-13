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
    let { pfp, user, text, time = $bindable() } = $props();

    import * as Avatar from "$lib/components/ui/avatar";
    import * as Bubble from "$lib/components/ui/bubble";

    let formattedTime = $derived(
        time 
            ? new Date(time).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit' }) 
            : ''
    );
</script>

<div class="flex w-full p-1 gap-3 items-start">
    <Avatar.Root class="shrink-0">
		<Avatar.Image src={pfp} alt="@user" />
		<Avatar.Fallback>{user.slice(0, 2).toUpperCase()}</Avatar.Fallback>
	</Avatar.Root>
    <div class="flex flex-1 min-w-0 flex-col gap-1">
        <div class="flex items-baseline gap-2 px-1">
            <span class="text-xs font-semibold text-foreground">{user}</span>
            {#if formattedTime}
                <time datetime={time} class="text-[11px] text-muted-foreground">
                    {formattedTime}
                </time>
            {/if}
        </div>

        <Bubble.Root variant="muted" class="w-full max-w-none rounded-2xl rounded-tl-sm">
            <Bubble.Content class="whitespace-pre-wrap wrap-break-word text-sm leading-relaxed w-full">
                {text}
            </Bubble.Content>
        </Bubble.Root>
    </div>
</div>

