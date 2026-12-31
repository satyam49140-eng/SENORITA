import sys
import json
import html

from PySide6.QtWidgets import (
    QApplication, QWidget, QPushButton,
    QLabel, QVBoxLayout, QHBoxLayout,
    QGridLayout,QDialog,QLineEdit,QTextEdit

)
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import QCheckBox
from pathlib import Path
from PySide6.QtCore import QSize
from senorita import ask_local_ai
import senorita
senorita.GUI_MODE = True
from PySide6.QtCore import Qt, QThread, Signal
from senorita import speak
from PySide6.QtWidgets import QComboBox

senorita.GUI_MODE = True
SETTINGS_FILE = Path(__file__).resolve().parent / "settings.json"


# Persistent voice settings
def load_settings():
    try:
        with open(SETTINGS_FILE, "r", encoding="utf-8") as file:
            settings = json.load(file)

        senorita.VOICE_ENABLED = settings.get("voice_enabled", True)
        voice_index = settings.get("voice_index", 1)
        senorita.set_voice(voice_index)

    except (FileNotFoundError, json.JSONDecodeError):
        senorita.VOICE_ENABLED = True


def save_settings():
    settings = {
        "voice_enabled": senorita.VOICE_ENABLED,
        "voice_index": senorita.VOICE_INDEX
    }

    with open(SETTINGS_FILE, "w", encoding="utf-8") as file:
        json.dump(settings, file, indent=4)


load_settings()

def update_voice_setting(checked):
    senorita.VOICE_ENABLED = checked
    save_settings()

class AIWorker(QThread):
    response_ready = Signal(str)

    def __init__(self, message):
        super().__init__()
        self.message = message

    def run(self):
        answer = senorita.process_message(self.message)
        self.response_ready.emit(answer)

class MicWorker(QThread):
    text_ready = Signal(str)
    error_occurred = Signal(str)

    def run(self):
        try:
            text = senorita.listen()
            self.text_ready.emit(text.strip())
        except Exception as error:
            self.error_occurred.emit(str(error))

ai_worker = None
# Chat message layout
def add_message_bubble(sender, message):
    safe_message = html.escape(str(message)).replace("\n", "<br>")
    is_user = sender == "You"
    alignment = "right" if is_user else "left"
    bubble_color = "#303653" if is_user else "#25283D"
    text_color = "#FFFFFF"

    chat_display.append(
        f"<table width='100%' cellspacing='0' cellpadding='5'>"
        f"<tr><td align='{alignment}'>"
        f"<table cellspacing='0' cellpadding='0'><tr>"
        f"<td bgcolor='{bubble_color}' style='padding: 10px 14px; color: {text_color};'>"
        f"<b>{sender}</b><br>{safe_message}</td>"
        f"</tr></table></td></tr></table>"
    )
    scroll_bar = chat_display.verticalScrollBar()
    scroll_bar.setValue(scroll_bar.maximum())

mic_worker = None


def put_voice_text_in_box(text):
    if text:
        user_input.setPlainText(text)
        user_input.setFocus()
    else:
        add_message_bubble("Senorita", "I didn't catch that. Please try again.")


def show_microphone_error(error):
    add_message_bubble("Senorita", f"Microphone error: {error}")


def start_voice_input():
    global mic_worker

    mic_button.setEnabled(False)

    mic_worker = MicWorker()
    mic_worker.text_ready.connect(put_voice_text_in_box)
    mic_worker.error_occurred.connect(show_microphone_error)
    mic_worker.finished.connect(lambda: mic_button.setEnabled(True))
    mic_worker.start()


def show_response(answer):
    global voice_worker

    if answer == "CLEAR_SCREEN":
        chat_display.clear()
    else:
        add_message_bubble("Senorita", answer)
        voice_worker = VoiceWorker(answer)
        voice_worker.start()

class VoiceWorker(QThread):

    def __init__(self, message):
        super().__init__()
        self.message = message

    def run(self):
        senorita.speak(self.message, force=True)
voice_worker = None


class MessageInput(QTextEdit):
    returnPressed = Signal()

    def keyPressEvent(self, event):
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter) and not (event.modifiers() & Qt.KeyboardModifier.ShiftModifier):
            self.returnPressed.emit()
            event.accept()
            return
        super().keyPressEvent(event)


def send_message():
    global ai_worker

    message = user_input.toPlainText().strip()

    if message:
        add_message_bubble("You", message)
        user_input.clear()

        ai_worker = AIWorker(message)
        ai_worker.response_ready.connect(show_response)
        ai_worker.start()


def senorita_setting():
    setting = QDialog(window)
    setting.setWindowTitle("SETTING")
    setting.resize(300, 200)

    settings_layout = QVBoxLayout()

    settings_label = QLabel("Senorita Settings")
    voice_checkbox = QCheckBox("Enable Voice")
    voice_checkbox.setChecked(senorita.VOICE_ENABLED)
    voice_label = QLabel("Select Voice")

    voice_dropdown = QComboBox()
    voice_dropdown.addItems([
        "Microsoft David",
        "Microsoft Zira"
    ])

    voice_dropdown.setCurrentIndex(senorita.VOICE_INDEX)

    settings_layout.addWidget(voice_label)
    settings_layout.addWidget(voice_dropdown)
    voice_dropdown.currentIndexChanged.connect(
        senorita.set_voice
    )

    voice_checkbox.toggled.connect(update_voice_setting)

    settings_layout.addWidget(voice_checkbox)
    close_button = QPushButton("Close")

    settings_layout.addWidget(settings_label)
    settings_layout.addWidget(close_button)

    setting.setLayout(settings_layout)

    close_button.clicked.connect(setting.close)

    setting.exec()
    

BASE_DIR = Path(__file__).resolve().parent
app = QApplication(sys.argv)
app.setStyleSheet("""
    QPushButton {
        background-color: #25283D;
        color: white;
        border: 1px solid #454968;
        border-radius: 8px;
        padding: 8px 14px;
        font-size: 13px;
    }

    QPushButton:hover {
        background-color: #454968;
    }
    QPushButton:pressed {
        background-color: #17192A;
    }
""")

window = QWidget()
window.setWindowTitle("SENORITA")
window.resize(980, 760)

label = QLabel("Welcome to senorita", window)



layout = QVBoxLayout()
chat_display = QTextEdit()
chat_display.setReadOnly(True)
chat_display.setMinimumHeight(420)
chat_display.setStyleSheet("QTextEdit { background: #17192A; color: #FFFFFF; border: 1px solid #454968; border-radius: 10px; padding: 12px; font-size: 15px; }")
button4 = QPushButton("Settings",window)
button4.setIcon(QIcon(str(BASE_DIR / "assets" / "settings.png")))
button4.clicked.connect(senorita_setting)
button5 = QPushButton("Exit", window)
button5.setIcon(QIcon(str(BASE_DIR / "assets" / "exit.png")))

layout.addWidget(label)
top_layout = QHBoxLayout()

top_layout.addWidget(label)
top_layout.addStretch()

button4.setFixedSize(100, 32)
button5.setFixedSize(75, 32)

button4.setIconSize(QSize(16, 16))
button5.setIconSize(QSize(16, 16))

top_layout.addWidget(button4)
top_layout.addWidget(button5)

layout.addLayout(top_layout)

layout.addWidget(chat_display)

user_input = MessageInput()
user_input.setPlaceholderText("HEY WHATS ON YOUR MIND TODAY.")
user_input.setFixedHeight(72)
user_input.setStyleSheet("QTextEdit { background: #FFFFFF; color: #17192A; border: 1px solid #454968; border-radius: 8px; padding: 10px; font-size: 16px; }")
mic_button = QPushButton()
mic_button.setIcon(
    QIcon(str(BASE_DIR / "assets" / "mic.png"))
)
mic_button.setFixedSize(66, 66)
mic_button.setIconSize(QSize(34, 34))
mic_button.setToolTip("Voice Input")
send_button = QPushButton("send")
send_button.setIcon(QIcon(str(BASE_DIR / "assets" / "send.png")))
send_button.setFixedSize(118, 66)
send_button.setIconSize(QSize(26, 26))
button5.clicked.connect(QApplication.quit)

composer = QWidget()
composer.setObjectName("composer")
composer.setStyleSheet(
    "QWidget#composer { background: #25283D; border: 1px solid #454968; border-radius: 14px; }"
)
input_layout = QHBoxLayout(composer)
input_layout.setContentsMargins(10, 10, 10, 10)
input_layout.setSpacing(10)

input_layout.addWidget(user_input, 1)
input_layout.addWidget(mic_button)
input_layout.addWidget(send_button)
mic_button.clicked.connect(start_voice_input)

layout.addWidget(composer)
send_button.clicked.connect(send_message)



user_input.returnPressed.connect(send_message)

window.setLayout(layout)


window.showMaximized()

from PySide6.QtCore import QTimer

QTimer.singleShot(1000, lambda: speak("Hey, welcome back."))

sys.exit(app.exec())