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
  - generic [ref=e6]:
    - button "Contoured Seat" [ref=e10]
    - button "Lumbar Backrest" [ref=e12]
    - button "5-Star Caster Base" [ref=e14]
  - contentinfo [ref=e15]:
    - generic [ref=e16]:
      - heading "Ergonomic Office Chair" [level=1] [ref=e17]
      - paragraph [ref=e18]: Office Furniture · Seating
      - paragraph [ref=e19]: An ergonomic task chair featuring a contoured fabric backrest, padded seat and armrests, a gas-lift height cylinder, and a five-star chrome base. Drag to orbit, scroll to zoom, right-drag to pan.
    - generic [ref=e20]:
      - heading "Fabric Finish" [level=2] [ref=e21]
      - generic [ref=e22]:
        - button "Charcoal Fabric" [pressed] [ref=e23]
        - button "Crimson Fabric" [ref=e24]
        - button "Sage Fabric" [ref=e25]
    - generic [ref=e26]:
      - heading "View" [level=2] [ref=e27]
      - generic [ref=e28]:
        - button "Front" [ref=e29]
        - button "Side" [ref=e30]
        - button "Top" [ref=e31]
        - button "Hide Annotations" [active] [pressed] [ref=e32]
        - button "Reset Camera" [ref=e33]
```