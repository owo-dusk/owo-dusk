<script lang="ts">
	import type { HTMLAttributes } from "svelte/elements";
	import { cn, type WithElementRef } from "$lib/utils.js";

	let {
		ref = $bindable(null),
		class: className,
		children,
		...restProps
	}: WithElementRef<HTMLAttributes<HTMLDivElement>> = $props();
</script>

<div
	bind:this={ref}
	data-slot="card"
	class={cn(
		"bg-card/20 text-card-foreground flex flex-col gap-6 rounded-xl border py-6 shadow-sm backdrop-blur-xs backdrop-saturate-300",
		className
	)}
	{...restProps}
>
	{@render children?.()}
</div>
