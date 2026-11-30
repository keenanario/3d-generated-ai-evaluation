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
  - complementary [ref=e20]:
    - paragraph [ref=e21]: Lighting · Furniture
    - heading "Articulated Desk Lamp" [level=1] [ref=e22]
    - paragraph [ref=e23]: A classic studio task lamp with a weighted round base, two articulated steel stems joined by a friction hinge, and an adjustable metal shade that focuses warm light onto your work surface.
    - list [ref=e24]:
      - listitem [ref=e25]:
        - generic [ref=e26]: Parts
        - generic [ref=e27]: 7 named nodes
      - listitem [ref=e28]:
        - generic [ref=e29]: Materials
        - generic [ref=e30]: Charcoal · Satin metal · Warm bulb
      - listitem [ref=e31]:
        - generic [ref=e32]: Source
        - generic [ref=e33]: desk_lamp_generated.glb · glTF 2.0
  - generic [ref=e34]:
    - generic [ref=e35]:
      - paragraph [ref=e36]: Camera
      - button "Front" [ref=e37] [cursor=pointer]
      - button "Side" [ref=e38] [cursor=pointer]
      - button "Top" [ref=e39] [cursor=pointer]
      - button "Reset Camera" [ref=e40] [cursor=pointer]
    - generic [ref=e41]:
      - paragraph [ref=e42]: Finish
      - button "Charcoal" [ref=e43] [cursor=pointer]
      - button "Crimson Red" [ref=e44] [cursor=pointer]
      - button "Sage Green" [ref=e45] [cursor=pointer]
    - generic [ref=e46]:
      - paragraph [ref=e47]: Annotations
      - button "Hide Annotations" [active] [pressed] [ref=e48] [cursor=pointer]
```