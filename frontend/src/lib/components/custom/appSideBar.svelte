<script lang="ts">
    import * as Sidebar from "$lib/components/ui/sidebar";
</script>

<!--
Sidebar.Provider — Handles collapsible state and provides sidebar context to child components. (wrapper)
Sidebar.Root — The main collapsible sidebar panel. (visible bg)
Sidebar.Header — Sticky at the top; use for branding, titles, or workspace switchers.
Sidebar.Footer — Sticky at the bottom; use for user menus, settings, or actions.
Sidebar.Content — Scrollable region between the header and footer.
Sidebar.Group — Groups related navigation with optional label, action, and content areas.
Sidebar.Menu / Sidebar.MenuItem — Menu structure for links, badges, actions, and nested submenus.
Sidebar.Rail — Resize handle for adjusting sidebar width when applicable.
Sidebar.Inset — Wraps main content when using the inset variant.
Sidebar.Trigger — Control that toggles the sidebar open or collapsed.
-->


<Sidebar.Root>
    <Sidebar.Header>
        <div>
            d
        </div>
    </Sidebar.Header>
    <Sidebar.Content>
        <Sidebar.Group />
        <Sidebar.Group />
    </Sidebar.Content>
    <Sidebar.Footer />
</Sidebar.Root>
