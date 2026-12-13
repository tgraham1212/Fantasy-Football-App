# Spec Delta

## ADDED Requirements

### Requirement: 9.9.5.3 Manager colours as text
Each Manager colour SHALL have a text tone with at least 4.5:1 contrast on the `/next/` card and raised backgrounds, a deep colour raised to the lowest lightness, in steps of 0.01, that reaches it, hue and chroma kept.

**Rationale:** Owner 2026-12-12: names in their colours, not dots. Deep colours (lightness 0.535) fall below 4.5:1 as text; the tones land at 0.62 to 0.66.
**Traces to:** 9.9.5; 9.7
**Verified by:** Test: `tests/test_colour_contrast.py::test_manager_text_tones`

#### Scenario: A deep colour
- **WHEN** Willy's colour is the deep tone of hue 100
- **THEN** his name is written at lightness 0.64, chroma 0.13, hue 100, with at least 4.5:1 contrast on a card and on a raised row
