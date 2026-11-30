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
- main [ref=e3]:
  - generic [ref=e4]:
    - paragraph [ref=e5]: 3D PRODUCT VIEWER
    - heading "Ergonomic Office Chair" [level=1] [ref=e6]
  - region "Interactive office chair viewer" [ref=e7]:
    - generic [ref=e8]:
      - generic [ref=e9]:
        - button "Contoured Seat" [ref=e13] [cursor=pointer]:
          - generic [aria-hidden] [ref=e14]: +
          - text: Contoured Seat
        - button "Lumbar Backrest" [ref=e16] [cursor=pointer]:
          - generic [aria-hidden] [ref=e17]: +
          - text: Lumbar Backrest
        - button "5-Star Caster Base" [ref=e19] [cursor=pointer]:
          - generic [aria-hidden] [ref=e20]: +
          - text: 5-Star Caster Base
      - generic "3D viewer controls" [ref=e21]:
        - generic [ref=e22]: Drag to orbit · Scroll to zoom
        - generic "Camera views" [ref=e23]:
          - button "Front" [ref=e24] [cursor=pointer]
          - button "Side" [ref=e25] [cursor=pointer]
          - button "Top" [ref=e26] [cursor=pointer]
        - button "Hide annotations" [active] [ref=e27] [cursor=pointer]
        - button "Reset camera" [ref=e28] [cursor=pointer]
      - region "Fabric finish" [ref=e29]:
        - generic [ref=e31]:
          - button "Charcoal Fabric" [ref=e32] [cursor=pointer]
          - button "Crimson Fabric" [ref=e33] [cursor=pointer]
          - button "Sage Fabric" [ref=e34] [cursor=pointer]
    - complementary [ref=e35]:
      - paragraph [ref=e36]: OBJECT DETAILS
      - heading "Ergonomic Office Chair" [level=2] [ref=e37]
      - generic [ref=e39]:
        - term [ref=e40]: Category
        - definition [ref=e41]: Office Furniture
      - paragraph [ref=e42]: A supportive, adjustable task chair designed for focused work and everyday comfort.
```