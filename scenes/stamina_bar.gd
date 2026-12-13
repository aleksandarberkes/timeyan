class_name StaminaBar
extends Node2D
## Sprint bar in the bottom-left corner of the screen (it lives in a CanvasLayer,
## so it stays put while the camera moves). The node's position is its top-left corner.
## Hidden while full; it appears as soon as sprinting starts.
## After it was run down to empty it turns dark yellow until it can be used again.

## Width of the yellow part when full, in pixels.
@export var width := 160
## Height of the yellow part, in pixels.
@export var height := 6
@export var fill_color := Color("f5d04a")
@export var back_color := Color("111c1b")
## Colour while locked (after running it empty).
@export var locked_color := Color("a3862e")  # dark yellow
## Blinks per second while locked, alternating with Locked Blink Color. 0 = no blinking.
@export var blink_rate := 0.0
@export var locked_blink_color := Color("4a5654")  # dark grey

## 0 = empty, 1 = full. The player script sets this every frame.
var ratio := 1.0:
	set(value):
		ratio = clampf(value, 0.0, 1.0)
		visible = ratio < 1.0
		queue_redraw()

## True while sprinting is locked. The player script sets this.
var locked := false:
	set(value):
		if value != locked:
			locked = value
			_blink_time = 0.0
			queue_redraw()

var _blink_time := 0.0  # seconds spent locked; drives the blinking


func _ready() -> void:
	visible = ratio < 1.0


func _process(delta: float) -> void:
	if locked:
		_blink_time += delta
		queue_redraw()


func _draw() -> void:
	draw_rect(Rect2(-1, -1, width + 2, height + 2), back_color)
	var color := fill_color
	if locked:
		var first_half := fmod(_blink_time * blink_rate, 1.0) < 0.5
		color = locked_color if first_half else locked_blink_color
	draw_rect(Rect2(0, 0, roundf(width * ratio), height), color)
