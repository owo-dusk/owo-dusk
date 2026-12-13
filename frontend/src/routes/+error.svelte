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
    import { page } from '$app/state';
    import meme from "$lib/assets/loading_meme.jpg";
    import { Backlight } from "$lib/components/magic/backlight";
</script>

<div class="flex flex-col items-center justify-center min-h-[60vh] gap-4">
    {#if page.status === 404}
        <h1 class="text-4xl font-bold">404 - Page Not Found</h1>
        <br>
        <Backlight blur={15}>
            <img src={meme} alt="error meme">
        </Backlight>
        <p class="text-muted-foreground">This is awkward. The page you are looking for doesn't exist.. Should it?</p>
    {:else}
        <h1 class="text-4xl font-bold">Error {page.status}</h1>
        <p class="text-muted-foreground">{page.error?.message}</p>
    {/if}
</div>