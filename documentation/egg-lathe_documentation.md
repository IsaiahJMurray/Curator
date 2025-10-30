# Egg‑Lathe: An Automated Pysanky Lathe

Automating the art of Ukrainian egg dying (Pysanky) with a custom-built lathe, embedded firmware, and a cross‑platform driver application. This project merges mechanical design, electronics, and software into a cohesive, reproducible system that can generate intricate line patterns on rotating eggs.

Link to Fusion 360 production CAD: https://a360.co/3VEWWg4

Table of Contents
- Overview
- Highlights
- System Architecture
- Repository Structure
- Hardware
  - Mechanical design
  - Electronics and wiring
  - Fabrication files
- Firmware
  - Build and deploy
  - Serial command protocol
  - Function-by-function breakdown
- Driver Application (Python)
  - Installation
  - Running the app
  - GUI and workflow
  - Pattern generators
  - Core data structures
  - Function-by-function breakdown
- Usage Guide
  - Quick start
  - Building custom patterns
  - Serial command examples
- Troubleshooting
- Design notes and limitations
- Acknowledgments

Overview
Egg‑Lathe is a creative engineering project designed to automate Pysanky—the traditional Ukrainian process of wax-resist egg decoration. The system consists of:

- A compact mechanical lathe designed in Fusion 360, with laser‑cut and 3D‑printed parts.
- Embedded firmware running on an Arduino-compatible board driving two stepper axes (linear and rotary) via an Adafruit Motor Shield, with a homing switch and an LED matrix for status/telemetry.
- A Python desktop application (PyQt5 + Pygame) for simulation, preview, serial control, and generation of parametric movement patterns.

Highlights
- Fully reproducible hardware with provided CAD, STL, and SVG fabrication files
- Robust firmware with a simple serial command protocol for movement/calibration/config
- Desktop driver app supporting real-time preview, simulation, and layered patterns
- Modular pattern generators: sine bands, zig-zag, circles, lon/lat grids, and random walks
- Visual ETA, serial feedback, and manual movement controls in UI

System Architecture
- Hardware
  - Rotary axis: rotates the egg
  - Linear axis: moves tool/pen along the egg length
  - Limit switch for homing the linear axis
  - MAX72xx LED matrix (via LedControl) for status and coordinates
  - Adafruit Motor Shield drives two stepper motors

- Firmware (Arduino)
  - Serial-controlled state machine
  - Commands: calibrate, move X/Y, wait/breakwait, set speed/step mode/manual input
  - Manual joystick mode via analog inputs A0/A1
  - LED display shows messages and X/Y position snapshots

- Desktop Driver (Python)
  - PyQt5 GUI for connect/execute/simulate/manual controls
  - Pygame preview of paths with layer coloring
  - Serial command queue and acknowledgment handling
  - Pattern generation utilities produce sequences of movement commands

Repository Structure
- README.md – Project introduction and image links
- Production/
  - Lathe Hardware/
    - Egg Lathe.f3d – Fusion 360 master model
    - EggLatheVariableEgg Drawing v0.pdf – Drawing/assembly
    - Fabrication/
      - Laser Cutting/*.svg – Side panels, gaskets, braces, etc.
      - Printing/*.stl – Brackets, mounts, clamps, egg chuck, linear axis components
    - Renders/ – Renders and an explosion animation
    - egglathe serial.csv – Supporting data
  - Lathe Firmware/Egg_Lathe/
    - Egg_Lathe.ino – Main firmware
    - CommandMapping.h – Serial command string definitions (see Protocol)
  - Lathe Application/
    - main.py – Builds a demo queue and launches the app
    - structure.py – PyQt5 GUI and app runtime
    - commands.py – Command and Queue classes, Pygame preview, pattern utilities
    - Images/ – GUI icons
- init test/ – Early iteration of the application (legacy code)
- Tools and artifacts (root)
  - seriallisten.py – Serial helper
  - filetoimage.py, hexToRGB.py – Utilities
  - Various PNGs illustrating outputs and file mappings

Hardware

Mechanical Design
- CAD: Fusion 360 master file (Egg Lathe.f3d) and drawing PDF with interfaces and dimensions
- 3D-printed parts include:
  - Egg chuck, bearing braces/clamps, linear bushings, Arduino mount, brackets, etc.
- Laser-cut parts include:
  - Left/Right side panels, spacers, motor buffers, handle holders, gaskets, braces, bumpers, base plate, etc.

Electronics and Wiring
Primary components:
- Arduino-compatible microcontroller
- Adafruit Motor Shield for dual stepper drivers
- 2x stepper motors (200 steps/rev assumed in firmware)
- Limit switch (linear axis homing) on D7 (INPUT_PULLUP)
- MAX72xx LED matrix module driven by LedControl (DIN=12, CLK=11, CS=10)
- Optional analog joystick (or potentiometers) on A0/A1 for manual control

Reference wiring table:
- Stepper Rotary: Adafruit Motor Shield Port 1 (AFMS.getStepper(200, 1))
- Stepper Linear: Adafruit Motor Shield Port 2 (AFMS.getStepper(200, 2))
- Limit Switch: D7 -> Normally Open to GND (trigger = LOW due to INPUT_PULLUP)
- LED Matrix (MAX72xx via LedControl):
  - DIN -> D12
  - CLK -> D11
  - CS/LOAD -> D10
- Manual Inputs:
  - Analog X -> A0
  - Analog Y -> A1

Fabrication Files
- Laser Cutting SVGs: ready for 2D fabrication; file names describe intended part and multiplicity
- Printing STLs: optimized to print structural brackets and articulated elements
- Renders: visual reference, plus an explodable assembly animation

Firmware

Build and Deploy
1. Open Production/Lathe Firmware/Egg_Lathe/Egg_Lathe.ino in Arduino IDE.
2. Required libraries:
   - Adafruit_MotorShield
   - LedControl
3. Board and Port:
   - Select your Arduino board and correct serial port
4. Upload:
   - Click Upload; serial monitor should print “Ready” after startup and calibration prompt

Serial Command Protocol
Commands originate from the Python app and are parsed by the firmware. The CommandMapping.h file defines exact prefixes. From the Python implementation and firmware usage, the following patterns are used:

- Movement
  - Linear X move: C-MX <steps>
  - Rotary Y move: C-MY <steps>
- Calibration (home linear axis): C-CB
- Configuration (examples inferred from set()):
  - C-CS:steptype micro|double|inter|single
  - C-CS:speed <int>
  - C-CS:input enabled|disabled
- Wait/breakwait:
  - C-W <key>
  - C-BW <key> to release wait; FORCEBREAKWAIT to emergency release
- Status:
  - getState returns current state string (idle/waiting/calibrating)
  - Command complete signal from firmware: -CC

Note: Exact strings depend on CommandMapping.h. The examples above match observed usage in the Python app and firmware. Adjust if your CommandMapping.h differs.

Function-by-Function (Firmware)
- setup()
  - Initializes serial (9600), Adafruit motor shield, limit switch
  - Sets stepper speeds (SPEED and SPEED/2)
  - Stores analog baselines for manual X/Y inputs (A0/A1)
  - Wakes MAX72xx, sets intensity, clears display
  - Displays “CAL”, then calls calibrateMachine()

- loop()
  - Reads analog deltas from baseline (A0/A1)
  - Updates displayText showing “HELLO EGG” or xPos/yPos via formatIntegers
  - If manualControl, calls processMovement(xValue, yValue)
  - If serial input available, reads line and processCommand()

- processMovement(int xValue, int yValue)
  - Implements joystick threshold control (limit=100)
  - Moves linear one step at a time within bounds [0..200]
  - Rotates egg in single-step increments for Y axis

- calibrateMachine()
  - Drives linear axis backward until LIMIT_SWITCH goes LOW
  - Sets xPos=0; state transitions: calibrating -> idle

- processCommand(String command)
  - Parses serial commands using CommandMapping prefixes
  - Supports calibrate, getState, move X/Y, wait, and set(key, value)
  - Prints CommandComplete token when finished

- set(String key, String value)
  - Configures:
    - STEPTYPE: MICROSTEP, DOUBLE, INTERLEAVE, SINGLE
    - SPEED: updates stepper target speeds (linear and rotary=SPEED/2)
    - Input (manualControl): enabled/disabled

- wait(String unlock)
  - Enters blocking loop until matching breakwait or FORCEBREAKWAIT is received
  - Responds to getState and ignores other commands while waiting

- moveLinear(int steps, bool direction)
  - Updates xPos by +/-|steps|, steps motor accordingly, prints status

- rotateEgg(int steps, bool direction)
  - Updates yPos by +/-|steps|, steps motor accordingly, prints status

- displayString(String str)
  - Displays up to 8 characters on LED matrix using LedControl rows

- charToSegment(char c)
  - Maps digits and a subset of letters to 7‑segment-style bit patterns (used per row)

- formatIntegers(int a, int b)
  - Left-pads/truncates each integer to 4 chars and concatenates to 8‑char display

Driver Application (Python)

Installation
- Python version: 3.10+ recommended (repo pyc suggests 3.11)
- Dependencies:
  - pip install pyqt5 pygame pyserial
- OS notes:
  - macOS/Linux: Serial devices like /dev/cu.usbmodemXXX
  - Windows: Serial devices like COM3, COM4, etc.

Running the App
- Navigate to Production/Lathe Application
- Command:
  - python main.py
- main.py builds a demo command queue (calibrate, moves, pattern sequences), then runs the GUI.

GUI and Workflow
The PyQt5 application provides:
- Live Preview (Pygame-rendered)
  - Shows the toolpath, with distinct colors per layer
  - Can visualize execution progress and bounds
- Console status text and ETA counter
- Connect button
  - Attempts to open serial at 9600 baud (default port hard-coded as /dev/cu.usbmodem101; update as needed)
- Execute button
  - Sends queued commands to firmware, awaits acknowledgments
- Simulation button
  - Runs the queue without hardware, stepping through commands visually
- MovementControlPanel
  - Arrow buttons send immediate jog commands (moveX/moveY)
  - Home button sends a calibration command

Pattern Generators
Available in the pattern utilities module:
- SineBand(amplitude, frequency, layer=0, steps=STEPS)
  - Generates sinusoidal modulation along Y with small X oscillation
- Circle(radius, layer=0, resolution=None, center=True)
  - Approximates a circle using differential moves; optional centering
  - Handles fractional overflow to improve roundness with integer steps
- ZigZagBand(amplitude, frequency, layer=0, steps=STEPS)
  - Alternating X movement producing a zig-zag with controllable frequency
- Band(thickness=1, steps=STEPS)
  - Stacks straight-line bands with step‑wise offsets
- LonLatLines(londiv=10, latdiv=10, layer=None, steps=(STEPS,STEPS))
  - Creates a grid of longitudinal/latitudinal lines (good calibration pattern)
- RandomWalk(iterations=100, distancebounds=(1,10), pos=(0,0), layer=None, clipping=(True,False), vertchance=1, circlechance=0)
  - Produces stochastic movement with optional circle insertions, boundary clipping

Core Data Structures
Command
- Purpose: Encapsulates a high-level action (move, calibrate, raw serial)
- Constructor signature:
  - Command(type, value="None", layer=0, split_pattern=r"[\{\[\|\]\}]")
- Behavior:
  - type="move" converts value=(dx,dy) to two serial commands: C-MX <dx>, C-MY <dy>
  - type in ["cal", "calibrate"] emits C-CB
  - type="raw" splits raw string into command chunks via regex (for low-level control)
- Key methods:
  - execute(serial): writes each command and waits for -CC
  - send_command(command, ser): blocks with timeout, prints responses

Queue
- Purpose: Manage a sequence of Command objects; track layers and position
- add(command_or_list):
  - Accepts a Command or list of Commands; auto-assigns layers when unspecified
  - Maintains current position; resets to (0,0) on calibrate
- execute(serial, window=None):
  - Iterates commands, sends them, updates GUI progress/ETA if window provided
  - Averages command execution time for ETA
- previewPygame(bounds=(False,True), interleave=False, surface=None, executionIndex=None):
  - Renders the toolpath:
    - Bounds handling/wrapping for X/Y
    - Layer-based coloring (HSV)
    - Stepped-lines look for clarity
- get_layer_colors():
  - Assigns high-contrast HSV colors to layers

GUI MainWindow (structure.py)
- Key elements:
  - QLabel image preview (receives Pygame surface)
  - Console text and ETA labels
  - Connect/Execute/Simulate buttons
  - MovementControlPanel (up/down/left/right/home)
- Important methods:
  - connectSerial(port='/dev/cu.usbmodem101'): opens serial; update as needed
  - executeButtonClicked(): runs queue execution when connected
  - startSimulation()/stopSimulation()/simulate(): timer-driven simulation
  - previewPaths(progress=None): calls queue.previewPygame for rendered pixmap
  - updateConsoleText(): shows status; recomputes ETA based on average command time

Function-by-Function (Application)

main.py
- Builds a demo Queue:
  - Calibrates, moves, generates layered ZigZagBand and SineBand sequences
  - Runs the GUI via run(queue)

structure.py (GUI)
- class MainWindow(QMainWindow)
  - updatePreview(): refresh preview only on progress change
  - startSimulation()/stopSimulation(): toggle QTimer
  - simulate(): increment progress; update console; estimate command time
  - updateAll(): batch update UI and preview
  - previewPaths(): render via Pygame and display in QLabel
  - updateExecuteButton(): swap Connect/Execute actions based on serial presence
  - connectSerial(): open pyserial port; update UI
  - executeButtonClicked(): run queue.execute
  - updateConsoleText(): console text + ETA calculation
  - pygameSurfaceToQPixmap()/displayPygameSurface(): convert and display
  - class MovementControlPanel(QWidget)
    - moveUp()/moveDown()/moveLeft()/moveRight()/moveHome(): send jog/calibrate commands if connected
    - movementSend(command): executes immediately; updates console
- run(queue): instantiate app/window and exec_()

commands.py (Commands, Queue, Preview, Patterns)
- Constants:
  - STEPS = 200
  - interleave = False
  - COMMAND_TIME = 663723456 (ns baseline for ETA)
- class Command: see Core Data Structures
- class Queue: see Core Data Structures
- previewPygame(): implements layered rendering, bounds wrapping, stepped-lines
- preview(): turtle graphics preview (legacy/alt)
- Pattern functions:
  - SineBand, Circle, ZigZagBand, Band, LonLatLines, RandomWalk (see Pattern Generators)

Usage Guide

Quick Start
1. Hardware
   - Assemble per Fusion 360 and fabrication files
   - Wire motors to Adafruit Motor Shield (rotary on port 1, linear on port 2)
   - Wire limit switch to D7/ground (normally open)
   - Connect LED matrix to pins 12/11/10
   - Optional joystick/pots to A0/A1

2. Firmware
   - Install libraries; upload Egg_Lathe.ino
   - Open Serial Monitor; expect “Ready” and auto-calibration on boot

3. Application
   - pip install pyqt5 pygame pyserial
   - python main.py
   - In GUI:
     - Click Connect (update port in code if needed)
     - Click Simulate to preview
     - Click Execute to run on hardware
     - Use arrow buttons for manual jogs; Home to calibrate

Building Custom Patterns
- Edit Production/Lathe Application/main.py to construct your pattern queue:
  Example:
  ```python
  from commands import *
  from structure import *
  from application import *

  queue = Queue()
  queue.add(Command("calibrate"))
  # Draw concentric circles
  for r in range(10, 60, 10):
      queue.add(Circle(radius=r, layer=0 if r % 20 else 1))

  # Add a zig-zag band
  queue.add(ZigZagBand(amplitude=8, frequency=6, layer=2))

  run(queue)
  ```
- Common tips:
  - Use layers to differentiate passes/colors in preview
  - Insert periodic calibrate commands to realign axes
  - Keep X movements within [0..STEPS] (default 200) or enable wrapping in preview
  - Tune amplitudes and frequencies based on real hardware limits

Serial Command Examples
Note: These strings come from the Command/Queue implementation and firmware parser.

- Calibrate (home):
  - C-CB

- Move linear X by +20 steps, Y by -5:
  - C-MX 20
  - C-MY -5

- Configure steptype and speed:
  - C-CS:steptype micro
  - C-CS:speed 40

- Toggle manual input:
  - C-CS:input enabled
  - C-CS:input disabled

- Wait until break key “abc123”:
  - C-W abc123
  - To break: C-BW abc123 (or FORCEBREAKWAIT)

- Command completion response:
  - -CC

Troubleshooting
- Cannot connect to serial
  - Update port in connectSerial (structure.py) to your platform device (e.g., COM3, /dev/ttyACM0)
  - Ensure Arduino IDE serial monitor is closed
- Motors don’t move
  - Verify Adafruit Motor Shield power and motor connections
  - Check SPEED/STEPTYPE configuration via commands
  - Confirm CommandComplete (-CC) is received after each command
- Homing never completes
  - Check limit switch wiring: D7 with INPUT_PULLUP expects a LOW when pressed
  - Invert switch wiring if needed
- LED display garbled
  - Confirm MAX72xx wiring to 12/11/10 and LedControl library installed
- Preview doesn’t match real motion
  - Ensure STEPS constant matches your mechanical reality
  - Large fractional moves are rounded—tune pattern parameters accordingly

Design Notes and Limitations
- Fixed port string in GUI (defaults to /dev/cu.usbmodem101); change per-machine
- SPEED is set via integer parsing in firmware even though declared float
- LED “7‑segment style” mapping is rendered to an 8x8 matrix—legibility varies by character
- Movement domain for X is enforced in manual mode [0..200]; preview wraps optionally
- Command timeout in Python side is ~5 seconds per command; adjust if long moves
- No explicit license file present in the repo at time of writing

Acknowledgments
- Author: LoveAsAConstruct
- Libraries:
  - Adafruit_MotorShield, LedControl (Arduino)
  - PyQt5, Pygame, PySerial (Python)
- Inspiration: The cultural practice of Pysanky and the intersection of craft and automation

Appendix

Ports and Parameters Table
| Component            | Default Pin/Port       | Notes                                      |
|---------------------|-------------------------|--------------------------------------------|
| Stepper Rotary      | AFMS Port 1             | 200 steps/rev configured                   |
| Stepper Linear      | AFMS Port 2             | 200 steps/rev configured                   |
| Limit Switch        | D7 (INPUT_PULLUP)       | LOW when pressed                           |
| LED Matrix (MAX72xx)| DIN=12, CLK=11, CS=10   | LedControl(DIN=12,CLK=11,CS=10,devices=1)  |
| Analog X/Y Inputs   | A0, A1                  | Manual jog threshold around 100            |
| Serial Speed        | 9600 baud               | Line‑delimited commands, -CC on complete   |

Example: End-to-End Minimal Program (Python)
```python
# Minimal runner: home, draw a band, and finish
from commands import *
from structure import *

q = Queue()
q.add(Command("calibrate"))
q.add(Band(thickness=3, steps=150))  # three horizontal lines
run(q)
```

Example: Manual Serial Session (for debugging)
```text
C-CB
-CC
C-MX 50
-CC
C-MY 200
-CC
C-CS:speed 40
-CC
getState
idle
```

This document is suitable for a portfolio-ready presentation and should enable reproduction, extension, and critical evaluation of the Egg‑Lathe system. If you’d like, I can tailor the README to a specific audience (engineering hiring managers, artists/makers, or academic reviewers) and add a bill of materials or detailed wiring diagram.