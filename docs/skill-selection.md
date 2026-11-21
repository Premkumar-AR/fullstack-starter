# Choosing guidance for frontend work

| Task | Start with | Finish with |
| --- | --- | --- |
| New public site or portfolio demo | Taste. Identify the audience, primary action, content hierarchy and one visual direction. | Impeccable critique, then verify the selected fixes in Playwright. |
| Existing product screen, onboarding or dashboard | Impeccable. Capture the current UI and preserve its brand, layout conventions and user workflows. | Test the affected interactions, focus order and viewport sizes. |
| Routine admin or CRUD change | Existing components, tokens and forms. | Playwright for the changed flow. |
| A timeline explaining how a process unfolds | GSAP React and the specific timeline, ScrollTrigger or plugin guide that fits the interaction. | Test interruption and navigation, check the reduced-motion state and measure runtime cost. |
| An object whose shape must be explored | The R3F guide and the renderer's React compatibility notes. Keep the explanation and controls in the DOM. | Test touch, keyboard, loading and a usable WebGL fallback. |
| One interaction in an app that already uses Motion | The runtime's React documentation. | Verify it completes or cancels cleanly when state changes. |
| A specific React Bits component requested for a client build | The component source, dependency list and license. | Verify rights, keyboard access and bundle impact. |

For a portfolio homepage, a visitor might need to select a project in two taps. Start with the project images, short names and destination links. Choose a layout that works with those actual assets. Capture the landing page and the selected project on mobile and desktop before asking Impeccable for a critique.

For a crowded item-edit form, open it with typical values and validation errors. Trace the tab order, labels and submit feedback. Review only those elements with Impeccable, then exercise the same path after the fix.

For a 3D product demo, define the spatial question before loading a scene. A buyer might need to rotate a chair and inspect its joints. A labelled photo can cover the same information while the model loads or when the device lacks WebGL. Fiber 9 pairs with this starter's React 19. [React Three Fiber compatibility](https://github.com/pmndrs/react-three-fiber#%EF%B8%8F-getting-started)

## Evidence for a UI change

- Capture and inspect screenshots around 390, 820, 1024 and 1440 CSS pixels. Check horizontal overflow, long content, wrapping, image cropping and useful actions at each width.
- Use Tab, Shift+Tab, Enter and Escape where appropriate. Check names, labels, contrast and visible focus. Test validation, loading and empty states when the change touches them.
- Emulate reduced motion. For time-dependent interactions, inspect a trace or short recording and exercise the route twice to detect duplicate event handlers or timelines.
- Check transfer size and layout shifts against the current baseline. Lazy-load heavy effects on the route that needs them. The first meaningful content should appear before the effect initializes.
- Fetch public pages with JavaScript disabled or use an HTTP request to inspect the initial title, canonical, robots and social tags. Use a real browser separately for hydration and navigation.

Project skills are optional. With only the base checkout, the decision matrix, established UI components and Playwright cover the same design and verification decisions. Find pinned sources, licenses and selective setup in [the catalog](../agent-skills/README.md).
