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
- generic [ref=e3]:
  - generic [ref=e5]:
    - button "Weighted Base" [ref=e9] [cursor=pointer]
    - button "Articulated Hinge" [ref=e13] [cursor=pointer]
    - button "Directional Shade" [ref=e17] [cursor=pointer]
  - generic:
    - generic [ref=e20]:
      - heading "Articulated Desk Lamp" [level=1] [ref=e21]
      - generic [ref=e22]: Lighting · Desk Accessory
      - paragraph [ref=e23]: An articulated desk lamp with an adjustable two-segment stem, a pivoting hood, and a weighted base. Click and drag to orbit, scroll to zoom, and right-drag to pan.
    - generic:
      - generic [ref=e24]:
        - heading "Camera" [level=2] [ref=e25]
        - generic [ref=e26]:
          - button "Reset Camera" [ref=e27] [cursor=pointer]
          - button "Front" [ref=e28] [cursor=pointer]
          - button "Side" [ref=e29] [cursor=pointer]
          - button "Top" [ref=e30] [cursor=pointer]
      - generic [ref=e31]:
        - heading "Finish" [level=2] [ref=e32]
        - generic [ref=e33]:
          - button "Charcoal" [pressed] [ref=e34] [cursor=pointer]
          - button "Crimson Red" [ref=e36] [cursor=pointer]
          - button "Sage Green" [ref=e38] [cursor=pointer]
      - button "Hide Annotations" [active] [pressed] [ref=e41] [cursor=pointer]
```