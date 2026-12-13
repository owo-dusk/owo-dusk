<script lang="ts">
	import type { ClassValue } from "svelte/elements";
	import { cn } from "$lib/utils.js";
	import type { Snippet } from "svelte";

	type AuroraTextProps = {
		children: Snippet;
		class?: ClassValue;
		colors?: string[];
		speed?: number;
	};

	let {
		children,
		class: className = "",
		colors = [
			"#93c5fd", // Light Sky Blue
			"#bae6fd", // Pale Ice Cyan
			"#a5b4fc", // Soft Periwinkle Indigo
			"#c7d2fe", // Pastel Lavender-Indigo
			"#7dd3fc", // Bright Soft Cyan
			"#e0e7ff", // Near-White Indigo Tint
		],
		speed = 1,
	}: AuroraTextProps = $props();
</script>

<span class={cn("relative inline-block", className)}>
	<span class="sr-only">{@render children()}</span>
	<span
		class="animate-aurora relative bg-size-[200%_auto] bg-clip-text text-transparent"
		aria-hidden="true"
		style="
    background-image: linear-gradient(135deg, {colors.join(', ')}, {colors[0]});
    webkit-background-clip: text;
    webkit-text-fill-color: transparent;
    animation-duration: {10 / speed}s;"
	>
		{@render children()}
	</span>
</span>
