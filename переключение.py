import pyautogui
import time

print("Начинаю через 3 секунды — переключись в игру!")
time.sleep(3)

for i in range(10):
    print(f"Q #{i+1}")
    pyautogui.keyDown("q")
    time.sleep(0.1)
    pyautogui.keyUp("q")
    time.sleep(1.5)