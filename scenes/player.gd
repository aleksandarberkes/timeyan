extends CharacterBody2D

@export_group("Movement")
## Walking speed in pixels per second (32 px = 1 tile).
@export var walk_speed := 160.0
## Speed while sprinting, in pixels per second.
@export var run_speed := 260.0

@export_group("Sprint")
## How much sprint the waiter has when the bar is full.
@export var max_stamina := 100.0
## How fast the bar empties while sprinting, per second. 40 = a full bar lasts 2.5 seconds.
@export var drain_per_second := 40.0
## How fast the bar fills back up when not sprinting, per second. 20 = 5 seconds from empty to full.
@export var refill_per_second := 20.0
## After running the bar down to empty, sprinting is locked until it refills
## to at least this much (0.7 = 70%). Stopping before empty never locks it.
@export_range(0.0, 1.0, 0.05) var min_to_start := 0.7

@onready var sprite: AnimatedSprite2D = $AnimatedSprite2D
@onready var stamina_bar: StaminaBar = $HUD/StaminaBar

var facing := "down"
var stamina := 0.0
var exhausted := false  # ran the bar to 0: locked until it refills to min_to_start


func _ready() -> void:
	stamina = max_stamina


func _physics_process(delta: float) -> void:
	var direction := Input.get_vector("move_left", "move_right", "move_up", "move_down")
	var sprinting := _update_stamina(direction, delta)
	var speed := run_speed if sprinting else walk_speed
	velocity = direction * speed
	move_and_slide()
	sprite.speed_scale = speed / walk_speed  # legs move faster when running
	_update_animation(direction)


## Locks or unlocks sprinting, then drains or refills stamina.
## Returns true when the waiter is running this frame.
func _update_stamina(direction: Vector2, delta: float) -> bool:
	if stamina == 0.0:
		exhausted = true  # ran the bar dry: locked
	elif exhausted and stamina >= max_stamina * min_to_start:
		exhausted = false  # refilled enough: unlocked again

	var running := Input.is_action_pressed("sprint") and not exhausted and direction != Vector2.ZERO
	if running:
		stamina = maxf(stamina - drain_per_second * delta, 0.0)
	else:
		stamina = minf(stamina + refill_per_second * delta, max_stamina)

	stamina_bar.ratio = stamina / max_stamina
	stamina_bar.locked = exhausted
	return running


func _update_animation(direction: Vector2) -> void:
	if direction == Vector2.ZERO:
		sprite.play("idle_" + facing)
		return
	if absf(direction.x) > absf(direction.y):
		facing = "side"
		sprite.flip_h = direction.x < 0
	elif direction.y < 0:
		facing = "up"
	else:
		facing = "down"
	sprite.play("walk_" + facing)
