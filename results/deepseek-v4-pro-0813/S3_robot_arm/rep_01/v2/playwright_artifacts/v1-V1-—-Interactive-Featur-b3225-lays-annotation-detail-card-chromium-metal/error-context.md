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
  - banner [ref=e4]:
    - heading "Articulated Robot Arm Viewer" [level=1] [ref=e5]
  - main [ref=e6]:
    - generic [ref=e7]:
      - generic:
        - button "Pedestal Base" [ref=e11] [cursor=pointer]
        - button "Elbow Actuator" [ref=e14] [cursor=pointer]
        - button "Wrist & Gripper Mount" [ref=e17] [cursor=pointer]
    - generic [ref=e20]:
      - generic [ref=e21]:
        - heading "Articulated Robot Arm" [level=2] [ref=e22]
        - paragraph [ref=e23]: Industrial Robotics
        - paragraph [ref=e24]: A six-axis articulated robot arm with a rotating turret base, shoulder, elbow, and wrist joints, plus a parallel gripper. Orbit, zoom, and pan to inspect the assembly.
      - generic [ref=e25]:
        - heading "Arm Coating" [level=3] [ref=e26]
        - generic [ref=e27]:
          - button "Industrial Orange" [ref=e28] [cursor=pointer]
          - button "Stealth Charcoal" [ref=e31] [cursor=pointer]
          - button "Olive Green" [ref=e34] [cursor=pointer]
      - generic [ref=e37]:
        - heading "Camera Views" [level=3] [ref=e38]
        - generic [ref=e39]:
          - button "Front" [ref=e40] [cursor=pointer]
          - button "Side" [ref=e41] [cursor=pointer]
          - button "Top" [ref=e42] [cursor=pointer]
      - button "Reset Camera" [ref=e43] [cursor=pointer]
      - button "Hide Annotations" [active] [pressed] [ref=e44] [cursor=pointer]
```