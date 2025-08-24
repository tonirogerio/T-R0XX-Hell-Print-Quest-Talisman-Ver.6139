import sys
import os
from datetime import datetime
import cv2
import json
import time
import win32gui
import win32ui
import win32con
import ctypes
import numpy as np
import psutil
from PyQt6.QtGui import QIcon
from PyQt6.QtCore import QThread, pyqtSignal
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QPushButton, QLabel, QLineEdit, QFormLayout, QMessageBox,
                             QDialog, QTableWidget, QTableWidgetItem, QHBoxLayout,
                             QHeaderView, QSpinBox, QSpacerItem, QSizePolicy, QComboBox,
                             QProgressBar, QTextEdit)
from PyQt6.QtCore import Qt
import mouse
import keyboard
from pointers import Pointers
from img_finder import ImageFinder



# Resource path para arquivos.
def resource_path(relative_path):
    try:
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")
    return os.path.join(base_path, relative_path)


class AccountDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Account Manager")
        self.setMinimumSize(700, 600)
        self.setStyleSheet("font-size: 14px; font-family: Consolas")

        self.button_style = """
                        QPushButton {
                            border: 2px solid #696969;
                            border-radius: 4px;
                            padding: 2px 2px;
                            font-size: 12px;
                            font-weight: bold;
                            text-align: center;
                            text-decoration: none;
                        }

                        QPushButton:hover {
                            background-color: #415fa1;
                            border-color: #696969;
                        }

                        QPushButton:pressed {
                            background-color: #F4A460;
                            border-color: #696969;
                            color: #d4d4d4;
                        }"""

        self.server_list = ["Light in the Darkness", "All Stars", "Tiger Fish", "Giant Sky Medal", "Wild Wave(EE)",
                            "Blue Ice", "White Horse [NEW]"]
        self.pos = ["Left", "Center", "Right"]

        # Layout principal
        layout = QVBoxLayout()
        self.setLayout(layout)

        # Tabela de contas
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["ID", "Login", "Senha", "Posição", "Server"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table)

        # Form para adicionar nova conta
        form_layout = QFormLayout()

        self.login_input = QLineEdit()
        self.password_input = QLineEdit()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.position_select = QComboBox()
        self.position_select.addItems(self.pos)
        self.server_select = QComboBox()
        self.server_select.addItems(self.server_list)

        form_layout.addRow("Login:", self.login_input)
        form_layout.addRow("Password:", self.password_input)
        form_layout.addRow("Position:", self.position_select)
        form_layout.addRow("Server:", self.server_select)

        layout.addLayout(form_layout)

        # Botões
        button_layout = QHBoxLayout()

        self.add_button = QPushButton("Add Account")
        self.add_button.setStyleSheet(self.button_style)
        self.add_button.clicked.connect(self.add_account)

        self.remove_button = QPushButton("Delete Account")
        self.remove_button.setStyleSheet(self.button_style)
        self.remove_button.clicked.connect(self.remove_account)

        self.save_button = QPushButton("Save")
        self.save_button.setStyleSheet(self.button_style)
        self.save_button.clicked.connect(self.accept)

        button_layout.addWidget(self.add_button)
        button_layout.addWidget(self.remove_button)
        button_layout.addWidget(self.save_button)

        layout.addLayout(button_layout)

        # Carregar contas existentes
        self.accounts = []
        self.load_accounts()
        self.update_table()

    def load_accounts(self):
        try:
            with open('accounts.json', 'r') as f:
                data = json.load(f)
                self.accounts = data.get("accounts", [])
        except Exception as e:
            print(f"Erro ao carregar contas: {str(e)}")

    def save_accounts(self):
        try:
            with open('accounts.json', 'w') as f:
                json.dump({"accounts": self.accounts}, f, indent=4)
            return True
        except Exception as e:
            print(f"Erro ao salvar contas: {str(e)}")
            return False

    def update_table(self):
        try:
            self.table.cellChanged.disconnect()
        except:
            pass

        self.table.setRowCount(0)
        for i, account in enumerate(self.accounts):
            self.table.insertRow(i)
            self.table.setItem(i, 0, QTableWidgetItem(str(i + 1)))
            self.table.setItem(i, 1, QTableWidgetItem(account["login"]))
            self.table.setItem(i, 2, QTableWidgetItem("*" * len(account["password"])))
            self.table.setItem(i, 3, QTableWidgetItem(str(account["position"])))
            self.table.setItem(i, 4, QTableWidgetItem(str(account["server"])))

        self.table.cellChanged.connect(self.on_cell_changed)

    def on_cell_changed(self, row, column):
        if 0 <= row < len(self.accounts):
            try:
                item = self.table.item(row, column)
                if item is None:
                    return

                new_value = item.text().strip()

                if column == 1:
                    self.accounts[row]["login"] = new_value
                elif column == 3:
                    if new_value in self.pos:
                        self.accounts[row]["position"] = new_value
                    else:
                        item.setText(self.accounts[row]["position"])
                        QMessageBox.warning(self, "Valor Inválido",
                                            f"Posição deve ser uma das opções: {', '.join(self.pos)}")
                        return
                elif column == 4:
                    if new_value in self.server_list:
                        self.accounts[row]["server"] = new_value
                    else:
                        item.setText(self.accounts[row]["server"])
                        QMessageBox.warning(self, "Valor Inválido",
                                            f"Servidor deve ser uma das opções: {', '.join(self.server_list)}")
                        return

                if self.save_accounts():
                    print(f"Conta {row + 1} atualizada e salva com sucesso")
                else:
                    QMessageBox.warning(self, "Erro", "Erro ao salvar as alterações!")

            except Exception as e:
                print(f"Erro ao editar célula: {e}")
                QMessageBox.warning(self, "Erro", f"Erro ao processar alteração: {str(e)}")

    def add_account(self):
        login = self.login_input.text().strip()
        password = self.password_input.text().strip()
        position = self.position_select.currentText()
        server = self.server_select.currentText()

        if not login or not password:
            QMessageBox.warning(self, "Aviso", "Login e senha são obrigatórios!")
            return

        self.accounts.append({
            "login": login,
            "password": password,
            "position": position,
            "server": server
        })

        self.login_input.clear()
        self.password_input.clear()
        self.position_select.currentText()
        self.server_select.currentText()

        self.update_table()
        self.save_accounts()

    def remove_account(self):
        selected_rows = self.table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, "Aviso", "Selecione uma conta para remover!")
            return

        row = selected_rows[0].row()
        if 0 <= row < len(self.accounts):
            self.accounts.pop(row)
            self.update_table()
            self.save_accounts()


class AutoLoginWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self._start_pos = None
        self.continuous_processor = None
        self.active_login_threads = {}

        self.setWindowTitle("T-R0XX Hell Print Quest Talisman Ver.6139")
        self.setWindowIcon(QIcon(resource_path("bot.ico")))
        self.setFixedSize(500, 230)

        self.button_style = """
                        QPushButton {
                            border: 2px solid #696969;
                            border-radius: 4px;
                            padding: 2px 2px;
                            font-size: 12px;
                            font-weight: bold;
                            text-align: center;
                            text-decoration: none;
                        }

                        QPushButton:hover {
                            background-color: #415fa1;
                            border-color: #696969;
                        }

                        QPushButton:pressed {
                            background-color: #F4A460;
                            border-color: #696969;
                            color: #d4d4d4;
                        }"""

        # Widget central
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # Layout principal
        layout = QVBoxLayout()
        central_widget.setLayout(layout)

        # Form layout para configurações
        form_layout = QFormLayout()

        # Campo do Client.bat
        with open("client_folder.txt", "r") as f:
            path = f.read()
            self.client_path = QLineEdit(path)
            self.client_path.setStyleSheet("font-weight: bold; font-size: 12px; font-family: Consolas")
            self.client_path.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Botão para selecionar pasta
        self.browse_button = QPushButton("Select Folder")
        self.browse_button.setFixedSize(110, 24)
        self.browse_button.setStyleSheet(self.button_style)
        self.browse_button.clicked.connect(self.browse_client_path)

        # Layout horizontal para campo e botão
        path_layout = QHBoxLayout()
        path_layout.addWidget(self.client_path)

        folder_layout = QHBoxLayout()
        folder_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        folder_layout.addWidget(self.browse_button)
        folder_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))

        # Configuração de max clients
        max_clients_layout = QHBoxLayout()
        max_clients_label = QLabel("Maximum Simultaneous Client.exe:")
        max_clients_label.setStyleSheet("font-weight: bold; font-size: 14px; font-family: Consolas")
        self.max_clients_spinbox = QSpinBox()
        self.max_clients_spinbox.setRange(1, 999)
        self.max_clients_spinbox.setValue(25)
        self.max_clients_spinbox.setStyleSheet("font-weight: bold; font-size: 14px; font-family: Consolas")

        max_clients_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        max_clients_layout.addWidget(max_clients_label)
        max_clients_layout.addWidget(self.max_clients_spinbox)
        max_clients_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))

        # Configuração de delay entre clientes
        delay_layout = QHBoxLayout()
        delay_label = QLabel("Seconds to Open Client:")
        delay_label.setStyleSheet("font-weight: bold; font-size: 14px; font-family: Consolas")
        self.delay_spinbox = QSpinBox()
        self.delay_spinbox.setRange(1, 15)
        self.delay_spinbox.setValue(2)
        self.delay_spinbox.setStyleSheet("font-weight: bold; font-size: 14px; font-family: Consolas")

        delay_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        delay_layout.addWidget(delay_label)
        delay_layout.addWidget(self.delay_spinbox)
        delay_layout.addItem(QSpacerItem(20, 40, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))

        # Barra de progresso
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)

        # Status label
        self.status_label = QLabel("Ready to Start")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("color: #4CAF50; font-weight: bold; font-size: 14px; font-family: Consolas")

        buttons_layout = QHBoxLayout()
        # Botão para gerenciar contas
        self.accounts_button = QPushButton("Manage Accounts")
        self.accounts_button.setFixedSize(110, 30)
        self.accounts_button.setStyleSheet(self.button_style)
        self.accounts_button.clicked.connect(self.open_accounts_dialog)

        # Botão de Start
        self.start_button = QPushButton("Start")
        self.start_button.setFixedSize(80, 30)
        self.start_button.setStyleSheet(self.button_style)
        self.start_button.clicked.connect(self.start_auto_login)

        # Botão de Pause
        self.pause_button = QPushButton("Pause")
        self.pause_button.setFixedSize(60, 30)
        self.pause_button.setStyleSheet(self.button_style)
        self.pause_button.clicked.connect(self.toggle_pause)
        self.pause_button.setEnabled(False)

        # Botão de Stop
        self.stop_button = QPushButton("Stop")
        self.stop_button.setFixedSize(60, 30)
        self.stop_button.setStyleSheet(self.button_style)
        self.stop_button.clicked.connect(self.stop_process)
        self.stop_button.setEnabled(False)

        # Botão de Toggle Print
        self.print_toggle_button = QPushButton("Save Image: OFF")
        self.print_toggle_button.setFixedSize(110, 30)
        self.print_toggle_button.setStyleSheet(self.button_style)
        self.print_toggle_button.clicked.connect(self.toggle_print_mode)
        self.print_enabled = False

        buttons_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))
        buttons_layout.addWidget(self.accounts_button)
        buttons_layout.addWidget(self.start_button)
        buttons_layout.addWidget(self.pause_button)
        buttons_layout.addWidget(self.stop_button)
        buttons_layout.addWidget(self.print_toggle_button)
        buttons_layout.addItem(QSpacerItem(20, 20, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Minimum))

        client_folder_title = QLabel("Path to Client.bat:")
        client_folder_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        client_folder_title.setStyleSheet("color: #FF4500; font-weight: bold; font-size: 20px; font-family: Consolas")

        # Adiciona ao form layout
        form_layout.addWidget(client_folder_title)
        form_layout.addRow(path_layout)
        form_layout.addRow(folder_layout)
        form_layout.addRow(max_clients_layout)
        form_layout.addRow(delay_layout)
        form_layout.addWidget(self.progress_bar)
        form_layout.addWidget(self.status_label)
        form_layout.addRow(buttons_layout)

        layout.addLayout(form_layout)

        # Variáveis de controle
        self.initial_pids = self.get_client_pids()
        self.accounts = []
        self.batch_processor = None
        self.is_processing = False
        self.load_accounts()

    def mousePressEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._start_pos = event.globalPosition().toPoint() - self.frameGeometry().topLeft()
            event.accept()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.MouseButton.LeftButton and self._start_pos:
            self.move(event.globalPosition().toPoint() - self._start_pos)
            event.accept()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._start_pos = None
            event.accept()

    def get_client_pids(self):
        client_pids = []
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                if proc.info['name'].lower() == 'client.exe':
                    client_pids.append(proc.info['pid'])
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        return client_pids

    def load_accounts(self):
        try:
            with open('accounts.json', 'r') as f:
                data = json.load(f)
                self.accounts = data.get("accounts", [])
        except Exception as e:
            print(f"Erro ao carregar contas: {str(e)}")
            self.accounts = []

    def open_accounts_dialog(self):
        dialog = AccountDialog(self)
        if dialog.exec():
            if dialog.save_accounts():
                self.accounts = dialog.accounts
                QMessageBox.information(self, "Sucesso", "Contas salvas com sucesso!")
            else:
                QMessageBox.warning(self, "Erro", "Erro ao salvar as contas!")

    def browse_client_path(self):
        from PyQt6.QtWidgets import QFileDialog
        folder = QFileDialog.getExistingDirectory(self, "Selecionar Pasta do Jogo")
        if folder:
            client_path = os.path.normpath(os.path.join(folder, "Client.bat"))
            self.client_path.setText(client_path)
            with open("client_folder.txt", 'w') as f:
                f.write(client_path)

    def toggle_pause(self):
        if self.continuous_processor:
            if not self.continuous_processor.pause_requested:
                self.continuous_processor.pause_requested = True
                self.pause_button.setText("Resume")
                self.status_label.setText("Process paused...")
                self.status_label.setStyleSheet(
                    "color: #FFA500; font-weight: bold; font-size: 12px; font-family: Consolas")
            else:
                self.continuous_processor.pause_requested = False
                self.pause_button.setText("Pause")
                self.status_label.setText("Process resume...")
                self.status_label.setStyleSheet(
                    "color: #4CAF50; font-weight: bold; font-size: 12px; font-family: Consolas")

    def stop_process(self):
        if self.continuous_processor:
            self.continuous_processor.stop_requested = True
            self.continuous_processor.pause_requested = False
            self.status_label.setText("Stopping process")
            self.status_label.setStyleSheet("color: #FF6347; font-weight: bold; font-size: 12px; font-family: Consolas")

    def toggle_print_mode(self):
        self.print_enabled = not self.print_enabled
        if self.print_enabled:
            self.print_toggle_button.setText("Save Image: ON")
            self.print_toggle_button.setStyleSheet(self.button_style.replace("#415fa1", "#4CAF50"))
        else:
            self.print_toggle_button.setText("Save Image: OFF")
            self.print_toggle_button.setStyleSheet(self.button_style)

    def start_auto_login(self):
        client_path = self.client_path.text()

        if not os.path.exists(client_path):
            QMessageBox.critical(self, "Erro", f"Arquivo não encontrado: {client_path}")
            return

        print("Recarregando contas do arquivo...")
        self.load_accounts()

        if len(self.accounts) == 0:
            QMessageBox.warning(self, "Toni Say:", "Restart is required! Reinicie o bot.")
            return

        max_clients = self.max_clients_spinbox.value()

        try:
            client_dir = os.path.dirname(client_path)
            os.chdir(client_dir)

            # Desabilita botões durante o processamento
            self.start_button.setEnabled(False)
            self.stop_button.setEnabled(True)
            self.pause_button.setEnabled(True)
            self.accounts_button.setEnabled(False)
            self.max_clients_spinbox.setEnabled(False)
            self.delay_spinbox.setEnabled(False)

            # Mostra barra de progresso
            self.progress_bar.setVisible(True)
            self.progress_bar.setMaximum(len(self.accounts))
            self.progress_bar.setValue(0)

            self.is_processing = True
            self.active_login_threads = {}  # Dicionário para controlar threads ativas

            # Cria e inicia o processador contínuo
            delay_seconds = self.delay_spinbox.value()
            self.continuous_processor = ContinuousProcessor(
                client_path,
                self.accounts,
                max_clients,
                self.initial_pids,
                delay_seconds
            )
            self.continuous_processor.progress_updated.connect(self.update_progress)
            self.continuous_processor.status_updated.connect(self.update_status)
            self.continuous_processor.finished.connect(self.on_process_finished)
            self.continuous_processor.login_ready.connect(self.handle_single_login)
            self.continuous_processor.start()

        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao executar: {str(e)}")
            self.reset_ui()

    def handle_single_login(self, pid, account):
        """Cria e inicia uma LoginThread individual"""
        thread = self.LoginThread(pid, account, self)
        thread.batch_processor = self.continuous_processor
        thread.finished.connect(lambda: self.on_login_finished(pid))

        # Armazena a thread ativa
        self.active_login_threads[pid] = thread
        thread.start()

        print(f"Thread de login iniciada para {account['login']} (PID: {pid})")

    def on_login_finished(self, pid):
        """Callback quando uma thread de login termina"""
        if pid in self.active_login_threads:
            del self.active_login_threads[pid]
            print(f"Thread de login finalizada para PID {pid}")

    def update_progress(self, value):
        self.progress_bar.setValue(value)

    def update_status(self, message):
        self.status_label.setText(message)

    def on_process_finished(self):  # Renomeado de on_batch_finished
        self.reset_ui()
        if hasattr(self.continuous_processor, 'stop_requested') and self.continuous_processor.stop_requested:
            self.status_label.setText("Process interrupted by user")
            self.status_label.setStyleSheet("color: #FF6347; font-weight: bold; font-size: 12px; font-family: Consolas")
        else:
            self.status_label.setText("Process completed successfully!")
            self.status_label.setStyleSheet("color: #4CAF50; font-weight: bold; font-size: 12px; font-family: Consolas")

    def reset_ui(self):
        self.start_button.setEnabled(True)
        self.stop_button.setEnabled(False)
        self.pause_button.setEnabled(False)
        self.pause_button.setText("Pause")
        self.accounts_button.setEnabled(True)
        self.max_clients_spinbox.setEnabled(True)
        self.delay_spinbox.setEnabled(True)
        self.progress_bar.setVisible(False)
        self.is_processing = False

    class LoginThread(QThread):
        def __init__(self, pid, account, parent=None):
            super().__init__(parent)
            self.pid = pid
            self.account = account
            self.hwnd = None
            self.batch_processor = None
            self.coords = {
                "account": (625, 395),
                "password": (613, 425),
                "passError": (515, 333),
                "ok_button": (518, 495),
                "server_1": (339,365),
                "server_2": (344,345),
                "server_3": (354,323),
                "server_4": (360,302),
                "server_5": (342,283),
                "server_6": (342,264),
                "server_7": (339,245),
                "ok_server": (557, 531),
                "pos_1": (144, 453),
                "pos_2": (465, 466),
                "pos_3": (827, 471),
                "entergame": (515, 735),
                "npc": (472, 393),
                "hp_quest": (296, 406),
                "accept": (305, 658),
                "close": (364, 658),
                "done": (306, 656),
                "position": (253, -538),
                "reset_view": [866, 58]
            }

            self.coords_move = {
                "stop": [919, 115],
                "right": [920, 115],
                "left": [918, 115],
                "up": [919, 114],
                "down": [919, 116],
                "minimize": [995, 126],
                "mouse_reset": [900, 182],
            }

        def find_window_alternative(self):
            try:
                import win32gui
                import win32process

                try:
                    hwnd = win32gui.GetTopWindow(0)
                    while hwnd:
                        try:
                            _, window_pid = win32process.GetWindowThreadProcessId(hwnd)
                            if window_pid == self.pid and win32gui.IsWindowVisible(hwnd):
                                self.hwnd = hwnd
                                return
                        except Exception:
                            pass
                        hwnd = win32gui.GetWindow(hwnd, win32con.GW_HWNDNEXT)
                except Exception:
                    pass

            except Exception as e:
                print(f"Erro no método alternativo para PID {self.pid}: {str(e)}")

        def run(self):
            try:
                if not psutil.pid_exists(self.pid):
                    print(f"Processo {self.pid} não existe mais")
                    return

                time.sleep(1)

                import win32gui
                import win32process

                def enum_windows_callback(hwnd, extra):
                    try:
                        if win32gui.IsWindowVisible(hwnd):
                            _, found_pid = win32process.GetWindowThreadProcessId(hwnd)
                            if found_pid == self.pid:
                                self.hwnd = hwnd
                                return False
                    except Exception:
                        pass
                    return True

                try:
                    win32gui.EnumWindows(enum_windows_callback, None)
                except Exception as e:
                    print(f"Erro ao enumerar janelas para PID {self.pid}: {str(e)}")
                    self.find_window_alternative()

                if self.hwnd:
                    success = self.perform_account_login()
                    if success:
                        print(f"Login realizado com sucesso para {self.account['login']}")
                    else:
                        print(f"Falha ao fazer login para {self.account['login']}")
                else:
                    print(f"Não foi possível encontrar a janela para o PID: {self.pid}")

            except Exception as e:
                print(f"Erro ao realizar login para o PID {self.pid}: {str(e)}")

        def wait_while_moving(self):
            countspot = 0
            prevX, prevY = None, None

            while True:
                x = Pointers(self.pid).get_x()
                y = Pointers(self.pid).get_y()

                if prevX == x and prevY == y:
                    countspot += 1
                    if countspot >= 4:
                        time.sleep(0.1)
                        break
                else:
                    countspot = 0

                prevX, prevY = x, y
                time.sleep(0.2)

        def safe_spot_back(self, xY, tolerance=1):
            while True:
                # Atualiza continuamente a posição atual

                get_x = Pointers(self.pid).get_x()
                get_y = Pointers(self.pid).get_y()
                time.sleep(0.1)
                print(f"Primeiro {get_x} {get_y}")

                # Verifica se já está na posição correta com tolerância
                if abs(get_x - xY[0]) <= tolerance and abs(get_y - xY[1]) <= tolerance:
                    print("Char posicionado no Npc")
                    break

                # Calcula a diferença entre a posição atual e o destino
                x, y = get_x, get_y
                via = [self.coords_move["stop"][0], self.coords_move["stop"][1]]
                repos = [x - xY[0], y - xY[1]]
                time.sleep(0.1)

                # Corrige a posição
                if repos[0] != 0 or repos[1] != 0:
                    # Ajusta eixo X
                    if repos[0] != 0:
                        via[0] -= repos[0]
                        time.sleep(0.1)
                    # Ajusta eixo Y
                    if repos[1] != 0:
                        via[1] += repos[1]
                        time.sleep(0.1)

                    # Move o personagem
                    mouse.right(self.hwnd, int(via[0]), int(via[1]))
                    self.wait_while_moving()

            # Reseta o cursor após chegar no destino
            mouse.left(self.hwnd, int(self.coords_move["mouse_reset"][0]), int(self.coords_move["mouse_reset"][1]))
            time.sleep(0.1)

        def check_pause(self):
            """Verifica e aguarda se o processo está pausado"""
            if hasattr(self, 'batch_processor') and self.batch_processor:
                while self.batch_processor.pause_requested and not self.batch_processor.stop_requested:
                    time.sleep(0.1)
                return self.batch_processor.stop_requested
            return False

        def save_print(self):
            """Salva um print da tela do cliente atual"""
            try:
                # Obter o diretório onde está o executável atual
                if getattr(sys, 'frozen', False):
                    # Executável compilado
                    exe_dir = os.path.dirname(sys.executable)
                else:
                    # Script Python
                    exe_dir = os.path.dirname(os.path.abspath(__file__))

                # Criar pasta "prints" no mesmo diretório do executável
                prints_dir = os.path.join(exe_dir, "prints")
                if not os.path.exists(prints_dir):
                    os.makedirs(prints_dir)

                # Obter dimensões da janela
                rect = win32gui.GetWindowRect(self.hwnd)
                width = rect[2] - rect[0]
                height = rect[3] - rect[1]

                # Criar contexto de dispositivo para captura
                hwndDC = win32gui.GetWindowDC(self.hwnd)
                mfcDC = win32ui.CreateDCFromHandle(hwndDC)
                saveDC = mfcDC.CreateCompatibleDC()

                # Criar bitmap
                saveBitMap = win32ui.CreateBitmap()
                saveBitMap.CreateCompatibleBitmap(mfcDC, width, height)
                saveDC.SelectObject(saveBitMap)

                # Capturar tela
                saveDC.BitBlt((0, 0), (width, height), mfcDC, (0, 0), win32con.SRCCOPY)

                # Converter para numpy array
                bmpinfo = saveBitMap.GetInfo()
                bmpstr = saveBitMap.GetBitmapBits(True)
                img = np.frombuffer(bmpstr, dtype='uint8')
                img.shape = (height, width, 4)
                img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)

                # Gerar nome do arquivo
                current_date = datetime.now().strftime(" %d-%m-%Y")
                filename = f"{self.account['login']} _ {self.account['position']} _ {current_date}.png"
                filepath = os.path.join(prints_dir, filename)

                # Salvar imagem
                cv2.imwrite(filepath, img)

                # Limpar recursos
                win32gui.DeleteObject(saveBitMap.GetHandle())
                saveDC.DeleteDC()
                mfcDC.DeleteDC()
                win32gui.ReleaseDC(self.hwnd, hwndDC)

                print(f"Print salvo: {filepath}")
                return True

            except Exception as e:
                print(f"Erro ao salvar print: {str(e)}")
                return False

        def perform_account_login(self):
            try:
                if not win32gui.IsWindow(self.hwnd):
                    print(f"Janela não existe mais para {self.account['login']}")
                    return False

                if self.check_pause():
                    return False

                # Login process
                mouse.left(self.hwnd, self.coords['account'][0], self.coords['account'][1])
                time.sleep(0.5)

                for _ in range(50):
                    keyboard.send(self.hwnd, "BACKSPACE")
                time.sleep(0.5)

                keyboard.write(self.hwnd, self.account["login"])
                time.sleep(0.5)

                mouse.left(self.hwnd, self.coords['password'][0], self.coords['password'][1])
                time.sleep(0.5)
                keyboard.write(self.hwnd, self.account["password"])
                time.sleep(0.5)

                mouse.left(self.hwnd, self.coords['ok_button'][0], self.coords['ok_button'][1])
                time.sleep(2)

                # Check login error, senha ou login incorreto.
                while True:
                    pointers = Pointers(self.pid)
                    login = pointers.check_login()

                    if login == 1:
                        print(f"Erro de login detectado para {self.account['login']}")
                        mouse.left(self.hwnd, self.coords['passError'][0], self.coords['passError'][1])
                        time.sleep(1)
                        return self.perform_account_login()
                    elif login == 0:
                        break

                    time.sleep(1)

                if self.check_pause():
                    return False

                # Server selection
                server = self.account["server"]
                server_coords = {
                    "Light in the Darkness": 'server_1',
                    "All Stars": 'server_2',
                    "Tiger Fish": 'server_3',
                    "Giant Sky Medal": 'server_4',
                    "Wild Wave(EE)": 'server_5',
                    "Blue Ice": 'server_6',
                    "White Horse [NEW]": 'server_7'
                }

                if server in server_coords:
                    mouse.left(self.hwnd, self.coords[server_coords[server]][0], self.coords[server_coords[server]][1])
                    time.sleep(0.5)

                mouse.left(self.hwnd, self.coords['ok_server'][0], self.coords['ok_server'][1])

                # espera até aparecer imagem arrow
                time.sleep(1) # reduzido de 5 pra 1 no formato imagem

                # Checa disconnect depois de entrar no servidor
                while True:
                    finder = ImageFinder(self.hwnd)
                    found = finder.find_arrow()
                    time.sleep(1)
                    if found:
                        print("Arrow found")
                        break

                    pointers = Pointers(self.pid)
                    login = pointers.check_login()

                    if login == 1:
                        print(f"Disconnect depois de selecionar o server {self.account['login']}")
                        mouse.left(self.hwnd, self.coords['passError'][0], self.coords['passError'][1])
                        time.sleep(0.5)
                        return self.perform_account_login()
                    elif login == 0:
                        break

                    time.sleep(0.5)

                if self.check_pause():
                    return False

                # Queue check - aguarda indefinidamente até sair da fila
                finder = ImageFinder(self.hwnd)
                found = finder.find_image()
                time.sleep(1)

                if found:
                    print(f"Char {self.account['login']} está na fila. Aguardando...")
                    while found:
                        if self.check_pause():
                            return False
                        time.sleep(30)
                        found = finder.find_image()
                        time.sleep(1)
                    print(f"Char {self.account['login']} saiu da fila.")
                else:
                    print(f"Char {self.account['login']} sem fila.")

                if self.check_pause():
                    return False

                # Character position selection
                position_coords = {
                    "Left": 'pos_1',
                    "Center": 'pos_2',
                    "Right": 'pos_3'
                }


                if self.account["position"] in position_coords:
                    mouse.left(self.hwnd, self.coords[position_coords[self.account["position"]]][0],
                               self.coords[position_coords[self.account["position"]]][1])
                time.sleep(1)

                # Checa disconnect antes de entrar no jogo
                while True:
                    pointers = Pointers(self.pid)
                    login = pointers.check_login()

                    if login == 1:
                        print(f"Erro de login antes do Enter Game {self.account['login']}")
                        mouse.left(self.hwnd, self.coords['passError'][0], self.coords['passError'][1])
                        time.sleep(1)
                        return self.perform_account_login()
                    elif login == 0:
                        break

                    time.sleep(1)

                mouse.left(self.hwnd, self.coords['entergame'][0], self.coords['entergame'][1])
                time.sleep(2)

                if self.check_pause():
                    return False

                # Character name and quest
                pointers = Pointers(self.pid)
                char_name = pointers.get_char_name()
                win32gui.SetWindowText(self.hwnd, char_name)
                time.sleep(0.5)

                mouse.left(self.hwnd, self.coords['reset_view'][0], self.coords['reset_view'][1])
                time.sleep(0.5)

                # Esconde os Players
                keyboard.press(self.hwnd, "F12")
                time.sleep(0.5)

                # Verifica x e y antes de pegar quest
                x = pointers.get_x()
                y = pointers.get_y()

                print(f"Posição do char X: {x} Y: {y}")
                time.sleep(0.5)

                # se x ou y for maior distancia de 30, usa guild token
                if abs(x - self.coords['position'][0]) > 30 or abs(y - self.coords['position'][1]) > 30:
                    print("Char está a mais de 30 de distância do lugar certo")
                    keyboard.send(self.hwnd, "i")
                    time.sleep(1)
                    finder = ImageFinder(self.hwnd)
                    token = finder.find_token()
                    print(f"Token X: {token[0]} Y: {token[1]}")
                    mouse.right(self.hwnd, token[0], token[1])

                    time.sleep(2)
                    keyboard.send(self.hwnd, "i")
                    time.sleep(1)

                if x != self.coords['position'][0] or y!= self.coords['position'][1]:
                    # Minimiza o minimapa
                    for _ in range(5):
                        mouse.left(self.hwnd, self.coords_move['minimize'][0], self.coords_move['minimize'][1])
                        time.sleep(0.2)

                    print(f"Char {self.account['login']} está em posição incorreta. Movendo...")
                    self.safe_spot_back([self.coords['position'][0], self.coords['position'][1]])

                # Hell Print quest
                if hasattr(self, 'batch_processor') and self.batch_processor:
                    while self.batch_processor.pause_requested and not self.batch_processor.stop_requested:
                        time.sleep(0.5)
                    if self.batch_processor.stop_requested:
                        return False
                        
                for _ in range(3):
                    mouse.right(self.hwnd, self.coords['npc'][0], self.coords['npc'][1])
                    time.sleep(0.2)
                time.sleep(1)
                mouse.left(self.hwnd, self.coords['hp_quest'][0], self.coords['hp_quest'][1])
                time.sleep(1)
                mouse.left(self.hwnd, self.coords['accept'][0], self.coords['accept'][1])
                time.sleep(1)
                mouse.left(self.hwnd, self.coords['close'][0], self.coords['close'][1])
                time.sleep(0.5)
                for _ in range(3):
                    mouse.right(self.hwnd, self.coords['npc'][0], self.coords['npc'][1])
                    time.sleep(0.2)
                time.sleep(1)
                mouse.left(self.hwnd, self.coords['hp_quest'][0], self.coords['hp_quest'][1])
                time.sleep(1)
                mouse.left(self.hwnd, self.coords['done'][0], self.coords['done'][1])
                time.sleep(0.5)

                # Verifica x e y depois de pegar quest
                x = pointers.get_x()
                y = pointers.get_y()

                print(f"Posição do char X: {x} Y: {y}")
                time.sleep(0.5)

                if x != self.coords['position'][0] or y!= self.coords['position'][1]:
                    # Minimiza o minimapa
                    for _ in range(5):
                        mouse.left(self.hwnd, self.coords_move['minimize'][0], self.coords_move['minimize'][1])
                        time.sleep(0.2)

                    print(f"Char {self.account['login']} está em posição incorreta. Movendo...")
                    self.safe_spot_back([self.coords['position'][0], self.coords['position'][1]])

                keyboard.release(self.hwnd, "F12")

                time.sleep(0.2)
                # Salvar print se habilitado
                if hasattr(self.parent(), 'print_enabled') and self.parent().print_enabled:
                    self.save_print()

                # Close window
                title = win32gui.GetWindowText(self.hwnd)
                print(f"Fechando a janela do Char {title}")

                # Método alternativo para fechar janela
                win32gui.PostMessage(self.hwnd, win32con.WM_CLOSE, 0, 0)
                time.sleep(0.5)

                return True

            except Exception as e:
                print(f"Erro no login de {self.account['login']}: {str(e)}")
                return False


class ContinuousProcessor(QThread):
    login_ready = pyqtSignal(int, dict)  # pid, account (individual)
    progress_updated = pyqtSignal(int)
    status_updated = pyqtSignal(str)
    finished = pyqtSignal()

    def __init__(self, client_path, accounts, max_clients, initial_pids, delay_seconds=2):
        super().__init__()
        self.client_path = client_path
        self.accounts = accounts
        self.max_clients = max_clients
        self.delay_seconds = delay_seconds
        self.initial_pids = initial_pids
        self.stop_requested = False
        self.pause_requested = False
        self.processed_accounts = 0
        self.active_pids = []  # Lista de PIDs ativos
        self.account_queue = accounts.copy()  # Fila de contas a processar
        self.running_logins = {}  # Dicionário {pid: account} para controle

    def run(self):
        try:
            print(f"Total de contas: {len(self.accounts)}")
            print(f"Máximo de clientes simultâneos: {self.max_clients}")

            while self.account_queue or self.active_pids:
                if self.stop_requested:
                    print("Processo interrompido pelo usuário")
                    break

                # Verifica pausa
                while self.pause_requested and not self.stop_requested:
                    self.status_updated.emit("Process paused...")
                    time.sleep(1)
                    continue

                # Limpa PIDs finalizados
                self.cleanup_finished_pids()

                # Se há espaço e contas na fila, inicia novo cliente
                if len(self.active_pids) < self.max_clients and self.account_queue:
                    account = self.account_queue.pop(0)
                    self.start_single_client(account)

                # Atualiza status
                active_count = len(self.active_pids)
                remaining = len(self.account_queue)
                self.status_updated.emit(f"Active: {active_count}, Remaining: {remaining}")

                time.sleep(1)  # Intervalo entre verificações

            if not self.stop_requested:
                self.status_updated.emit("All processes terminated!")
                print("Processamento contínuo concluído!")

        except Exception as e:
            print(f"Erro no processamento contínuo: {str(e)}")
            self.status_updated.emit(f"Erro: {str(e)}")
        finally:
            self.finished.emit()

    def start_single_client(self, account):
        """Inicia um único cliente para uma conta específica"""
        try:
            print(f"Iniciando cliente para {account['login']}")
            initial_pids = self.get_current_client_pids()

            os.startfile(self.client_path)
            time.sleep(self.delay_seconds)  # Tempo para inicialização

            # Encontra o novo PID
            current_pids = self.get_current_client_pids()
            new_pids = [pid for pid in current_pids
                        if pid not in initial_pids and pid not in self.initial_pids]

            if new_pids:
                new_pid = new_pids[0]  # Pega o primeiro novo PID
                self.active_pids.append(new_pid)
                self.running_logins[new_pid] = account

                print(f"Cliente iniciado: PID {new_pid} para {account['login']}")

                # Emite sinal para iniciar login
                self.login_ready.emit(new_pid, account)

                # Aguarda um pouco antes de iniciar o próximo
                time.sleep(2)
            else:
                print(f"Falha ao iniciar cliente para {account['login']}")
                # Recoloca a conta na fila
                self.account_queue.insert(0, account)

        except Exception as e:
            print(f"Erro ao iniciar cliente para {account['login']}: {str(e)}")
            self.account_queue.insert(0, account)

    def cleanup_finished_pids(self):
        """Remove PIDs que já finalizaram"""
        finished_pids = []
        for pid in self.active_pids:
            if not psutil.pid_exists(pid):
                finished_pids.append(pid)
                if pid in self.running_logins:
                    account = self.running_logins[pid]
                    print(f"Cliente finalizado: PID {pid} ({account['login']})")
                    del self.running_logins[pid]
                    self.processed_accounts += 1
                    self.progress_updated.emit(self.processed_accounts)

        for pid in finished_pids:
            self.active_pids.remove(pid)

    def get_current_client_pids(self):
        """Obtém todos os PIDs de client.exe atualmente em execução"""
        client_pids = []
        for proc in psutil.process_iter(['pid', 'name']):
            try:
                if 'client.exe' in proc.info['name'].lower():
                    client_pids.append(proc.info['pid'])
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        return client_pids


def main():
    app = QApplication(sys.argv)
    app.setStyle("Fusion")
    window = AutoLoginWindow()
    window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()

