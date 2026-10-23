# -*- coding: utf-8 -*-

from PyQt5 import QtCore, QtGui, QtWidgets
from PyQt5.QtGui import QPixmap, QFont, QImage
from PyQt5.QtCore import Qt
import os
import recognition as sheet
import cv2


class Ui_MainWindow:
    def __init__(self):
        self.ans = []
        self.checkState = []
        self.correctNum = 0
        self.score = 0
        self.NO = "Nan"
        self.course = "Nan"
        self.IDAnswer = []
        self.currentNumImg = None  # 存储当前学号图片
        self.currentCourseImg = None  # 存储当前科目图片
        self.currentAnsImg = None  # 存储当前答题卡图片

    def setupUi(self, MainWindow):
        MainWindow.setObjectName("MainWindow")
        # 增大主窗口尺寸
        MainWindow.resize(1200, 800)  # 宽度从1000增加到1200
        MainWindow.setStyleSheet("""
            QMainWindow {
                background-color: #f5f5f5;
            }
            QLabel {
                font: 12px 'Microsoft YaHei';
            }
            QTextEdit {
                background-color: white;
                border: 1px solid #ddd;
                border-radius: 4px;
                padding: 5px;
                font: 12px 'Microsoft YaHei';
            }
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 8px 16px;
                border-radius: 4px;
                font: bold 12px 'Microsoft YaHei';
            }
            QPushButton:hover {
                background-color: #45a049;
            }
            QGroupBox {
                font: bold 14px 'Microsoft YaHei';
                border: 1px solid #ddd;
                border-radius: 5px;
                margin-top: 10px;
                padding-top: 15px;
            }
        """)

        # 中央部件
        self.centralwidget = QtWidgets.QWidget(MainWindow)
        self.centralwidget.setObjectName("centralwidget")

        # 主布局
        self.mainLayout = QtWidgets.QHBoxLayout(self.centralwidget)

        # 左侧面板 - 增大比例
        self.leftPanel = QtWidgets.QWidget()
        self.leftLayout = QtWidgets.QVBoxLayout(self.leftPanel)

        # 学号信息组 - 移除最大高度限制
        self.numGroup = QtWidgets.QGroupBox("学号信息")
        self.numLayout = QtWidgets.QVBoxLayout(self.numGroup)

        # 学号图片标签 - 设置尺寸策略
        self.numImgLabel = QtWidgets.QLabel()
        self.numImgLabel.setAlignment(QtCore.Qt.AlignCenter)
        self.numImgLabel.setStyleSheet("background-color: white; border: 1px solid #ddd;")
        # 设置尺寸策略为Expanding以便扩展
        self.numImgLabel.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
        # 添加双击放大功能
        self.numImgLabel.mouseDoubleClickEvent = self.enlargeNumImage
        self.numLayout.addWidget(self.numImgLabel)

        # 学号显示
        self.numDisplay = QtWidgets.QLabel("学号: 未识别")
        self.numDisplay.setAlignment(QtCore.Qt.AlignCenter)
        self.numDisplay.setFont(QFont('Microsoft YaHei', 12, QFont.Bold))
        self.numLayout.addWidget(self.numDisplay)

        self.leftLayout.addWidget(self.numGroup)

        # 科目信息组 - 移除最大高度限制
        self.courseGroup = QtWidgets.QGroupBox("科目信息")
        self.courseLayout = QtWidgets.QVBoxLayout(self.courseGroup)

        # 科目图片标签 - 设置尺寸策略
        self.courseImgLabel = QtWidgets.QLabel()
        self.courseImgLabel.setAlignment(QtCore.Qt.AlignCenter)
        self.courseImgLabel.setStyleSheet("background-color: white; border: 1px solid #ddd;")
        # 设置尺寸策略为Expanding以便扩展
        self.courseImgLabel.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
        # 添加双击放大功能
        self.courseImgLabel.mouseDoubleClickEvent = self.enlargeCourseImage
        self.courseLayout.addWidget(self.courseImgLabel)

        # 科目显示
        self.courseDisplay = QtWidgets.QLabel("科目: 未识别")
        self.courseDisplay.setAlignment(QtCore.Qt.AlignCenter)
        self.courseDisplay.setFont(QFont('Microsoft YaHei', 12, QFont.Bold))
        self.courseLayout.addWidget(self.courseDisplay)

        self.leftLayout.addWidget(self.courseGroup)

        # 操作按钮组
        self.btnGroup = QtWidgets.QGroupBox("操作")
        self.btnLayout = QtWidgets.QVBoxLayout(self.btnGroup)

        # 扫描按钮
        self.scanBtn = QtWidgets.QPushButton("扫描答题卡")
        self.scanBtn.clicked.connect(self.selectImg)
        self.btnLayout.addWidget(self.scanBtn)

        # 导入答案按钮
        self.importBtn = QtWidgets.QPushButton("导入标准答案")
        self.importBtn.clicked.connect(self.readAns)
        self.btnLayout.addWidget(self.importBtn)

        # 检查按钮
        self.checkBtn = QtWidgets.QPushButton("检查答案")
        self.checkBtn.clicked.connect(self.check)
        self.btnLayout.addWidget(self.checkBtn)

        # 放大答题卡按钮
        self.enlargeAnsBtn = QtWidgets.QPushButton("放大答题卡")
        self.enlargeAnsBtn.clicked.connect(self.enlargeAnswerImage)
        self.btnLayout.addWidget(self.enlargeAnsBtn)

        self.leftLayout.addWidget(self.btnGroup)

        # 右侧面板
        self.rightPanel = QtWidgets.QWidget()
        self.rightLayout = QtWidgets.QVBoxLayout(self.rightPanel)

        # 答题卡图片组
        self.ansGroup = QtWidgets.QGroupBox("答题卡识别结果")
        self.ansLayout = QtWidgets.QVBoxLayout(self.ansGroup)

        # 答题图片标签 - 设置尺寸策略
        self.ansImgLabel = QtWidgets.QLabel()
        self.ansImgLabel.setAlignment(QtCore.Qt.AlignCenter)
        self.ansImgLabel.setStyleSheet("background-color: white; border: 1px solid #ddd;")
        self.ansImgLabel.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
        # 添加双击放大功能
        self.ansImgLabel.mouseDoubleClickEvent = self.enlargeAnswerImage
        self.ansLayout.addWidget(self.ansImgLabel)

        # 结果显示组
        self.resultGroup = QtWidgets.QGroupBox("检查结果")
        self.resultLayout = QtWidgets.QVBoxLayout(self.resultGroup)

        # 结果显示文本框
        self.textEdit = QtWidgets.QTextEdit()
        self.textEdit.setReadOnly(True)
        self.textEdit.setSizePolicy(QtWidgets.QSizePolicy.Expanding, QtWidgets.QSizePolicy.Expanding)
        self.resultLayout.addWidget(self.textEdit)

        # 添加到右侧布局，设置拉伸因子使两者各占50%
        self.rightLayout.addWidget(self.ansGroup, 1)
        self.rightLayout.addWidget(self.resultGroup, 1)

        # 调整布局比例：左侧面板比例从1增加到1.5，右侧面板比例从2减少到1.5
        self.mainLayout.addWidget(self.leftPanel, 1.5)  # 增加左侧宽度比例
        self.mainLayout.addWidget(self.rightPanel, 1.5)  # 右侧宽度比例相应调整

        MainWindow.setCentralWidget(self.centralwidget)

        # 状态栏
        self.statusbar = QtWidgets.QStatusBar(MainWindow)
        self.statusbar.setObjectName("statusbar")
        MainWindow.setStatusBar(self.statusbar)

        self.retranslateUi(MainWindow)
        QtCore.QMetaObject.connectSlotsByName(MainWindow)

    def retranslateUi(self, MainWindow):
        _translate = QtCore.QCoreApplication.translate
        MainWindow.setWindowTitle(_translate("MainWindow", "答题卡识别系统"))
        self.numGroup.setTitle(_translate("MainWindow", "学号信息"))
        self.courseGroup.setTitle(_translate("MainWindow", "科目信息"))
        self.btnGroup.setTitle(_translate("MainWindow", "操作"))
        self.ansGroup.setTitle(_translate("MainWindow", "答题卡识别结果"))
        self.resultGroup.setTitle(_translate("MainWindow", "检查结果"))

    def reset_state(self):
        """重置检查状态和计数器"""
        self.checkState = ['N' for _ in range(len(self.ans) + 1)]
        self.correctNum = 0
        self.score = 0

    def cv2_to_pixmap(self, cv_img):
        """将OpenCV图像转换为QPixmap"""
        # 转换颜色空间从BGR到RGB
        rgb_image = cv2.cvtColor(cv_img, cv2.COLOR_BGR2RGB)
        # 获取图像尺寸
        h, w, ch = rgb_image.shape
        # 计算每行的字节数
        bytes_per_line = ch * w
        # 创建QImage
        q_img = QImage(rgb_image.data, w, h, bytes_per_line, QImage.Format_RGB888)
        # 转换为QPixmap
        return QPixmap.fromImage(q_img)

    def selectImg(self):
        """选择并处理答题卡图片"""
        fileName, _ = QtWidgets.QFileDialog.getOpenFileName(
            None, "选取文件", os.getcwd(), "Image Files(*.jpg *.png)")

        if not fileName:
            return

        self.reset_state()
        try:
            # 调用识别模块处理图片
            (numImg, courseImg, ansImg), (NO, course, IDAnswer) = sheet.solve(fileName)

            # 存储原始图片用于后续放大
            self.currentNumImg = numImg.copy()
            self.currentCourseImg = courseImg.copy()
            self.currentAnsImg = ansImg.copy()

            # 设置学号区域 - 使用更高质量的缩放
            num_pixmap = self.cv2_to_pixmap(numImg)
            self.numImgLabel.setPixmap(
                num_pixmap.scaled(
                    self.numImgLabel.width() * 1.5,  # 放大1.5倍
                    self.numImgLabel.height() * 1.5,
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation
                )
            )
            self.NO = NO
            self.numDisplay.setText(f"学号: {NO}")

            # 设置科目区域 - 使用更高质量的缩放
            course_pixmap = self.cv2_to_pixmap(courseImg)
            self.courseImgLabel.setPixmap(
                course_pixmap.scaled(
                    self.courseImgLabel.width() * 1.5,  # 放大1.5倍
                    self.courseImgLabel.height() * 1.5,
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation
                )
            )
            self.course = course
            self.courseDisplay.setText(f"科目: {course}")

            # 设置答题卡区域 - 使用更高质量的缩放
            ans_pixmap = self.cv2_to_pixmap(ansImg)
            self.ansImgLabel.setPixmap(
                ans_pixmap.scaled(
                    self.ansImgLabel.width() * 1.2,  # 放大1.2倍
                    self.ansImgLabel.height() * 1.2,
                    Qt.KeepAspectRatio,
                    Qt.SmoothTransformation
                )
            )
            self.IDAnswer = IDAnswer

        except Exception as e:
            QtWidgets.QMessageBox.warning(None, "错误", f"处理图片时出错: {str(e)}")

    def readAns(self):
        """读取标准答案文件"""
        fileName, _ = QtWidgets.QFileDialog.getOpenFileName(
            None, "选取文件", os.getcwd(), "Text Files(*.txt)")

        if not fileName:
            return

        try:
            with open(fileName, 'r', encoding='utf-8') as f:
                self.ans = f.read().split()
            self.reset_state()
            QtWidgets.QMessageBox.information(None, "成功", f"已导入{len(self.ans)}道题的标准答案")
        except Exception as e:
            QtWidgets.QMessageBox.warning(None, "错误", f"读取答案文件时出错: {str(e)}")

    def check(self):
        """检查答案并显示结果"""
        if not self.IDAnswer or not self.ans:
            QtWidgets.QMessageBox.warning(None, "警告", "请先扫描答题卡并导入标准答案")
            return

        # 初始化检查状态
        self.checkState = ['N'] * (len(self.ans) + 1)  # 索引0不使用，从1开始

        # 检查答案
        for i, a in self.IDAnswer:
            if 0 < i <= len(self.ans):
                if a == self.ans[i - 1]:
                    self.checkState[i] = 'T'
                else:
                    self.checkState[i] = 'F'

        # 计算正确数和分数
        self.correctNum = self.checkState.count('T')
        self.score = self.correctNum  # 每题一分

        # 构建结果字符串
        result = [
            f"<h3>科目：{self.course}</h3>",
            f"<h3>学号：{self.NO}</h3>",
            f"<h3>正确率：{self.correctNum}/{len(self.ans)}</h3>",
            f"<h3>得分：{self.score}</h3>",
            "<h4>答题情况为（N表示没涂卡，T表示正确，F表示错误）：</h4>"
        ]

        # 添加每题答题情况
        for i in range(1, len(self.checkState)):
            color = "green" if self.checkState[i] == 'T' else "red" if self.checkState[i] == 'F' else "gray"
            result.append(f"<span style='color:{color}'>第{i}题: {self.checkState[i]}</span>")

        self.textEdit.setHtml("<br>".join(result))

    def enlargeNumImage(self, event):
        """放大显示学号图片"""
        if self.currentNumImg is not None:
            self.showEnlargedImage(self.currentNumImg, "学号识别结果")

    def enlargeCourseImage(self, event):
        """放大显示科目图片"""
        if self.currentCourseImg is not None:
            self.showEnlargedImage(self.currentCourseImg, "科目识别结果")

    def enlargeAnswerImage(self, event=None):
        """放大显示答题卡图片"""
        if self.currentAnsImg is not None:
            self.showEnlargedImage(self.currentAnsImg, "答题卡识别结果")

    def showEnlargedImage(self, cv_img, title):
        """显示放大后的图片"""
        # 创建新窗口
        self.enlargeWindow = QtWidgets.QDialog()
        self.enlargeWindow.setWindowTitle(title)
        self.enlargeWindow.setGeometry(100, 100, 800, 600)

        # 创建布局和标签
        layout = QtWidgets.QVBoxLayout(self.enlargeWindow)
        image_label = QtWidgets.QLabel()
        image_label.setAlignment(QtCore.Qt.AlignCenter)
        layout.addWidget(image_label)

        # 转换并显示图片
        pixmap = self.cv2_to_pixmap(cv_img)
        # 调整图片大小以适应窗口，但保持宽高比
        pixmap = pixmap.scaled(
            780,  # 窗口宽度减去边距
            580,  # 窗口高度减去边距
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation
        )
        image_label.setPixmap(pixmap)

        # 添加关闭按钮
        close_btn = QtWidgets.QPushButton("关闭")
        close_btn.clicked.connect(self.enlargeWindow.close)
        layout.addWidget(close_btn)

        self.enlargeWindow.exec_()