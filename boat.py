"""Runs on the boat (Raspberry Pi + camera + rudder servo + brushless motor).

Rewritten in 2026. NOT tested on the real boat: I no longer have it.
Same pins and same signals as the original program.
"""
import time

import numpy as np
import RPi.GPIO as GPIO
from picamera import PiCamera
from picamera.array import PiRGBArray

from steering import rudder_for

MOTOR_PIN, SERVO_PIN = 18, 17
SIZE = (320, 240)
CRUISE = 7.5               # motor signal used in 2024


def main():
    GPIO.setmode(GPIO.BCM)
    GPIO.setup([MOTOR_PIN, SERVO_PIN], GPIO.OUT)
    motor, servo = GPIO.PWM(MOTOR_PIN, 50), GPIO.PWM(SERVO_PIN, 50)
    motor.start(0)
    servo.start(0)
    camera = PiCamera(resolution=SIZE, framerate=10)
    frame = PiRGBArray(camera, size=SIZE)
    last = 0.0
    try:
        time.sleep(2)                                  # let the camera adjust to the light
        motor.ChangeDutyCycle(CRUISE)
        for _ in camera.capture_continuous(frame, format="rgb", use_video_port=True):
            rudder, angle = rudder_for(np.asarray(frame.array), last)
            if angle is not None:
                last = angle
            servo.ChangeDutyCycle((rudder + 90) / 18 + 2.5)
            frame.truncate(0)
    finally:
        motor.stop()
        servo.stop()
        GPIO.cleanup()
        camera.close()


if __name__ == "__main__":
    main()
