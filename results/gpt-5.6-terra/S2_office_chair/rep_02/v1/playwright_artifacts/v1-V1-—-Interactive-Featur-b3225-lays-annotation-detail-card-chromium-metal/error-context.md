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
      - paragraph [ref=e6]: Product visualization
      - heading "Ergonomic Office Chair" [level=1] [ref=e7]
    - generic [ref=e8]: Interactive model
  - region "Interactive 3D office chair viewer" [ref=e10]:
    - generic [ref=e11]:
      - generic [ref=e12]:
        - button "Contoured Seat" [ref=e16] [cursor=pointer]:
          - generic [aria-hidden] [ref=e17]: +
        - button "Lumbar Backrest" [ref=e20] [cursor=pointer]:
          - generic [aria-hidden] [ref=e21]: +
        - button "5-Star Caster Base" [ref=e24] [cursor=pointer]:
          - generic [aria-hidden] [ref=e25]: +
      - complementary "Chair viewer controls" [ref=e27]:
        - generic [ref=e28]:
          - button "Reset view" [ref=e29] [cursor=pointer]
          - button "Hide annotations" [active] [pressed] [ref=e33] [cursor=pointer]
        - generic [ref=e34]:
          - generic [ref=e35]: Fabric finish
          - generic [ref=e36]:
            - button "Charcoal Fabric" [ref=e37] [cursor=pointer]
            - button "Crimson Fabric" [ref=e39] [cursor=pointer]
            - button "Sage Fabric" [ref=e41] [cursor=pointer]
        - generic [ref=e43]:
          - generic [ref=e44]: Camera views
          - generic [ref=e45]:
            - button "Front" [ref=e46] [cursor=pointer]
            - button "Side" [ref=e47] [cursor=pointer]
            - button "Top" [ref=e48] [cursor=pointer]
        - paragraph [ref=e49]: Drag to orbit · Scroll to zoom · Right-drag to pan
    - complementary [ref=e50]:
      - paragraph [ref=e51]: Office seating
      - heading "Ergonomic Office Chair" [level=2] [ref=e52]
      - generic [ref=e54]:
        - term [ref=e55]: Category
        - definition [ref=e56]: Workspace furniture
      - paragraph [ref=e57]: A supportive task chair designed for focused work, with an adjustable silhouette and clean, contemporary form.
```