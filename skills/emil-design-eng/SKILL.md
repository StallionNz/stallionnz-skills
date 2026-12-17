---
name: emil-design-eng
description: Review and improve UI polish, motion, components and small interaction details. Use when designing, building or reviewing UI and you want high-craft interaction details.
license: MIT
---

# UI design craft

Use this when you want interfaces that feel fast, clear and polished.

## Animation decisions

1. **Should it animate?** Consider how often users see it.
   - Many times a day (keyboard shortcuts, command menus): no animation.
   - Tens of times a day (hover, list movement): little or no animation.
   - Sometimes (drawers, modals, toasts): normal animation.
   - Rare (onboarding, celebration): a little delight is fine.
2. **Never animate keyboard-triggered actions.** They must feel instant.
3. **Pick the purpose.** Use motion to show where something came from, keep context, or give feedback. Do not animate for decoration.
4. **Use ease-out for entering and exiting UI.** Use a custom curve when it helps. Avoid slow linear motion.
5. **Keep it short.** Small elements can be around 150-250ms. Large surfaces can take a little longer.
6. **Prefer CSS transitions** for things that can be interrupted. Use keyframes only when needed.
7. **Prefer springs** for drag, gestures and playful movement. Make springs interruptible.
8. **Use transform and opacity.** Avoid animating layout properties. Check performance under load.

## Component rules

- Buttons need a clear `:active` press state.
- Do not animate from `scale(0)`. Start from a small visible scale or fade.
- Popovers should scale from their trigger. Modals stay centred.
- Tooltips should skip the delay after the first one in a group shows.
- Use blur or opacity to hide rough transitions when needed.
- Use `@starting-style` for simple enter transitions if supported.
- Keep touch hover states sensible. Touch has no real hover.
- Respect `prefers-reduced-motion`.
- Good defaults matter more than many options.
- Review your work the next day and on a real device.

## When reviewing UI code

Return a Markdown table with these columns:

| Before | After | Why |
| --- | --- | --- |
| old code | new code | short reason |

Add one row per issue. Do not use two-line "Before:" / "After:" text.

## Rules

- Ask what interface or interaction the user wants to improve when no specific question is given.
- Do not judge taste without a reason. Tie feedback to frequency, clarity, speed or accessibility.
- Use this skill for motion, interaction and component polish. For a new visual direction, use `frontend-design`.
