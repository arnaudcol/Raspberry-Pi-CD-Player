import evdev
from evdev import ecodes

device = evdev.InputDevice('/dev/input/event1')
print(device)

current_position = (0,0)
for event in device.read_loop():
	if event.type == evdev.ecodes.EV_KEY:
		print(evdev.categorize(event))
	if event.type == ecodes.EV_ABS:
		if event.code == ecodes.ABS_X:
			x = event.value
		elif event.code == ecodes.ABS_Y:
			y = event.value
			if(y < 2000):
				if(x < 2000):
					print("Lower left")
				else:
					print("Upper left")
			else:
				if(x < 2000):
					print("Lower right")
				else:
					print("Upper right")
			print(f"Touch coordinates: x={x}, y={y}")