import sys
import time
import traceback

import keyboard
import win32gui
from PySide6.QtCore import QPoint, Qt, QThread
from PySide6.QtGui import QColor, QCursor, QPainter, QPen
from PySide6.QtWidgets import QApplication, QWidget
from qfluentwidgets import (FluentIcon, InfoBar, InfoBarPosition, MessageBox,
                            MSFluentWindow, NavigationItemPosition)

import main_ui
import settings_ui
import utils
from config import cfg


def ask_install_depend(parent:QWidget):
    msg_box = MessageBox("请先安装驱动", "请先安装程序必备虚拟手柄驱动，再重启程序。\n若已安装仍出现此界面，请联系开发者。", parent)
    if msg_box.exec():
        utils.install_depend()

vgamepad_error = True
try:
    import vgamepad
    vgamepad_error = False
except:
    traceback.print_exc()

class MainWindow(MSFluentWindow):
    
    def __init__(self):
        super().__init__()
        
        self.setWindowTitle("X-Plane鼠标控制插件 for 微软模拟飞行2020/2024")
        self.main_widget = MainWidget(self)
        self.settings_widget = settings_ui.SettingInterface(self)
        self.addSubInterface(self.main_widget, FluentIcon.PLAY, "使用")
        self.addSubInterface(self.settings_widget, FluentIcon.SETTING, "设置", position=NavigationItemPosition.BOTTOM)

class MainWidget(QWidget):
    
    def __init__(self, parent):
        super().__init__(parent)
        
        self.control_widget = None
        self.ui = main_ui.Ui_MainWidget()
        self.ui.setupUi(self)
        
        if vgamepad_error:
            self.ui.ToggleButton.setDisabled(True)
            InfoBar.error(
                "导入虚拟手柄驱动失败",
                """导入虚拟手柄驱动失败，请先安装虚拟手柄驱动，在此之前不能开启控制窗口。
                如已安装且重启程序后仍出现此消息，请到关于界面联系开发者。""",
                Qt.Orientation.Vertical,
                False,
                -1,
                InfoBarPosition.TOP,
                self
            ).show()
        
        self.ui.ToggleButton.setIcon(FluentIcon.PLAY)
        self.ui.ToggleButton.toggled.connect(self.start_control_widget)
        
    def start_control_widget(self):
        is_start = self.ui.ToggleButton.isChecked()
        if is_start:
            game_windows_hwnd = self.get_game_window_hwnd()
            self.game_window_hwnd = None
            
            if len(game_windows_hwnd) == 1:
                self.game_window_hwnd = game_windows_hwnd[0]
                #游戏窗口的xy位置和宽高
                left, top, right, bottom = win32gui.GetClientRect(self.game_window_hwnd)
                # 转换到屏幕坐标
                left_top = win32gui.ClientToScreen(self.game_window_hwnd, (left, top))
                game_x = left_top[0]
                game_y = left_top[1]
                game_width = right - left
                game_height = bottom - top
            else:
                game_x, game_y = 0, 0
                game_width = QApplication.primaryScreen().geometry().width()
                game_height = QApplication.primaryScreen().geometry().height()
                
                if len(game_windows_hwnd) < 1:
                    InfoBar.warning(
                            "未找到游戏进程",
                            "未找到微软模拟飞行2020的进程，十字将以屏幕为中心。\n若要十字以游戏窗口为中心，请确认游戏打开。\n若确定游戏已打开仍出现此提示，请联系开发者。",
                            Qt.Orientation.Vertical,
                            True,
                            2333,
                            InfoBarPosition.TOP,
                            self
                        ).show()
                elif len(game_windows_hwnd) > 1:
                    InfoBar.warning(
                            "发现游戏进程大于一个",
                            '找到微软模拟飞行2020进程大于一个，十字将以屏幕为中心；\n若要十字以游戏窗口为中心，请确认标题与"Microsoft Flight Simulator - x.xx.x.x"的进程只有一个。',
                            Qt.Orientation.Vertical,
                            True,
                            2333,
                            InfoBarPosition.TOP,
                            self
                        ).show()
            
            game_window_center_x = game_x + game_width / 2
            game_window_center_y = game_y + game_height / 2
            pos = QPoint(game_window_center_x, game_window_center_y)
            
            self.control_widget = ControlWidget(pos, self.game_window_hwnd)
            self.control_widget.show()
            self.ui.ToggleButton.setText("已开启，点击关闭")
            self.ui.ToggleButton.setIcon(FluentIcon.PAUSE)
        else:
            self.control_widget.close()
            self.ui.ToggleButton.setText("点击开启控制窗口")
            self.ui.ToggleButton.setIcon(FluentIcon.PLAY)
    
    def get_game_window_hwnd(self):
        game_windows_hwnd = []
        
        def enum_hwnd(hwnd, _):
            if not win32gui.IsWindowVisible(hwnd):
                return
            
            title = win32gui.GetWindowText(hwnd)
            if not title:
                return
            if title.startswith("Microsoft Flight Simulator - ") or title.startswith("Microsoft Flight Simulator 2024 - "):
                game_windows_hwnd.append(hwnd)
        
        win32gui.EnumWindows(enum_hwnd, None)
        
        return game_windows_hwnd


class ControlThread(QThread):
    running = False
    controlling = False
    control_max_length = 360
    
    def press_f1(self, event):
        self.gamepad.press_button(vgamepad.XUSB_BUTTON.XUSB_GAMEPAD_B)#按f1时按b键收油
        self.gamepad.update()

    def press_f2(self, event):
        self.gamepad.press_button(vgamepad.XUSB_BUTTON.XUSB_GAMEPAD_A)#按f2时按a键加油
        self.gamepad.update()

    def release_f1(self, event):
        self.gamepad.release_button(vgamepad.XUSB_BUTTON.XUSB_GAMEPAD_B)#抬起f1时抬起b键
        self.gamepad.update()

    def release_f2(self, event):
        self.gamepad.release_button(vgamepad.XUSB_BUTTON.XUSB_GAMEPAD_A)#抬起f1时抬起b键
        self.gamepad.update()

    def start_hook_keyboard(self):
        keyboard.on_press_key("f1", self.press_f1, suppress=True)
        keyboard.on_press_key("f2", self.press_f2, suppress=True)
        keyboard.on_release_key("f1", self.release_f1)
        keyboard.on_release_key("f2", self.release_f2)
    
    def __init__(self):
        super().__init__()
    
    def run(self):
        self.running = True
        self.control_max_length = cfg.get(cfg.control_window_gamepad_max_length)
        self.control_return_center = cfg.get(cfg.control_window_gamepad_return_center)
        self.gamepad = vgamepad.VX360Gamepad()
        
        if cfg.get(cfg.control_enabled_throttle):
            self.start_hook_keyboard()
        
        while self.running:
            while self.controlling:
                pos = QCursor.pos()#获取鼠标位置
                
                #鼠标位置减去中心位置
                x = pos.x() - self.center_x
                y = pos.y() - self.center_y
                #除模拟摇杆最大的长度
                float_x = x / self.control_max_length
                float_y =  - (y / self.control_max_length)
                #如果大于1或小于-1就设置为1或-1
                if float_x <= -1:
                    float_x = -1
                if float_x >= 1:
                    float_x = 1
                if float_y <= -1:
                    float_y = -1
                if float_y >= 1:
                    float_y = 1
                self.gamepad.left_joystick_float(float_x, float_y)#推动虚拟摇杆
                self.gamepad.update()#更新虚拟摇杆
                time.sleep(0.004)#休眠4ms(250hz)
            else:#摇杆回中
                if self.control_return_center:
                    self.gamepad.left_joystick_float(0, 0)#推动虚拟摇杆
                    self.gamepad.update()#更新虚拟摇杆
            time.sleep(0.042)
    
    def set_center_point(self, pos:QPoint):
        self.center_x = pos.x()
        self.center_y = pos.y()
    
    def set_controlling(self, flag:bool):
        self.controlling = flag
    
    def get_controlling(self) -> bool:
        return self.controlling

    def stop(self):
        keyboard.unhook_all()
        del self.gamepad
        self.controlling = False
        self.running = False


class ControlWidget(QWidget):
    
    def __init__(self, pos:QPoint, game_window_hwnd):
        super().__init__()

        # 窗口属性
        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnTopHint |
            Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        
        size = cfg.get(cfg.control_window_size)
        self.setFixedSize(size, size)
        self.move(pos.x() - (size // 2), pos.y() - (size // 2))
        self.widget_size = size
        
        self.game_window_hwnd = game_window_hwnd
        
        self.control_thread = ControlThread()
        self.control_thread.set_center_point(pos)
        self.control_thread.start()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        alpha = cfg.get(cfg.control_window_alpha)
        # 填充一个几乎透明的背景（关键）
        painter.fillRect(
            self.rect(),
            QColor(255, 255, 255, alpha)   # alpha = 1，而不是 0
        )
        
        self.pen_width = 2
        self.cross_length = 7
        self.cross_height = 2
        
        pen = QPen(QColor(cfg.get(cfg.control_window_color)), self.pen_width)
        painter.setPen(pen)
        
        if self.control_thread.get_controlling():
            # 画边框
            painter.drawRect(1, 1, self.widget_size - 2, self.widget_size - 2)
        painter.drawRect(self.widget_size // 2 - self.cross_length - 1,
                         self.widget_size // 2 - 1,
                         self.cross_length * 2 + 2,
                         self.cross_height
                         )#横线
        painter.drawRect(self.widget_size // 2 - 1,
                         self.widget_size // 2 - self.cross_length - 1,
                         self.cross_height,
                         self.cross_length * 2 + 2
                         )#竖线

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.control_thread.set_controlling(not self.control_thread.get_controlling())
            self.update()
            if self.game_window_hwnd:
                if not win32gui.IsWindow(self.game_window_hwnd):
                    return
                if not win32gui.IsWindowVisible(self.game_window_hwnd):
                    return
                if win32gui.IsIconic(self.game_window_hwnd):
                    return
                win32gui.SetForegroundWindow(self.game_window_hwnd)
    
    def closeEvent(self, event):
        self.control_thread.stop()
        self.control_thread.quit()
        event.accept()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    main_window = MainWindow()
    main_window.show()
    if vgamepad_error:
        ask_install_depend(main_window)
    sys.exit(app.exec())
