# Instructions

- Following Playwright test failed.
- Explain why, be concise, respect Playwright best practices.
- Provide a snippet of code with the fix, if possible.

# Test info

- Name: v1.spec.ts >> V1 — Interactive Feature Evolution Acceptance Tests >> V1-01: Color switcher updates ONLY target colorable nodes
- Location: tests/v1.spec.ts:19:3

# Error details

```
Test timeout of 30000ms exceeded.
```

# Page snapshot

```yaml
- generic [ref=e3]:
  - banner [ref=e4]:
    - generic [ref=e5]:
      - generic [ref=e6]: S3
      - generic [ref=e7]:
        - heading "Articulated Robot Arm" [level=1] [ref=e8]
        - generic [ref=e9]: 6-DOF Manipulator Workstation
    - generic [ref=e10]:
      - generic [ref=e11]: READY
      - button "Toggle 3D Hotspot Annotations" [ref=e14] [cursor=pointer]:
        - generic [ref=e15]: 📍
        - generic [ref=e16]: Hide Annotations
  - main [ref=e17]:
    - generic:
      - generic [ref=e18]:
        - heading "Industrial Coating" [level=2] [ref=e20]
        - paragraph [ref=e21]: Polyurethane finish for arm chassis
        - generic [ref=e22]:
          - 'button "Industrial Orange #e85d04" [ref=e23] [cursor=pointer]':
            - generic [ref=e25]:
              - generic [ref=e26]: Industrial Orange
              - generic [ref=e27]: "#e85d04"
          - 'button "Stealth Charcoal #2b2d42" [ref=e28] [cursor=pointer]':
            - generic [ref=e30]:
              - generic [ref=e31]: Stealth Charcoal
              - generic [ref=e32]: "#2b2d42"
          - 'button "Olive Green #4f772d" [ref=e33] [cursor=pointer]':
            - generic [ref=e35]:
              - generic [ref=e36]: Olive Green
              - generic [ref=e37]: "#4f772d"
      - generic [ref=e38]:
        - heading "Camera Views" [level=2] [ref=e40]
        - paragraph [ref=e41]: Orthogonal inspection viewpoints
        - generic [ref=e42]:
          - button "👁 Front" [ref=e43] [cursor=pointer]:
            - generic [ref=e44]: 👁
            - generic [ref=e45]: Front
          - button "📐 Side" [ref=e46] [cursor=pointer]:
            - generic [ref=e47]: 📐
            - generic [ref=e48]: Side
          - button "⬒ Top" [ref=e49] [cursor=pointer]:
            - generic [ref=e50]: ⬒
            - generic [ref=e51]: Top
    - generic [ref=e52]:
      - button "Elbow Actuator" [ref=e56] [cursor=pointer]
      - button "Wrist & Gripper Mount" [ref=e62] [cursor=pointer]
```