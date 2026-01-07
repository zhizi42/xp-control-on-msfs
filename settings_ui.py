import webbrowser

from PySide6.QtGui import QFont, QPixmap
from PySide6.QtWidgets import QVBoxLayout, QWidget
from qfluentwidgets import (CaptionLabel, ColorSettingCard, FluentIcon,
                            HyperlinkCard, ImageLabel, MessageBox,
                            MessageBoxBase, PrimaryPushSettingCard,
                            PushSettingCard, RangeSettingCard, ScrollArea,
                            SettingCardGroup, SwitchSettingCard)

import resources_rc
import utils
from config import cfg


class DonateMessageBox(MessageBoxBase):
    
    def __init__(self, parent=None):
        super().__init__(parent)
        
        img = ImageLabel(QPixmap(":/give_img.png"))
        img.scaledToHeight(300)
        self.viewLayout.addWidget(img)
        self.cancelButton.hide()
        self.buttonLayout.insertStretch(1)

class SettingInterface(ScrollArea):
    def __init__(self, parent=None):
        super().__init__(parent)
        
        self.setObjectName("settings")
        self.scroll_widget = QWidget()
        self.expand_layout = QVBoxLayout(self.scroll_widget)
        self.expand_layout.setSpacing(28)
        self.expand_layout.setContentsMargins(36, 36, 36, 36)
        self.setting_label = CaptionLabel("设置", self)
        font = QFont()
        font.setPointSize(32)
        self.setting_label.setFont(font)
        self.setting_label.move(36, 30)
        
        self.control_group = SettingCardGroup("控制界面", self.scroll_widget)
        self.enabled_throttle_card = SwitchSettingCard(
            FluentIcon.SPEED_MEDIUM,
            "开启F1F2控制油门",
            "开启后，按F1减小油门，按F2增加油门（绑定到手柄B键和A键",
            cfg.control_enabled_throttle,
            self.control_group
        )
        self.control_window_size = RangeSettingCard(
            cfg.control_window_size, 
            FluentIcon.FULL_SCREEN,
            "控制悬浮窗大小",
            "控制窗口的大小，单位像素",
            self.control_group
        )
        self.control_window_alpha = RangeSettingCard(
            cfg.control_window_alpha, 
            FluentIcon.TRANSPARENT,
            "控制悬浮窗透明度",
            "控制窗口的透明度，越小越透明",
            self.control_group
        )
        self.control_window_color = ColorSettingCard(
            cfg.control_window_color,
            FluentIcon.PALETTE,
            "选择悬浮窗颜色",
            "选择悬浮窗十字和方框的颜色",
            self.control_group,
            True
        )
        self.control_window_gamepad_max_length = RangeSettingCard(
            cfg.control_window_gamepad_max_length, 
            FluentIcon.UNIT,
            "鼠标模拟摇杆极限长度",
            "窗口中心到此项长度，为摇杆0%-100%，单位像素",
            self.control_group
        )
        self.control_window_gamepad_return_center = SwitchSettingCard(
            FluentIcon.MOVE,
            "鼠标取消控制时摇杆是否回中",
            "开启后，取消控制摇杆时，摇杆将自动回中；关闭则保持当前位置。",
            cfg.control_window_gamepad_return_center, 
            self.control_group
        )
        self.control_return_default = PushSettingCard(
            "恢复默认设置",
            FluentIcon.DELETE,
            "恢复默认设置",
            "点击恢复所有设置项为默认",
            self.control_group
        )
        self.control_install_depend = PushSettingCard(
            "安装",
            FluentIcon.DOWNLOAD,
            "手动安装虚拟手柄驱动",
            "点击安装以手动安装虚拟手柄驱动",
            self.control_group
        )
        
        self.control_group.addSettingCard(self.enabled_throttle_card)
        self.control_group.addSettingCard(self.control_window_size)
        self.control_group.addSettingCard(self.control_window_alpha)
        self.control_group.addSettingCard(self.control_window_color)
        self.control_group.addSettingCard(self.control_window_gamepad_max_length)
        self.control_group.addSettingCard(self.control_window_gamepad_return_center)
        self.control_group.addSettingCard(self.control_return_default)
        self.control_group.addSettingCard(self.control_install_depend)
        self.control_return_default.clicked.connect(self.on_return_default_clicked)
        self.control_install_depend.clicked.connect(utils.install_depend)
        
        self.about_group = SettingCardGroup("关于", self.scroll_widget)
        self.github_link_card = HyperlinkCard(
            "https://github.com/zhizi42/",
            "打开GitHub仓库",
            FluentIcon.GITHUB,
            "GitHub仓库（请star呀~）",
            "点击打开GitHub仓库（给个star好不好啊球球你啦球球你啦）",
            self.about_group
        )
        self.qq_group_link_card = HyperlinkCard(
            "https://qm.qq.com/q/BFK9RH7XRC",
            "加入",
            FluentIcon.CHAT,
            "加入QQ群",
            "加入作者的QQ交流群（供反馈和交流）",
            self.about_group
        )
        self.help_card = PrimaryPushSettingCard(
            "使用帮助",
            FluentIcon.HELP,
            "使用帮助",
            "点击按钮显示使用帮助",
            self.about_group
        )
        self.about_card = PrimaryPushSettingCard(
            "关于",
            FluentIcon.INFO,
            "关于",
            "关于本应用",
            self.about_group
        )
        self.donate_card = PrimaryPushSettingCard(
            "投喂",
            FluentIcon.HEART,
            "向开发者投喂",
            "向窝投喂巧克力(*/ω＼*)窝一定会认真继续开发的！",
            self.about_group
        )
        self.no_money_plan_card = PushSettingCard(
            "无钱计划",
            FluentIcon.INFO,
            "无钱计划",
            "本应用承诺 免费使用 且 无收费附加功能",
            self.about_group
        )
        
        self.about_group.addSettingCard(self.github_link_card)
        self.about_group.addSettingCard(self.qq_group_link_card)
        self.about_group.addSettingCard(self.help_card)
        self.about_group.addSettingCard(self.about_card)
        self.about_group.addSettingCard(self.donate_card)
        self.about_group.addSettingCard(self.no_money_plan_card)
        self.help_card.clicked.connect(self.on_help_clicked)
        self.about_card.clicked.connect(self.on_about_clicked)
        self.donate_card.clicked.connect(self.on_donate_clicked)
        
        self.no_money_plan_card.clicked.connect(self.on_no_money_clicked)
        
        self.expand_layout.addWidget(self.setting_label)
        self.expand_layout.addWidget(self.control_group)
        self.expand_layout.addWidget(self.about_group)
        self.expand_layout.addStretch(1)
        
        self.setWidget(self.scroll_widget)
        self.setWidgetResizable(True)
    
    def on_help_clicked(self):
        msg_box = MessageBox(
            "使用帮助",
            """使用帮助：
            操作方式与X-Plane类似，
            在主界面点击开启悬浮窗，点击十字悬浮窗，出现方框，此时移动鼠标相当于移动摇杆。
            再次点击悬浮窗，方框消失，取消模拟摇杆。
            改动任何设置项后需要重新开启悬浮窗才能生效哦~""",
            self
        )
        msg_box.cancelButton.hide()
        msg_box.buttonLayout.insertStretch(1)
        msg_box.exec()
    
    def on_about_clicked(self):
        msg_box = MessageBox(
            "关于 X-Plane鼠标控制插件 for 微软模拟飞行2020/2024",
            """X-Plane鼠标控制插件 for 微软模拟飞行2020/2024 v1.0 beta， By AI丿质子
            本应用使用GPLv3在GitHub开源，欢迎star和PR，有问题可进群交流或提issue""",
            self
        )
        msg_box.cancelButton.hide()
        msg_box.buttonLayout.insertStretch(1)
        msg_box.exec()
    
    def on_donate_clicked(self):
        msg_box = DonateMessageBox(self)
        msg_box.exec()
    
    def on_no_money_clicked(self):
        msg_box = MessageBox(
            "关于无钱计划",
            """关于 无钱计划：
            本应用承诺免费使用且无收费附加功能""",
            self
        )
        msg_box.cancelButton.setText("打开无钱计划链接")
        if not msg_box.exec():
            webbrowser.open("https://github.com/NoMoneyPlan")
    
    def on_return_default_clicked(self):
        cfg.set(cfg.control_enabled_throttle, True)
        cfg.set(cfg.control_window_size, 120)
        cfg.set(cfg.control_window_alpha, 1)
        cfg.set(cfg.control_window_color, "#FFFFFFFF")
        cfg.set(cfg.control_window_gamepad_max_length, 360)