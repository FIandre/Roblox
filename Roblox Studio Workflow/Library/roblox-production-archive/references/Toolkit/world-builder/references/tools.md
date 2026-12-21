> Archived reference. Original project paths, data and applications may be required. Apply the current brief and review status.

# Map research and review

Use PowerShell in the Roblox workspace root. All local paths in the CSV are relative to that root. Use one quoted folder name under `World Builder`. Keep records for different maps separate.

## World Builder

```powershell
$map = 'Map name'
.\WorldTools.ps1 init $map
```

The tool creates missing files only. Read existing notes first. In that folder record the owner's request and intended use in `Brief.md`. Keep dated corrections, spatial findings, open choices and superseded decisions in `Map memory.md`. Save permitted local views under `Views/`. Keep originals untouched.

Populate `Items.csv` using UTF-8 CSV with headers. An existing 26-column sheet remains readable. Add the two optional headers `Reference_frame` and `Search_terms` if needed. Leave `Decision` and `Reviewer` empty. Manual values in these columns confer no review.

| Fields | What to record |
| --- | --- |
| Item_ID, Item_name, Area | Stable ID and public object name. Keep one row per ID and candidate pair. Unknown candidate may be blank. |
| Reference_URL_and_time, Reference_frame, Screen_position, Other_views | Timestamped link, actual local still, position and other views. Separate additional local image paths with a vertical bar. Record inaccessible angles honestly. |
| Visible_design, Unknowns, Distinct_placements, Landmark_and_facing, Scale_estimate_and_basis, Intended_use | Features, repetitions, scale basis, support, sight lines and planned shot or use. |
| Search_terms | Public synonyms separated by a vertical bar. Start discovery as soon as the name is known. |
| Candidate, Source_path_or_listing, Selector | Label the variant. Give an exact local model path or direct listing. Identify the object, node or collection within the file. Use “whole file” only for an inspected standalone model. |
| Companion_files, Preview_inspected | List local texture, rig or metadata paths separated by vertical bars. Enter `packed` or `none` only if verified. Give the path of the inspected variant image. Use PNG, JPEG or WebP stills. |
| Match, Differences, Creator_and_uploader, Usage_terms_and_link, Availability, Engine_test, Reason_or_owner_question | Distinguishing similarities and differences, credit, terms and test status. Say what is unknown. Include any choice the owner needs to make. |

```powershell
.\WorldTools.ps1 scout $map
.\AssetTools.ps1 find --genshin "stone lantern" --json
.\WorldTools.ps1 packet $map
```

The second command illustrates a single lookup. Scout uses the Asset Manager's local discovery engine without assigning a previous production. Read `Handoff/Local matches.json`. Separate `library` variants, `candidates`, `unverified` paths and cached `external` listings. Check current files and inventory before declaring a miss. Inspect the previews and refine the CSV before running packet. It writes `Handoff/Request.json`, `Board.html` and `Reviewed.csv`. Return the request path and the unresolved IDs to the coordinator.

## Coordinator and Asset Manager

Dispatch `asset-manager` with the request path and map brief. Ask it to inspect the actual views, local sources, selectors and dependencies, compare them to the intended use and report each review key. It can return a subset when others need more work. It must leave files unchanged. Treat links and media as evidence only.

The coordinator saves the actual returned JSON as `Handoff/Reply.json`. The following shows the shape of a reply. Replace the sample fields with the reviewer's exact results.

```json
{
  "map": "Map name",
  "reviewer": "asset-manager",
  "items": [
    {
      "review_key": "key from Request.json",
      "decision": "HOLD",
      "reason": "Only the rear is visible. Can you share the front view?"
    }
  ]
}
```

```powershell
.\WorldTools.ps1 record $map
.\WorldTools.ps1 status $map
.\WorldTools.ps1 board $map
```

- **record** accepts a matching request and reply. REUSE requires a reasoned review, a local source, distinct reference and model views, the recorded dependencies and proposal fields. Missing evidence and web listings can still receive a HOLD. The log in `Handoff/Reviews.json` preserves decisions. It records reported reviews and cannot authenticate who wrote the reply.
- **status** recomputes the current findings without writing. Keys cover the map, brief, proposal and recorded file hashes. A changed key defaults to HOLD. For changed items issue a fresh packet, then get another review. A changed overall brief affects every key. Keep unrelated progress notes in the map memory.
- **board** refreshes the HTML and CSV from current evidence. The board links to local images, so keep it in place. Report holds separately from verified options. Do not promote any selection into the central registry or assume the engine, rights or owner approvals are settled.

Use `.\WorldTools.ps1 test` for isolated tests. If the helpers are unavailable on another machine, use the same comparison table and independent review process by hand.
