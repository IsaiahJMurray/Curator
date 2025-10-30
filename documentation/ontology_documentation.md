# Ontology

Generative, AI-driven automation sandbox inspired by Factorio. Ontology procedurally creates industrial entities, environments, and visual assets, then simulates environmental dynamics using convolutional fields. It’s built as a modular toolkit for designing and exploring automated, resource-processing ecosystems with minimal manual content authoring.

- Project code: P-2024-001
- Author: LoveAsAConstruct
- Tech: Python, OpenAI API, Pygame, NumPy/SciPy, rembg
- Focused use case: Generating Factorio-like experiences with an emphasis on recycling, waste management, and industrial ecology

---

## Table of Contents

- Overview
- Features
- Architecture
- Repository Structure
- Installation and Setup
- Configuration
- Usage
  - Procedural Scenario Generation
  - Image/Sprite Generation
  - Convolution Field Simulation (GUI)
- Data and Schema
  - OntologyStruct.yml (Entity Schema)
  - Data Models (v1/classes.py)
- Module-by-Module Reference
  - v1/class_populator.py
  - main.py
  - generate_images.py
  - conv_sim.py
- Outputs and Logging
- Extensibility
- Known Issues and Caveats
- Roadmap
- FAQ
- License

---

## Overview

Ontology is a generative factorio: a toolchain that produces a Factorio-like automation experience by using LLM tools to fabricate game entities (resources, machines, turrets), environmental fields (e.g., contamination, heat), and sprites, then simulates grid-based diffusion dynamics. It’s suited for rapid ideation: define a “focus” or theme (e.g., planetary wasteland and recycling), and Ontology fills in the details—registry entries, visuals, and simulation parameters—programmatically.

---

## Features

- AI-driven Procedural Generation
  - Uses OpenAI Responses API and custom tools for generating class instances (objects, machines, items, fields).
  - Curates and logs a structured “registry” of all generated entities.
- Rich Entity Schema
  - A normalized schema defining Generic, Object, Machine, Turret, Field, SolidItem, LiquidItem, Trigger, and Event.
  - Supports triggers and events for reactive behaviors.
- Convolutional Field Simulation
  - Pygame-based GUI to model diffusion/falloff via adjustable convolution kernels.
  - Real-time kernel editing and immediate visualization.
- Visual Asset Generation
  - DALL·E-driven sprite/icon generation for items and buildings.
  - Automated background removal using rembg to produce clean sprite assets.
- Traceable and Reproducible
  - Comprehensive logging of AI calls and registry snapshots.
  - JSON/YAML structures for portability and post-process analysis.

---

## Architecture

High-level workflow:
1. Prompt/Focus
   - Provide a scenario or thematic focus (e.g., “planetary wasteland, recycling-heavy”).
2. AI-Orchestrated Generation
   - The system queries OpenAI with tool calls to create entity class instances matching the schema.
3. Registry Assembly
   - Generated entities are parsed into dataclasses and stored in a central registry.
4. Visuals and Fields
   - DALL·E prompts generate consistent iconography; Pygame simulates environmental fields with kernels.
5. Logging and Iteration
   - Logs of AI calls and registry snapshots support iteration and refinement.

Key modules:
- v1/class_populator.py: Manager for AI interactions, registry building, and logging.
- v1/classes.py: Dataclasses mirroring the schema.
- OntologyStruct.yml: Schema specification and constraints.
- generate_images.py: DALL·E sprite generation + rembg post-processing.
- conv_sim.py: Pygame-based field simulation and kernel editor.
- main.py: Alternative script for initial response generation and tool-call harvesting.

---

## Repository Structure

```
Ontology/
├─ .env                          # Environment variables (OPENAI_API_KEY, etc.)
├─ .gitignore
├─ OntologyStruct.yml            # Core schema for entities, fields, triggers/events
├─ conv_sim.py                   # Convolutional field simulator (Pygame)
├─ generate_images.py            # Sprite/icon generation with DALL·E + rembg
├─ initial_response.json         # Example/temporary output from main.py
├─ main.py                       # Alternative OpenAI pipeline driver
├─ output.json                   # Tool-call parsing output from main.py
├─ temp                          # Temporary file used by generate_images.py
├─ v1/
│  ├─ classes.py                 # Dataclasses representing schema
│  ├─ class_populator.py         # Manager: AI calls, registry, logging
│  ├─ f.txt                      # Instructional prompt (referenced by code)
│  ├─ images/
│  │  └─ archive/                # Example/archived sprites
│  ├─ logs/                      # Instance-specific logs and registry snapshots
│  └─ tools.json                 # Tool schema for OpenAI Responses API
└─ v2/
   └─ tools.json                 # Alternative tools definition
```

Note: The paths used by some scripts assume a particular working directory; see Known Issues.

---

## Installation and Setup

Prerequisites:
- Python 3.10+ recommended
- An OpenAI API key with access to the Responses and Images endpoints

Install system dependencies for rembg (if required by your OS; often libpng, libjpeg):
- macOS: brew install libjpeg libpng
- Linux: apt-get install libjpeg-dev zlib1g-dev (or distro equivalents)
- Windows: ensure compatible wheels via pip install

Python dependencies (no bundled requirements.txt; install manually):

```
pip install openai python-dotenv pygame numpy scipy rembg requests tqdm pyyaml
```

Environment variables:
- Create a .env file at project root with:
```
OPENAI_API_KEY=your_api_key_here
```

---

## Configuration

- .env: Loads API keys via python-dotenv.
- v1/tools.json and v2/tools.json: Define OpenAI tool schemas used by the Responses API for structured function calling. Ensure the script you run references the correct tools.json path.
- OntologyStruct.yml: Update this if you extend the schema (e.g., add new entity types, attributes, or constraints).
- v1/f.txt: Instructional prompt the system uses to guide AI generation in v1/class_populator.py and main.py (path may need adjustment).

---

## Usage

### 1) Procedural Scenario Generation

Run the Manager (v1/class_populator.py) to iteratively generate registry content from a focus prompt:

```
python -m v1.class_populator
```

You’ll be prompted:
```
Enter a focus for instance <uuid>: 
```

Examples:
- “planetary wasteland, prioritize recycling and waste management”
- “sterile, ceramic-based infrastructure with minimalistic advanced tech”

What it does:
- Loads v1/tools.json (or tools.json depending on working dir).
- Reads v1/f.txt as instructions for the AI.
- Calls OpenAI Responses with parallel tool calls enabled.
- Parses function_call outputs to populate self.registry with dataclass instances (Objects, Machines, Turrets, Fields, SolidItems, LiquidItems).
- Writes logs to v1/logs/instance_<uuid>/openai_calls and snapshots to v1/logs/instance_<uuid>/registry.

Outputs:
- Human-readable status from the AI (if second pass succeeds).
- JSON registry snapshot files under logs/instance_<uuid>/registry/.

Programmatic example (inside a Python REPL):

```python
from v1.class_populator import Manager
m = Manager()
m.create_background("planetary wasteland focusing on circular resource flows")
print(m.registry_to_json())  # view the generated registry
```

### 2) Image/Sprite Generation

Generate pixel-art styled sprites for your registry entries:

```
python generate_images.py
```

- The script constructs DALL·E prompts tailored for either buildings or items and removes backgrounds with rembg.
- Writes outputs to images/<key>.png (relative to script CWD; adjust paths as needed).

Customize in code:

```python
from generate_images import generate_images
img_map = {
    "scrap_metal": "rusty metallic shards under harsh light",
    "scrap_recycler": "large crusher and separator machine",
}
setting = "the ground is layered with volcanic ash and the air is thick with industrial haze"
urls = generate_images(img_map, setting)
```

Notes:
- Requires OPENAI_API_KEY.
- Uses “temp” as an intermediate file. Ensure no naming conflicts.

### 3) Convolution Field Simulation (GUI)

Explore field diffusion with a live kernel editor:

```
python conv_sim.py
```

Controls:
- Left mouse: Paints field at cursor.
- Mouse wheel (over kernel grid): Adjusts selected kernel cell value by ±0.1.
- N: Toggle noise.
- C: Clear the field.
- GUI: 5x5 kernel editor appears on the right; click a cell to select it.

How it works:
- Maintains a 2D grid (GRID_W x GRID_H).
- Applies SciPy’s convolve2d at each frame using your current kernel.
- Displays grayscale intensity as field strength.
- Useful for testing falloff/diffusion behaviors that map to Field.falloff_kernel in the schema.

---

## Data and Schema

### OntologyStruct.yml (Entity Schema)

This YAML defines the contract for generated classes, including shared behavior and constraints. Highlights:

- $defs:
  - vec2: [x, y] tuples
  - item_array: [{ item_id, item_count }]
  - convolution_kernel: flattened n×n, odd-sized array
  - state_enum: idle | unpowered | active | critical
  - execution/expression: script strings used by triggers/events

- Generic (base class):
  - class_id (static), name (static), description (static), tags (static), sprite_prompt (static)

- Object (extends Generic):
  - size (vec2, static), max_health (static), composition (items, static)
  - triggers (static), events (static)
  - position (relative), current_health (relative)

- Machine (extends Object):
  - input, output (item arrays)
  - cycle_time (seconds), power_requirement (watts)
  - cycle_progress (relative), inventory (relative), state (relative)

- Turret (extends Machine):
  - range (tiles), target_filter (friendly | hostile | indiscriminate), damage

- Unit (abstract resource):
  - mass, flammability, custom_attributes

- SolidItem (extends Unit):
  - stack_size (static), position (relative)

- LiquidItem (extends Unit):
  - ideal_pressure (static)

- Field (extends Generic):
  - falloff_kernel (convolution_kernel)
  - tick_period (seconds)
  - triggers/events (executed per field tick per tile with value > 0)

Scope notion:
- static: class-level constant
- relative: instance-level mutable state

This contract informs both AI generation and runtime validation.

### Data Models (v1/classes.py)

Dataclasses mirror schema entities for runtime use:

- Trigger(condition: str, event_id: str)
- Event(event_id: str, action: str)
- Generic(class_id, name, description, sprite_prompt, tags)

- Object(Generic)
  - size: tuple[int,int], max_health: int
  - composition: list[str]
  - triggers: list[Trigger], events: list[Event]

- Machine(Object)
  - input: list[str], output: list[str]
  - cycle_time: float, power_requirement: int

- Turret(Machine)
  - range: float, target_filter: str, damage: float

- Field(Generic)
  - falloff_kernel: list[float], tick_period: float
  - triggers: list[Trigger], events: list[Event]

- SolidItem(Generic)
  - mass: float, flammability: float, stack_size: int

- LiquidItem(Generic)
  - mass: float, flammability: float, ideal_pressure: float

Note: Some list types (e.g., composition, input/output) are simplified versus OntologyStruct.yml’s item_array; harmonize as needed.

---

## Module-by-Module Reference

### v1/class_populator.py

Central manager for AI-assisted content generation and logging.

Imports:
- OpenAI client (openai)
- v1.classes dataclasses
- uuid, json, os
- dataclasses.asdict

Class: Manager
- Attributes:
  - client: OpenAI client
  - registry: dict of lists keyed by type:
    - objects, solid_items, machines, turrets, units, liquid_items, fields
  - id: UUID for the current generation session
  - logging_locations: root/openai_calls/registry path strings under v1/logs/instance_<id>
  - tools: loaded from tools.json (see caveat on path below)

Methods:
- __init__(self)
  - Initializes OpenAI client, registry, tools, and logging directories.
- registry_to_json(self) -> str
  - Serializes registry dataclasses to JSON (string), converting each list to a list of dicts via asdict.
- log_registry(self) -> str
  - Writes a snapshot JSON under logs/instance_<id>/registry/
  - Returns a new file uuid for reference.
- create_background(self, prompt: str) -> None
  - Calls self.query_class_creator(prompt), prints a response/status, then logs the registry.
- handle_class_instance(self, class_instance: dict, type: str)
  - Transforms a raw dict (from a tool call) into a dataclass instance for the given type.
  - Supports all registered types: objects, machines, turrets, fields, solid_items, liquid_items, trigger, event.
  - Ensures nested triggers/events are converted recursively.
- handle_tool_call(self, name: str, arguments: dict, tool_call)
  - Parses the tool payload and appends new dataclass instances to the registry.
  - Returns "Success" (used for chaining calls).
- query_openai(self, input, model="gpt-4o", instructions="", log=True)
  - Core method invoking client.responses.create with tools and parallel calls enabled.
  - Logs the raw response into openai_calls.
  - Returns the response.output list (which may include function_call entries).
- query_class_creator(self, focus: str)
  - Loads prompt content from v1/f.txt (see caveat on absolute path in main.py).
  - Sends the user-provided focus and current registry state to OpenAI with instructions.
  - Collects function_call outputs and feeds them back to a second pass to generate a status message.
  - Returns the secondary response if successful, else tool results.
- __main__ loop
  - When executed directly, continuously prompts for new focus strings and calls create_background.

Notes:
- Logging structure is robust, creating segregated folders per session/instance UUID.
- Tools are loaded via open('tools.json'); ensure the working directory contains the file (v1/tools.json). See Known Issues.

### main.py

Alternative pipeline to seed an initial generation pass and extract tool-call artifacts.

Key flow:
- Reads .env and instantiates OpenAI client.
- Loads focus string and tools from tools.json.
- Reads prompt body from f.txt via an absolute path (machine-specific).
- Calls client.responses.create with a user message to “Read this documentation: <prompt>...” and generate scenario components.
- Iterates response.output entries:
  - For function_call types, parses arguments and collects call IDs and arguments.
  - Builds tool_call_info: calls, class_list (extracted class summaries), img_map (sprite_prompts keyed by class_id), args (raw).
- Writes tool_call_info to output.json and the complete response to initial_response.json.
- Executes a second responses.create, now feeding back tool results and requiring tool_choice="required" to induce a structured output sequence.

Strength:
- Useful for investigating the tool-calling behavior and collecting image prompts via img_map.

Caveats:
- Absolute path to f.txt is not portable (see Known Issues).
- Expects tools.json in the current working directory.

### generate_images.py

Automates sprite/icon creation using DALL·E 3 and rembg.

Key functions:
- generate_images(image_map: dict, setting: str) -> dict
  - image_map: { key: label/prompt }
  - Determines “building” vs “item” prompts using a small set of building_keys.
  - Calls client.images.generate(model="dall-e-3", quality="hd", size="1024x1024").
  - Downloads results and runs background removal.
  - Saves to images/{key}.png.
  - Returns a dict of { key: url } for provenance.

- process_prompt(label: str, is_building: bool, setting: str) -> str
  - Constructs a consistent “2D pixelated sprite in the style of Factorio” prompt.
  - For buildings, emphasizes isometric, top-down, mechanical/industrial design.
  - Ensures a bright white background for easy removal.

- save_image_from_url(url: str, file_path: str) -> None
  - Streams image to a temporary file named “temp”, then applies rembg, and writes final output to file_path.

Usage:
- Run standalone or import.
- Ensure OPENAI_API_KEY is set and your plan supports DALL·E.

### conv_sim.py

Interactive field simulator for designing/previewing diffusion kernels.

Configuration constants:
- WIDTH, HEIGHT: window size (600x600)
- GRID_W, GRID_H: resolution of the simulation grid (150x150)
- FPS: 30
- Kernel GUI: 5x5 matrix overlaid on the right

Main loop:
- Event handling
  - Left click to paint grid, drag to continue painting.
  - Scroll to modify selected kernel element.
  - N toggles noise injection.
  - C clears the field.
- Simulation step
  - grid = convolve2d(grid, kernel, mode='same', boundary='wrap')
  - Optional noise addition
  - Clipping values to [0, 1]
- Rendering
  - Convert grid to grayscale surface and scale to window.
  - Render kernel GUI with current values.

Use case:
- Prototype falloff_kernel for Field in OntologyStruct.yml.
- Export your chosen kernel as a flattened list to attach to a Field entity.

---

## Outputs and Logging

- v1/logs/instance_<uuid>/
  - openai_calls/openai_call_<uuid>.json: Raw OpenAI Responses for reproducibility.
  - registry/registry_export_<uuid>.json: Snapshot JSON of the current registry.

- initial_response.json (root): A raw dump from main.py’s initial pass.
- output.json (root): Processed tool-call IDs, arguments, and extracted img_map.

Example registry snapshot structure:
```json
{
  "objects": [
    {
      "class_id": "waste_incinerator",
      "name": "Waste Incinerator",
      "description": "Industrial furnace that consumes compacted waste cubes.",
      "sprite_prompt": "industrial furnace with smoke plumes",
      "tags": ["machine", "thermal"],
      "size": [3,3],
      "max_health": 500,
      "composition": ["refined_alloy", "insulation_panels"],
      "triggers": [{"condition": "on_tick && inventory_not_empty", "event_id": "burn"}],
      "events": [{"event_id": "burn", "action": "consume_input_emit_heat"}]
    }
  ],
  "machines": [],
  "turrets": [],
  "units": [],
  "liquid_items": [],
  "solid_items": [],
  "fields": []
}
```

---

## Extensibility

- Add new entity types:
  - Update OntologyStruct.yml to define new classes, properties, and constraints.
  - Extend v1/classes.py with matching dataclasses.
  - Update Manager.handle_class_instance to parse the new type.

- Customize image prompts:
  - Edit generate_images.process_prompt to reflect your art direction.
  - Expand building_keys to include your new building class IDs.

- Add/modify tools:
  - Adjust v1/tools.json or v2/tools.json to define new tool functions the AI can call.
  - Ensure your OpenAI Responses invocations load the correct tools file.

- Integrate new simulations:
  - Fork conv_sim.py to add multi-field interactions, non-linear kernels, or boundary conditions.

---

## Known Issues and Caveats

- tools.json path mismatch
  - v1/class_populator.py and main.py load "tools.json" relative to the current working directory.
  - The repository stores it at v1/tools.json and v2/tools.json.
  - Workarounds:
    - Run scripts with working dir set to v1/, or
    - Modify code to open "v1/tools.json" explicitly.

- Absolute path in main.py
  - main.py references f.txt via an absolute path:
    - /Users/isaiahmurray/Documents/.../Ontology/f.txt
  - Update this to a relative path such as "v1/f.txt" for portability.

- Item array simplification
  - v1/classes.py uses list[str] for composition/input/output where the schema expects item_array objects with { item_id, item_count }.
  - Align these for consistency, or translate appropriately in Manager.handle_class_instance.

- “temp” naming collision
  - generate_images.py uses a file named "temp" for intermediate downloads.
  - Ensure no directory or reserved file conflicts; consider using tempfile.NamedTemporaryFile.

- API usage
  - Requires OpenAI API access (Responses API, DALL·E Images API).
  - Costs may be incurred; rate limits apply.

---

## Roadmap

- Harmonize Data Model vs. Schema
  - Introduce strict validation of generated payloads against OntologyStruct.yml.
  - Adjust dataclasses to support item_array structured types natively.

- Packaging and CLI
  - Provide a pip-installable package and a CLI for common tasks (generate, simulate, render).

- Asset pipeline
  - Add sprite sheet packing, metadata export, and animation frames.

- Multi-field simulation
  - Introduce layered fields (heat, contamination, pressure) with cross-coupled kernels.

- Tests
  - Unit tests for Manager parsing and schema validation.
  - Golden tests for DALL·E prompt formats.

---

## FAQ

- Is this a game?
  - It’s primarily a generation and simulation toolkit that could be embedded into a game or used for content prototyping.

- Do I need an OpenAI key?
  - Yes, for both AI-generated content (Responses API) and images (DALL·E). Set OPENAI_API_KEY in .env.

- Can I use different models?
  - Yes; adjust model names in Manager.query_openai and generate_images.py as needed.

- How do I change the art style?
  - Update the prompt templates in generate_images.process_prompt.

---

## License

- Not specified in this repository. If you plan to open-source or distribute, consider adding a LICENSE file.

---

## Appendix: Quick Commands

- Generate content interactively:
```
python -m v1.class_populator
```

- Generate sprites:
```
python generate_images.py
```

- Run field simulation:
```
python conv_sim.py
```

- Programmatic generation:
```python
from v1.class_populator import Manager
m = Manager()
m.create_background("planetary wasteland, prioritize recycling and waste management")
print(m.registry_to_json())
```

---

If you’d like, I can:
- Fix path inconsistencies (tools.json and f.txt).
- Add a requirements.txt and a Makefile.
- Implement JSON schema validation against OntologyStruct.yml.
- Provide a CLI wrapper for common tasks (generate, simulate, render).