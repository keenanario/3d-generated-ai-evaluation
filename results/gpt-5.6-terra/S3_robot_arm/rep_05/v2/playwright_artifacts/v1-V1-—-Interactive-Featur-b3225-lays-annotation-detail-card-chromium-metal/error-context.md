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
  - region "Interactive articulated robot arm model" [ref=e4]:
    - generic [ref=e5]:
      - button "Pedestal Base" [ref=e9] [cursor=pointer]
      - button "Elbow Actuator" [ref=e13] [cursor=pointer]
      - button "Wrist & Gripper Mount" [ref=e17] [cursor=pointer]
    - complementary "Viewer controls" [ref=e20]:
      - paragraph [ref=e21]: 3D asset viewer
      - button "Reset camera" [ref=e22] [cursor=pointer]:
        - generic [aria-hidden] [ref=e23]: ↺
        - text: Reset camera
      - region "Camera views" [ref=e24]:
        - generic [ref=e25]: Camera view
        - generic [ref=e26]:
          - button "Front" [ref=e27] [cursor=pointer]
          - button "Side" [ref=e28] [cursor=pointer]
          - button "Top" [ref=e29] [cursor=pointer]
      - region "Arm coating color" [ref=e30]:
        - generic [ref=e31]: Arm coating
        - generic [ref=e32]:
          - button "Industrial Orange" [pressed] [ref=e33] [cursor=pointer]
          - button "Stealth Charcoal" [ref=e35] [cursor=pointer]
          - button "Olive Green" [ref=e37] [cursor=pointer]
      - button "Hide annotations" [active] [pressed] [ref=e39] [cursor=pointer]
      - paragraph [ref=e40]: Drag to orbit · Scroll to zoom · Right-drag to pan
  - region "Articulated Robot Arm" [ref=e41]:
    - paragraph [ref=e42]: Industrial automation
    - heading "Articulated Robot Arm" [level=1] [ref=e43]
    - generic [ref=e44]:
      - generic [ref=e45]:
        - term [ref=e46]: Category
        - definition [ref=e47]: Robotics · Manipulator
      - generic [ref=e48]:
        - term [ref=e49]: About
        - definition [ref=e50]: A six-axis industrial arm designed for precise, repeatable material handling and assembly tasks.
```