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
    - generic [ref=e5]:
      - paragraph [ref=e6]: Workspace / Seating
      - heading "Ergonomic Office Chair" [level=1] [ref=e7]
    - generic [ref=e8]: Interactive 3D
  - region "Interactive chair viewer" [ref=e10]:
    - generic [ref=e11]:
      - generic [ref=e12]:
        - button "Contoured Seat" [ref=e16] [cursor=pointer]
        - button "Lumbar Backrest" [ref=e20] [cursor=pointer]
        - button "5-Star Caster Base" [ref=e24] [cursor=pointer]
      - generic [ref=e27]:
        - generic [ref=e28]: 360° product view
        - generic [ref=e29]: Scroll to inspect details
    - generic [ref=e30]:
      - generic [ref=e31]:
        - paragraph [ref=e32]: Product details
        - heading "Ergonomic Office Chair" [level=2] [ref=e33]
        - generic [ref=e34]:
          - generic [ref=e35]:
            - term [ref=e36]: Category
            - definition [ref=e37]: Office seating
          - generic [ref=e38]:
            - term [ref=e39]: Designed for
            - definition [ref=e40]: Focused workspaces
        - paragraph [ref=e41]: A supportive task chair with a sculpted backrest, adjustable armrests, and a stable five-point base.
      - region "Fabric finish" [ref=e42]:
        - generic [ref=e44]:
          - button "Charcoal Fabric" [pressed] [ref=e45] [cursor=pointer]
          - button "Crimson Fabric" [ref=e47] [cursor=pointer]
          - button "Sage Fabric" [ref=e49] [cursor=pointer]
      - complementary "Viewer controls" [ref=e51]:
        - generic [ref=e52]: View controls
        - paragraph [ref=e53]: Drag to orbit · scroll to zoom · right-drag to pan
        - generic "Camera presets" [ref=e54]:
          - button "Front" [ref=e55] [cursor=pointer]
          - button "Side" [ref=e56] [cursor=pointer]
          - button "Top" [ref=e57] [cursor=pointer]
        - button "Hide annotations" [active] [ref=e58] [cursor=pointer]
        - button "Reset camera" [ref=e59] [cursor=pointer]
```