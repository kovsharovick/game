import os
import re

from MainWindowUI import Ui_MainWindow as MainWindowUI, Style
from Game import *

from PyQt5 import QtSvg
from PyQt5.QtGui import QMouseEvent, QPainter, QStandardItemModel, QColor, QCursor, QPixmap, QGuiApplication
from PyQt5.QtWidgets import QMainWindow, QItemDelegate, QStyleOptionViewItem, QDialog, QVBoxLayout, QLabel, QPushButton, \
    QLineEdit, QWidget, QScrollArea, QMessageBox
from PyQt5.QtCore import QModelIndex, QRectF, Qt, QTimer


class MainWindow(QMainWindow, MainWindowUI):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._game = None
        self.setupUi(self, Style.WHITE)
        self.current_color = CellColor.NOT_COLOR
        self.last_item = None
        self.selected = []
        self.select_bonus = None
        self.level = 1
        self.score = 1
        self.bonus_counter = True
        self.style = Style.WHITE
        self.difficult = GameDifficult.NOT_SELECT
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.bonus = False
        self.standard_size = QGuiApplication.primaryScreen().size()
        self.cursor_bonus = QCursor(QPixmap("images/bonus.svg").scaled(
            max(min(self.standard_size.width(), self.standard_size.height()) // 64, 32),
            max(min(self.standard_size.width(), self.standard_size.height()) // 64, 32),
            Qt.KeepAspectRatio,
            Qt.SmoothTransformation))
        self.player = None
        self.rules_text = ("Ваша цель - помочь персонажу опуститься к своей цели.\n"
                           "Персонаж находится над своей целью и опускается вниз, когда рузрушаются ячейки под ним.\n"
                           "Чтобы разрушить ячейку, соедините линией не менее 4 ячеек одного цвета.\n"
                           "Линия может быть ломанной. На каждом уровне есть бонус в виде меча - он позволяет\n"
                           "разрушить любую выбранную вами ячейку. Игра идет на время.\n"
                           "Если время закончится - вы проиграете. За каждую разрушенную ячейку вы получаете 10 очков.\n"
                           "Каждые 1000 очков добавляют 60 секунд к таймеру.\n"
                           "По ходу игры будут появлятся новшества:\n\n"
                           "Второй уровень: \n"
                           "Появляются каменные блоки, которые мешают падению ячеек.\n"
                           "Чтобы разрушить блок, нужно дважды разрушить соседнюю ячейку любого цвета (не мечом).\n"
                           "Угловые ячейки не считаются соседними.\n\n"
                           "Третий уровень: \n"
                           "Появляются сердца, которые принимают цвет выделенных до или после них ячеек.\n"
                           "Сердце может соединять только ячейки одного цвета\n\n"
                           "Четвертый уровень: \n"
                           "Появляются часовые блоки, которые будут прибавлять вам 15 секунд, \n"
                           "при разрушении соседней ячейки любого цвета.\n\n"
                           "Пятый уровень: \n"
                           "Появляются бомбы, которые разрушают вокруг себя все ячейки в радиусе одной клетки.\n"
                           "Бомбы не разшрушают каменные блоки, но разрушают сердца, время и другие бомбы. \n"
                           "Часовые блоки в этом случае прибавят вам по 15 секунд, а другие бомбы также взорвутся.\n\n"
                           "Шестой уровень: \n"
                           "Появляются двойные ячейки. Они имеют более темный цвет и \n"
                           "разрушаются только при выделении дважды в одной комбинации.\n\n"
                           "Удачи!\n")
        self.remaining_time = 0
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.on_timer_timeout)

        images_dir = os.path.join(os.path.dirname(__file__), 'images')
        self._images = {
            os.path.splitext(f)[0]: QtSvg.QSvgRenderer(os.path.join(images_dir, f))
            for f in os.listdir(images_dir)
        }

        self.hide()
        self.starting()
        if self._game is None:
            self.close()


        class MyDelegate(QItemDelegate):
            def __init__(self, parent=None):
                super().__init__(parent)

            def paint(self, painter: QPainter, option: QStyleOptionViewItem, idx: QModelIndex):
                painter.save()
                self.parent().on_item_paint(idx, painter, option)
                painter.restore()

        self.gameFieldTableView.setItemDelegate(MyDelegate(self))

        def new_mouse_press_event(e: QMouseEvent) -> None:
            idx = self.gameFieldTableView.indexAt(e.pos())
            self.on_item_clicked(idx, e)

        def new_mouse_move_event(e: QMouseEvent) -> None:
            self.mouseMoveEvent(e)

        def new_mouse_release_event(e: QMouseEvent) -> None:
            self.mouseReleaseEvent(e)

        self.gameFieldTableView.mousePressEvent = new_mouse_press_event
        self.gameFieldTableView.mouseMoveEvent = new_mouse_move_event
        self.gameFieldTableView.mouseReleaseEvent = new_mouse_release_event

        self.PauseButton.clicked.connect(self.pause)
        self.bonusButton.clicked.connect(self.bonus_cursor)

    def bonus_cursor(self) -> None:
        if self.bonus_counter:
            if self.bonus and self.cursor_bonus:
                self.setCursor(Qt.ArrowCursor)
            else:
                if self.cursor_bonus:
                    self.setCursor(self.cursor_bonus)
            self.bonus = not self.bonus
        else:
            pass

    def set_remaining_time(self, seconds: int) -> None:
        self.remaining_time = seconds
        self.timeLcdNumber.display(seconds)

    def set_score(self, score: int) -> None:
        if score // 1000 == self.score:
            self.score += 1
            self.remaining_time += 60
        self.scoreLcdNumber.display(score)

    def on_timer_timeout(self) -> None:
        self.remaining_time -= 1
        self.timeLcdNumber.display(self.remaining_time)

        if self.remaining_time <= 0:
            self.timer.stop()
            self.show_game_over_message()

    def show_game_over_message(self) -> None:
        self.hide()

        if not hasattr(self, 'window_game_over'):
            self.window_game_over = QDialog(self)
            self.window_game_over.setWindowTitle("Поражение!")
            self.window_game_over.resize(400, 300)

            self.game_over_message = QLabel(f"Мне жаль, {self.player}. Вы проиграли... Ваше время истекло(")
            self.again_button = QPushButton("Попробовать заново")
            self.rules_after_button = QPushButton("Правила игры")
            self.in_menu_over_button = QPushButton("Главное меню")
            self.change_style_game_over_button = QPushButton("Поменять тему")
            self.finish_game_over_button = QPushButton("Выйти из игры")


            layout = QVBoxLayout()
            layout.addWidget(self.game_over_message)
            layout.addWidget(self.again_button)
            layout.addWidget(self.in_menu_over_button)
            layout.addWidget(self.rules_after_button)
            layout.addWidget(self.change_style_game_over_button)
            layout.addWidget(self.finish_game_over_button)

            self.window_game_over.setLayout(layout)

            self.rules_after_button.clicked.connect(lambda : self.dialog_rules(self.window_game_over))
            self.again_button.clicked.connect(lambda : self.play_again_next_last(self.window_game_over))
            self.in_menu_over_button.clicked.connect(lambda : self.in_menu(self.window_game_over))
            self.finish_game_over_button.clicked.connect(lambda: self.closeEvent(exit()))
            self.change_style_game_over_button.clicked.connect(lambda : self.change_style(self.window_game_over))

        self.window_game_over.exec_()

    def play_again_next_last(self, parent) -> None:
        parent.hide()
        self.reset_game()

    def reset_game(self) -> None:
        self.score = 1
        self.bonusButton.setText("Использовать бонус")
        self.bonus_counter = True
        self._game = Game(self.difficult, self.level)
        self.set_remaining_time(self._game.time)
        self.timeLcdNumber.display(self._game.time)
        self.remaining_time = self._game.time
        self.game_resize(self._game)
        self.show()
        self.set_score(0)
        self.timer.start(1000)

    def starting(self) -> None:
        if not hasattr(self, 'window_menu') or self.level > 1:
            self.window_menu = QDialog(self)
            self.window_menu.setWindowTitle("Начало игры!")
            self.window_menu.resize(400, 400)

            self.inputing_label = QLabel()
            self.save_name_button = QPushButton()
            self.diff_label = QLabel()
            self.change_diff_button = QPushButton("Выбрать сложность")
            self.rules_button = QPushButton("Правила игры")
            self.menu_style_button = QPushButton("Поменять тему")
            self.finish_button = QPushButton("Выйти из игры")
            self.about_button = QPushButton("О разработчике")
            self.edit = QLineEdit()

            layout = QVBoxLayout()
            layout.addWidget(self.inputing_label)
            layout.addWidget(self.edit)
            layout.addWidget(self.save_name_button)
            layout.addWidget(self.diff_label)
            layout.addWidget(self.change_diff_button)
            layout.addWidget(self.rules_button)
            if self.level > 1:
                self.start_button = QPushButton("Начать новую игру")
                layout.addWidget(self.start_button)
                self.continue_game_button = QPushButton("Продолжить игру")
                layout.addWidget(self.continue_game_button)
                self.continue_game_button.clicked.connect(lambda : self.play_again_next_last(self.window_menu))
            else:
                self.start_button = QPushButton("Начать игру")
                layout.addWidget(self.start_button)
            layout.addWidget(self.menu_style_button)
            layout.addWidget(self.finish_button)
            layout.addWidget(self.about_button)

            self.window_menu.setLayout(layout)

            self.save_name_button.clicked.connect(self.save_name)
            self.change_diff_button.clicked.connect(self.change_diff)
            self.rules_button.clicked.connect(lambda : self.dialog_rules(self.window_menu))
            self.start_button.clicked.connect(self.start_game)
            self.finish_button.clicked.connect(lambda : self.closeEvent(exit()))
            self.about_button.clicked.connect(self.dialog_author)
            self.menu_style_button.clicked.connect(lambda : self.change_style(self.window_menu))

        if self.player is None:
            self.inputing_label.setText("По умолчанию вы Замай. Введите свое имя:")
            self.save_name_button.setText("Сохранить")
        else:
            self.inputing_label.setText(f"Ваше имя: {self.player}")
            self.save_name_button.setText("Изменить")

        if self.difficult == GameDifficult.NOT_SELECT:
            self.diff_label.setText("По умолчанию стоит средняя сложность прохождения.")
        elif self.difficult == GameDifficult.LIGHT:
            self.diff_label.setText("Вы выбрали легкую сложность игры")
        elif self.difficult == GameDifficult.MIDDLE:
            self.diff_label.setText("Вы выбрали среднюю сложность игры")
        else:
            self.diff_label.setText("Вы выбрали максимальную сложность игры")
        if self.edit.isVisible():
            self.edit.clear()

        self.window_menu.exec_()

    def start_game(self) -> None:
        self.level = 1
        self.set_score(0)
        self._game = Game(self.difficult, self.level)
        self.bonus_counter = True
        if self.player is None:
            self.player = "Замай"
        self.window_menu.hide()
        self.timeLcdNumber.display(self._game.time)
        self.remaining_time = self._game.time
        self.game_resize(self._game)
        self.show()
        self.timer.start(1000)

    def save_name(self) -> None:
        regex = "^[a-zA-Zа-яА-ЯёЁ]|[0-9]+$"
        pattern = re.compile(regex)
        if len(self.edit.text()) != 0:
            if pattern.search(self.edit.text()) is not None:
                self.player = self.edit.text()
                self.starting()
                return
        if not hasattr(self, 'error_name_window'):
            self.error_name_window = QDialog(self.window_menu)
            self.error_name_window.setWindowTitle("Допустимые имена")
            self.text_error = QLabel("Имя не должно содержать пробелов и не может быть пустым!!!")
            layout = QVBoxLayout()
            layout.addWidget(self.text_error)
            self.error_name_window.setLayout(layout)
        self.error_name_window.exec_()

    def dialog_rules(self, parent) -> None:
        self.window_help = QDialog(parent)
        self.window_help.setWindowTitle("Правила игры")
        self.window_help.resize(700, 400)
        self.scroll = QScrollArea()
        self.content = QWidget()
        self.content.setObjectName("rules")
        self.rules = QLabel(self.rules_text)
        self.rules.setWordWrap(True)
        layout = QVBoxLayout(self.content)
        layout.addWidget(self.rules)
        self.scroll.setWidget(self.content)
        self.scroll.setWidgetResizable(True)
        self.main_layout = QVBoxLayout(self.window_help)
        self.main_layout.addWidget(self.scroll)
        self.window_help.setLayout(layout)
        self.window_help.exec_()
        self.update()

    def dialog_author(self) -> None:
        self.window_about = QDialog(self.window_menu)
        self.window_about.setWindowTitle("О разработчике")
        text_about = QLabel(
                "Есиков Владимир Романович - студент 2го курса ВГУ ФКН ИСИТ.\nСвязь с разработчиком:")
        vk_link = QLabel()
        vk_link.setText(
                '<a href="https://vk.com/vovvodya">Перейти в VK</a>')
        vk_link.setOpenExternalLinks(True)
        layout = QVBoxLayout()
        layout.addWidget(text_about)
        layout.addWidget(vk_link)
        self.window_about.setLayout(layout)
        self.window_about.exec_()

    def change_style(self, parent) -> None:
        if not hasattr(self, 'style_window'):
            self.style_window = QDialog(parent)
            self.style_window.setWindowTitle("Выбор темы")
            layout = QVBoxLayout()
            self.white = QPushButton("Светлая")
            self.white.clicked.connect(lambda : self.change_style_and_close(self.style_window, Style.WHITE))
            self.dark = QPushButton("Темная")
            self.dark.clicked.connect(lambda : self.change_style_and_close(self.style_window, Style.BLACK))
            self.zamay = QPushButton("Замай")
            self.zamay.clicked.connect(lambda : self.change_style_and_close(self.style_window, Style.ZAMAY))
            layout.addWidget(self.white)
            layout.addWidget(self.dark)
            layout.addWidget(self.zamay)
            self.style_window.setLayout(layout)
        self.style_window.exec_()

    def change_style_and_close(self, window, style: Style) -> None:
        self.apply_style(style)
        self.style = style
        window.hide()
        self.update()

    def change_diff(self) -> None:
        if not hasattr(self, 'diff_window'):
            self.diff_window = QDialog(self.window_menu)
            self.diff_window.setWindowTitle("Выбор сложности")
            layout = QVBoxLayout()
            self.light = QPushButton("Легкая")
            self.light.clicked.connect(lambda : self.change_diff_and_close(GameDifficult.LIGHT))
            self.middle = QPushButton("Средняя")
            self.middle.clicked.connect(lambda : self.change_diff_and_close(GameDifficult.MIDDLE))
            self.hard = QPushButton("Максимальная")
            self.hard.clicked.connect(lambda : self.change_diff_and_close(GameDifficult.HARD))
            layout.addWidget(self.light)
            layout.addWidget(self.middle)
            layout.addWidget(self.hard)
            self.diff_window.setLayout(layout)
        self.diff_window.exec_()

    def change_diff_and_close(self, diff: GameDifficult) -> None:
        self.difficult = diff
        self.diff_window.hide()
        self.starting()

    def game_resize(self, game: Game) -> None:
        model = QStandardItemModel(game.row_count, game.col_count)
        self.gameFieldTableView.setModel(model)
        self.gameFieldTableView.update()
        self.update_view()

    def show_victory_window(self) -> None:
        self.timer.stop()
        self.hide()
        self.level += 1
        self.bonus_counter = True

        if not hasattr(self, 'window_victory'):
            self.window_victory = QDialog(self)
            self.window_victory.setWindowTitle("Победа!")
            self.window_victory.resize(400, 300)

            self.victory_message = QLabel()
            self.next_level_button = QPushButton("Следующий уровень")
            self.in_menu_victory_button = QPushButton("Главное меню")
            self.change_style_victory_button = QPushButton("Поменять тему")
            self.rules_before_button = QPushButton("Правила игры")
            self.finish_victory_button = QPushButton("Выйти из игры")

            layout = QVBoxLayout()
            layout.addWidget(self.victory_message)
            layout.addWidget(self.rules_before_button)
            layout.addWidget(self.next_level_button)
            layout.addWidget(self.in_menu_victory_button)
            layout.addWidget(self.change_style_victory_button)
            layout.addWidget(self.finish_victory_button)

            self.window_victory.setLayout(layout)

            self.rules_before_button.clicked.connect(lambda : self.dialog_rules(self.window_victory))
            self.change_style_victory_button.clicked.connect(lambda: self.change_style(self.window_victory))
            self.next_level_button.clicked.connect(lambda : self.play_again_next_last(self.window_victory))
            self.finish_victory_button.clicked.connect(lambda: self.closeEvent(exit()))
            self.in_menu_victory_button.clicked.connect(lambda : self.in_menu(self.window_victory))
        self.victory_message.setText(f"Поздравляем, {self.player}! Вы выиграли!\nВы итоговый счет: {self._game.score}")
        self.window_victory.exec_()

    def close_game(self) -> None:
        self.close()

    def update_view(self) -> None:
        self.gameFieldTableView.viewport().update()

    def continue_game(self) -> None:
        self.window_pause.hide()
        self.show()
        self.timer.start(1000)

    def pause(self) -> None:
        self.timer.stop()
        self.hide()

        if not hasattr(self, 'window_pause'):

            self.window_pause = QDialog(self)
            self.window_pause.setWindowTitle("Пауза!")
            self.window_pause.resize(400, 300)

            self.continue_button = QPushButton("Продолжить игру")
            self.rules_pause_button = QPushButton("Правила игры")
            self.in_menu_pause_button = QPushButton("Главное меню")
            self.change_style_pause_button = QPushButton("Поменять тему")
            self.finish_pause_button = QPushButton("Выйти из игры")
            self.label_count = QLabel()

            layout = QVBoxLayout()
            layout.addWidget(self.label_count)
            layout.addWidget(self.rules_pause_button)
            layout.addWidget(self.continue_button)
            layout.addWidget(self.change_style_pause_button)
            layout.addWidget(self.in_menu_pause_button)
            layout.addWidget(self.finish_pause_button)

            self.window_pause.setLayout(layout)

            self.rules_pause_button.clicked.connect(lambda : self.dialog_rules(self.window_pause))
            self.continue_button.clicked.connect(self.continue_game)
            self.finish_pause_button.clicked.connect(lambda: self.closeEvent(exit()))
            self.in_menu_pause_button.clicked.connect(lambda : self.in_menu(self.window_pause))
            self.change_style_pause_button.clicked.connect(lambda : self.change_style(self.window_pause))

        self.label_count.setText(f"Набрано очков: {self._game.score}\nОсталось времени: {self.remaining_time}")
        self.window_pause.exec_()

    def in_menu(self, parent) -> None:
        parent.hide()
        self.score = 1
        self.starting()

    def on_item_paint(self, e: QModelIndex, painter: QPainter, option: QStyleOptionViewItem) -> None:
        item = self._game[e.column(), e.row()]
        if item.state == CellState.MAN:
            if self.style == Style.ZAMAY:
                img = self._images['man']
            else:
                img = self._images['knight']

            painter.fillRect(option.rect, QColor(255, 255, 255))
        elif item.state == CellState.WOMAN:
            img = self._images['finish']
        elif item.state == CellState.BOMB:
            img = self._images['bomb']
        elif item.state == CellState.BLOCK:
            img = self._images['block']
        elif item.state == CellState.TIME:
            img = self._images['time']
            painter.fillRect(option.rect, QColor(200, 200, 255))
        elif item.state == CellState.HEART:
            if item.select:
                if self.current_color == CellColor.RED:
                    painter.fillRect(option.rect, QColor(100, 0, 0))
                elif self.current_color == CellColor.GREEN:
                    painter.fillRect(option.rect, QColor(0, 100, 0))
                elif self.current_color == CellColor.BLUE:
                    painter.fillRect(option.rect, QColor(0, 0, 100))
                elif self.current_color == CellColor.YELLOW:
                    painter.fillRect(option.rect, QColor(70, 70, 0))
                elif self.current_color == CellColor.PINK:
                    painter.fillRect(option.rect, QColor(70, 40, 50))
                else:
                    painter.fillRect(option.rect, QColor(0, 0, 0))
            else:
                painter.fillRect(option.rect, QColor(0, 0, 0))
            img = self._images['heart']
        elif item.select:
            if item.color == CellColor.RED:
                painter.fillRect(option.rect, QColor(100, 0, 0))
                return
            elif item.color == CellColor.GREEN:
                painter.fillRect(option.rect, QColor(0, 100, 0))
                return
            elif item.color == CellColor.BLUE:
                painter.fillRect(option.rect, QColor(0, 0, 100))
                return
            elif item.color == CellColor.YELLOW:
                painter.fillRect(option.rect, QColor(70, 70, 0))
                return
            elif item.color == CellColor.PINK:
                painter.fillRect(option.rect, QColor(70, 40, 50))
                return
        elif item.state == CellState.DOUBLE:
            if item.color == CellColor.RED:
                painter.fillRect(option.rect, QColor(200, 0, 0))
                return
            elif item.color == CellColor.GREEN:
                painter.fillRect(option.rect, QColor(0, 200, 0))
                return
            elif item.color == CellColor.BLUE:
                painter.fillRect(option.rect, QColor(0, 0, 200))
                return
            elif item.color == CellColor.YELLOW:
                painter.fillRect(option.rect, QColor(150, 150, 0))
                return
            elif item.color == CellColor.PINK:
                painter.fillRect(option.rect, QColor(150, 90, 100))
                return
        elif item.state == CellState.SIMPLE:
            if item.color == CellColor.RED:
                painter.fillRect(option.rect, QColor(255, 0, 0))
                return
            elif item.color == CellColor.GREEN:
                painter.fillRect(option.rect, QColor(0, 255, 0))
                return
            elif item.color == CellColor.BLUE:
                painter.fillRect(option.rect, QColor(0, 0, 255))
                return
            elif item.color == CellColor.YELLOW:
                painter.fillRect(option.rect, QColor(255, 255, 0))
                return
            elif item.color == CellColor.PINK:
                painter.fillRect(option.rect, QColor(255, 190, 200))
                return
        else:
            img = self._images['break']
        img.render(painter, QRectF(option.rect))

    def on_item_clicked(self, e: QModelIndex, me: QMouseEvent = None) -> None:
        item = self._game[e.column(), e.row()]
        if self.bonus and self.select_bonus is None:
            pos = me.pos()
            index = self.gameFieldTableView.indexAt(pos)
            if index.isValid() and self._game[index.column(), index.row()].state in [CellState.SIMPLE, CellState.DOUBLE]:
                self.select_bonus = index
                self._game[index.column(), index.row()].set_select(True)
            else:
                return
        elif self.last_item is None:
            self.last_item = e
        else:
            return
        if me.button() == Qt.LeftButton:
            if item.state in [CellState.SIMPLE, CellState.DOUBLE, CellState.HEART]:
                self.selected.append([e.column(), e.row()])
                item.set_select(True)
                if item.color != CellColor.EVERY:
                    self.current_color = item.color
                self.update_view()
            else:
                pass

    def mouseMoveEvent(self, me: QMouseEvent) -> None:
        if self.bonus:
            pos = me.pos()
            index = self.gameFieldTableView.indexAt(pos)
            if index.isValid():
                item = self._game[index.column(), index.row()]
                if item.state in [CellState.SIMPLE, CellState.DOUBLE]:
                    if self.select_bonus.row() != index.row() or self.select_bonus.column() != index.column():
                        self._game[self.select_bonus.column(), self.select_bonus.row()].set_select(False)
                        item.set_select(True)
                        self.select_bonus = index
                self.update_view()
        elif me.buttons() & Qt.LeftButton:
            pos = me.pos()
            index = self.gameFieldTableView.indexAt(pos)

            if index.isValid():
                item = self._game[index.column(), index.row()]
                if item.state in [CellState.SIMPLE, CellState.DOUBLE, CellState.HEART] or item.select:
                    if item.color in [self.current_color, CellColor.EVERY] or self.current_color == CellColor.NOT_COLOR:
                        if (self.last_item.row() != index.row() or self.last_item.column() != index.column()
                                or self.last_item is None):
                            if not ((self.last_item.row() == index.row() and (
                                        self.last_item.column() == index.column() + 1 or self.last_item.column() == index.column() - 1))
                                    or (self.last_item.column() == index.column()) and (
                                            self.last_item.row() == index.row() + 1 or self.last_item.row() == index.row() - 1)):
                                pass
                            else:
                                if item.select:
                                    idx = self.selected.index([index.column(), index.row()])
                                    for i in range(idx + 1, len(self.selected)):
                                        self._game[*self.selected[i]].set_select(False)
                                    self.selected = self.selected[:idx + 1]
                                else:
                                    self.selected.append([index.column(), index.row()])
                                    item.set_select(True)
                                self.last_item = index
                            if item.color != CellColor.EVERY:
                                self.current_color = item.color
                    self.update_view()
                else:
                    pass

    def mouseReleaseEvent(self, me: QMouseEvent) -> None:
        index = self.gameFieldTableView.indexAt(me.pos())
        if self.bonus:
            if self.select_bonus is not None:
                self._game[self.select_bonus.column(), self.select_bonus.row()].set_select(False)
                self._game.bonus_dell_cell(self.select_bonus.column(), self.select_bonus.row())
                self.select_bonus = None
                self.bonus_counter = False
                self.bonus = False
                self.setCursor(Qt.ArrowCursor)
                self.bonusButton.setText("Бонусов нет")
            else:
                return
        elif index.isValid():
            for i in range(0, len(self.selected)):
                self._game[self.selected[i][0], self.selected[i][1]].set_select(False)
            if len(self.selected) >= 3:
                self.selected.sort()
                self._game.del_cell(self.selected)
        self.last_item = None
        self.selected.clear()
        self.current_color = CellColor.NOT_COLOR
        self.remaining_time += self._game.add_time
        self.set_score(self._game.score)
        self._game.add_time = 0
        if self._game.check_win():
            self.show_victory_window()
        self.update_view()

    def closeEvent(self, event) -> None:
        if self._game is None:
            for dialog in self.findChildren(QDialog):
                dialog.close()
                dialog.deleteLater()
            self.close()
            return

        reply = QMessageBox.question(
            self, 'Подтверждение',
            'Вы уверены, что хотите выйти?',
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        if reply == QMessageBox.Yes:
            event.accept()
        else:
            event.ignore()

