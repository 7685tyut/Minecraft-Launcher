import sys
import requests
import os
import subprocess
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QLabel, QListWidget, QPushButton, QProgressBar, QMessageBox, QGraphicsBlurEffect, QGraphicsDropShadowEffect
from PyQt5.QtCore import Qt, QThread, pyqtSignal, QTimer
from PyQt5.QtGui import QFont, QPalette, QColor, QPixmap, QPainter, QBrush, QFontDatabase
import minecraft_launcher_lib

class DownloadThread(QThread):
    progress = pyqtSignal(int)
    finished = pyqtSignal(str)

    def __init__(self, version):
        super().__init__()
        self.version = version

    def run(self):
        minecraft_directory = os.path.join(os.getcwd(), "minecraft")
        try:
            minecraft_launcher_lib.install.install_minecraft_version(self.version, minecraft_directory, callback=self.callback)
            self.finished.emit(minecraft_directory)
        except Exception as e:
            self.finished.emit(str(e))

    def callback(self, current, total):
        if total > 0:
            self.progress.emit(int((current / total) * 100))

class LauncherWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Minecraft Launcher")
        self.setGeometry(100, 100, 600, 400)
        self.setWindowOpacity(1.0)  # Убрать прозрачность для iOS стиля
        self.setAttribute(Qt.WA_TranslucentBackground, False)  # Не прозрачный
        self.setWindowFlags(Qt.Window)  # Обычное окно с рамкой

        # Убрать размытие для чистого iOS стиля
        # self.blur_effect = QGraphicsBlurEffect(self)
        # self.blur_effect.setBlurRadius(3)
        # self.setGraphicsEffect(self.blur_effect)

        # Цвета для переливания (Minecraft style)
        self.colors = [QColor("#5CB85C"), QColor("#0275D8"), QColor("#D9534F"), QColor("#F0AD4E"), QColor("#9B59B6"), QColor("#E67E22")]
        self.color_index = 0
        self.next_color_index = 1
        self.animation_step = 0
        self.animation_steps = 50  # Шаги для плавности

        layout = QVBoxLayout()

        self.title = QLabel("Minecraft Launcher")
        # Стандартный шрифт
        standard_font = QFont()
        standard_font.setPointSize(24)  # Размер 24
        self.title.setFont(standard_font)
        self.title.setAlignment(Qt.AlignCenter)
        self.update_title_color()  # Установить начальный цвет
        
        # Неоновая подсветка для заголовка (адаптировано под iOS)
        title_effect = QGraphicsDropShadowEffect()
        title_effect.setBlurRadius(8)
        title_effect.setColor(QColor(0, 122, 255, 100))  # iOS blue
        title_effect.setOffset(0, 2)
        self.title.setGraphicsEffect(title_effect)
        
        layout.addWidget(self.title)

        # Таймер для плавной переливки цветов
        self.color_timer = QTimer(self)
        self.color_timer.timeout.connect(self.animate_color)
        self.color_timer.start(20)  # Каждые 20 мс для плавности

        self.version_list = QListWidget()
        self.version_list.setStyleSheet("""
            QListWidget {
                background-color: rgba(255, 255, 255, 0.9);
                color: #1C1C1E;
                border: 1px solid #C6C6C8;
                border-radius: 12px;
                selection-background-color: #007AFF;
                selection-color: white;
            }
            QListWidget::item {
                padding: 12px;
                border-bottom: 1px solid #E5E5EA;
            }
            QListWidget::item:selected {
                background-color: #007AFF;
            }
        """)
        layout.addWidget(self.version_list)

        self.download_button = QPushButton("Download and Launch")
        self.download_button.setStyleSheet("""
            QPushButton {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #007AFF, stop:1 #0056CC);
                color: white;
                border: none;
                padding: 12px;
                border-radius: 12px;
                font-size: 16px;
                font-weight: 600;
            }
            QPushButton:hover {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #0056CC, stop:1 #004499);
            }
            QPushButton:pressed {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #004499, stop:1 #003366);
            }
        """)
        
        # Неоновая подсветка для кнопки (iOS адаптация)
        button_effect = QGraphicsDropShadowEffect()
        button_effect.setBlurRadius(6)
        button_effect.setColor(QColor(0, 122, 255, 80))
        button_effect.setOffset(0, 2)
        self.download_button.setGraphicsEffect(button_effect)
        
        self.download_button.clicked.connect(self.download_and_launch)
        layout.addWidget(self.download_button)

        self.progress_bar = QProgressBar()
        self.progress_bar.setStyleSheet("""
            QProgressBar {
                border: 1px solid #C6C6C8;
                border-radius: 6px;
                text-align: center;
                background-color: #F2F2F7;
                color: #1C1C1E;
            }
            QProgressBar::chunk {
                background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #34C759, stop:1 #28A745);
                border-radius: 5px;
            }
        """)
        self.progress_bar.setVisible(False)
        layout.addWidget(self.progress_bar)

        self.setLayout(layout)

        self.load_versions()

    def update_title_color(self):
        current_color = self.colors[self.color_index]
        next_color = self.colors[self.next_color_index]
        r = int(current_color.red() + (next_color.red() - current_color.red()) * (self.animation_step / self.animation_steps))
        g = int(current_color.green() + (next_color.green() - current_color.green()) * (self.animation_step / self.animation_steps))
        b = int(current_color.blue() + (next_color.blue() - current_color.blue()) * (self.animation_step / self.animation_steps))
        color = QColor(r, g, b)
        self.title.setStyleSheet(f"color: {color.name()};")

    def animate_color(self):
        self.animation_step += 1
        if self.animation_step > self.animation_steps:
            self.animation_step = 0
            self.color_index = self.next_color_index
            self.next_color_index = (self.next_color_index + 1) % len(self.colors)
        self.update_title_color()

    def load_versions(self):
        try:
            url = "https://launchermeta.mojang.com/mc/game/version_manifest.json"
            response = requests.get(url)
            data = response.json()
            versions = data['versions'][:20]  # Первые 20 версий
            for version in versions:
                self.version_list.addItem(f"{version['id']} ({version['type']}) - {version['releaseTime'][:10]}")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to load versions: {str(e)}")

    def download_and_launch(self):
        selected_item = self.version_list.currentItem()
        if not selected_item:
            QMessageBox.warning(self, "Warning", "Please select a version.")
            return

        version_id = selected_item.text().split()[0]
        self.progress_bar.setVisible(True)
        self.download_button.setEnabled(False)

        self.download_thread = DownloadThread(version_id)
        self.download_thread.progress.connect(self.progress_bar.setValue)
        self.download_thread.finished.connect(self.on_download_finished)
        self.download_thread.start()

    def on_download_finished(self, result):
        self.progress_bar.setVisible(False)
        self.download_button.setEnabled(True)
        if "minecraft" in result:
            self.launch_game(self.download_thread.version, result)
        else:
            QMessageBox.critical(self, "Error", f"Download failed: {result}")

    def launch_game(self, version, minecraft_directory):
        options = {
            "username": "Player",
            "uuid": "00000000-0000-0000-0000-000000000000",
            "token": "",
            "launcherName": "MinecraftLauncher",
            "launcherVersion": "1.0",
            "gameDirectory": minecraft_directory,
            "javaExecutable": "java"
        }
        try:
            command = minecraft_launcher_lib.command.get_minecraft_command(version, minecraft_directory, options)
            subprocess.Popen(command)
            QMessageBox.information(self, "Success", "Minecraft launched!")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to launch: {str(e)}")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = LauncherWindow()
    window.show()
    sys.exit(app.exec_())