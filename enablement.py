import sys
from PyQt5.QtWidgets import QApplication, QMainWindow
from interface import Ui_MainWindow

if __name__ == "__main__":
    app = QApplication(sys.argv)  # 创建应用实例

    # 创建并设置主窗口
    main_window = QMainWindow()
    ui = Ui_MainWindow()
    ui.setupUi(main_window)

    main_window.show()  # 显示窗口
    sys.exit(app.exec_())  # 启动事件循环