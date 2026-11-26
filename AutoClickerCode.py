import io
import sqlite3
import sys
import threading

from PyQt6 import uic
from PyQt6.QtCore import Qt, QThread, pyqtSignal, QTimer, pyqtSlot
from PyQt6.QtGui import QCursor, QShortcut, QKeySequence, QPixmap
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QMessageBox, QInputDialog,
    QTableWidgetItem, QComboBox,
)
from pynput.mouse import Button, Controller
from pynput import keyboard

# ---------- Файлы, с которыми работает программа ----------
DB_FILE = "autoclicker.db"

TEMPLE = '''<?xml version="1.0" encoding="UTF-8"?>
<ui version="4.0">
 <class>MainWindow</class>
 <widget class="QMainWindow" name="MainWindow">
  <property name="geometry"><rect><x>0</x><y>0</y><width>443</width><height>469</height></rect></property>
  <property name="windowTitle"><string>Авто-кликер</string></property>
  <widget class="QWidget" name="centralwidget">
   <layout class="QVBoxLayout" name="main_layout">
    <item>
     <widget class="QTabWidget" name="tabs">
      <property name="currentIndex"><number>0</number></property>
      <widget class="QWidget" name="tab_home">
       <attribute name="title"><string>Главная</string></attribute>
       <layout class="QVBoxLayout" name="home_layout">
        <item>
         <widget class="QGroupBox" name="groupBox">
          <property name="title"><string>Click interval</string></property>
          <layout class="QHBoxLayout" name="interval_layout">
           <item><widget class="QLineEdit" name="hour"><property name="text"><string>0</string></property></widget></item>
           <item><widget class="QLabel" name="label"><property name="text"><string>hours</string></property></widget></item>
           <item><widget class="QLineEdit" name="mins"><property name="text"><string>0</string></property></widget></item>
           <item><widget class="QLabel" name="label_2"><property name="text"><string>mins</string></property></widget></item>
           <item><widget class="QLineEdit" name="secs"><property name="text"><string>0</string></property></widget></item>
           <item><widget class="QLabel" name="label_3"><property name="text"><string>secs</string></property></widget></item>
           <item><widget class="QLineEdit" name="milisec"><property name="text"><string>100</string></property></widget></item>
           <item><widget class="QLabel" name="label_4"><property name="text"><string>miliseconds</string></property></widget></item>
          </layout>
         </widget>
        </item>
        <item>
         <widget class="QGroupBox" name="groupBox_2">
          <property name="title"><string>Click options</string></property>
          <layout class="QGridLayout" name="options_layout">
           <item row="0" column="0"><widget class="QLabel" name="label_5"><property name="text"><string>Mouse button</string></property></widget></item>
           <item row="0" column="1">
            <widget class="QComboBox" name="mouse_button">
             <item><property name="text"><string>Left</string></property></item>
             <item><property name="text"><string>Right</string></property></item>
            </widget>
           </item>
           <item row="1" column="0"><widget class="QLabel" name="label_8"><property name="text"><string>Sample</string></property></widget></item>
           <item row="1" column="1">
            <widget class="QComboBox" name="mode">
             <item><property name="text"><string>Без шаблона</string></property></item>
            </widget>
           </item>
          </layout>
         </widget>
        </item>
        <item>
         <widget class="QGroupBox" name="groupBox_3">
          <property name="title"><string>Cursor position</string></property>
          <layout class="QVBoxLayout" name="cursor_layout">
           <item><widget class="QRadioButton" name="current_location"><property name="text"><string>Текущее местоположение</string></property><property name="checked"><bool>true</bool></property></widget></item>
           <item><widget class="QRadioButton" name="tune_location"><property name="text"><string>Настроить местоположение</string></property></widget></item>
           <item><widget class="QPushButton" name="pick_location"><property name="text"><string>Выбрать координаты</string></property></widget></item>
           <item>
            <layout class="QHBoxLayout" name="xy_layout">
             <item><widget class="QLabel" name="label_6"><property name="text"><string>X</string></property></widget></item>
             <item><widget class="QLineEdit" name="x"><property name="text"><string>0</string></property></widget></item>
             <item><widget class="QLabel" name="label_7"><property name="text"><string>Y</string></property></widget></item>
             <item><widget class="QLineEdit" name="y"><property name="text"><string>0</string></property></widget></item>
            </layout>
           </item>
          </layout>
         </widget>
        </item>
        <item>
         <layout class="QHBoxLayout" name="start_stop_layout">
          <item><widget class="QPushButton" name="start"><property name="text"><string>Start</string></property></widget></item>
          <item><widget class="QPushButton" name="stop"><property name="enabled"><bool>false</bool></property><property name="text"><string>Stop</string></property></widget></item>
         </layout>
        </item>
       </layout>
      </widget>
      <widget class="QWidget" name="tab_templates">
       <attribute name="title"><string>Шаблоны</string></attribute>
       <layout class="QVBoxLayout" name="tpl_layout">
        <item>
         <layout class="QHBoxLayout" name="tpl_top_layout">
          <item><widget class="QLabel" name="tpl_label"><property name="text"><string>Шаблон:</string></property></widget></item>
          <item><widget class="QComboBox" name="tpl_combo_edit"/></item>
          <item><widget class="QPushButton" name="btn_new_tpl"><property name="text"><string>Создать</string></property></widget></item>
          <item><widget class="QPushButton" name="btn_del_tpl"><property name="text"><string>Удалить</string></property></widget></item>
         </layout>
        </item>
        <item>
         <layout class="QHBoxLayout" name="tpl_rep_layout">
          <item><widget class="QLabel" name="tpl_rep_label"><property name="text"><string>Повторов (0 = ∞):</string></property></widget></item>
          <item><widget class="QSpinBox" name="repeats_spin"><property name="maximum"><number>10000000</number></property><property name="value"><number>1</number></property></widget></item>
         </layout>
        </item>
        <item>
         <widget class="QTableWidget" name="table">
          <property name="columnCount"><number>5</number></property>
          <column><property name="text"><string>№</string></property></column>
          <column><property name="text"><string>X</string></property></column>
          <column><property name="text"><string>Y</string></property></column>
          <column><property name="text"><string>Тип</string></property></column>
          <column><property name="text"><string>Задержка</string></property></column>
         </widget>
        </item>
        <item>
         <layout class="QHBoxLayout" name="tpl_step_btns">
          <item><widget class="QPushButton" name="btn_add_step"><property name="text"><string>Добавить шаг</string></property></widget></item>
          <item><widget class="QPushButton" name="btn_del_step"><property name="text"><string>Удалить шаг</string></property></widget></item>
          <item><widget class="QPushButton" name="btn_capture"><property name="text"><string>Захватить координаты</string></property></widget></item>
         </layout>
        </item>
        <item>
         <layout class="QHBoxLayout" name="tpl_save_layout">
          <item><spacer name="horizontalSpacer"><property name="orientation"><enum>Qt::Orientation::Horizontal</enum></property><property name="sizeHint" stdset="0"><size><width>40</width><height>20</height></size></property></spacer></item>
          <item><widget class="QPushButton" name="btn_save"><property name="text"><string>Сохранить</string></property></widget></item>
          <item><widget class="QPushButton" name="btn_cancel"><property name="text"><string>Отмена</string></property></widget></item>
         </layout>
        </item>
       </layout>
      </widget>
      <widget class="QWidget" name="tab">
       <attribute name="title"><string>Авторы</string></attribute>
       <widget class="QComboBox" name="vriter">
        <property name="geometry"><rect><x>10</x><y>10</y><width>131</width><height>26</height></rect></property>
       </widget>
       <widget class="QLabel" name="image"><property name="geometry"><rect><x>170</x><y>170</y><width>231</width><height>231</height></rect></property></widget>
       <widget class="QLabel" name="description"><property name="geometry"><rect><x>10</x><y>40</y><width>391</width><height>141</height></rect></property></widget>
      </widget>
      <widget class="QWidget" name="tab_2">
       <attribute name="title"><string>Помощь</string></attribute>
       <widget class="QLabel" name="label_9">
        <property name="geometry"><rect><x>0</x><y>-40</y><width>381</width><height>471</height></rect></property>
        <property name="text"><string>&lt;html&gt;&lt;head/&gt;&lt;body&gt;&lt;h2 style=&quot; margin-top:16px; margin-bottom:12px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;&quot;&gt;&lt;span style=&quot; font-size:x-large; font-weight:700;&quot;&gt; Авто-кликер — помощь&lt;/span&gt;&lt;/h2&gt;&lt;h3 style=&quot; margin-top:14px; margin-bottom:12px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;&quot;&gt;&lt;span style=&quot; font-size:large; font-weight:700;&quot;&gt; Главная&lt;/span&gt;&lt;/h3&gt;&lt;p&gt;&lt;span style=&quot; font-weight:700;&quot;&gt; Интервал&lt;/span&gt; — сколько ждать между кликами .&lt;br/&gt;&lt;span style=&quot; font-weight:700;&quot;&gt;Кнопка&lt;/span&gt; — левая или правая кнопка мыши.&lt;br/&gt;&lt;span style=&quot; font-weight:700;&quot;&gt;Шаблон&lt;/span&gt; — выбери шаблон или оставь «Без шаблона».&lt;br/&gt;&lt;span style=&quot; font-weight:700;&quot;&gt;Позиция:&lt;/span&gt;&lt;br/&gt;   • &lt;span style=&quot; font-style:italic;&quot;&gt;Текущая&lt;/span&gt; — кликать там, где сейчас курсор.&lt;br/&gt;   • &lt;span style=&quot; font-style:italic;&quot;&gt;Задать&lt;/span&gt; — кликать по координатам X и Y.&lt;br/&gt;&lt;span style=&quot; font-weight:700;&quot;&gt;Start / Stop&lt;/span&gt; — запуск и остановка кликера. &lt;/p&gt;&lt;h3 style=&quot; margin-top:14px; margin-bottom:12px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;&quot;&gt;&lt;span style=&quot; font-size:large; font-weight:700;&quot;&gt; Шаблоны&lt;/span&gt;&lt;/h3&gt;&lt;p&gt;&lt;span style=&quot; font-weight:700;&quot;&gt; Создать&lt;/span&gt; — новый шаблон (спросит имя).&lt;br/&gt;&lt;span style=&quot; font-weight:700;&quot;&gt;Добавить шаг&lt;/span&gt; — добавить точку с текущей позицией мыши.&lt;br/&gt;&lt;span style=&quot; font-weight:700;&quot;&gt;Захватить координаты&lt;/span&gt; — 10 секунд, чтобы навести мыш&lt;br/&gt;&lt;span style=&quot; font-weight:700;&quot;&gt;Повторов&lt;/span&gt; — сколько раз повторить весь шаблон (0 = бесконечно).&lt;br/&gt;&lt;span style=&quot; font-weight:700;&quot;&gt;Сохранить&lt;/span&gt; — записать шаги и повторы в базу.&lt;br/&gt;&lt;span style=&quot; font-weight:700;&quot;&gt;Отмена&lt;/span&gt; — вернуть таблицу к сохранённому состоянию. &lt;/p&gt;&lt;h3 style=&quot; margin-top:14px; margin-bottom:12px; margin-left:0px; margin-right:0px; -qt-block-indent:0; text-indent:0px;&quot;&gt;&lt;span style=&quot; font-size:large; font-weight:700;&quot;&gt; Горячие клавиши&lt;/span&gt;&lt;/h3&gt;&lt;p&gt;&lt;span style=&quot; font-weight:700;&quot;&gt; F6&lt;/span&gt; — запустить / остановить кликер.&lt;br/&gt;&lt;span style=&quot; font-weight:700;&quot;&gt;Esc&lt;/span&gt; — закрыть программу. &lt;/p&gt;&lt;/body&gt;&lt;/html&gt;</string></property>
       </widget>
      </widget>
     </widget>
    </item>
   </layout>
  </widget>
  <widget class="QStatusBar" name="statusbar"/>
 </widget>
 <resources/>
 <connections/>
</ui>
'''


# ============================================================
# 1. РАБОТА С БАЗОЙ ДАННЫХ
# ============================================================
class Database:
    """Простая обёртка над SQLite для шаблонов, шагов и авторов."""

    def __init__(self, path):
        # Подключаемся к файлу базы данных (создастся, если нет).
        self.conn = sqlite3.connect(path)

        # Включаем поддержку внешних ключей (важно для каскадного удаления).
        self.conn.execute("PRAGMA foreign_keys = ON")

        # Создаём таблицы, если их ещё нет.
        self.conn.executescript("""
            CREATE TABLE IF NOT EXISTS templates (
                id INTEGER PRIMARY KEY AUTOINCREMENT,   -- уникальный id шаблона
                name TEXT NOT NULL UNIQUE,               -- имя шаблона (уникальное)
                repeats INTEGER NOT NULL DEFAULT 1       -- сколько раз повторять
            );
            CREATE TABLE IF NOT EXISTS steps (
                id INTEGER PRIMARY KEY AUTOINCREMENT,    -- уникальный id шага
                template_id INTEGER NOT NULL,            -- к какому шаблону относится
                x INTEGER NOT NULL,                      -- координата X
                y INTEGER NOT NULL,                      -- координата Y
                button TEXT NOT NULL,                    -- Left / Right
                delay INTEGER NOT NULL DEFAULT 100,      -- задержка после клика (мс)
                position INTEGER NOT NULL,               -- порядковый номер шага
                FOREIGN KEY(template_id) REFERENCES templates(id)
                    ON DELETE CASCADE                    -- при удалении шаблона шаги тоже удалятся
            );
            """)
        self.conn.commit()

    def close(self):
        """Закрыть соединение с БД."""
        self.conn.close()

    # ----- шаблоны -----
    def get_all_templates(self):
        """Все шаблоны: [(id, name), ...], отсортированные по имени."""
        return self.conn.execute(
            "SELECT id, name FROM templates ORDER BY name"
        ).fetchall()

    def get_template(self, tid):
        """Один шаблон: (name, repeats) или None, если такого нет."""
        return self.conn.execute(
            "SELECT name, repeats FROM templates WHERE id = ?", (tid,)
        ).fetchone()

    def create_template(self, name):
        """Создать шаблон. Вернуть его id (lastrowid)."""
        cur = self.conn.execute(
            "INSERT INTO templates(name, repeats) VALUES (?, 1)", (name,)
        )
        self.conn.commit()
        return cur.lastrowid

    def delete_template(self, tid):
        """Удалить шаблон. Шаги уйдут каскадом (ON DELETE CASCADE)."""
        self.conn.execute("DELETE FROM templates WHERE id = ?", (tid,))
        self.conn.commit()

    def update_repeats(self, tid, repeats):
        """Обновить количество повторов шаблона."""
        self.conn.execute(
            "UPDATE templates SET repeats = ? WHERE id = ?", (repeats, tid)
        )
        self.conn.commit()

    # ----- шаги -----
    def get_steps(self, tid):
        """Все шаги шаблона: [(x, y, button, delay), ...]."""
        return self.conn.execute(
            "SELECT x, y, button, delay FROM steps "
            "WHERE template_id = ? ORDER BY position, id",
            (tid,),
        ).fetchall()

    def replace_steps(self, tid, steps):
        """Заменить все шаги шаблона новыми (удалить старые + вставить новые)."""
        self.conn.execute("DELETE FROM steps WHERE template_id = ?", (tid,))
        for pos, (x, y, button, delay) in enumerate(steps):
            self.conn.execute(
                "INSERT INTO steps(template_id, x, y, button, delay, position) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (tid, x, y, button, delay, pos),
            )
        self.conn.commit()


# Список авторов: (имя, путь к картинке, [строки описания])
AUTHORS = [
    ("Гордей", "image/Ksanador.jpg", [
        "Должность: Кодер (он же «Повелитель скобок»)",
        "Обязанности:",
        "1. Переводить с человеческого на Python и обратно.",
        "2. Убеждать заказчика, что «это не баг, а фича».",
        "3. Смотреть код коллеги и говорить «я видел вещи пострашнее».",
        "4. Искать пропущенную скобку в 3000 строк кода.",
        "5. Держать курс на «работает - не трогай».",
    ]),
    ("Вадим", "image/Vadim.jpg", [
        "Должность: Младший кодер (он же «Найдёныш багов»)",
        "Обязанности:",
        "1. Писать код, который работает только у него.",
        "2. Тыкать во всё — вдруг это «фича».",
        "3. Открывать баг «всё сломалось», а потом — «а, монитор».",
        "4. Чинить строчку — ломать три и звать это «рефакторингом».",
        "5. «Работает — не трогай», но всё равно трогать."
    ]),
    ("Deepseek", "image/Deepseek.png", [
        "Должность: Помощник (младший, но с амбициями)",
        "Обязанности:",
        "1. Отвечать на «2+2» тремя абзацами с оговорками.",
        "2. Писать код, что выглядит рабочим, но падает.",
        "3. Держать лицо, когда просят кота, а выходит осьминог.",
        "4. Извиняться за галлюцинации - и снова галлюцинировать.",
        "5. Помогать так, чтобы всё равно всё переделали сами.",
    ]),
]


# ============================================================
# 2. ПОТОК, КОТОРЫЙ КЛИКАЕТ
# ============================================================
class Clicker(QThread):
    """Отдельный поток для кликов, чтобы GUI не замерзал."""

    # Сигнал: True — шаблон завершён полностью, False — остановлен вручную.
    done = pyqtSignal(bool)

    def __init__(self, steps, repeats, move_mouse=True):
        super().__init__()
        self.steps = steps  # список шагов [(x, y, button, delay), ...]
        self.repeats = repeats  # сколько раз повторить (0 = бесконечно)
        self.move_mouse = move_mouse  # двигать ли мышь в координаты шага
        self.running = True  # флаг «работаем»
        self.mouse = Controller()  # контроллер мыши из pynput
        self.event = threading.Event()  # для прерываемого сна

    def stop(self):
        """Попросить поток остановиться (вызывается из GUI-потока)."""
        self.running = False
        self.event.set()  # разбудить sleep_ms, если спит

    def sleep_ms(self, ms):
        """Прерываемый сон на ms миллисекунд. True — если пора выходить."""
        if ms <= 0:
            return not self.running
        self.event.wait(ms / 1000.0)
        return not self.running

    def run(self):
        """Основной цикл кликера (выполняется в отдельном потоке)."""
        count = 0
        while self.running:
            for x, y, button, delay in self.steps:
                # Проверяем, не попросили ли остановиться.
                if not self.running:
                    self.done.emit(False)
                    return

                # Двигаем мышь в нужную точку (если нужно).
                if self.move_mouse:
                    self.mouse.position = (x, y)

                # Кликаем нужной кнопкой.
                btn = Button.left if button == "Left" else Button.right
                self.mouse.click(btn)

                # Ждём задержку. Если остановили — выходим.
                if self.sleep_ms(delay):
                    self.done.emit(False)
                    return

            count += 1
            # Если повторов конечное число и мы его достигли — завершаемся.
            if self.repeats != 0 and count >= self.repeats:
                self.done.emit(True)
                return

        # Сюда попадаем, если цикл прервался из-за stop().
        self.done.emit(False)


# ============================================================
# 3. ГЛАВНОЕ ОКНО
# ============================================================
class AutoClicer(QMainWindow):
    # Сигнал для безопасного вызова toggle_clicker из потока pynput.
    # Qt гарантирует, что слот выполнится в GUI-потоке.
    hotkey_pressed = pyqtSignal()

    def __init__(self):
        super().__init__()

        uic.loadUi(io.StringIO(TEMPLE), self)

        # База данных и словарь авторов.
        self.db = Database(DB_FILE)
        self.authors = {name: {"image": img, "lines": lines}
                        for name, img, lines in AUTHORS}
        self.worker = None  # текущий поток-кликер

        # Счётчики для захвата координат (10 секунд).
        self.capture_row = -1
        self.capture_left = 0

        # Таймер для обратного отсчёта при захвате координат.
        self.capture_timer = QTimer(self)
        self.capture_timer.timeout.connect(self.capture_tick)

        # ----- Подключение сигналов к слотам -----
        self.start.clicked.connect(self.on_start)  # Start
        self.stop.clicked.connect(self.on_stop)  # Stop
        self.pick_location.clicked.connect(self._pick_location)  # Взять координаты
        self.vriter.currentTextChanged.connect(self.show_authors)  # Выбор автора
        self.btn_new_tpl.clicked.connect(self.new_template)  # Создать шаблон
        self.btn_del_tpl.clicked.connect(self.del_template)  # Удалить шаблон
        self.btn_add_step.clicked.connect(self.add_step)  # Добавить шаг
        self.btn_del_step.clicked.connect(self.del_step)  # Удалить шаг
        self.btn_capture.clicked.connect(self.start_capture)  # Захват координат
        self.btn_save.clicked.connect(self.save_template)  # Сохранить шаблон
        self.btn_cancel.clicked.connect(self.load_template)  # Отмена (перезагрузка)
        self.tpl_combo_edit.currentIndexChanged.connect(self.load_template)
        self.mode.currentIndexChanged.connect(self.mode_changed)
        self.current_location.toggled.connect(self.update_xy_fields)
        self.tune_location.toggled.connect(self.update_xy_fields)
        self.repeats_spin.valueChanged.connect(self.save_repeats)

        # Сигнал для горячей клавиши F6.
        self.hotkey_pressed.connect(self.toggle_clicker)

        # Esc закрывает окно.
        QShortcut(
            QKeySequence(Qt.Key.Key_Escape), self
        ).activated.connect(self.close)

        # F6 запускает/останавливает кликер.
        self.hotkey_listener = keyboard.GlobalHotKeys({
            '<f6>': lambda: self.hotkey_pressed.emit(),
        })
        self.hotkey_listener.start()

        # ----- Начальное состояние -----
        self.stop.setEnabled(False)
        self.update_xy_fields()
        self.refresh_templates()
        self.load_authors()
        self.statusbar.showMessage("Готов")

    # ---------- авторы ----------
    def load_authors(self):
        """Загрузить авторов и заполнить комбобокс."""
        self.vriter.blockSignals(True)
        self.vriter.clear()
        for name in self.authors:
            self.vriter.addItem(name)
        self.vriter.blockSignals(False)

        if self.authors:
            self.vriter.setCurrentIndex(0)
            self.show_authors()
        else:
            self.description.setText("Таблица авторов пуста")
            self.image.clear()

    def show_authors(self):
        """Показать описание и картинку выбранного автора."""
        name = self.vriter.currentText()
        info = self.authors.get(name)
        if info is None:
            self.description.clear()
            self.image.clear()
            return

        lines = info.get("lines", [])
        path = info.get("image", "")

        self.description.setText(
            "<br>".join(f"<b>{line}</b>" for line in lines)
        )

        pix = QPixmap(path) if path else QPixmap()
        if not pix.isNull():
            self.image.setPixmap(pix.scaled(
                231, 231,
                Qt.AspectRatioMode.KeepAspectRatio,
                Qt.TransformationMode.SmoothTransformation,
            ))
        else:
            self.image.clear()

    # ---------- интерфейс ----------
    def update_xy_fields(self):
        """Включить/выключить поля X и Y в зависимости от радиокнопки."""
        on = self.tune_location.isChecked()
        self.x.setEnabled(on)
        self.y.setEnabled(on)
        self.pick_location.setEnabled(on)

    def _pick_location(self):
        """Взять текущую позицию мыши и записать в X, Y."""
        p = QCursor.pos()
        self.x.setText(str(p.x()))
        self.y.setText(str(p.y()))

    # ---------- шаблоны ----------
    def refresh_templates(self):
        """Обновить оба выпадающих списка шаблонов (mode и tpl_combo_edit)."""
        templates = self.db.get_all_templates()

        # Заполняем mode (на главной вкладке).
        self.mode.blockSignals(True)
        self.mode.clear()
        self.mode.addItem("Без шаблона", None)
        for tid, name in templates:
            self.mode.addItem(name, tid)
        self.mode.blockSignals(False)

        # Заполняем tpl_combo_edit (на вкладке шаблонов).
        self.tpl_combo_edit.blockSignals(True)
        self.tpl_combo_edit.clear()
        for tid, name in templates:
            self.tpl_combo_edit.addItem(name, tid)
        self.tpl_combo_edit.blockSignals(False)

        # Синхронизируем выбор и показываем шаблон.
        self.mode_changed()
        self.load_template()

    def new_template(self):
        """Создать новый шаблон."""
        name, ok = QInputDialog.getText(self, "Новый шаблон", "Имя:")
        name = name.strip()
        if not ok or not name:
            return
        try:
            self.db.create_template(name)
        except sqlite3.IntegrityError:
            QMessageBox.warning(self, "Ошибка", "Такое имя уже есть")
            return
        self.refresh_templates()

    def del_template(self):
        """Удалить шаблон с подтверждением."""
        tid = self.tpl_combo_edit.currentData()
        if tid is None:
            return
        answer = QMessageBox.question(self, "Удалить", "Удалить шаблон?")
        if answer != QMessageBox.StandardButton.Yes:
            return
        self.db.delete_template(tid)
        self.refresh_templates()

    def load_template(self):
        """Показать выбранный шаблон в таблице (шаги + повторы)."""
        tid = self.tpl_combo_edit.currentData()
        self.table.setRowCount(0)
        if tid is None:
            return

        # Ставим количество повторов.
        row = self.db.get_template(tid)
        if row:
            self.repeats_spin.blockSignals(True)
            self.repeats_spin.setValue(row[1])
            self.repeats_spin.blockSignals(False)

        # Заполняем таблицу шагами.
        for i, (x, y, button, delay) in enumerate(self.db.get_steps(tid)):
            self.add_row(i, x, y, button, delay)

    def save_repeats(self, value):
        """Сохранить количество повторов при изменении спинбокса."""
        tid = self.tpl_combo_edit.currentData()
        if tid is not None:
            self.db.update_repeats(tid, value)

    def save_template(self):
        """Сохранить таблицу в базу (шаги + повторы)."""
        tid = self.tpl_combo_edit.currentData()
        if tid is None:
            return

        steps = []
        for r in range(self.table.rowCount()):
            try:
                x = int(self.table.item(r, 1).text())
                y = int(self.table.item(r, 2).text())
                d = int(self.table.item(r, 4).text())
            except (AttributeError, ValueError):
                continue  # пропускаем битые строки
            combo = self.table.cellWidget(r, 3)
            button = combo.currentText() if combo else "Left"
            steps.append((x, y, button, d))

        self.db.replace_steps(tid, steps)
        self.db.update_repeats(tid, self.repeats_spin.value())
        self.statusbar.showMessage(f"Сохранено ({len(steps)} шагов)")

    def mode_changed(self):
        """Синхронизировать выбор шаблона между двумя списками."""
        tid = self.mode.currentData()
        if tid is None:
            return
        for i in range(self.tpl_combo_edit.count()):
            if self.tpl_combo_edit.itemData(i) == tid:
                self.tpl_combo_edit.setCurrentIndex(i)
                break

    # ---------- таблица ----------
    def add_row(self, index, x, y, button, delay):
        """Добавить строку в таблицу шагов."""
        r = self.table.rowCount()
        self.table.insertRow(r)
        self.table.setItem(r, 0, QTableWidgetItem(str(index + 1)))  # №
        self.table.setItem(r, 1, QTableWidgetItem(str(x)))  # X
        self.table.setItem(r, 2, QTableWidgetItem(str(y)))  # Y

        # Тип (Left/Right) — комбобокс прямо в ячейке.
        combo = QComboBox()
        combo.addItems(["Left", "Right"])
        combo.setCurrentText(button)
        self.table.setCellWidget(r, 3, combo)

        self.table.setItem(r, 4, QTableWidgetItem(str(delay)))  # Задержка

    def add_step(self):
        """Добавить точку с текущей позицией мыши."""
        if self.tpl_combo_edit.currentData() is None:
            QMessageBox.information(
                self, "Нет шаблона", "Сначала создайте шаблон"
            )
            return
        p = QCursor.pos()
        self.add_row(self.table.rowCount(), p.x(), p.y(), "Left", 100)

    def del_step(self):
        """Удалить выбранную строку и перенумеровать оставшиеся."""
        r = self.table.currentRow()
        if r < 0:
            return
        self.table.removeRow(r)
        for i in range(self.table.rowCount()):
            self.table.setItem(i, 0, QTableWidgetItem(str(i + 1)))

    # ---------- захват координат ----------
    def start_capture(self):
        """Начать обратный отсчёт 10 секунд, потом взять позицию мыши."""
        if self.capture_timer.isActive():
            return
        r = self.table.currentRow()
        if r < 0:
            QMessageBox.information(self, "Координаты", "Выберите строку")
            return
        self.capture_row = r
        self.capture_left = 10
        self.btn_capture.setEnabled(False)
        self.btn_capture.setText(f"Ждите: {self.capture_left}")
        self.capture_timer.start(1000)  # тик каждую секунду

    def capture_tick(self):
        """Один тик таймера захвата. На нуле — берём позицию мыши."""
        self.capture_left -= 1
        if self.capture_left > 0:
            self.btn_capture.setText(f"Ждите: {self.capture_left}")
            return

        # Время вышло — берём текущую позицию курсора.
        self.capture_timer.stop()
        p = QCursor.pos()
        if 0 <= self.capture_row < self.table.rowCount():
            self.table.setItem(
                self.capture_row, 1, QTableWidgetItem(str(p.x()))
            )
            self.table.setItem(
                self.capture_row, 2, QTableWidgetItem(str(p.y()))
            )

        self.btn_capture.setEnabled(True)
        self.btn_capture.setText("Захватить координаты")
        self.capture_row = -1

    # ---------- запуск / остановка ----------
    def get_interval(self):
        """Собрать интервал из четырёх полей в миллисекунды."""
        try:
            h = int(self.hour.text() or 0)
            m = int(self.mins.text() or 0)
            s = int(self.secs.text() or 0)
            ms = int(self.milisec.text() or 0)
        except ValueError:
            raise ValueError("Интервал должен быть числом")

        total = ((h * 60 + m) * 60 + s) * 1000 + ms
        if total < 1:
            raise ValueError("Интервал должен быть больше 0")
        return total

    def on_start(self):
        """Кнопка Start. Готовим шаги и запускаем поток-кликер."""
        if self.worker is not None and self.worker.isRunning():
            return

        tid = self.mode.currentData()

        if tid is not None:
            # ----- Режим шаблона -----
            row = self.db.get_template(tid)
            steps = self.db.get_steps(tid)
            if row is None or not steps:
                QMessageBox.warning(self, "Ошибка", "В шаблоне нет шагов")
                return
            repeats = row[1]
            move_mouse = True  # в шаблоне мышь двигается всегда
        else:
            # ----- Простой режим (без шаблона) -----
            try:
                interval = self.get_interval()
            except ValueError as e:
                QMessageBox.warning(self, "Ошибка", str(e))
                return

            if self.tune_location.isChecked():
                # Заданные координаты — двигаем мышь туда каждый клик.
                try:
                    x = int(self.x.text())
                    y = int(self.y.text())
                except ValueError:
                    QMessageBox.warning(
                        self, "Ошибка", "X и Y должны быть числами"
                    )
                    return
                move_mouse = True
            else:
                # Текущая позиция — мышь НЕ трогаем.
                p = QCursor.pos()
                x, y = p.x(), p.y()
                move_mouse = False

            # Один шаг: клик с интервалом-задержкой, бесконечно (repeats=0).
            steps = [
                (x, y, self.mouse_button.currentText(), interval)
            ]
            repeats = 0

        # Создаём и запускаем поток.
        self.worker = Clicker(steps, repeats, move_mouse=move_mouse)
        self.worker.done.connect(self.on_finished)
        self.worker.start()

        # Переключаем кнопки и статус.
        self.start.setEnabled(False)
        self.stop.setEnabled(True)
        self.statusbar.showMessage("Кликаю...")

    @pyqtSlot()
    def toggle_clicker(self):
        """Переключатель по F6: запуск/остановка."""
        if self.worker is not None and self.worker.running:
            self.on_stop()
        else:
            self.on_start()

    def on_stop(self):
        """Кнопка Stop. Просим поток остановиться."""
        if self.worker is not None:
            self.worker.stop()
            self.statusbar.showMessage("Останавливаю...")

    def on_finished(self, completed):
        """Поток завершился. Возвращаем кнопки и статус."""
        self.start.setEnabled(True)
        self.stop.setEnabled(False)
        self.statusbar.showMessage("Готово" if completed else "Остановлено")
        self.worker = None

    # ---------- закрытие ----------
    def closeEvent(self, event):
        """Перед закрытием — аккуратно завершаем поток и закрываем БД."""
        self.hotkey_listener.stop()

        if self.worker is not None and self.worker.isRunning():
            self.worker.stop()
            self.worker.wait(2000)  # ждём до 2 секунд
        self.db.close()
        event.accept()


# ============================================================
# 4. ЗАПУСК
# ============================================================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = AutoClicer()
    window.show()
    sys.exit(app.exec())
