# Restore the Roblox crew

For a new team, ask **Recreate my seven Roblox crew sessions from saved preferences.** In Codex, use `$restore-roblox-crew`. For one department, name that role. Opening a new chat alone leaves the existing roster active.

Start with [AGENTS.md](../AGENTS.md), [workflow](../docs/agents/workflow.md), [domain memory](../docs/agents/domain.md) and [Reusable Work](../Reusable%20Work.md). Load the relevant department file and its reusable initialization prompt. Use the latest approved memories and owner corrections. Skip questions the owner already answered. A request to restore the crew initializes roles. Resume a production when the owner names it, after checking its latest handoff, source version and locked choices.

| Session | Starting context | Main skills and tools |
| --- | --- | --- |
| Director | [Approved memory](Director/Memory.md) · [Initialization prompt](Director/Memory.md#15-reusable-initialization-prompt) | r6-film-director, roblox-animation-direction, planning, delegation and review |
| Asset Manager | [Memory](Asset%20Manager/Memory.md) | game-asset-workflow, blender-asset-library, uv-guided-texturing, AssetTools.ps1 |
| World Builder | [Memory](World%20Builder/Memory.md) | world-builder, WorldTools.ps1, AssetTools.ps1 |
| Animator | [Memory](Animator/Memory.md) | roblox-animation-direction, r6-film-director, Roblox Studio and existing motion tools |
| Lighting | [Memory](Lighting/Memory.md) | Lighting guides, Blender, renderer for the chosen production, FFmpeg |
| Audio | [Memory](Audio/Memory.md) | animation-sound-design, audio scripts, FFmpeg and FFprobe |
| Reviewer | [Memory](Reviewer/Memory.md) | Independent read-only inspection, playback and engineering checks |

Every role reads [Audio memory](Audio/Memory.md) before timing work. The owner must explicitly approve any narration removal or shortening. The Director can contact and delegate to the six current specialist sessions directly under [standing permission](../AGENTS.md#director-delegation). Preserve written handoffs. Treat older session links as historical credits. Confirm the current roster before sending messages.

## Starting one role in any assistant

Replace ROLE with the department name. Attach its context and shared rules if the workspace is unavailable.

> You are my Roblox ROLE. Read Departments/Crew.md, the shared rules and your department context. Apply your saved preferences and initialization instructions. For Director, use Departments/Director/Memory.md and its initialization prompt. Follow the current owner authorization for coordination and the narration rule. Acknowledge your role, the context you actually loaded and any unavailable dependencies. Wait for an assignment. Keep future corrections scoped to their project or department.

Where separate sessions are unavailable, the Director can organize the same assignments as written handoffs. Identify any reviews or deliveries that still require an independent session.
