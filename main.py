"""
Бот-кликер для "Легенда: Наследие Драконов"
Версия 2.1 — пауза/продолжение на горячую клавишу

pip install pyautogui opencv-python pillow numpy keyboard
"""

import pyautogui
import cv2
import numpy as np
import time
import random
import math
import threading
from PIL import ImageGrab
from datetime import datetime

# ─── Флаг паузы (управляется горячей клавишей) ────────────────
paused = False

def toggle_pause():
    global paused
    paused = not paused
    state = "⏸ ПАУЗА — управляй сам" if paused else "▶ ПРОДОЛЖАЮ работу"
    print(f"\n[БОТ] {state}\n")

def listen_hotkeys():
    """Слушает горячие клавиши в отдельном потоке."""
    try:
        import keyboard
        keyboard.add_hotkey("F2", toggle_pause)
        keyboard.add_hotkey("F3", lambda: exit())  # F9 — полная остановка
        keyboard.wait()
    except ImportError:
        print("[ИНФО] Установи 'keyboard' для горячих клавиш: pip install keyboard")
    except Exception as e:
        print(f"[ИНФО] Горячие клавиши недоступны: {e}")

# ─── Настройки ────────────────────────────────────────────────
CONFIDENCE = 0.7
BOT_DURATION = 3600       # секунд работы (1 час)
HUNT_INTERVAL = 0.5       # базовая пауза между тиками


TEMPLATES = {
    "hunt_btn":  "templates/hunt_btn.png",   # кнопка Охоты (обычная)
    "hunt_btn2": "templates/hunt_btn2.png",  # кнопка Охоты (при наведении курсора)
    "mob":       "templates/mob.png",         # моб угол 1 (основной)
    "mob2":      "templates/mob2.png",        # моб угол 2
    "mob3":      "templates/mob3.png",        # моб угол 3
    "mob4":      "templates/mob4.png",        # моб угол 4
    "attack1":   "templates/attack1.png",     # кнопка атаки 1 (скилл)
    "attack2":   "templates/attack2.png",     # кнопка атаки 2 (скилл)
    "attack3":   "templates/attack3.png",     # кнопка атаки 3 (скилл)
    "victory":   "templates/victory.png",     # окно победы/лута
    "hp_potion": "templates/hp_potion.png",   # зелье жизни
}

# Таймаут боя — если за это время моб не умер, считаем зависон
BATTLE_TIMEOUT = 60    # секунд
# Пауза между ударами в бою (подбери под кулдаун скиллов)
ATTACK_DELAY = 1.5     # секунд
# На сколько пикселей выше надписи кликать по спрайту моба
MOB_CLICK_OFFSET_Y = 35  # пикселей выше центра шаблона

# ─── Кривая Безье — плавное движение мыши ─────────────────────

def bezier_curve(p0, p1, p2, p3, t):
    """Вычисляет точку на кубической кривой Безье."""
    x = (1-t)**3 * p0[0] + 3*(1-t)**2*t * p1[0] + 3*(1-t)*t**2 * p2[0] + t**3 * p3[0]
    y = (1-t)**3 * p0[1] + 3*(1-t)**2*t * p1[1] + 3*(1-t)*t**2 * p2[1] + t**3 * p3[1]
    return (int(x), int(y))

def human_move(target_x, target_y):
    """
    Двигает мышь по кривой Безье с переменной скоростью.
    Имитирует естественное движение руки человека.
    """
    start_x, start_y = pyautogui.position()

    # Случайные контрольные точки для изгиба траектории
    cp1 = (
        start_x + random.randint(-100, 100),
        start_y + random.randint(-80, 80)
    )
    cp2 = (
        target_x + random.randint(-100, 100),
        target_y + random.randint(-80, 80)
    )

    # Количество шагов зависит от расстояния
    dist = math.hypot(target_x - start_x, target_y - start_y)
    steps = max(20, int(dist / 8))

    prev_x, prev_y = start_x, start_y

    for i in range(steps + 1):
        t = i / steps

        # Ускорение в начале, замедление в конце (ease in-out)
        t_eased = t * t * (3 - 2 * t)

        px, py = bezier_curve(
            (start_x, start_y), cp1, cp2, (target_x, target_y), t_eased
        )

        # Микро-дрожание руки
        jitter_x = random.randint(-1, 1) if random.random() < 0.3 else 0
        jitter_y = random.randint(-1, 1) if random.random() < 0.3 else 0

        pyautogui.moveTo(px + jitter_x, py + jitter_y, _pause=False)

        # Переменная скорость: быстро в середине, медленно в начале и конце
        if t < 0.2 or t > 0.8:
            time.sleep(random.uniform(0.008, 0.015))
        else:
            time.sleep(random.uniform(0.002, 0.006))

def human_click(x, y, double=False):
    """
    Клик с человекоподобным движением и случайным смещением.
    """
    # Небольшое смещение — никто не попадает идеально в центр
    offset_x = random.randint(-5, 5)
    offset_y = random.randint(-5, 5)

    human_move(x + offset_x, y + offset_y)

    # Случайная задержка перед кликом (рука "прицеливается")
    time.sleep(random.uniform(0.05, 0.25))

    if double:
        pyautogui.doubleClick()
    else:
        pyautogui.click()

    # Небольшое движение после клика (рука "отдёргивается")
    after_x = x + random.randint(-10, 10)
    after_y = y + random.randint(-10, 10)
    human_move(after_x, after_y)

    print(f"[КЛИК] ({x}, {y})")

# ─── Паузы и поведение ─────────git init───────────────────────────────

def think_pause():
    """Пауза как будто игрок думает что делать."""
    time.sleep(random.uniform(0.5, 2.0))

def reaction_pause():
    """Время реакции человека на событие."""
    time.sleep(random.uniform(0.15, 0.6))

def tired_pause():
    """Усталость — более длинная пауза раз в несколько минут."""
    pause = random.uniform(5, 20)
    print(f"[БОТ] Устал, отдыхаю {pause:.1f}с...")
    time.sleep(pause)

def lunch_break():
    """Длинный перерыв — как будто игрок отошёл."""
    pause = random.uniform(120, 300)  # 2-5 минут
    print(f"[БОТ] Длинный перерыв {pause/60:.1f} мин...")
    time.sleep(pause)

def idle_behaviour():
    """
    Случайное поведение в момент бездействия.
    Имитирует что игрок просто сидит и смотрит на экран.
    """
    action = random.choice(["scroll", "move", "nothing", "nothing"])

    if action == "scroll":
        # Прокрутить мышкой вверх-вниз
        pyautogui.scroll(random.choice([-1, 1]) * random.randint(1, 3))
        time.sleep(random.uniform(0.5, 1.5))

    elif action == "move":
        # Бесцельно подвигать мышью
        x = random.randint(300, 1400)
        y = random.randint(200, 800)
        human_move(x, y)
        time.sleep(random.uniform(1, 3))

    # "nothing" — просто ничего не делаем

# ─── Проверка рабочего времени ────────────────────────────────

def is_work_time():
    """Проверяет — должен ли бот сейчас работать по времени суток."""
    hour = datetime.now().hour
    return WORK_HOURS_START <= hour < WORK_HOURS_END

def wait_for_work_time():
    """Ждёт наступления рабочего времени."""
    while not is_work_time():
        print(f"[БОТ] Ночь — сплю. Текущий час: {datetime.now().hour}")
        time.sleep(300)  # проверять каждые 5 минут

# ─── Поиск на экране ──────────────────────────────────────────

def screenshot():
    img = ImageGrab.grab()
    return cv2.cvtColor(np.array(img), cv2.COLOR_RGB2BGR)

def find_on_screen(template_path, confidence=CONFIDENCE):
    """Находит ОДНО вхождение шаблона. Возвращает (x, y) или None."""
    screen = screenshot()
    template = cv2.imread(template_path)
    if template is None:
        print(f"[ОШИБКА] Шаблон не найден: {template_path}")
        return None
    result = cv2.matchTemplate(screen, template, cv2.TM_CCOEFF_NORMED)
    _, max_val, _, max_loc = cv2.minMaxLoc(result)
    if max_val >= confidence:
        h, w = template.shape[:2]
        return (max_loc[0] + w // 2, max_loc[1] + h // 2)
    return None

def find_all_on_screen(template_path, confidence=CONFIDENCE):
    """
    Находит ВСЕ иконки мобов на экране.
    Возвращает список [(x, y), ...] без дублей.
    """
    screen = screenshot()
    template = cv2.imread(template_path)
    if template is None:
        print(f"[ОШИБКА] Шаблон не найден: {template_path}")
        return []
    h, w = template.shape[:2]
    result = cv2.matchTemplate(screen, template, cv2.TM_CCOEFF_NORMED)
    locations = np.where(result >= confidence)
    points = list(zip(locations[1], locations[0]))  # (x, y)
    if not points:
        return []
    # Убираем дубли — точки слишком близко друг к другу
    filtered = []
    used = set()
    for i, (x, y) in enumerate(points):
        if i in used:
            continue
        filtered.append((x + w // 2, y + h // 2))
        for j, (x2, y2) in enumerate(points):
            if abs(x - x2) < w and abs(y - y2) < h:
                used.add(j)
    return filtered

def find_nearest_mob():
    """
    Ищет моба по 4 шаблонам (разные углы поворота спрайта).
    Шаблоны: templates/mob.png, mob2.png, mob3.png, mob4.png
    Возвращает позицию ближайшего к центру экрана (где стоит персонаж).
    """
    import os
    screen_w, screen_h = pyautogui.size()
    center_x, center_y = screen_w // 2, screen_h // 2

    # Собираем все существующие шаблоны мобов
    mob_templates = []
    for key in ["mob", "mob2", "mob3", "mob4"]:
        path = TEMPLATES.get(key)
        if path and os.path.exists(path):
            mob_templates.append(path)

    if not mob_templates:
        print("[БОТ] Нет ни одного шаблона моба (mob.png, mob2.png...)")
        return None

    # Ищем по всем шаблонам
    all_mobs = []
    for tpl in mob_templates:
        found = find_all_on_screen(tpl)
        all_mobs.extend(found)

    if not all_mobs:
        return None

    # Убираем дубли — если два шаблона нашли одного моба (расстояние < 30px)
    merged = []
    for pos in all_mobs:
        if not any(math.hypot(pos[0]-m[0], pos[1]-m[1]) < 30 for m in merged):
            merged.append(pos)

    print(f"[БОТ] Мобов на экране: {len(merged)} (шаблонов: {len(mob_templates)})")
    return min(merged, key=lambda p: math.hypot(p[0] - center_x, p[1] - center_y))

# ─── Действия бота ────────────────────────────────────────────

def click_hunt_button():
    """
    Находит кнопку Охоты по двум шаблонам (обычная + при наведении).
    Одиночный клик с человеческой задержкой между нажатием и отпусканием.
    """
    import os
    pos = find_on_screen(TEMPLATES["hunt_btn"])
    if pos is None and os.path.exists(TEMPLATES.get("hunt_btn2", "")):
        pos = find_on_screen(TEMPLATES["hunt_btn2"])
    if pos:
        reaction_pause()
        # Двигаем мышь к кнопке
        human_move(*pos)
        # Человеческая задержка перед нажатием — рука "прицеливается"
        time.sleep(random.uniform(0.08, 0.22))
        # Нажимаем и держим как человек (не мгновенный клик)
        pyautogui.mouseDown()
        time.sleep(random.uniform(0.06, 0.18))
        pyautogui.mouseUp()
        print("[БОТ] Нажал кнопку Охоты")
        return True
    print("[БОТ] Кнопка Охоты не найдена!")
    return False

def battle_started():
    """Проверяет появились ли кнопки атаки — значит бой начался."""
    a1 = find_on_screen(TEMPLATES["attack1"], confidence=0.7)
    a2 = find_on_screen(TEMPLATES["attack2"], confidence=0.7)
    a3 = find_on_screen(TEMPLATES["attack3"], confidence=0.7)
    return a1 is not None or a2 is not None or a3 is not None

def select_mob():
    """
    Ищет надпись моба на экране (стабильная, не крутится).
    Кликает ВЫШЕ надписи на MOB_CLICK_OFFSET_Y пикселей — по спрайту.
    Если бой не начался — повторяет охоту заново (до 5 попыток).
    """
    for attempt in range(5):
        # Нажимаем охоту перед повторной попыткой
        if attempt > 0:
            print(f"[БОТ] Бой не начался — повторяю охоту (попытка {attempt+1}/5)")
            click_hunt_button()
            time.sleep(random.uniform(1.0, 1.5))

        # Ищем надпись моба (она стабильна — не крутится со спрайтом)
        label_pos = find_nearest_mob()
        if not label_pos:
            print(f"[БОТ] Надпись моба не найдена, жду... (попытка {attempt+1}/5)")
            time.sleep(random.uniform(1.0, 2.0))
            continue

        # Кликаем ВЫШЕ надписи — туда где находится спрайт
        click_x = label_pos[0]
        click_y = label_pos[1] - MOB_CLICK_OFFSET_Y
        reaction_pause()
        print(f"[БОТ] Надпись на {label_pos} → кликаю по спрайту на ({click_x}, {click_y})")
        human_click(click_x, click_y, double=True)

        # Ждём появления кнопок атаки — признак что бой начался
        print("[БОТ] Жду начала боя...")
        for _ in range(8):  # ждём до 4 секунд
            time.sleep(0.5)
            if battle_started():
                print("[БОТ] Бой начался!")
                return True

        print("[БОТ] Кнопки атаки не появились — бой не начался")

    print("[БОТ] Не удалось начать бой после 5 попыток")
    return False

def do_battle():
    """
    Цикл боя — чередует 2 кнопки атаки пока не появится окно победы.
    Возвращает True если победили, False если таймаут.
    """
    print("[БОТ] Начало боя!")
    attack_keys = ["attack1", "attack2", "attack3"]
    attack_index = 0
    battle_start = time.time()

    while True:
        # Проверяем паузу
        global paused
        if paused:
            time.sleep(0.5)
            continue

        # Таймаут — бой завис
        if time.time() - battle_start > BATTLE_TIMEOUT:
            print("[БОТ] Таймаут боя — что-то пошло не так")
            return False

        # Проверяем — не появилось ли окно победы
        victory_pos = find_on_screen(TEMPLATES["victory"])
        if victory_pos:
            print("[БОТ] Победа! Окно победы обнаружено")
            return True

        # Лечимся если нужно прямо в бою
        check_and_heal()

        # Чередуем удары
        btn = TEMPLATES[attack_keys[attack_index]]
        attack_pos = find_on_screen(btn)
        if attack_pos:
            reaction_pause()
            human_click(*attack_pos)
            print(f"[БОТ] Удар #{attack_index + 1}")
        else:
            print(f"[БОТ] Кнопка атаки {attack_index + 1} не найдена, жду...")

        # Переключаем на следующую кнопку
        attack_index = (attack_index + 1) % 3

        # Человеческая пауза между ударами:
        # иногда жмёт быстро, иногда чуть тормозит
        roll = random.random()
        if roll < 0.6:
            # Обычный удар — небольшой разброс
            pause = ATTACK_DELAY + random.uniform(-0.15, 0.25)
        elif roll < 0.85:
            # Чуть медленнее — отвлёкся на секунду
            pause = ATTACK_DELAY + random.uniform(0.3, 0.7)
        else:
            # Редко — заметная пауза (посмотрел на HP, подумал)
            pause = ATTACK_DELAY + random.uniform(0.8, 1.5)
        time.sleep(pause)

def hunt_cycle():
    """
    Полный цикл охоты:
    1. Жмём Охота
    2. Двойной клик на моба
    3. Чередуем 2 удара в бою
    4. Победа → жмём Охота (закрывает окно и начинает новый цикл)
    """
    # Шаг 1 — открываем список охоты
    if not click_hunt_button():
        return False

    think_pause()

    # Шаг 2 — выбираем моба
    if not select_mob():
        return False

    think_pause()

    # Шаг 3 — ведём бой
    won = do_battle()

    if won:
        # Шаг 4 — жмём Охота чтобы закрыть окно победы и начать снова
        reaction_pause()
        click_hunt_button()
        think_pause()
        return True

    return False

def check_and_heal():
    """Проверяет HP и пьёт зелье если нужно."""
    potion_pos = find_on_screen(TEMPLATES["hp_potion"], confidence=0.9)
    if potion_pos:
        print("[БОТ] HP низкий — пьём зелье")
        reaction_pause()
        human_click(*potion_pos)
        think_pause()

# ─── Главный цикл ─────────────────────────────────────────────

def run_bot():
    print("[БОТ] Запуск охоты")
    print("[БОТ] F8 — пауза/продолжение  |  F9 — остановить  |  Ctrl+C — выход\n")

    # Запускаем горячие клавиши в отдельном потоке
    t = threading.Thread(target=listen_hotkeys, daemon=True)
    t.start()

    start_time = time.time()
    tick = 0
    miss_streak = 0

    while time.time() - start_time < BOT_DURATION:

        # Пауза по F8
        if paused:
            time.sleep(0.5)
            continue

        tick += 1
        elapsed = int(time.time() - start_time)
        print(f"\n[ТИК {tick}] Прошло: {elapsed}с")

        try:
            success = hunt_cycle()

            if success:
                miss_streak = 0
                # Небольшой отдых между циклами охоты
                time.sleep(random.uniform(0.5, 1.5))
            else:
                miss_streak += 1
                print(f"[БОТ] Цикл не завершён ({miss_streak} раз подряд)")
                time.sleep(random.uniform(2, 5))

            # Если долго не получается — пауза
            if miss_streak >= 5:
                tired_pause()
                miss_streak = 0

            # Периодические перерывы
            if tick % random.randint(25, 35) == 0:
                tired_pause()

            if tick % random.randint(180, 220) == 0:
                lunch_break()

        except KeyboardInterrupt:
            print("\n[БОТ] Остановлен пользователем")
            break
        except Exception as e:
            print(f"[ОШИБКА] {e}")
            time.sleep(2)

    print("[БОТ] Завершено!")

# ─── Точка входа ──────────────────────────────────────────────

if __name__ == "__main__":
    print("=" * 40)
    print("  Бот охоты — Легенда: Наследие Драконов")
    print("=" * 40)
    print("Перед запуском убедись что в папке templates/ есть:")
    print("  hunt_btn.png  — кнопка Охоты")
    print("  mob.png       — моб в списке")
    print("  attack1.png   — кнопка удара 1")
    print("  attack2.png   — кнопка удара 2")
    print("  victory.png   — окно победы")
    print("  hp_potion.png — зелье жизни")
    print()
    input("Нажми Enter чтобы начать (потом 3 сек на переключение в игру)...")
    print("\nЗапуск через 3 секунды!")
    time.sleep(3)
    run_bot()
