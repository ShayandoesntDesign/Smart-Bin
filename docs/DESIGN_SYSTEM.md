# KailaBD design system — Stage 1

The frontend uses CSS custom properties in `frontend/src/design-system/tokens.css`.
The visual language uses restrained green accents, black/white/soft-grey surfaces,
1px borders, approximately 2px radius, Inter/Arial typography, and an 8px spacing
scale. `components.tsx` currently exports Button, Card, Status and the exact
four-compartment indicator. Status indicators always include text; simulated data
uses a visible `SIMULATED` label. Reduced-motion preferences are respected.

Future components must preserve keyboard focus, 44px practical touch targets,
responsive behavior, WCAG 2.2 AA contrast, and explicit loading/error/empty states.
