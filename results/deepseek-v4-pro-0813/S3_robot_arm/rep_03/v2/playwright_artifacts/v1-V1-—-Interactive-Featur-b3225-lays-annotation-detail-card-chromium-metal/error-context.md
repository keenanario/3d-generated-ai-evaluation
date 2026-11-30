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
    - button "Pedestal Base" [ref=e9] [cursor=pointer]
    - button "Elbow Actuator" [ref=e13] [cursor=pointer]
    - button "Wrist & Gripper Mount" [ref=e17] [cursor=pointer]
  - button "Reset camera" [ref=e20] [cursor=pointer]: Reset Camera
  - generic [ref=e21]:
    - generic [ref=e22]:
      - heading "Industrial Coating" [level=3] [ref=e23]
      - generic [ref=e24]:
        - button "Industrial Orange" [ref=e25] [cursor=pointer]
        - button "Stealth Charcoal" [ref=e27] [cursor=pointer]
        - button "Olive Green" [ref=e29] [cursor=pointer]
    - generic [ref=e31]:
      - heading "Annotations" [level=3] [ref=e32]
      - button "Hide Hotspots" [active] [pressed] [ref=e33] [cursor=pointer]
    - generic [ref=e34]:
      - heading "Camera Views" [level=3] [ref=e35]
      - generic [ref=e36]:
        - button "Front" [ref=e37] [cursor=pointer]
        - button "Side" [ref=e38] [cursor=pointer]
        - button "Top" [ref=e39] [cursor=pointer]
  - generic [ref=e40]:
    - generic [ref=e41]: Industrial Robotics
    - heading "Articulated Robot Arm" [level=2] [ref=e42]
    - paragraph [ref=e43]: A multi-axis articulated robot arm featuring a rotating turret, shoulder and elbow joints, and a two-finger gripper for precision pick-and-place tasks.
```