# Egg Lathe: A CNC Pysanky (Egg-Dyeing) Machine

Automating the traditional Ukrainian art of Pysanky with a CNC-style lathe. This project integrates custom hardware, embedded firmware, and a Python-based control application to generate repeatable, complex patterns on eggs. It also includes companion visualization utilities used for a postmortem poster (binary-to-image tools), which are documented separately from the core system.

- Author: LoveAsAConstruct
- Repository: https://github.com/LoveAsAConstruct/Egg-Lathe
- Fusion 360 Assembly: https://a360.co/3VEWWg4

---

## Table of Contents

- [Overview](#overview)
- [Key Features](#key-features)
- [System Architecture](#system-architecture)
- [Hardware](#hardware)
  - [Fabrication Files](#fabrication-files)
  - [Bill of Materials (High-Level)](#bill-of-materials-high-level)
  - [Mechanical Notes](#mechanical-notes)
- [Firmware](#firmware)
  - [Setup & Libraries](#setup--libraries)
  - [Core Behaviors](#core-behaviors)
  - [Pins, Ports & Devices](#pins-ports--devices)
- [Host Software (Python)](#host-software-python)
  - [Application Structure](#application-structure)
  - [GUI (PyQt5) Overview](#gui-pyqt5-overview)
  - [Core Classes & Functions](#core-classes--functions)
  - [Patterns & Generators](#patterns--generators)
  - [Command Protocol (PC ↔ Arduino)](#command-protocol-pc--arduino)
- [Installation & Setup](#installation--setup)
  - [Firmware Upload](#firmware-upload)
  - [Python Environment](#python-environment)
  - [Running the Application](#running-the-application)
- [Usage Guide](#usage-guide)
  - [Connecting](#connecting)
  - [Manual Movement](#manual-movement)
  - [Simulating and Previewing](#simulating-and-previewing)
  - [Executing Patterns](#executing-patterns)
- [Visualization Utilities (Separate from Core)](#visualization-utilities-separate-from-core)
- [Design Decisions & Rationale](#design-decisions--rationale)
- [Troubleshooting](#troubleshooting)
- [Roadmap & Future Work](#roadmap--future-work)
- [Credits](#credits)
- [License](#license)

---

## Overview

Egg Lathe is a compact CNC system that rotates and linearly translates an egg to apply dye in controllable patterns. It features:

- A hybrid egg chuck designed with cast silicone, TPU, and PETG for gentle yet secure gripping.
- Two stepper-driven axes (rotary + linear) controlled by an Arduino via an Adafruit Motor Shield.
- A custom serial protocol enabling the host application to send precise motion commands and receive confirmations.
- A Python-based GUI for connecting to the device, previewing toolpaths, simulating execution, and manual jogging.
- Pattern generators (sine/zigzag bands, circles, long/lat gridlines, random walk) that compose complex paths programmatically.

A separate set of visualization scripts convert binary files and data into RGB images; these are used for analytical and presentation purposes and do not affect the device operation.

---

## Key Features

- CNC-like motion control for eggs using stepper motors
- Custom egg chuck combining silicone + flexible/rigid prints
- Homing and calibration with limit switch
- Host-side path generation with layering and visual preview
- Serial command protocol with acknowledgments
- Manual control via on-device analog inputs or GUI jogging
- Postmortem binary visualization utilities (separate)

---

## System Architecture

High-level data flow:

1. User creates a queue of pattern commands in Python.
2. GUI previews the full toolpath and/or simulates execution steps.
3. On Execute, the host streams serial commands to Arduino.
4. Firmware interprets commands, drives motors (linear + rotary), and returns command-complete markers.
5. The result is a precise, repeatable dye pattern on the egg surface.

---

## Hardware

- Materials: 3D printed plastics (PETG, TPU), wood frame/components.
- Custom chuck: Cast silicone interface + TPU/PETG structure for controlled compliance.
- Mechanisms: 
  - Linear axis (stepper-driven, limit switch for homing)
  - Rotary axis (stepper-driven to spin egg)

Fusion 360 models, renders, and fabrication files are included in the repository.

### Fabrication Files

- 3D Prints (STL), e.g.:
  - Arduino Mount.stl
  - Bearing Brace.stl, Bearing Brace Clamp.stl
  - Linear Axis Base.stl, Linear Axis Mount.stl, Linear bushing.stl
  - Egg Chuck.stl
  - Brackets and clamps for assembly

- Laser Cutting (SVG), e.g.:
  - LeftSide.svg, RightSide.svg
  - FrontBrace.svg, FrontBumper.svg, BottomBumper.svg
  - EggBase.svg, TopChuckSlide.svg
  - Gaskets/spacers (SideGasket.svg, Spacerotron.svg)
  - Misc. braces (BeltBraceR.svg, BeltBraceBrace.svg)

- Renders:
  - ExplosionAnimation.mp4
  - PNG renders for portfolio views

- Fusion 360:
  - Egg Lathe.f3d (Binary file, open in Fusion 360)
  - Engineering drawing: EggLatheVariableEgg Drawing v0.pdf

### Bill of Materials (High-Level)

- 2x Stepper motors (200 steps/rev assumed)
- Adafruit Motor Shield (V2) + Arduino compatible board
- Power supply for steppers (per motor specs)
- Limit switch (digital input)
- 7-segment LED module (via MAX7219 or similar, driven by LedControl)
- Mechanical materials: PETG/TPU filaments, wood, hardware (bearings, shafts, screws)
- Silicone casting materials for chuck interface

Note: Exact quantities and part numbers depend on design choices and are implicit in the Fusion assembly and fabrication files.

### Mechanical Notes

- The chuck uses a compliant interface to avoid cracking eggs while providing sufficient grip.
- The linear axis homes to a limit switch before operations.
- The working envelope is modeled around STEPS=200 units in software (see firmware/software), used for path generation and preview bounds.

---

## Firmware

File: Production/Lathe Firmware/Egg_Lathe/Egg_Lathe.ino

The Arduino firmware handles:
- Motor control via Adafruit Motor Shield
- Homing/calibration logic
- Serial command parsing and state management
- Manual control via analog input (for bench testing/jogging)
- A 7-segment display for feedback

### Setup & Libraries

Required Arduino libraries:
- Adafruit_MotorShield (with Adafruit_MS_PWMServoDriver)
- LedControl (for the 7-segment display)

Includes:
- CommandMapping.h (defines protocol strings/prefixes)
- LedControl wiring on pins: DIN=12, CLK=11, CS=10

### Core Behaviors

- Homing: On startup, displays “CAL” on LED and moves linear axis toward a limit switch (pin 7) to find home (xPos = 0).
- Manual Control: Reads analog inputs A0, A1; deviations beyond a threshold trigger jogging in X/Y.
- Serial Protocol: Receives commands like C-MX {steps}, C-MY {steps}, C-CB (calibrate), and configuration commands to change speed/microstepping.
- Status Display: LED shows either “HELLO EGG” or x/y positions (formatted to 8 chars: 4 for X, 4 for Y).
- Command Completion: Sends a completion token (“-CC”) after handling commands so the host can proceed.

### Pins, Ports & Devices

| Purpose             | Pin/Port                           |
|---------------------|------------------------------------|
| Limit Switch        | D7 (INPUT_PULLUP)                  |
| Manual X input      | A0                                 |
| Manual Y input      | A1                                 |
| LED Control DIN     | D12                                |
| LED Control CLK     | D11                                |
| LED Control CS      | D10                                |
| Linear Stepper      | Adafruit Motor Shield Port 2       |
| Rotary Stepper      | Adafruit Motor Shield Port 1       |

Stepper Settings:
- Step types: SINGLE, DOUBLE (default), INTERLEAVE, MICROSTEP (configurable via serial)
- Speed: configurable via serial (default SPEED ≈ 10)

---

## Host Software (Python)

Directory: Production/Lathe Application/

Python-based application for:
- Generating drawing/motion paths
- Queuing and executing commands
- Visual preview (Turtle/Pygame)
- GUI control (PyQt5) for connectivity, jogging, and simulation

### Application Structure

Files:
- main.py – Example program constructing a queue of commands/patterns and launching GUI.
- application.py – GUI application (PyQt5) and run() wrapper.
- structure.py – Core Command/Queue classes, preview utilities, and drawing logic.
- commands.py – Pattern generators and drawing primitives (naming is split; see functions below).
- Images/ – UI icons (arrow icons for movement panel)

Note: Some function groupings are split across files named “application.py” and “structure.py”. The functional overview below reflects what’s inside, not strictly the file names.

### GUI (PyQt5) Overview

Class: MainWindow
- Panels:
  - Preview viewport (Pygame surface embedded into PyQt via QPixmap)
  - Console text (current command/status)
  - ETA panel (estimates time based on average command duration)
  - MovementControlPanel with directional buttons (Up/Down/Left/Right/Home)
- Actions:
  - Connect to serial device (default port '/dev/cu.usbmodem101', configurable in code)
  - Simulate (steps through the queue without serial, updates preview/ETA)
  - Execute (streams commands to firmware)
- Preview:
  - Uses Queue.previewPygame(...) to draw the path with layer-based colors
  - Can show partial execution progress (executionIndex)

Helper:
- run(queue): Boots the PyQt application with provided queue

### Core Classes & Functions

File: structure.py (core logic)

- Constants:
  - STEPS = 200 (working envelope for preview and path planning)
  - interleave = False (when True, scales movement for finer stepping)
  - COMMAND_TIME (nanoseconds accumulator used for ETA)

- class Command:
  - Types: "raw", "move", "cal"/"calibrate"
  - For move: rounds movement (x,y) to integers (or halves if interleave True)
  - Serial encoding:
    - move: emits two commands
      - C-MX {dx}
      - C-MY {dy}
    - calibrate: emits
      - C-CB
    - raw: splits raw string payload on delimiters into subcommands
  - execute(serial): sends each subcommand and waits for "-CC" response (with a 5s timeout guard)

- class Queue:
  - add(command or list[Command]):
    - Supports flattening lists
    - Auto-assigns layer index if layer is None
    - Tracks position and length
  - execute(serial, window=None):
    - Streams commands, updates ETA/console if a GUI window is provided
  - get_layer_colors():
    - Generates distinct, vivid layer colors using HSV spread
  - previewPygame(bounds=(xWrap,yWrap), interleave=False, surface=None, executionIndex=None):
    - Renders the queued commands to a Pygame surface with boundary handling (wraps Y by default)
    - Draws as stepped lines (horizontal then vertical) to match motion discretization
  - preview(bounds=(True,True)):
    - Turtle-based preview (alternative)

File: application.py (pattern set A) – Generators and helpers

- SineBand(amplitude, frequency, layer=0, steps=STEPS) -> list[Command]
  - Creates a band with sinusoidal modulation in X as Y increases

- Circle(radius, layer=0, resolution=None, center=True) -> list[Command]
  - Generates a circular path using the derivative of parametric equations
  - Center=True moves to circle edge, draws full circle with rounding compensation, and corrects drift

- ZigZagBand(amplitude, frequency, layer=0, steps=STEPS) -> list[Command]
  - Produces a band with X zigzags while moving in Y
  - Accumulates fractional movement and emits when rounding thresholds exceeded

- Band(thickness=1, steps=STEPS) -> list[Command]
  - Draws a rectangular band by sweeping Y then stepping X, repeated by thickness

- LonLatLines(londiv=10, latdiv=10, layer=None, steps=(STEPS, STEPS)) -> list[Command]
  - Draws longitude/latitude-like gridlines over the working envelope
  - Includes calibration before each axis sweep

- RandomWalk(iterations=100, distancebounds=(1,10), pos=(0,0), layer=None, clipping=(True,False), vertchance=1, circlechance=0) -> list[Command]
  - Randomly moves in X or Y within distances; optional clipping; random circle insertion

File: application.py (GUI) – MainWindow and run()

- class MainWindow(QMainWindow)
  - previewPaths(progress=None)
  - connectSerial(port='/dev/cu.usbmodem101'): opens serial, sets state
  - executeButtonClicked(): calls queue.execute(self.serial, window=self)
  - simulate()/startSimulation()/stopSimulation()
  - MovementControlPanel(QWidget):
    - moveUp/Down/Left/Right/Home → emits single-step Command to firmware if connected

### Patterns & Generators

Patterns are composed into a Queue and executed. Example (main.py):

```python
from commands import *
from structure import *
from application import *

queue = Queue()
queue.add(Command("calibrate"))
queue.add(Command("move", (200, 0)))

# Zigzag bands
for i in range(0, 8):
    queue.add(ZigZagBand(10 * i, 10))

queue.add(Command("calibrate"))
queue.add(Command("move", (100, 0)))

# Sine bands with increasing frequency
for i in range(0, 5):
    queue.add(Command("calibrate"))
    queue.add(Command("move", (100, 0)))
    queue.add(SineBand(7, 2 ** i))

queue.add(Command("calibrate"))

# Final band sweeps
for i in range(0, 7):
    queue.add(Command("move", (i * 2, 0)))
    queue.add(Band())

run(queue)
```

This builds a layered path consisting of calibrations, translations, and banded patterns before launching the GUI and preview.

### Command Protocol (PC ↔ Arduino)

Host emits string commands, one per line; firmware processes and responds with completion tokens.

Protocol (as used by software):
- Calibrate:
  - PC → Arduino: `C-CB`
  - Arduino runs homing routine and responds with `-CC`

- Movement:
  - PC → Arduino: `C-MX {dx}`
  - PC → Arduino: `C-MY {dy}`
  - For each, Arduino moves the respective axis and responds per command with `-CC`
  - Command.movement is integer-rounded (or scaled if interleave=True)

- Configuration (firmware-supported, sent as single lines):
  - Step type: `C-SET:STEPTYPE micro|double|inter|single`
  - Speed: `C-SET:SPEED {value}`
  - Manual input toggle: `C-SET:INPUT enabled|disabled`
  - Firmware prints status responses (prefixed per CommandMapping.h) and ends with `-CC`

- Wait/Breakwait (in firmware):
  - `C-WT {key}` enters wait loop until `C-BW {key}` or `FORCEBREAKWAIT` is received

- Status:
  - `getState` returns firmware state (idle/waiting/calibrating)

Note: `CommandMapping.h` defines detailed string prefixes (CommandPrefix, MovementPrefix, etc.).

---

## Installation & Setup

### Firmware Upload

1. Open `Production/Lathe Firmware/Egg_Lathe/Egg_Lathe.ino` in Arduino IDE.
2. Install required libraries:
   - Adafruit Motor Shield V2
   - LedControl
3. Verify wiring:
   - Steppers on Motor Shield ports 1 (rotary) and 2 (linear)
   - Limit switch on D7 (INPUT_PULLUP)
   - LED module on pins 12/11/10 with LedControl
4. Upload to the Arduino.

### Python Environment

Recommended: Python 3.10+ (project has 3.11 bytecode in __pycache__)

Install dependencies:
```bash
pip install pyqt5 pygame pyserial pillow numpy matplotlib pandas
```

Additional (optional):
- turtle is part of standard library (for alternate previews)

### Running the Application

```bash
cd "Production/Lathe Application"
python3 main.py
```

- Ensure the serial port in the GUI code matches your system (default: `/dev/cu.usbmodem101` on macOS).
  - Edit `connectSerial` in the GUI file (application.py) as needed for Windows (COMx) or Linux (/dev/ttyACMx, /dev/ttyUSBx).

---

## Usage Guide

### Connecting

1. Power the device and connect via USB.
2. Launch the app (`python main.py`).
3. Click “Connect”. If successful, console shows “Connected!”.
4. If port is wrong/unavailable, update `connectSerial()` to use your device path and retry.

### Manual Movement

- Use the MovementControlPanel arrows (Up/Down/Left/Right) to jog.
- Home button issues a `C-CB` (calibrate) command.

### Simulating and Previewing

- Click “Simulate” to step through the command queue without sending serial.
- Preview updates show executed segments in black and pending segments in color-coded layers.
- ETA is estimated from average command time accumulation.

### Executing Patterns

- Build a Queue in `main.py` with your desired patterns. Example:
  ```python
  queue = Queue()
  queue.add(Command("calibrate"))
  queue.add(Circle(radius=25, layer=0))
  queue.add(ZigZagBand(amplitude=10, frequency=8, layer=1))
  run(queue)
  ```
- Connect, then click “Execute.” The host streams commands and awaits `-CC` after each subcommand.

---

## Visualization Utilities (Separate from Core)

These scripts are used for postmortem/analysis displays and are not part of the lathe control stack.

- filetoimage.py
  - Converts a file’s binary content into an RGB image by mapping bit triplets to pixel colors.
  - Example generates `firmware.png` from the firmware source.

- hexToRGB.py
  - Reads hex codes (e.g., from a CSV) and constructs a spectrogram-like image where each hex maps to an RGB pixel.
  - Useful for visual explorations of datasets.

Both tools require Pillow, NumPy, Matplotlib, and optionally Pandas for CSV handling.

---

## Design Decisions & Rationale

- Host-Side Path Generation:
  - Python is flexible for procedural pattern generation (bands, sinusoids, circles, random walks).
  - Preview capability allows rapid iteration and safety checks before execution.

- Simple, Transparent Serial Protocol:
  - Human-readable commands for debugging (C-MX, C-MY, C-CB).
  - Command completion token `-CC` ensures synchronized stepping.

- Hybrid Chuck:
  - Eggs are fragile; combining silicone with TPU/PETG provides compliance and grip.
  - Modular printing and casting enable rapid prototyping and tailored fit.

- Visual Layering:
  - Layer colors differentiate pattern segments and help debug path planning.
  - Pygame/Turtle previews speed development cycles.

---

## Troubleshooting

- Device Not Connecting:
  - Verify serial port path; confirm Arduino shows up in device manager.
  - Check baud rate (9600) matches firmware.

- No Motion / Wrong Direction:
  - Verify stepper wiring and Adafruit Motor Shield ports.
  - Check limit switch orientation and pull-up wiring.

- Firmware Unresponsive:
  - Open Arduino Serial Monitor; ensure commands start with expected prefixes (e.g., C-).
  - Confirm libraries installed and compiled without errors.

- Preview Looks Odd:
  - STEPS defaults to 200 and draws with stepped lines for clarity.
  - If your physical motion scale differs, adjust pattern parameters or STEPS.

- Command Timeout:
  - Host waits up to ~5 seconds for `-CC`. Ensure firmware prints `-CC` after each command and that serial buffering is fine.

---

## Roadmap & Future Work

- Acceleration/jerk control and richer motion planning
- Configurable serial port via settings dialog
- G-code or SVG importer for arbitrary path execution
- Toolhead/dye applicator integration logics (pressure, timing)
- Improved homing (rotary indexing sensor)
- Safety interlocks and e-stop

---

## Credits

- Mechanical Design: Fusion 360 (see linked .f3d and PDFs)
- Firmware: Arduino + Adafruit Motor Shield, LedControl
- Host Application: Python (PyQt5, Pygame, Turtle, PySerial)
- Visualization Utilities: Pillow, NumPy, Matplotlib, Pandas

Images and renders in README and repo illustrate the final build and WIP stages.

---

## License

No explicit license file found in the repository. If you plan to reuse/modify this work, please contact the author or consult the repository for updates to licensing terms.

---

## Appendix A: Example Serial Session

Example host-to-firmware session for a small move and calibrate:

```
# PC → Arduino
C-SET:SPEED 20
C-SET:STEPTYPE double
C-CB                   # home the axis
C-MX 50                # move X +50 steps
C-MY -25               # move Y -25 steps (rotate)
```

Firmware prints status and returns "-CC" after each line, enabling the host to proceed step-by-step.

---

## Appendix B: Repository Structure (Selected)

```
Egg-Lathe/
├─ README.md
├─ Production/
│  ├─ Lathe Application/
│  │  ├─ main.py
│  │  ├─ application.py              # GUI and run()
│  │  ├─ structure.py                # Command, Queue, preview
│  │  ├─ commands.py                 # Pattern generators and helpers
│  │  └─ Images/                     # Arrow icons for GUI
│  ├─ Lathe Firmware/
│  │  └─ Egg_Lathe/
│  │     ├─ Egg_Lathe.ino
│  │     └─ CommandMapping.h
│  └─ Lathe Hardware/
│     ├─ Egg Lathe.f3d               # Fusion assembly (binary)
│     ├─ EggLatheVariableEgg Drawing v0.pdf
│     ├─ Fabrication/
│     │  ├─ Laser Cutting/           # SVG panels/components
│     │  └─ Printing/                # STL parts
│     └─ Renders/
│        ├─ ExplosionAnimation.mp4
│        └─ *.PNG
├─ filetoimage.py                     # Visualization utility (postmortem)
├─ hexToRGB.py                        # Visualization utility (postmortem)
└─ patterntest/                       # Experimental pattern sources (not core)
```

This documentation consolidates the system’s hardware, firmware, and software, with an emphasis on clear communication protocols, motion control strategies, and pattern generation workflows for portfolio-quality presentation.