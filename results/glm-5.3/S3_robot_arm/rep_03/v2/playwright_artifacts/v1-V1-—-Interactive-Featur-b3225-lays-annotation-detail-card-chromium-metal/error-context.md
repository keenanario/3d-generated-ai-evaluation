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
    - generic [ref=e5]:
      - heading "3D Robot Arm Viewer" [level=1] [ref=e6]
      - paragraph [ref=e7]: Interactive articulated robot arm
  - generic [ref=e8]:
    - generic [ref=e9]:
      - button "Pedestal Base" [ref=e13] [cursor=pointer]
      - button "Elbow Actuator" [ref=e15] [cursor=pointer]
      - button "Wrist & Gripper Mount" [ref=e17] [cursor=pointer]
    - generic [ref=e18]:
      - generic [ref=e19]:
        - generic [ref=e20]: Industrial Robotics
        - heading "Articulated Robot Arm" [level=2] [ref=e21]
        - paragraph [ref=e22]: A multi-axis articulated robot arm with a rotating base, shoulder, elbow and wrist joints, and a gripper end effector. Drag to orbit, scroll or pinch to zoom, and right-drag to pan around the model.
      - generic [ref=e23]:
        - generic [ref=e24]: Coating Finish
        - generic [ref=e25]:
          - button "Industrial Orange" [ref=e26] [cursor=pointer]
          - button "Stealth Charcoal" [ref=e28] [cursor=pointer]
          - button "Olive Green" [ref=e30] [cursor=pointer]
      - generic [ref=e32]:
        - generic [ref=e33]: Inspection
        - button "Hide Annotations" [active] [pressed] [ref=e34] [cursor=pointer]
      - generic [ref=e35]:
        - generic [ref=e36]: Camera Views
        - generic [ref=e37]:
          - button "Front" [ref=e38] [cursor=pointer]
          - button "Side" [ref=e39] [cursor=pointer]
          - button "Top" [ref=e40] [cursor=pointer]
      - button "Reset Camera" [ref=e41] [cursor=pointer]
```