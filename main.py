"""
Утилита для скриншота кнопки с курсором на ней.
Запусти, наведи мышь на кнопку Охоты и жди 3 секунды.
"""
import pyautogui
import cv2
import numpy as np
from PIL import ImageGrab
import time

print("Наведи мышь на кнопку Охоты...")
print("Скриншот через 3 секунды!")

for i in range(3, 0, -1):
    print(f"{i}...")
    time.sleep(1)

# Делаем скриншот
screen = ImageGrab.grab()
screen_bgr = cv2.cvtColor(np.array(screen), cv2.COLOR_RGB2BGR)

# Берём область вокруг текущей позиции мыши
x, y = pyautogui.position()
print(f"Позиция мыши: ({x}, {y})")

# Вырезаем область 80x80 вокруг курсора
size = 40
x1, y1 = max(0, x-size), max(0, y-size)
x2, y2 = x+size, y+size

crop = screen_bgr[y1:y2, x1:x2]
cv2.imwrite("templates/hunt_btn2.png", crop)

# Показываем где вырезали
cv2.rectangle(screen_bgr, (x1,y1), (x2,y2), (0,255,0), 2)
cv2.imwrite("debug_hover.png", screen_bgr)

print("✅ Сохранено templates/hunt_btn2.png")
print("Открой debug_hover.png и проверь что кнопка попала в рамку")
print("Если нужно — измени size = 40 на больше/меньше")
import os
desktop = os.path.join(os.path.expanduser("~"), "Desktop")
path = os.path.join(desktop, "hunt_btn2.png")
cv2.imwrite(path, crop)
print(f"Сохранено на рабочий стол: {path}")