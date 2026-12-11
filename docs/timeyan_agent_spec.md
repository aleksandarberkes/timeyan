---
art_direction: pixel art
camera: 2D top-down
document_type: game_design_and_implementation_spec
engine: Godot 4
engine_version: Latest stable Godot 4.x (4.4 or newer). Standard build, not .NET.
language: GDScript (statically typed). No C#.
renderer: Compatibility (OpenGL / WebGL 2)
genre:
- time-management
- arcade simulation
- cozy pressure
input: keyboard + pointer (mouse and touch)
networking: false
players: 1
project_name: Timeyan
base_resolution: 320x180
target_platforms:
- desktop (macOS, Windows, Linux)
- web (HTML5, desktop and mobile browsers)
- mobile (Android, iOS)
status: MVP implementation brief
version: 2.0 (Godot rewrite of the "Last Call" Unity spec)
---

# TIMEYAN --- Agent-First Game Specification (Godot 4)

> **Implementation directive:** Treat this document as the source of
> truth for the MVP. Build a playable vertical slice with the complete
> service loop before expanding content. Where a value is marked
> configurable, expose it through custom `Resource` files (`.tres`) or
> `@export` variables rather than scattering constants through gameplay
> code. Do not add unrequested mechanics that complicate the core loop.

## 0. Agent execution contract

### 0.1 Primary objective

Implement a small, polished, single-player 2D pixel-art bar-service game
in **Godot 4 using GDScript**. The same project must export to desktop,
web, and mobile. The player is a server. Customers arrive, sit, verbally
communicate orders at their tables, and expect the player to remember
those orders. The player submits remembered items at a counter, collects
food and drinks from separate stations, carries a limited number of
items, and delivers the correct items to the correct tables before
customers become dissatisfied.

The game evaluates the shift using customer satisfaction, service speed,
mistakes, and tips. Customer wealth/personality affects their tipping
behavior independently of satisfaction.

### 0.2 Required order of implementation

Implement in this order:

1.  Godot project setup, bar scene, player movement, collision,
    interaction, and an input abstraction layer.
2.  Bar layout with tables, register, food pickup, and drink pickup.
3.  Customer spawn, seating, and basic state machine.
4.  Order-taking interaction and temporary order speech bubble.
5.  Memory-based order submission at register.
6.  Separate food/drink preparation queues and pickup.
7.  Inventory/carry capacity and delivery validation.
8.  Patience, frustration, satisfaction, and tips.
9.  Shift timer, end-of-shift summary, and restart.
10. Audio, adaptive music intensity, visual polish, balancing, and
    accessibility.
11. Pointer/touch controls, web and mobile export, and platform
    behavior (focus loss, audio unlock, orientation).

Do not implement all content before the end-to-end loop works. Use
placeholder sprites and UI initially. Build the input abstraction in
step 1 so that touch controls in step 11 are an addition, not a rewrite.

### 0.3 Definition of done

The MVP is complete only when a player can:

-   Start a shift.
-   Move around the bar and interact with objects.
-   Have customers enter and occupy seats.
-   Approach a seated customer and receive an order.
-   Remember the order after its speech bubble disappears.
-   Return to the register and submit the correct items.
-   Collect food and drinks from different locations.
-   Carry no more than the configured capacity.
-   Deliver the correct items to the correct customer.
-   Cause customer satisfaction and tip values to respond to service
    quality.
-   Finish a timed shift and see a results screen.
-   Restart and play another shift.
-   Hear/feel the music become more energetic as room pressure rises.

Platform completion (Milestone 8) additionally requires that:

-   A desktop build runs on macOS (and exports for Windows and Linux).
-   A web build runs in a desktop browser and a mobile browser.
-   An Android build runs on a phone; an iOS build exports when a Mac
    with Xcode is available.
-   A complete shift can be played with touch alone.

The game must not require a persistent order list to complete the MVP. A
temporary speech bubble is allowed while the customer is communicating.
Once dismissed, order contents must not remain visible in a ticket UI.

### 0.4 Godot ground rules for coding agents

These rules exist because AI-generated Godot code often mixes in Godot 3
APIs. Follow them strictly.

-   **Godot 4.x only.** Never use Godot 3 syntax or classes.

    | Godot 3 (do not use)              | Godot 4 (use)                          |
    |-----------------------------------|----------------------------------------|
    | `KinematicBody2D`                 | `CharacterBody2D`                      |
    | `move_and_slide(velocity)`        | set `velocity`, then `move_and_slide()`|
    | `export var`, `onready var`       | `@export var`, `@onready var`          |
    | `tool`                            | `@tool`                                |
    | `yield(...)`                      | `await ...`                            |
    | `connect("sig", obj, "method")`   | `sig.connect(callable)`                |
    | `instance()`                      | `instantiate()`                        |
    | `rand_range()`                    | `randf_range()` / `randi_range()`      |
    | `Tween` node                      | `create_tween()`                       |
    | `setget`                          | property `set`/`get` blocks            |
    | `PoolStringArray` etc.            | `PackedStringArray` etc.               |
    | `File`, `Directory`               | `FileAccess`, `DirAccess`              |
    | `OS.get_ticks_msec()`             | `Time.get_ticks_msec()`                |
    | `TileMap` node                    | `TileMapLayer` node                    |
    | `Curve.interpolate()`             | `Curve.sample()`                       |

-   **GDScript only, statically typed.** Type variables, parameters, and
    return values (`var speed: float = 64.0`, `func f(x: int) -> bool:`).
    Give reusable classes a `class_name`.
-   **Compatibility renderer.** Required for web export and the widest
    mobile support. Do not switch to Forward+ or Mobile.
-   **Text-first project.** Scenes (`.tscn`), resources (`.tres`), and
    `project.godot` are text. When editing them by hand keep them valid:
    correct `[gd_scene ... format=3]` headers, unique `ext_resource` and
    `sub_resource` IDs, and correct `res://` paths. Prefer creating
    complex node trees in code or with small, simple scene files.
-   **Verify from the command line** after every change set (see 18.4):
    import the project headless, check scripts for parse errors, and run
    the tests. A milestone is not done while errors remain.
-   Do not commit the `.godot/` cache folder. Add a standard Godot
    `.gitignore`.

------------------------------------------------------------------------

# 1. Product definition

## 1.1 High concept

The player works as the only server in a small neighborhood bar.
Customers arrive, sit down, and tell the server what they want. The
player must remember each order, submit it at the counter, collect food
and drinks from separate pickup points, and deliver the right items to
the right customers.

The challenge comes from juggling several partially completed orders
while new customers arrive. The player chooses which customer to serve,
which orders to submit, which station to visit, and which items to
carry.

## 1.2 Player fantasy

"I can handle this shift if I stay organized."

## 1.3 Core tension

"I have too many orders in my head, and everyone is waiting for
something different."

## 1.4 Experience target

-   At low workload: relaxed, warm, cozy, and rhythmic.
-   At medium workload: focused, busy, and satisfying.
-   At high workload: hectic but readable; the player should feel
    pressure without feeling that the game is unfair.
-   After a shift: clear feedback, a sense of accomplishment, and
    motivation to improve the next run.

## 1.5 Design pillars

1.  **Memory under pressure:** Orders are spoken at tables and are not
    stored in a persistent player-facing ticket list.
2.  **Readable urgency:** The player can identify waiting customers and
    operational bottlenecks without seeing the hidden order contents.
3.  **Meaningful prioritization:** Food and drinks are prepared and
    collected separately.
4.  **Fair simulation:** Patience, preferences, and tipping behavior are
    distinct systems with understandable feedback.
5.  **Short replayable shifts:** A shift has a finite duration and a
    clear result.
6.  **Cozy atmosphere, hectic service:** The bar remains inviting even
    as the workload increases.
7.  **Plays anywhere:** The same game works with a keyboard on desktop
    and with taps on a phone, without changing the rules.

------------------------------------------------------------------------

# 2. Scope

## 2.1 MVP scope

-   One small bar that fits on one screen (static camera).
-   One playable character.
-   One shift mode.
-   Fixed-duration shift; default `360` seconds of game time.
-   Keyboard controls (desktop and web).
-   Pointer controls: mouse click and touch tap (Milestone 8).
-   Top-down 2D movement.
-   Static bar layout.
-   Customer arrival, seating, ordering, waiting, serving, leaving.
-   Food and drink menus.
-   Separate food and drink preparation/pickup stations.
-   Carry capacity.
-   Customer patience and frustration.
-   Customer-specific tip profiles.
-   Satisfaction and shift scoring.
-   Adaptive music intensity based on room pressure.
-   End-of-shift report.
-   Exports for desktop, web, and mobile (Milestone 8).

## 2.2 Explicitly out of scope for MVP

Do not implement these unless the core game is already complete:

-   Multiplayer or online services (leaderboards, accounts).
-   Procedural restaurant construction.
-   Multiple venues.
-   Staff hiring or staff AI.
-   Cooking minigames.
-   Drink-mixing minigames.
-   Complex dialogue trees.
-   Customer relationship stories.
-   Inventory purchasing or ingredient economy.
-   Persistent campaign map.
-   Save/load of campaign progression (saving settings is allowed).
-   Gamepad support (architecture should not prevent it).
-   On-screen virtual joystick (tap-to-move replaces it).
-   Realistic pathfinding for crowds beyond what the small room needs.
-   In-app purchases, ads, or store integrations.

## 2.3 Default assumptions

-   Each customer orders one food item and one drink by default. The
    data model must support optional food or optional drink.
-   Customers can place another order only if a later feature enables
    it. For MVP, one order per customer per visit.
-   Orders are submitted at one register/service counter.
-   Food and drinks are collected from separate stations.
-   Each individual food or drink occupies one carry slot.
-   The player can carry mixed item types.
-   A correct item delivered to the wrong table is a mistake and must
    not satisfy the intended order.
-   A customer can become too frustrated and leave before receiving
    their order.
-   The shift timer continues while the player moves and interacts.
-   The shift ends when the timer reaches zero. The player may complete
    already accepted deliveries only if the design setting
    `allow_grace_period` is true; default false.
-   Tips are paid only when the customer leaves or their order is
    resolved. A customer who leaves without being served may leave zero
    or a small penalty-adjusted tip; default zero.
-   **World units:** one tile is `16` pixels. The base viewport is
    `320 × 180` pixels (20 × 11.25 tiles). Distances in this document are
    given in pixels with the tile equivalent in brackets.

------------------------------------------------------------------------

# 3. Game flow

## 3.1 Application flow

``` text
BOOT
  -> MAIN_MENU
      -> START_SHIFT
          -> SHIFT_INITIALIZATION
              -> ACTIVE_SHIFT
                  -> SHIFT_END
                      -> RESULTS
                          -> RESTART_SHIFT -> SHIFT_INITIALIZATION
                          -> MAIN_MENU
```

In Godot, `BOOT` is a tiny boot scene (or the main menu itself) that
loads settings, then changes to `main_menu.tscn`. Starting a shift
changes to `bar.tscn`. Use `get_tree().change_scene_to_packed()` or
`change_scene_to_file()`.

## 3.2 Customer flow

``` text
SPAWNING
  -> SEEKING_SEAT
  -> WALKING_TO_SEAT
  -> SEATED_NEEDS_ORDER
  -> ORDER_BEING_TAKEN
  -> ORDER_TAKEN
  -> WAITING_FOR_ORDER_SUBMISSION
  -> PREPARING
  -> PARTIALLY_READY / READY
  -> WAITING_FOR_DELIVERY
  -> PARTIALLY_SERVED
  -> COMPLETED
  -> LEAVING
  -> DESPAWNED
```

Failure/alternate transitions:

``` text
SEEKING_SEAT -> LEAVING              (no seat available, if configured)
SEATED_NEEDS_ORDER -> LEAVING        (ignored for too long, if configured)
WAITING_* -> FRUSTRATED              (patience threshold crossed)
FRUSTRATED -> LEAVING                (patience exhausted)
ANY_ACTIVE_STATE -> SHIFT_RESOLUTION (shift ends; resolve consistently)
```

Do not let a customer enter an impossible state. State transitions must
be centralized in one `transition_to(new_state)` function per customer
and logged when `OS.is_debug_build()` is true.

## 3.3 Player flow

``` text
IDLE / MOVING
  -> INTERACTING_WITH_CUSTOMER
  -> IDLE / MOVING

IDLE / MOVING
  -> INTERACTING_WITH_REGISTER
  -> IDLE / MOVING

IDLE / MOVING
  -> INTERACTING_WITH_PICKUP_STATION
  -> IDLE / MOVING

IDLE / MOVING
  -> INTERACTING_WITH_TABLE_TO_DELIVER
  -> IDLE / MOVING

IDLE / MOVING                      (pointer controls only)
  -> WALKING_TO_TARGET
  -> INTERACTING_WITH_<TARGET>     (automatic on arrival)
  -> IDLE / MOVING
```

The player should not be locked in a long animation for routine
interactions. Interactions should be quick and responsive.

## 3.4 One complete example

1.  Customer A sits at Table 1.
2.  Player interacts with Customer A (presses `E` nearby, or taps the
    customer).
3.  A speech bubble says: "Could I get a coffee and a sandwich?"
4.  The bubble disappears after the player confirms the interaction or
    after a short configured display period.
5.  Customer A's order is now stored in game state, but is not displayed
    in a permanent order list.
6.  Player goes to the register.
7.  Player selects Coffee and Sandwich from the register UI and submits.
8.  The coffee enters the drink queue; the sandwich enters the food
    queue.
9.  Player visits the drink station and collects Coffee.
10. Player visits the food station and collects Sandwich.
11. Player goes to Table 1 and interacts to deliver.
12. The game checks whether the items match Customer A's outstanding
    order.
13. If both are correct, the customer is served and their final
    satisfaction/tip is calculated.
14. The customer reacts, pays, and leaves.

The player may submit multiple orders before collecting, collect one
category before another, or complete orders in a different sequence.

------------------------------------------------------------------------

# 4. Controls and interaction

## 4.1 Keyboard defaults

Define these actions in **Project Settings → Input Map** (stored in
`project.godot`). Gameplay code reads actions, never raw keys.

| Action name    | Purpose              | Default keys          |
|----------------|----------------------|-----------------------|
| `move_up`      | Move                 | W, Up arrow           |
| `move_down`    | Move                 | S, Down arrow         |
| `move_left`    | Move                 | A, Left arrow         |
| `move_right`   | Move                 | D, Right arrow        |
| `interact`     | Interact / confirm   | E                     |
| `cancel`       | Cancel / close       | Esc                   |
| `pause`        | Pause                | Esc                   |
| `ui_*`         | UI navigation        | Godot's built-in `ui_up`, `ui_accept`, `ui_cancel`, extended with WASD / E / Enter / Esc |

Read movement with `Input.get_vector("move_left", "move_right",
"move_up", "move_down")`, which returns a normalized direction.

All input passes through a small `InputRouter` (see 12.3) that turns
keyboard and pointer input into gameplay intents (move direction,
interact, walk-to-target, pause). Gameplay systems listen to intents,
not to input events, so new input methods can be added later.

## 4.2 Interaction rules

-   Use a short interaction radius, default `20` px (1.25 tiles).
-   The player must face the target or be within its interaction radius.
    For the MVP, distance-only interaction is acceptable if it feels
    reliable.
-   Implement interactables as `Area2D` nodes on a dedicated
    `interactables` physics layer; the player has a detection `Area2D`.
-   If several interactables overlap, choose the closest valid target.
-   Display a small interaction prompt when a valid target is in range.
-   Pressing `interact` executes the target's context action.
-   Interactions should be idempotent where possible: repeated input
    must not duplicate an order submission or item pickup.
-   Prevent interaction while a blocking modal is open.
-   The player may move while no modal interaction is active.

## 4.3 Register UI

At the register, open a compact menu (a `Control` scene) with:

-   Food item selection.
-   Drink item selection.
-   Submit button.
-   Cancel/back action.
-   Optional small confirmation of the items being submitted.

The register UI must **not** show the customer's existing order as a
convenient reminder. The player chooses what they believe the customer
ordered.

For MVP, the player submits one customer's order at a time. The register
interaction must identify the intended customer/table without displaying
their order contents. Suggested flow:

1.  Interact with register.
2.  Select a customer/table from a list of customers who have had an
    order taken but not submitted.
3.  Select the food and drink believed to belong to that customer.
4.  Confirm submission.
5.  If the selected items are wrong, record the mistake and apply the
    configured consequence. Do not silently correct the player.

The list may show table/customer identity and order-submission status,
but never the requested menu items.

All register controls must work with keyboard focus navigation **and**
with a single tap or click. Buttons must meet the touch-target size in
4.6.

## 4.4 Pickup station UI

-   Food station shows food items that are ready to collect.
-   Drink station shows drinks that are ready to collect.
-   Each ready item must be associated internally with its
    customer/order.
-   The player sees enough identifying information to distinguish
    pickups, such as table number or a small order token, but not a full
    reminder of what the customer ordered.
-   If no items are ready, show a short message such as "Nothing ready
    yet."
-   If the player is at capacity, show "Hands full."

A pickup action adds the item to the player's inventory and removes it
from the station queue.

## 4.5 Delivery interaction

-   Interacting with a customer/table while carrying relevant items
    opens a delivery action.
-   The game checks carried items against that customer's outstanding
    order.
-   Correct items are delivered and removed from inventory.
-   Incorrect items are not accepted as correct deliveries.
-   If the player has both correct and incorrect items, deliver only the
    correct items; leave the others in inventory.
-   Show a clear feedback response for correct, missing, or wrong items.
-   Do not allow one physical item to satisfy two customers.

## 4.6 Pointer and touch controls

Pointer controls let the game be played with a mouse (desktop, web) or
a finger (phones, tablets, mobile browsers). Keyboard and pointer
controls are both always active; the player can mix them.

**Tap-to-act (primary pointer control):**

-   Tapping or clicking an interactable (customer, table, register, food
    station, drink station) makes the player walk to that object's
    interaction point and run the same interaction as pressing
    `interact` on arrival.
-   Tapping empty floor walks the player to that point.
-   A new tap cancels the current walk and replaces its target.
-   Moving with the keyboard cancels a pointer walk.
-   Walking uses Godot navigation (`NavigationAgent2D` on a baked
    `NavigationRegion2D`), see 14.1.

**Hit areas:**

-   Every tappable world object has a tap hit area of at least
    `24 × 24` base pixels, even if its sprite is smaller.
-   When hit areas overlap, the object closest to the tap point wins.
-   Show a brief marker at the tap destination.

**UI and modals:**

-   Every button and selectable item is at least `24 × 24` base pixels
    (about 9 mm on a typical phone at integer scale).
-   The speech bubble can be dismissed by tapping it or anywhere on the
    screen (in "press to dismiss" mode).
-   An on-screen pause button is always visible in the HUD on touch
    devices; on desktop it may also be shown.

**Implementation notes:**

-   Godot converts touch to mouse events by default
    (`input_devices/pointing/emulate_mouse_from_touch = true`). Handle
    pointer input once, as left mouse button events, in
    `_unhandled_input`. Do not also handle `InputEventScreenTouch` for
    the same purpose, or taps will fire twice.
-   UI `Control` nodes must consume their own clicks so a button tap does
    not also trigger walk-to-floor.
-   Detect touch devices with `DisplayServer.is_touchscreen_available()`
    to decide whether to show touch-only UI (pause button, larger
    prompts).

------------------------------------------------------------------------

# 5. Orders and menu

## 5.1 MVP menu

Use a small menu to keep memory difficulty learnable.

| ID              | Display name | Category | Prep duration | Base price |
|-----------------|--------------|----------|--------------:|-----------:|
| `drink_water`   | Water        | Drink    |         2.0 s |        $1  |
| `drink_soda`    | Soda         | Drink    |         3.0 s |        $3  |
| `drink_coffee`  | Coffee       | Drink    |         4.0 s |        $4  |
| `drink_beer`    | Beer         | Drink    |         3.0 s |        $5  |
| `food_fries`    | Fries        | Food     |         5.0 s |        $4  |
| `food_sandwich` | Sandwich     | Food     |         7.0 s |        $8  |
| `food_burger`   | Burger       | Food     |         9.0 s |       $10  |

Each item is a `MenuItemDefinition` resource file in `res://data/menu/`.

Prices are flavor/economy data for feedback and future expansion. They
do not need to be charged to the customer in the MVP.

## 5.2 Order data model

An order should be represented independently from its customer and from
its physical prepared items.

Required fields:

``` text
Order
- order_id: unique ID
- customer_id: unique ID
- table_id: unique ID
- has_food / has_drink: bool
- requested_food_item_id: item ID (valid only if has_food)
- requested_drink_item_id: item ID (valid only if has_drink)
- food_submitted / drink_submitted: bool
- food_ready / drink_ready: bool
- food_picked_up / drink_picked_up: bool
- food_delivered / drink_delivered: bool
- order_taken_at: shift time
- submitted_at: optional shift time
- food_ready_at / drink_ready_at: optional shift time
- completed_at: optional shift time
- mistakes: integer
- status: enum
```

Order statuses:

-   `TAKEN`
-   `PARTIALLY_SUBMITTED`
-   `SUBMITTED`
-   `PARTIALLY_READY`
-   `READY`
-   `PARTIALLY_PICKED_UP`
-   `PICKED_UP`
-   `PARTIALLY_DELIVERED`
-   `COMPLETED`
-   `FAILED`
-   `CANCELLED`

Do not use one ambiguous `is_done` flag for the entire order. Food and
drink progress must be tracked separately.

## 5.3 Memory rule

The intended order is stored in the game's internal model, but is hidden
from the player after the temporary order communication ends.

Allowed:

-   Temporary speech bubble during order-taking.
-   Customer animation or emote that communicates general mood.
-   Table number.
-   General status indicators.
-   Station indicators showing how many items are ready.

Not allowed in MVP:

-   Persistent order ticket with item names.
-   Customer panel that reveals the hidden requested items.
-   Automatic correction of the player's memory at the register.
-   A global history of all orders.
-   Tooltips or hover/long-press popups that reveal order contents.

This is a core mechanic, not an optional UI detail.

## 5.4 Order-taking interaction

When the player interacts with a seated customer who needs to order:

1.  Pause or briefly slow the player's movement only if necessary for
    readability.
2.  Display a speech bubble with the customer's order.
3.  Play a short voice/text presentation cue.
4.  Wait for player confirmation, or auto-dismiss after a configurable
    period.
5.  Store the order in the customer's order object.
6.  Start the customer's order waiting timers.
7.  Change the customer's state to `ORDER_TAKEN`.

For accessibility, provide a configurable speech-bubble duration and an
optional "press to dismiss" mode (`interact`, click, or tap). Do not
make the text flash too quickly.

## 5.5 Wrong submission

The player can make a memory mistake at the register.

MVP recommended behavior:

-   Compare submitted food/drink IDs to the customer's true requested
    IDs.
-   Correct category/item: accept and queue for preparation.
-   Incorrect item: do not queue the requested item; record a mistake
    and give clear feedback such as "That doesn't sound right" or "Wrong
    order."
-   The player may try again, but repeated incorrect attempts should
    have a configurable penalty.
-   Do not permanently destroy the customer's ability to receive the
    correct order unless a difficulty setting explicitly enables that
    behavior.

The game should distinguish:

-   Wrong item submitted.
-   Correct item not yet submitted.
-   Correct item submitted but not ready.
-   Correct item ready but not collected.
-   Correct item collected but not delivered.

------------------------------------------------------------------------

# 6. Preparation, stations, and carrying

## 6.1 Separate preparation systems

Food and drinks must be prepared independently.

-   Register submission routes food items to the food preparation queue.
-   Register submission routes drink items to the drink preparation
    queue.
-   Each queue uses the item's configured preparation duration.
-   Preparation can run concurrently between food and drink stations.
-   For MVP, each station processes one item at a time in FIFO order.
-   Station processing continues while the player performs other tasks.
-   A ready item remains available until collected or the shift ends.

If multiple customers submit orders, each station builds its own queue.
Show a simple station status such as `Preparing`, `Ready: 2`, or `Idle`.

Advance preparation timers from the shift clock (see 9.1), not from
independent `Timer` nodes, so pause, restart, and tests stay consistent.

## 6.2 Pickup stations

Required interactables:

-   `FoodPickupStation`
-   `DrinkPickupStation`

Both are instances of one reusable `preparation_station.tscn` with an
exported `category` property.

Each ready item is a physical inventory entry with:

-   Item ID.
-   Order ID.
-   Customer ID.
-   Category.
-   Display name (visible when picking up).
-   Pickup timestamp.

Pickup should be one action per item in the MVP. A later quality-of-life
feature may allow collecting multiple items with one interaction, but it
must still respect carry capacity.

## 6.3 Carry capacity

Default capacity: **2 items**.

Rules:

-   One food item consumes one slot.
-   One drink item consumes one slot.
-   The player cannot pick up an item if there are no free slots.
-   The player may carry two drinks, two food items, or one of each.
-   Inventory is visible to the player as icons and short item names.
-   Each carried item retains its order/customer association internally.
-   Delivery removes the matching item from inventory.
-   Dropping items is not part of the MVP.

Expose `carry_capacity` as a configuration value. Default `2`.

## 6.4 Delivery validation

For every carried item delivered at a table:

``` text
if item.order_id == customer.active_order.order_id
and item.item_id matches an undelivered requested item:
    mark that item delivered
    remove item from inventory
    emit delivery event
else:
    do not mark the requested item complete
    apply wrong-delivery feedback/penalty
```

Avoid allowing the same requested slot to be delivered twice.

If a customer has already left, their items should be marked invalid or
discarded according to a clear shift rule. Default: items for departed
customers are removed from inventory and counted as waste.

------------------------------------------------------------------------

# 7. Customers

## 7.1 Customer profile

Each customer is generated from a data profile (a `CustomerProfile`
resource in `res://data/customers/`). Do not encode customer behavior in
individual scene scripts.

Required customer fields:

``` text
CustomerProfile
- profile_id
- display_name
- sprite_frames (SpriteFrames resource)
- patience_food
- patience_drink
- patience_before_order
- frustration_expression_thresholds
- base_tip
- wealth_tier
- generosity_multiplier
- service_sensitivity
- preferred_food_tags
- preferred_drink_tags
- optional_personality_text
```

A spawned customer instance additionally stores: `customer_id`,
`assigned_table_id`, `active_order_id`, `current_state`, `arrival_time`,
`seated_time`, `order_taken_time`, `food_wait_start_time`,
`drink_wait_start_time`, `current_food_frustration`,
`current_drink_frustration`, `current_satisfaction`, `final_tip`,
delivered items, and mistake count.

## 7.2 Customer archetypes

Create at least five profiles for the MVP. These are behavior
archetypes, not stereotypes that must be visually obvious.

| Archetype              | Patience   | Wealth tier | Tip tendency                                    | Behavior                          |
|------------------------|------------|-------------|-------------------------------------------------|-----------------------------------|
| Student                | Medium     | Low         | Low base, can be generous when happy            | Friendly, budget-conscious        |
| Regular                | High       | Medium      | Consistent                                      | Relaxed, familiar with the bar    |
| Business customer      | Low-medium | High        | High potential, strongly affected by service    | Checks time, expects efficiency   |
| Quiet customer         | High       | Medium      | Moderate                                        | Subtle mood reactions             |
| Celebratory group member | Medium   | Medium-high | Variable                                        | Expressive, may be generous when satisfied |

The customer profile system must support more profiles later without
changing the service logic.

## 7.3 Patience is separate for food and drinks

A customer has independent waiting tolerance for food and drinks.

Example: a customer may be very impatient about their drink but relaxed
about food; another may tolerate a slow meal but become frustrated if
their drink takes too long.

Track at least: `food_wait_elapsed`, `drink_wait_elapsed`,
`food_patience_limit`, `drink_patience_limit`.

If an order contains no food or no drink, do not run a timer for the
absent category.

## 7.4 Frustration model

Normalize frustration from 0 to 1:

``` text
frustration = clamp(wait_elapsed / patience_limit, 0.0, 1.0)
```

Use separate values for food and drink. The customer's overall displayed
mood can be derived from the maximum active frustration, with optional
weighting.

Suggested thresholds:

| Frustration | State              | Presentation                              |
|-------------|--------------------|-------------------------------------------|
| 0.00–0.24   | Calm               | Neutral/relaxed animation                 |
| 0.25–0.49   | Impatient          | Glance at watch, look toward counter      |
| 0.50–0.74   | Annoyed            | Foot tapping, arms crossed, visible emote |
| 0.75–0.99   | Very frustrated    | Strong visual reaction, warning cue       |
| 1.00        | Patience exhausted | Customer leaves or enters final grace state |

Thresholds must be configurable.

Do not make every customer display identical reactions. Use
profile-specific animation/emote mappings while keeping the underlying
numeric model consistent.

## 7.5 Customer leaving

When patience is exhausted:

-   Start a short configurable final grace period, default `5` seconds.
-   If the relevant missing item is delivered during this grace period,
    the customer may remain, but their satisfaction is already reduced.
-   If not resolved, the customer leaves.
-   Resolve the order as failed/abandoned.
-   Apply zero tip by default.
-   Remove or invalidate undelivered prepared items for that customer.
-   Free the table after the leaving animation completes.

The player should receive clear warning feedback before a customer
leaves.

## 7.6 Customer preferences

Preferences are optional in the first playable prototype but should be
supported by data.

A preferred item can add a small satisfaction bonus when correctly
served. An item outside a preference should not automatically cause
dissatisfaction. Preferences should reward attention, not create hidden
unfair penalties.

------------------------------------------------------------------------

# 8. Satisfaction, service quality, and tips

## 8.1 Separate concepts

Do not combine these into one number:

-   **Waiting time:** how long the customer has waited for food/drink.
-   **Frustration:** how close the customer is to exhausting patience.
-   **Satisfaction:** the final assessment of the service.
-   **Tip:** money left by the customer, affected by personality/wealth
    and satisfaction.

A rich unhappy customer can leave a larger tip than a poor happy
customer. This is explicitly intended. Satisfaction must not determine
tip in isolation.

## 8.2 Satisfaction model

Use a score from `0` to `100`.

Suggested components:

-   Base satisfaction: `70`.
-   Timely service bonus: up to `+20`.
-   Correct order bonus: `+10`.
-   Preferred item bonus: up to `+5`.
-   Wrong submission penalty: `-8` per mistake, configurable.
-   Wrong delivery penalty: `-12` per mistake, configurable.
-   Excessive waiting penalty: based on normalized food and drink
    frustration.
-   Customer-specific service sensitivity multiplier.

Suggested formula:

``` text
waiting_penalty =
    food_frustration * food_wait_penalty_weight
  + drink_frustration * drink_wait_penalty_weight

satisfaction =
    clamp(
        base_satisfaction
        + timely_service_bonus
        + correct_order_bonus
        + preference_bonus
        - waiting_penalty
        - mistake_penalty,
        0,
        100
    )
```

Initial default weights: `base_satisfaction = 70`,
`timely_service_bonus_max = 20`, `correct_order_bonus = 10`,
`preference_bonus_max = 5`, `food_wait_penalty_weight = 25`,
`drink_wait_penalty_weight = 25`, `wrong_submission_penalty = 8`,
`wrong_delivery_penalty = 12`.

Tune through playtesting. Avoid double-counting the same delay
excessively.

## 8.3 Tip model

The tip model must explicitly incorporate customer profile and
satisfaction as separate factors.

Suggested data: `base_tip`, `wealth_multiplier`,
`generosity_multiplier`, `satisfaction_multiplier`, optional random
variation.

Suggested satisfaction multiplier:

``` text
satisfaction_multiplier = 0.25 + (satisfaction / 100) * 1.25
```

Suggested final calculation:

``` text
raw_tip =
    base_tip
    * wealth_multiplier
    * generosity_multiplier
    * satisfaction_multiplier

final_tip = round_to_currency(max(0, raw_tip))
```

Example tuning values (results computed with the formula above):

| Customer                    | Base tip | Wealth mult. | Generosity | Satisfaction | Tip  |
|-----------------------------|---------:|-------------:|-----------:|-------------:|-----:|
| Poor but very satisfied     |      $4  |          0.8 |        1.0 |          100 | ≈ $5  |
| Wealthy but dissatisfied    |     $12  |          2.0 |        0.8 |           20 | ≈ $10 |
| Regular, average service    |      $5  |          1.0 |        1.0 |           60 | $5   |

The wealthy, dissatisfied customer still tips about twice as much as the
poor, satisfied one, which is the intended effect. (The original Unity
spec listed "$15" for this row, which its own formula does not produce;
this table uses the formula's real results.)

These examples are illustrative targets. The implementation should use
one consistent formula and tune the profile values so outcomes are
plausible. Do not special-case these examples.

Important: "wealth" is a game-character attribute, not a judgment about
real people. Keep it light and readable.

## 8.4 Shift earnings

For MVP:

-   Tips are the primary performance metric.
-   Track total tips.
-   Track number of customers served.
-   Track average satisfaction.
-   Track wrong submissions and wrong deliveries.
-   Track customers who left.
-   Optionally show a service rating.

Do not make menu price revenue a required mechanic in the MVP.

## 8.5 Results screen

At shift end show: total tips earned, customers served, customers who
left, average satisfaction, correct orders, mistakes, best tip, and a
short contextual shift summary, e.g. "A calm start, but the dinner rush
caught up with you."

The results screen should be readable at a glance and include a restart
button.

------------------------------------------------------------------------

# 9. Shift timing and difficulty curve

## 9.1 Shift duration

Default shift duration: `360` seconds of game time (6 minutes).

Expose: `shift_duration_seconds`, `time_scale`, `allow_grace_period`,
`customer_spawn_start_delay`, `spawn_interval_curve`.

The shift timer must use game time, not wall-clock time, so pausing
behaves correctly. In Godot:

-   `GameSession` owns a single shift clock advanced by `delta` in
    `_process` (or `_physics_process`) while the shift is running.
-   All gameplay timers (patience, preparation, spawning, grace periods)
    read from this clock or are advanced by `GameSession`, so pausing
    stops everything at once.
-   Pausing sets `get_tree().paused = true`. Gameplay nodes use
    `process_mode = PROCESS_MODE_PAUSABLE` (the default); the pause menu
    uses `PROCESS_MODE_WHEN_PAUSED`.
-   The clock accepts a manual `advance(seconds)` call so tests can run
    time forward deterministically.

## 9.2 Customer arrival

Use a configurable spawn schedule. Start slowly and increase the arrival
rate.

Suggested initial curve:

| Shift progress | Target spawn interval |
|----------------|-----------------------|
| 0–20%          | 22–28 seconds         |
| 20–45%         | 16–22 seconds         |
| 45–70%         | 12–18 seconds         |
| 70–100%        | 10–16 seconds         |

These are target ranges, not guarantees. Use a small random variation
within the configured range. Store the curve as a Godot `Curve` resource
in `ShiftConfig` and read it with `Curve.sample(progress)`, or as an
explicit array of bands; either is acceptable if it is configurable.

Spawn only when an available table exists. If no table is free, either
keep the next customer in a small entrance queue, or delay the next
spawn.

MVP default: queue up to `3` waiting customers at the entrance. Do not
spawn customers inside occupied geometry.

Use one `RandomNumberGenerator` owned by `GameSession` with a settable
seed so tests and bug reports can reproduce a shift.

## 9.3 Difficulty principles

Difficulty should rise through workload, not by making controls
unreliable or hiding essential information.

Increase: arrival frequency, variety of customer patience profiles,
number of simultaneous outstanding orders, occasional orders with only
one category or different combinations.

Do not initially increase: player movement speed difficulty, interaction
precision requirements, randomness of correct order processing,
untelegraphed customer behavior.

------------------------------------------------------------------------

# 10. Music, audio, and atmosphere

## 10.1 Audio direction

The bar should have music that feels appropriate to a real bar: relaxed,
warm, and atmospheric (warm bar jazz / lo-fi). The music should not
become ominous or frantic. As workload rises, it can become more upbeat,
rhythmically active, or instrumentally dense.

Music intensity must react to how many people are waiting and how busy
the bar is.

## 10.2 Adaptive music driver

Create a `MusicIntensityController` that calculates a normalized
pressure value from live gameplay metrics.

Inputs:

-   `waiting_customers`: customers waiting for an order to be taken.
-   `active_orders`: orders not yet completed.
-   `frustrated_customers`: customers above the frustration threshold.
-   `ready_items`: prepared items waiting to be picked up.
-   `entrance_queue_count`: customers waiting for a seat.

Normalize each input to 0–1 using configurable maximum values.

Pressure formula:

``` text
pressure = clamp(
    0.25 * normalize(waiting_customers)
  + 0.25 * normalize(active_orders)
  + 0.25 * normalize(frustrated_customers)
  + 0.15 * normalize(ready_items)
  + 0.10 * normalize(entrance_queue_count),
  0.0, 1.0
)
```

Smooth pressure over time to avoid abrupt changes:

``` text
smoothed_pressure = move_toward(
    smoothed_pressure,
    pressure,
    smoothing_speed * delta
)
```

Use the smoothed pressure to control music intensity.

## 10.3 Music implementation in Godot

Preferred implementation:

-   One loopable base track plus two or three layers (stems) of the same
    length and tempo.
-   Play them in sync with an `AudioStreamSynchronized` resource
    (Godot 4.3+) inside one `AudioStreamPlayer`, and adjust each
    sub-stream's volume from the smoothed pressure.
-   Fallback: one `AudioStreamPlayer` per layer, all started on the same
    frame, with volumes faded via `create_tween()`.
-   Keep tempo stable; use arrangement density and percussion to imply
    increased activity.
-   Return smoothly to a calmer mix when pressure falls.

If stems are unavailable, use two or three separate bar-appropriate
tracks and crossfade between them (compatible keys/tempos, no abrupt
cuts).

Intensity bands:

| Pressure  | Music behavior                               |
|-----------|----------------------------------------------|
| 0.00–0.24 | Calm, sparse, relaxed bar ambience           |
| 0.25–0.49 | Slightly fuller arrangement                  |
| 0.50–0.74 | More rhythmic energy and percussion          |
| 0.75–1.00 | Upbeat, full arrangement; still fits the bar |

Do not use music as the only indicator of urgency. Visual customer
reactions and UI cues remain necessary.

**Formats:** music and ambience as Ogg Vorbis (`.ogg`) with loop
enabled in the import settings; short sound effects as `.wav`.

**Web audio:** browsers block audio until the first user input. Start
music only after the player's first click, tap, or key press (e.g. on
the main menu), and never assume audio is already playing on boot.

## 10.4 Audio event list

Implement audio hooks for: customer enters, customer sits, order-taking
interaction, register submission success/failure, food becomes ready,
drink becomes ready, item pickup, correct delivery, wrong delivery,
customer becomes frustrated, customer leaves, tip payout, shift ends.

Use a centralized `AudioService` autoload. Gameplay systems emit
signals on the `EventBus`; `AudioService` listens and plays sounds.
Gameplay code must not look up audio players in the scene.

Sound style: retro 8-bit effects (door bell, order "blip", register
beeps and confirm "ding", counter bell when items are ready, cheerful
"pling" for correct delivery, short "bzzt" for mistakes, coin jingle for
tips, grumble and door slam when a customer leaves, a big bell at shift
end).

## 10.5 Sound mix

-   Create audio buses: `Master`, `Music`, `Ambience`, `SFX`.
-   Music should remain below important interaction cues.
-   Avoid loud repetitive alerts.
-   Provide separate volume settings for music, ambience, and sound
    effects, mapped to bus volumes with
    `AudioServer.set_bus_volume_db(index, linear_to_db(value))`.
-   Provide a mute option.
-   Do not make a high music intensity setting punish the player's
    ability to hear useful cues.

------------------------------------------------------------------------

# 11. Visual direction and UI

## 11.1 Art direction

-   Pixel art.
-   Warm neighborhood bar: dark green walls, warm wood floors, amber and
    gold accents.
-   Top-down or slightly angled top-down view.
-   Readable silhouettes and clear interaction zones.
-   Small, deliberate palette.
-   Cozy lighting and restrained decoration.
-   Customer expressions/emotes should be readable at the game's
    resolution.

The environment should feel like a place people want to spend time in,
not a sterile restaurant-management dashboard.

Concept art for characters, items, emotes, props, and screens exists in
`docs/img/` (generated by `docs/art.py`). It may be used as placeholder
or starting art; in-game sprites should be imported at native size
(e.g. characters are 18 × 28 px), not the enlarged copies.

## 11.2 Pixel-art project settings

Set these in `project.godot`:

| Setting                                                  | Value                  |
|----------------------------------------------------------|------------------------|
| `display/window/size/viewport_width` / `_height`         | `320` / `180`          |
| `display/window/size/window_width_override` / `_height_override` | `1280` / `720` (desktop window) |
| `display/window/stretch/mode`                            | `viewport`             |
| `display/window/stretch/aspect`                          | `keep`                 |
| `display/window/stretch/scale_mode`                      | `integer`              |
| `rendering/textures/canvas_textures/default_texture_filter` | `Nearest`           |
| `rendering/2d/snap/snap_2d_transforms_to_pixel`          | `true`                 |
| `rendering/renderer/rendering_method` (and `.mobile`)    | `gl_compatibility`     |
| `display/window/handheld/orientation`                    | sensor landscape       |

Integer scaling keeps every pixel square. On screens whose size is not
an exact multiple of 320 × 180, the remaining space is letterboxed; fill
it with the bar's dark green rather than black.

UI text uses a pixel font at its native size. All UI lives in a
`CanvasLayer` so it is not affected by world sorting.

## 11.3 Required scene objects

The bar scene must contain:

-   Player spawn (`Marker2D`).
-   Entrance and customer spawn point.
-   At least `4` customer tables/seats, each with an interaction point
    (`Marker2D`) for walk-to-target.
-   Register/service counter.
-   Food preparation/pickup station.
-   Drink preparation/pickup station.
-   Clear walkable paths connecting all stations and tables.
-   Walls and collision boundaries.
-   A `NavigationRegion2D` covering the walkable floor.
-   Optional decorative bar counter, windows, stools, plants, posters,
    lamps.

Build the floor and walls with a `TileMapLayer`. Start with a compact
layout that fits one 320 × 180 screen. Do not build a large venue before
the core loop is playable.

## 11.4 Required HUD

Display: shift timer, current tips earned, player carry inventory (up to
capacity), number of customers waiting for service, optional general
station-ready counts, pause control (an on-screen button on touch
devices).

Do not display: persistent order item contents, a complete customer
order list, hidden customer patience numbers.

## 11.5 Customer visual states

Use animation/emote states to communicate: calm, waiting, impatient,
annoyed, very frustrated, happy/served, leaving.

Use subtle indicators such as thought bubbles, watch-checking, tapping,
or small icons. Avoid making the scene visually noisy. Use
`AnimatedSprite2D` with a `SpriteFrames` resource per character.

## 11.6 Accessibility

-   Adjustable speech-bubble duration.
-   Option to require a press or tap to dismiss an order bubble.
-   Distinct icons as well as colors for food and drinks.
-   UI scale setting if practical.
-   Separate audio sliders.
-   Avoid relying on color alone to communicate frustration.
-   Pause must stop gameplay timers and customer frustration.
-   Touch targets of at least `24 × 24` base pixels.

------------------------------------------------------------------------

# 12. Technical architecture

## 12.1 General architecture rules

-   Use small, focused nodes, each with one script and one job.
-   Separate game state from scene presentation: pure logic lives in
    `RefCounted` classes (no node, no scene) that can be tested
    headless; nodes own presentation and call into the logic.
-   Use custom `Resource` classes (`.tres` files) for static
    content/configuration.
-   Use **signals** for communication between independent systems.
-   Keep autoloads (Godot's global singletons) to a small, fixed set:
    `EventBus`, `Settings`, `AudioService`. Shift-level services
    (`GameSession`, `OrderService`, etc.) are nodes inside `bar.tscn`,
    so restarting the scene resets them.
-   Avoid putting all gameplay logic in one `GameManager`.
-   Avoid direct references between every customer and every station.
-   Use IDs to connect customers, tables, orders, and prepared items.
-   Use deterministic state transitions where possible.
-   Make important tuning values `@export` properties on config
    resources, editable in the Inspector.
-   Keep the code testable without requiring rendered sprites.
-   Never store runtime state inside shared `.tres` resources. If a
    resource must hold per-instance state, `duplicate()` it first.

## 12.2 Folder structure

``` text
res://
  project.godot
  export_presets.cfg
  .gitignore                      (ignores .godot/ and build/)
  addons/
    gut/                          (test framework, see 18)
  assets/
    art/
      characters/
      environment/
      items/
      ui/
      vfx/
    audio/
      music/
      sfx/
      ambience/
    fonts/
  data/
    menu/                         (MenuItemDefinition .tres)
    customers/                    (CustomerProfile .tres)
    config/                       (ShiftConfig, GameBalanceConfig, AudioConfig .tres)
  scenes/
    boot.tscn
    main_menu.tscn
    bar.tscn
    player/
      player.tscn
    customers/
      customer.tscn
    interactables/
      table.tscn
      register.tscn
      preparation_station.tscn
    ui/
      hud.tscn
      register_ui.tscn
      pickup_ui.tscn
      speech_bubble.tscn
      pause_menu.tscn
      settings_menu.tscn
      results_screen.tscn
  scripts/
    autoload/                     (event_bus.gd, settings.gd, audio_service.gd)
    core/                         (game_session.gd, shift_clock.gd, shift_statistics.gd)
    domain/                       (pure RefCounted logic and data classes)
    input/                        (input_router.gd)
    player/
    interaction/
    customers/
    orders/
    stations/
    inventory/
    economy/                      (satisfaction_service.gd, tip_calculator.gd)
    audio/                        (music_intensity_controller.gd)
    ui/
    resources/                    (Resource class definitions)
  tests/
    unit/
    integration/
  build/                          (export output, not committed)
```

Naming: files and folders in `snake_case`; `class_name` in
`PascalCase`; signals, functions, and variables in `snake_case`;
constants and enum values in `UPPER_SNAKE_CASE`.

## 12.3 Systems and responsibilities

### `EventBus` (autoload)

Declares the game-wide typed signals (see 12.5). Holds no state.

### `Settings` (autoload)

Holds player settings (volumes, mute, bubble duration, dismiss mode, UI
scale). Saves and loads them with `ConfigFile` at
`user://settings.cfg` (works on desktop, mobile, and web).

### `AudioService` (autoload)

Listens to `EventBus` signals and plays sound effects on the `SFX` bus.
Owns the music player used by `MusicIntensityController`.

### `GameSession` (node in `bar.tscn`)

Owns the active shift lifecycle: start shift, pause/resume, own the
shift clock and RNG, end shift, emit shift signals.

It must not own customer AI, order preparation, or UI rendering.

### `InputRouter`

-   Reads the Input Map actions and pointer clicks/taps.
-   Emits intents: `move_vector`, `interact_pressed`,
    `walk_to_target(target)`, `walk_to_point(position)`,
    `pause_pressed`.
-   Ignores gameplay input while a modal UI is open.

### `CustomerSpawner`

-   Reads spawn configuration.
-   Instantiates `customer.tscn`.
-   Checks available seats/entrance queue capacity.
-   Emits customer-spawn signals.

### `SeatManager`

-   Tracks available and occupied tables/seats.
-   Assigns a seat to a customer.
-   Releases seat when customer leaves.
-   Prevents two customers occupying the same seat.

### `CustomerController` (script on `customer.tscn`)

-   Owns one customer's runtime state.
-   Handles state transitions and presentation.
-   Requests order generation.
-   Receives service events.
-   Does not implement the global order queue.

### `CustomerProfile` (Resource)

Static customer archetype data.

### `OrderService`

-   Creates orders.
-   Validates register submissions.
-   Tracks order progress.
-   Associates orders with customer IDs.
-   Emits order signals.

### `PreparationStation`

Reusable station logic parameterized by an exported `category`. Food
station accepts food; drink station accepts drinks. Processes a FIFO
queue. Marks items ready.

### `PlayerInventory`

-   Tracks carried prepared items.
-   Enforces carry capacity.
-   Adds/removes items.
-   Emits inventory changed signals.

### `PlayerController` (script on `player.tscn`, a `CharacterBody2D`)

-   Receives move intents from `InputRouter`.
-   Moves the character with `move_and_slide()`.
-   Follows a `NavigationAgent2D` path for walk-to-target intents.
-   Faces movement direction and drives walk animations.
-   Requests interactions.

### `InteractionController`

-   Finds the closest valid interactable in range.
-   Displays the interaction prompt.
-   Invokes the selected interaction.
-   Triggers the interaction automatically when a walk-to-target
    arrives.

### `SatisfactionService`

-   Calculates frustration.
-   Calculates final satisfaction.
-   Resolves customer departure outcomes.

### `TipCalculator`

-   Calculates tips from customer profile and satisfaction.
-   Pure logic (`RefCounted` or static functions); no UI or scene
    dependency.

### `ShiftStatistics`

Tracks shift metrics and creates a results data object.

### `MusicIntensityController`

-   Reads gameplay pressure metrics.
-   Smooths the intensity value.
-   Controls music layers/crossfades.

### `HUDController`

Displays timer, tips, inventory, non-spoiler status information, and
the touch pause button.

### `ResultsScreenController`

Displays the final shift report and restart action.

## 12.4 Data resources

Create custom `Resource` classes (scripts in `scripts/resources/`,
instances in `data/`):

-   `MenuItemDefinition`
-   `CustomerProfile`
-   `ShiftConfig`
-   `GameBalanceConfig`
-   `AudioConfig` (if useful)

``` gdscript
# scripts/resources/menu_item_definition.gd
class_name MenuItemDefinition
extends Resource

@export var item_id: StringName
@export var display_name: String
@export var category: Domain.ItemCategory
@export var prep_duration_seconds: float = 3.0
@export var base_price: int = 1
@export var icon: Texture2D
@export var tags: PackedStringArray
```

``` gdscript
# scripts/resources/shift_config.gd
class_name ShiftConfig
extends Resource

@export var shift_duration_seconds: float = 360.0
@export var initial_spawn_delay: float = 3.0
@export var spawn_interval_curve: Curve
@export var spawn_interval_jitter: float = 3.0
@export var max_entrance_queue: int = 3
@export var max_customers_per_shift: int = 40
@export var allow_grace_period: bool = false
@export var customer_grace_period_seconds: float = 5.0
```

``` gdscript
# scripts/resources/game_balance_config.gd
class_name GameBalanceConfig
extends Resource

@export var interaction_range_px: float = 20.0
@export var player_move_speed_px: float = 64.0
@export var carry_capacity: int = 2
@export var speech_bubble_duration: float = 4.0
@export var base_satisfaction: float = 70.0
@export var wrong_submission_penalty: float = 8.0
@export var wrong_delivery_penalty: float = 12.0
@export var food_wait_penalty_weight: float = 25.0
@export var drink_wait_penalty_weight: float = 25.0
```

## 12.5 Signals

Declare typed signals on the `EventBus` autoload. Connect with
`EventBus.order_submitted.connect(_on_order_submitted)`; never connect
by string name.

``` gdscript
# scripts/autoload/event_bus.gd
extends Node

signal shift_started
signal shift_time_changed(time_left: float)
signal shift_ended(results: ShiftResults)
signal customer_spawned(customer_id: StringName)
signal customer_seated(customer_id: StringName, table_id: StringName)
signal customer_order_taken(customer_id: StringName, order_id: StringName)
signal order_submitted(order_id: StringName, correct: bool)
signal prepared_item_ready(item: PreparedItem)
signal item_picked_up(item: PreparedItem)
signal item_delivered(item: PreparedItem, correct: bool)
signal customer_frustration_changed(customer_id: StringName, frustration: float)
signal customer_left(customer_id: StringName, served: bool)
signal tip_awarded(customer_id: StringName, amount: int)
signal inventory_changed(items: Array[PreparedItem])
signal room_pressure_changed(pressure: float)
```

Local signals (declared on a node and used only by its parent) are fine
for scene-internal communication, e.g. a button telling its menu it was
pressed.

------------------------------------------------------------------------

# 13. GDScript domain models

These are conceptual contracts. Adapt names and details to the project,
but preserve the separation of responsibilities.

``` gdscript
# scripts/domain/domain.gd
class_name Domain
extends RefCounted

enum ItemCategory { FOOD, DRINK }

enum CustomerState {
    SPAWNING,
    SEEKING_SEAT,
    WALKING_TO_SEAT,
    SEATED_NEEDS_ORDER,
    ORDER_BEING_TAKEN,
    ORDER_TAKEN,
    WAITING_FOR_ORDER_SUBMISSION,
    PREPARING,
    PARTIALLY_READY,
    READY,
    WAITING_FOR_DELIVERY,
    PARTIALLY_SERVED,
    COMPLETED,
    FRUSTRATED,
    LEAVING,
    DESPAWNED,
}

enum OrderStatus {
    TAKEN,
    PARTIALLY_SUBMITTED,
    SUBMITTED,
    PARTIALLY_READY,
    READY,
    PARTIALLY_PICKED_UP,
    PICKED_UP,
    PARTIALLY_DELIVERED,
    COMPLETED,
    FAILED,
    CANCELLED,
}
```

``` gdscript
# scripts/domain/prepared_item.gd
class_name PreparedItem
extends RefCounted

var prepared_item_id: StringName
var item_id: StringName
var order_id: StringName
var customer_id: StringName
var category: Domain.ItemCategory
```

``` gdscript
# scripts/domain/order_runtime.gd
class_name OrderRuntime
extends RefCounted

var order_id: StringName
var customer_id: StringName
var table_id: StringName

var has_food: bool = false
var has_drink: bool = false
var requested_food_item_id: StringName
var requested_drink_item_id: StringName

var food_submitted: bool = false
var drink_submitted: bool = false
var food_ready: bool = false
var drink_ready: bool = false
var food_picked_up: bool = false
var drink_picked_up: bool = false
var food_delivered: bool = false
var drink_delivered: bool = false

var order_taken_at: float = 0.0
var food_wait_started_at: float = -1.0
var drink_wait_started_at: float = -1.0

var mistakes: int = 0
var status: Domain.OrderStatus = Domain.OrderStatus.TAKEN
```

Implementation notes:

-   Do not rely on empty-string ambiguity to indicate whether an item
    category exists. Use the explicit `has_food` and `has_drink` flags.
-   Runtime data must not be stored inside shared `.tres` resources.
-   Generate unique IDs for every runtime customer, table, order, and
    prepared item from a counter owned by `GameSession` (e.g.
    `&"order_12"`), reset on restart.
-   Domain classes extend `RefCounted`, so they are freed automatically
    and can be created in tests without a scene tree.

------------------------------------------------------------------------

# 14. Movement, navigation, and collision

## 14.1 Movement

-   The player is a `CharacterBody2D`. Set `velocity` and call
    `move_and_slide()` in `_physics_process`.
-   Keyboard movement uses `Input.get_vector(...)`, which already
    normalizes diagonals.
-   Pointer movement (walk-to-target / walk-to-point) uses a
    `NavigationAgent2D` on the player: set `target_position`, then move
    toward `get_next_path_position()` each physics frame until
    `is_navigation_finished()`.
-   Name the physics layers in Project Settings: `1 walls`,
    `2 furniture`, `3 player`, `4 customers`, `5 interactables`,
    `6 tap_targets`.
-   Keep movement responsive; avoid momentum-heavy movement unless
    deliberately desired.
-   The camera is a fixed `Camera2D` (or none) because the bar fits on
    one screen.

## 14.2 Customer movement

For MVP, customers only need to move from the entrance to an assigned
seat and from their seat to the exit.

Options:

-   `NavigationAgent2D` on the same `NavigationRegion2D` the player uses
    (preferred; it is built into Godot).
-   Simple waypoint movement along a `Path2D` for a fixed layout.
-   Do not build a custom general-purpose pathfinding system.

If customers can block the player's route, ensure they do not create
unrecoverable bottlenecks. Customers should not collide with the player
(put them on a layer the player's mask ignores), or use the navigation
agent's avoidance.

## 14.3 Sorting

Use Y-sorting so characters appear behind/in front of objects
correctly: enable `y_sort_enabled` on the parent node that holds
characters and furniture, and set each sprite's offset so its origin is
at the character's feet or the object's base.

------------------------------------------------------------------------

# 15. UI behavior details

## 15.1 Main menu

Minimum: game title `TIMEYAN`, Start Shift, Settings, Quit.

Hide Quit on web and iOS (browsers and iOS do not allow apps to close
themselves); check with `OS.has_feature("web")` and
`OS.has_feature("ios")`.

## 15.2 Pause menu

Minimum: Resume, Restart Shift (with confirmation), Settings, Main
Menu.

Pause must freeze: shift timer, customer patience timers, preparation
timers, customer movement, spawn schedule, adaptive pressure smoothing
(or freeze the current mix).

The game also pauses automatically when it loses focus: handle
`NOTIFICATION_APPLICATION_FOCUS_OUT` (desktop and web tab switch) and
`NOTIFICATION_APPLICATION_PAUSED` (mobile app sent to background).

## 15.3 HUD

Suggested layout: top-left remaining shift time; top-right tips and the
pause button; bottom carry slots; small status area for waiting
customers and ready pickup counts; context prompt near the player or
target.

Avoid a large management dashboard. The room itself should remain the
main focus.

## 15.4 Feedback language

In-game text is in English. Use short, readable messages: "Order taken",
"Order submitted", "Wrong order", "Food ready", "Drink ready", "Hands
full", "Nothing ready yet", "Correct delivery", "That's not for this
table", "Customer is getting impatient".

Do not rely on text alone; pair important messages with audio/visual
cues.

------------------------------------------------------------------------

# 16. Failure cases and edge conditions

The implementation must explicitly handle:

1.  Customer leaves before the player takes their order.
2.  Customer leaves while food is preparing.
3.  Customer leaves while drink is preparing.
4.  Customer leaves after one category has been delivered.
5.  Player tries to submit an order twice.
6.  Player submits the wrong food but correct drink.
7.  Player submits the correct food but wrong drink.
8.  Player tries to collect an item when inventory is full.
9.  Player tries to collect an item that is not ready.
10. Player delivers an item to the wrong table.
11. Player attempts to deliver an item twice.
12. Two customers are assigned to one table due to a spawn race.
13. Shift ends while an order is in preparation.
14. Shift ends while the player is carrying items.
15. Shift ends while a customer is leaving.
16. Player pauses during an interaction.
17. Player restarts during an active shift.
18. A station queue contains an item for a customer who has left.
19. A customer has only food or only a drink.
20. A customer has no available seat.
21. The app loses focus or is sent to the background mid-shift.
22. A tap lands on a UI control and on the world at the same time.
23. The player taps a new target while already walking to another.
24. The walk-to-target is blocked or the target becomes invalid (e.g.
    the customer leaves) before arrival.
25. Audio has not been unlocked yet in the browser.

Default resolution policy:

-   Never duplicate an item.
-   Never let an invalid order state crash the shift.
-   Cancel or waste items for customers who have left.
-   Record all unresolved orders in shift statistics.
-   On shift end, stop spawning and resolve all active customers
    consistently. Default: freeze the simulation and show results
    immediately; unresolved customers count as unserved and do not tip.
-   Restart must clear all runtime data, queues, customer instances,
    inventory, timers, and statistics. Reloading `bar.tscn` with
    `get_tree().reload_current_scene()` is the preferred way, since all
    shift-level services live in that scene.
-   Focus loss pauses the game; it does not end the shift.
-   An invalid walk target cancels the walk; the player stops and stays
    idle.

------------------------------------------------------------------------

# 17. Balancing and tuning targets

These are initial values for a first playable build, not final balance.

| Parameter              | Initial value                |
|------------------------|------------------------------|
| Shift duration         | 360 seconds                  |
| Tables                 | 4                            |
| Carry capacity         | 2                            |
| Interaction range      | 20 px (1.25 tiles)           |
| Player move speed      | 64 px/s (4 tiles/s)          |
| Entrance queue max     | 3                            |
| Starting spawn interval| 22–28 seconds                |
| Late spawn interval    | 10–16 seconds                |
| Customer grace period  | 5 seconds                    |
| Food prep range        | 5–9 seconds                  |
| Drink prep range       | 2–4 seconds                  |
| Speech bubble duration | 4 seconds                    |
| Base satisfaction      | 70/100                       |
| Maximum satisfaction   | 100                          |
| Minimum satisfaction   | 0                            |
| Touch target minimum   | 24 × 24 base px              |

The first playtest should answer:

-   Can a new player understand the loop without explanation?
-   Is remembering one order manageable?
-   Does remembering two or three simultaneous orders feel challenging
    but fair?
-   Is two-item capacity meaningful?
-   Are food/drink station trips interesting rather than tedious?
-   Does the room become busy at a satisfying pace?
-   Does the adaptive music communicate pressure without becoming
    annoying?
-   Can a skilled player recover from one mistake?
-   Does tap-to-act feel as quick as the keyboard on a phone?

Tune only after observing a complete shift.

------------------------------------------------------------------------

# 18. Testing plan

Use **GUT** (Godot Unit Test, the Godot 4 version) installed in
`res://addons/gut/`. Tests live in `res://tests/` and are named
`test_*.gd`.

## 18.1 Unit tests (pure logic, `tests/unit/`)

Test `RefCounted` domain logic without any scene: tip calculation,
satisfaction calculation, frustration normalization, order submission
validation, delivery validation, carry capacity, shift statistics
aggregation, music pressure normalization, spawn interval sampling.

## 18.2 Integration tests (scenes, `tests/integration/`)

Instantiate `bar.tscn` (or smaller test scenes), set a fixed RNG seed,
and advance the shift clock with `advance(seconds)` instead of waiting
in real time. Test: customer spawns and gets a seat; customer can
receive an order; order is hidden after the speech bubble closes;
register accepts correct items; register rejects wrong items; food and
drink prepare independently; ready items appear at the correct stations;
inventory refuses pickup at capacity; correct delivery completes an
order; wrong-table delivery does not complete an order; patience changes
over time; customer leaves when patience is exhausted; pause freezes
timers; shift ends and displays results; restart produces a clean shift;
a walk-to-target intent ends in the target's interaction.

## 18.3 Manual acceptance checklist

-   [ ] Player can move through the entire bar without getting stuck.
-   [ ] All stations and tables are reachable, by keyboard and by tap.
-   [ ] Interaction prompt appears only when appropriate.
-   [ ] Order speech bubble is readable.
-   [ ] Order contents disappear after communication.
-   [ ] No persistent order contents are visible in the HUD/register.
-   [ ] Food and drinks use separate queues and pickup points.
-   [ ] Inventory capacity is enforced.
-   [ ] Items remain associated with their intended customer.
-   [ ] Customers react differently based on patience.
-   [ ] Food and drink frustration are independent.
-   [ ] Tips vary by customer profile and satisfaction.
-   [ ] Music intensity changes with room pressure.
-   [ ] Shift timer pauses correctly, including on focus loss.
-   [ ] Results screen accurately reports the shift.
-   [ ] Restart clears all state.
-   [ ] Pixels stay sharp and square at every window size.
-   [ ] Web build runs in a desktop and a mobile browser; music starts
        after the first input.
-   [ ] A full shift can be played on a phone with touch only.

## 18.4 Command-line verification

Run these from the project folder (`godot` is the Godot 4 executable;
on macOS it may be
`/Applications/Godot.app/Contents/MacOS/Godot`):

``` text
# Import resources and surface script/scene errors (Godot 4.3+)
godot --headless --path . --import

# Parse-check a single script
godot --headless --path . --check-only --script res://scripts/core/game_session.gd

# Run all tests
godot --headless --path . -s addons/gut/gut_cmdln.gd -gdir=res://tests -ginclude_subdirs -gexit

# Export builds (export templates must be installed)
godot --headless --path . --export-release "macOS" build/macos/Timeyan.zip
godot --headless --path . --export-release "Web" build/web/index.html
godot --headless --path . --export-release "Android" build/android/Timeyan.apk
```

A milestone is complete only when the import shows no errors and all
tests pass.

------------------------------------------------------------------------

# 19. Development milestones

## Milestone 1 --- Movement prototype

Deliver: Godot 4 project with the settings in 11.2, Input Map actions,
`.gitignore`, GUT installed, autoload stubs (`EventBus`, `Settings`,
`AudioService`), `InputRouter` (keyboard), bar test scene with
`TileMapLayer` walls, player `CharacterBody2D` movement, wall/furniture
collision, interactable detection and prompt.

Acceptance: the player can move around the room and interact with a
test object; headless import is clean; one sample test passes.

## Milestone 2 --- Customer prototype

Deliver: customer spawn, seat assignment, customer movement to seat
(`NavigationAgent2D` or waypoints), customer order-taking interaction,
temporary speech bubble, customer state machine.

Acceptance: one customer can enter, sit, communicate an order, and wait.

## Milestone 3 --- Order and memory prototype

Deliver: `MenuItemDefinition` resources, hidden order runtime data,
register UI, correct/wrong submission validation, separate food/drink
queues.

Acceptance: the player can memorize an order and submit it correctly or
incorrectly.

## Milestone 4 --- Preparation and delivery

Deliver: independent station timers driven by the shift clock, pickup
interactions, player inventory, carry capacity, delivery validation.

Acceptance: the player can complete a full order from memory through
delivery.

## Milestone 5 --- Customers and scoring

Deliver: five `CustomerProfile` resources, independent food/drink
patience, frustration presentation, satisfaction calculation, tip
calculation, customer leaving.

Acceptance: different service outcomes produce different customer
reactions and tips.

## Milestone 6 --- Full shift

Deliver: shift timer, spawn difficulty curve, shift statistics, results
screen, pause menu, restart flow.

Acceptance: a full shift can be played from start to results without
developer intervention.

## Milestone 7 --- Audio and polish

Deliver: audio buses, bar ambience, base music, adaptive music layers
(`AudioStreamSynchronized`) or crossfades, interaction SFX, pixel-art
pass, UI feedback, settings menu with saved settings, accessibility
options.

Acceptance: pressure changes are communicated through both gameplay
presentation and music.

## Milestone 8 --- Pointer, touch, and platforms

Deliver: pointer intents in `InputRouter` (click and tap), tap-to-act
and walk-to-point with `NavigationAgent2D`, enlarged tap hit areas, tap
destination marker, on-screen pause button on touch devices,
auto-pause on focus loss and backgrounding, web audio unlock on first
input, landscape orientation, Quit hidden where unsupported, export
presets for macOS, Windows, Linux, Web (single-threaded, no special
server headers needed), Android, and iOS.

Acceptance: a complete shift can be played with touch alone in a mobile
browser and on an Android phone; desktop and web builds export from the
command line; the iOS export produces an Xcode project when run on a
Mac with Xcode installed.

------------------------------------------------------------------------

# 20. Implementation instructions for the coding agent

1.  Inspect the existing project (`project.godot`, scenes, scripts)
    before creating or replacing files.
2.  Preserve existing project conventions and addons where sensible.
3.  If no project exists, create a Godot 4 project with the settings in
    11.2 and the folder structure in 12.2.
4.  Follow the Godot ground rules in 0.4 at all times (Godot 4 APIs,
    typed GDScript, Compatibility renderer).
5.  Implement the MVP in the milestone order above.
6.  Use placeholder art and audio until the complete loop works.
7.  Keep all important balancing values configurable in resources.
8.  Do not introduce a persistent order ticket UI.
9.  Do not collapse food and drink into one station or one timer.
10. Do not let customer wealth replace satisfaction in the tip
    calculation; both must matter.
11. Do not make music intensity depend only on elapsed shift time. It
    must respond to workload/waiting pressure.
12. Add GUT tests for pure domain logic.
13. Run the command-line checks in 18.4 and fix all errors before
    declaring a milestone complete.
14. If a requirement is ambiguous, choose the simplest behavior
    consistent with this document and record the assumption in
    `docs/implementation_notes.md`.
15. Do not stop after producing architecture diagrams or placeholder
    scripts. The target is a playable build.
16. At the end of each milestone, report:
    -   What was implemented.
    -   Files/scenes created or modified.
    -   Tests run and results.
    -   Known issues.
    -   Exact next milestone.

## Required final handoff

When the MVP is complete, provide:

-   How to open and run the project (Godot version, which file to
    open).
-   Controls (keyboard and touch).
-   Implemented gameplay systems.
-   Test results.
-   How to export each platform, and which tools each one needs
    (export templates; Android SDK and JDK for Android; a Mac with
    Xcode and an Apple developer account for iOS).
-   Known limitations.
-   Any required asset/audio placeholders.
-   Suggested next improvements, clearly separated from MVP
    requirements.

------------------------------------------------------------------------

# 21. Future expansion ideas (not MVP requirements)

Only consider these after the MVP is stable:

-   More bar layouts and venues.
-   More menu items and larger orders.
-   Customers who order multiple drinks or food items.
-   Customer groups sharing a table.
-   Special requests and modifiers.
-   Regular customers with recognizable personalities.
-   Daily challenges and shift modifiers.
-   Unlockable music and visual themes.
-   Upgradeable carrying capacity.
-   A tray mechanic.
-   Optional order notebook as an accessibility/easier difficulty mode.
-   Difficulty modes that alter memory support and customer patience.
-   More complex preparation stations.
-   End-of-day progression and cosmetic upgrades.
-   Gamepad support.
-   Store releases (Steam, itch.io, App Store, Google Play).

These ideas must not delay the first complete playable version.

------------------------------------------------------------------------

# 22. Open design decisions

Use the defaults below unless the project owner explicitly changes them:

| Decision             | MVP default                                              |
|----------------------|----------------------------------------------------------|
| Engine               | Godot 4.x, GDScript, Compatibility renderer             |
| Platforms            | Desktop (macOS, Windows, Linux), web, Android, iOS       |
| Input                | Keyboard + pointer (mouse and touch, tap-to-act)         |
| Base resolution      | 320 × 180, integer scaling, letterboxed                  |
| Tile size            | 16 px                                                    |
| Camera               | Top-down 2D, static (room fits one screen)               |
| Art                  | Pixel art                                                |
| Shift length         | 6 minutes                                                |
| Tables               | 4                                                        |
| Carry capacity       | 2 items                                                  |
| Menu size            | 7 items                                                  |
| Standard order       | 1 food + 1 drink                                         |
| Order memory         | No persistent order list                                 |
| Register             | One shared submission point                              |
| Preparation          | Separate food and drink stations                         |
| Station queues       | FIFO, one item at a time per station                     |
| Customer patience    | Separate food/drink values                               |
| Main score           | Tips                                                     |
| Tip factors          | Customer profile + satisfaction                          |
| Music                | Relaxed bar music that becomes more upbeat with workload |
| Test framework       | GUT                                                      |
| Multiplayer          | No                                                       |
| Campaign progression | No, not in MVP                                           |

------------------------------------------------------------------------

# 23. Core design summary for implementation

Build a compact top-down pixel-art bar in Godot 4 where the player takes
orders by speaking to seated customers, remembers the orders without a
persistent ticket list, submits them at a register, collects food and
drinks from separate stations, carries a maximum of two items, and
delivers them to the correct tables.

Customers have individual personalities, wealth/tip profiles, and
separate patience for food and drinks. Their frustration rises as the
relevant item takes longer. Final satisfaction depends on waiting,
correctness, and preferences. Tips depend on both satisfaction and the
customer's profile, so a wealthy dissatisfied customer can still leave
more money than a poor satisfied customer.

A shift lasts six minutes by default. Customer arrivals become more
frequent as the shift progresses. The room's pressure is calculated from
waiting customers, active orders, frustrated customers, ready items, and
the entrance queue. That pressure smoothly changes the music from calm
bar ambience to a fuller, more upbeat arrangement.

The game is played with a keyboard on desktop and with taps on phones
and in mobile browsers, from one Godot project that exports to desktop,
web, and mobile.

**The first development priority is not content volume or visual polish.
It is one complete, reliable, playable service loop.**
