---
name: import-chara
description: Preserve and verify an existing Roblox avatar, cast variant, accessory or face during handoff to Blender or an animation team. Use for source matching, layered outfits, native rigs, packed textures and appearance-only revisions.
---

# Import Chara

Start with the exact requested source and the intended use. Separate four questions. Is it the correct snapshot? Does it match the role? Is the target rig usable? Has the owner approved this use? Record each independently.

1. **Identify the look.** Compare the supplied profile, saved still, native model and production brief. Check existing local packages first. An account's outfit can change. Preserve the dated snapshot, item IDs, versions where available, scales, colors, hair, face, clothing layers, equipment and attachment assignments. For an unresolved match, show actual candidates with differences. Hold substitutions. For this owner's Roblox productions use complete existing models. No bare-body stand-ins or invented styling.
2. **Keep two sources.** Save an untouched native character with its joints and a separate selection export for Blender. Work in a disposable scene. Preserve the appearance record, part hierarchy, joint transforms, attachment transforms, original maps, OBJ and MTL together. Inspect third-party scripts before use. Do not run untrusted content. Keep review copies separate. Record unavailable maps and retry the original before searching for replacements.
3. **Verify the transfer.** [Check the OBJ bundle](references/obj.md). Preserve mesh groups and original UV corners. Account for coordinate and unit conversion once. Compare transformed vertices, face assignments, normals, silhouettes, alpha, accessory parents, map bytes and cut-specific scale. Reopen the packed file and [check the target collection](references/inspection.md). Compare front, back, side and a matched close-up. A valid file can still be the wrong character.
4. **Classify the rig.** A pivoted OBJ is a static export. R15 does not establish R6 compatibility. Check actual joint endpoints and influence or rigid attachments in the target, including carry items and hair. For crew work, require independent per-asset review before any blocking or motion test. After clearance, test a representative turn, plant and reach with the intended controller. Keep the approved source unchanged.
5. **Handle exceptions locally.** See [case notes](references/cases.md) for disappearing arms under clothing, tiny face islands and expression overlays. Preserve the original when adding variants. Keep a known-good fallback. For a face-only change, compare geometry, motion, cameras, timings, dialogue, captions and unaffected frames independently.
6. **Hand off.** Fill [the record](references/handoff.md). Mark what is verified, what is on hold and where to look. Use the Animator's motion checks only after source and rig questions are resolved for the intended use. Keep historical choices with their cut. No old approval permits new distribution.

For a study or archive request, read the evidence and stop at documentation. No scene edits, publications, communications or session creation follow from reading this skill.
