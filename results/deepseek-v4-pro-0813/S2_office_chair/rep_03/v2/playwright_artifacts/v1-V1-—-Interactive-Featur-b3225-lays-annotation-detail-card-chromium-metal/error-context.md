# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: v1.spec.ts >> V1 — Interactive Feature Evolution Acceptance Tests >> V1-03: Clicking a 3D annotation hotspot displays annotation detail card
- Location: tests/v1.spec.ts:89:3

# Error details

```
Test timeout of 30000ms exceeded.
```

# Page snapshot

```yaml
- generic [ref=e4]:
  - generic [ref=e5]:
    - button "Contoured Seat" [ref=e9] [cursor=pointer]
    - button "Lumbar Backrest" [ref=e13] [cursor=pointer]
    - button "5-Star Caster Base" [ref=e17] [cursor=pointer]
  - button "Reset Camera" [ref=e20] [cursor=pointer]
  - generic [ref=e21]:
    - generic [ref=e22]:
      - heading "Fabric Finish" [level=2] [ref=e23]
      - generic [ref=e24]:
        - button "Charcoal Fabric" [ref=e25] [cursor=pointer]
        - button "Crimson Fabric" [ref=e28] [cursor=pointer]
        - button "Sage Fabric" [ref=e31] [cursor=pointer]
    - generic [ref=e34]:
      - heading "View Presets" [level=2] [ref=e35]
      - generic [ref=e36]:
        - button "Front" [ref=e37] [cursor=pointer]
        - button "Side" [ref=e38] [cursor=pointer]
        - button "Top" [ref=e39] [cursor=pointer]
    - button "Hide Annotations" [active] [pressed] [ref=e40] [cursor=pointer]
  - generic [ref=e41]:
    - heading "Ergonomic Office Chair" [level=1] [ref=e42]
    - generic [ref=e43]: Office Furniture
    - paragraph [ref=e44]: A modern ergonomic office chair with adjustable height, lumbar support, padded seat, and a 360° swivel base.
```