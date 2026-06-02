import copy
import random as rnd
from enum import Enum


class GameState(Enum):
    PLAYING = 0
    WIN = 1
    FAIL = 2
    STOP = 3


class GameDifficult(Enum):
    NOT_SELECT = 0
    LIGHT = 1
    MIDDLE = 2
    HARD = 3


class CellState(Enum):
    SIMPLE = 0
    SELECT = 1
    BLOCK = 2
    BREAK = 3
    HEART = 4
    BOMB = 5
    DOUBLE = 6
    MAN = 8
    WOMAN = 9
    TIME = 10


class CellColor(Enum):
    RED = 0
    GREEN = 1
    BLUE = 2
    YELLOW = 3
    PINK = 4
    EVERY = 5
    NOT_COLOR = 6

class GameCell:
    def __init__(self, color: CellColor = CellColor.NOT_COLOR, around: int = 1, state: CellState = CellState.SIMPLE):
        self._color = color
        self._around = around
        self._state = state
        self._select = False

    @property
    def simple(self) -> bool:
        return self._state == CellState.SIMPLE

    @property
    def around(self) -> int:
        return self._around

    def set_around(self, around: int) -> None:
        self._around = around

    @property
    def state(self) -> CellState:
        return self._state

    def set_state(self, state: CellState) -> None:
        self._state = state

    @property
    def color(self) -> CellColor:
        return self._color

    def set_color(self, color: CellColor):
        self._color = color

    @property
    def select(self) -> bool:
        return self._select

    def set_select(self, select: bool) -> None:
        self._select = select


class Game:
    def __init__(self, difficult: GameDifficult, level: int = 1):
        self.state = GameState.PLAYING
        self._board = []
        self.break_count = 0
        self.add_time = 0
        self.current_color = CellColor.NOT_COLOR
        self.block_count = 0
        self.heart_count = 0
        self.time_count = 0
        self.bomb_count = 0
        self.double_count = 0
        self.score = 0
        if level == 1:
            self.row_count = 10
            self.col_count = 10
            self.color_count = 3
        elif level == 2: # block
            self.row_count = 15
            self.col_count = 10
            self.color_count = 3
            self.block_count = rnd.randint(1, int(self.row_count/5))
        elif level == 3: # heart
            self.row_count = 10
            self.col_count = 10
            self.color_count = 3
            self.heart_count = rnd.randint(1, int(self.row_count / 3))
            self.block_count = rnd.randint(1, int(self.row_count / 5))
        elif level == 4: # time
            self.row_count = 10
            self.col_count = 4
            self.color_count = 3
            self.time_count = rnd.randint(1, int(self.row_count / 2))
            self.heart_count = rnd.randint(0, int(self.row_count / 5))
            self.block_count = rnd.randint(0, int(self.row_count / 10))
        elif level == 5: # bomb
            self.row_count = 10
            self.col_count = 10
            self.color_count = 4
            self.bomb_count = rnd.randint(2, int(self.row_count / 5))
            self.time_count = rnd.randint(1, int(self.row_count / 5))
            self.heart_count = rnd.randint(0, int(self.row_count / 5))
            self.block_count = rnd.randint(0, int(self.row_count / 5))
        elif level == 6: # double
            self.row_count = 15
            self.col_count = 15
            self.color_count = 4
            self.double_count = rnd.randint(2, int(self.row_count / 2))
            self.bomb_count = rnd.randint(0, int(self.row_count / 5))
            self.time_count = rnd.randint(1, int(self.row_count / 5))
            self.heart_count = rnd.randint(0, int(self.row_count / 5))
            self.block_count = rnd.randint(0, int(self.row_count / 5))
        else:
            self.row_count = 15
            self.col_count = 15
            self.color_count = 5
            self.double_count += rnd.randint(2, int(self.row_count / 2))
            self.bomb_count += rnd.randint(0, int(self.row_count / 5))
            self.time_count += rnd.randint(0, int(self.row_count / 5))
            self.heart_count += rnd.randint(0, int(self.row_count / 5))
            self.block_count += rnd.randint(0, int(self.row_count / 5))

        if difficult == GameDifficult.LIGHT:
            self.diffK = 1
            self.time = 90
            self.col_man = [rnd.randint(0, self.col_count) - 1]
            self.row_man = [rnd.randint(0, int(self.row_count / 3) - int(self.row_count / 5))]
            self.row_woman = [rnd.randint(2 * int(self.row_count / 3) + int(self.row_count / 5), self.row_count - 1)]
        elif difficult == GameDifficult.HARD:
            self.diffK = 3
            self.time = 45
            self.col_man = [rnd.randint(0, int(self.col_count / 3) - 1),
                            rnd.randint(int(self.col_count / 3), 2*int(self.col_count / 3) - 1),
                            rnd.randint(2*int(self.col_count / 3), self.col_count - 1)]
            self.row_man = [rnd.randint(0, int(self.row_count / 3) - int(self.row_count / 5)),
                            rnd.randint(0, int(self.row_count / 3) - int(self.row_count / 5)),
                            rnd.randint(0, int(self.row_count / 3) - int(self.row_count / 5))]
            self.row_woman = [rnd.randint(2 * int(self.row_count / 3) + int(self.row_count / 5), self.row_count - 1),
                              rnd.randint(2 * int(self.row_count / 3) + int(self.row_count / 5), self.row_count - 1),
                              rnd.randint(2 * int(self.row_count / 3) + int(self.row_count / 5), self.row_count - 1)]
        else:
            self.diffK = 2
            self.time = 60
            self.col_man = [rnd.randint(0, int(self.col_count / 2) - 1),
                            rnd.randint(int(self.col_count / 2), self.col_count - 1)]
            self.row_man = [rnd.randint(0, int(self.row_count / 3) - int(self.row_count / 5)),
                            rnd.randint(0, int(self.row_count / 3) - int(self.row_count / 5))]
            self.row_woman = [rnd.randint(2 * int(self.row_count / 3) + int(self.row_count / 5), self.row_count - 1),
                              rnd.randint(2 * int(self.row_count / 3) + int(self.row_count / 5), self.row_count - 1)]
        self.count_man = len(self.row_man)
        self.block_count *= self.diffK
        self.double_count *= self.diffK

        self.new_game()

    def new_game(self) -> None:
        for i in range(self.col_count):
            col = []
            for j in range(self.row_count):
                col.append(GameCell(self.random_tile(), 1))
            self._board.append(col)
        for i in range(0, len(self.col_man)):
            self._board[self.col_man[i]][self.row_man[i]] = GameCell(CellColor.NOT_COLOR, 1, CellState.MAN)
            self._board[self.col_man[i]][self.row_woman[i]] = GameCell(CellColor.NOT_COLOR, 1, CellState.WOMAN)
        self.init()
        self.match()

    def match(self) -> None:
        self.clear_around_count()
        self.around_count()
        while not self.check_match():
            self.refill_board()
            self.clear_around_count()
            self.around_count()

    def init(self) -> None:
        for i in range(0, len(self.col_man)):
            self.init_func(int(self.block_count / len(self.col_man)),
                           self.row_man[i], self.row_woman[i], self.col_man[i], self.col_man[i] + 1,
                           CellColor.NOT_COLOR, 0, CellState.BLOCK)  # block
        self.init_func(self.heart_count, 1, self.row_count, 0, self.col_count,
                       CellColor.EVERY, 1, CellState.HEART)  # heart
        self.init_func(self.bomb_count, 1, self.row_count - 1, 1, self.col_count - 1,
                       CellColor.NOT_COLOR, 0, CellState.BOMB)  # bomb
        i = 0
        while i < self.double_count:
            for p in rnd.sample([(c, r) for r in range(1, self.row_count) for c in range(0, self.col_count)],
                                self.double_count):
                if self._board[p[0]][p[1]].simple:
                    self._board[p[0]][p[1]] = GameCell(self._board[p[0]][p[1]].color, 1, CellState.DOUBLE)
                    i = i + 1
        self.init_func(self.time_count, 1, self.row_count, 0, self.col_count,
                       CellColor.NOT_COLOR, 0, CellState.TIME)  # time

    def init_func(self, count, l_row, r_row, l_col, r_col, color, around, state) -> None:
        i = 0
        while i < count:
            for p in rnd.sample([(c, r) for r in range(l_row, r_row) for c in range(l_col, r_col)], count):
                if self._board[p[0]][p[1]].simple:
                    self._board[p[0]][p[1]] = GameCell(color, around, state)
                    i = i + 1

    def random_tile(self) -> CellColor:
        arr = [CellColor.RED, CellColor.GREEN, CellColor.BLUE,
               CellColor.YELLOW, CellColor.PINK]
        return rnd.choice(arr[0:self.color_count])

    def clear_around_count(self) -> None:
        for i in range(0, len(self._board)):
            for j in range(0, len(self._board[i])):
                self._board[i][j].set_around(1)

    def around_count(self) -> None:
        for i in range(1, len(self._board)):
            for j in range(1, len(self._board[i])):
                if self._board[i][j].state in [CellState.SIMPLE, CellState.HEART, CellState.DOUBLE]:
                    if self._board[i - 1][j].color == self._board[i][j].color or CellColor.EVERY in [self._board[i][j].color, self._board[i - 1][j].color]:
                        if self._board[i - 1][j].state == CellState.HEART and self._board[i][j].state in [CellState.SIMPLE, CellState.DOUBLE]:
                            self._board[i][j].set_around(self._board[i][j].around+1)
                        elif self._board[i - 1][j].state in [CellState.SIMPLE, CellState.DOUBLE] and self._board[i][j].state == CellState.HEART:
                            self._board[i - 1][j].set_around(self._board[i - 1][j].around+1)
                        elif self._board[i - 1][j].state in [CellState.SIMPLE, CellState.DOUBLE] and self._board[i][j].state in [CellState.SIMPLE, CellState.DOUBLE]:
                            self._board[i - 1][j].set_around(max(self._board[i - 1][j].around,self._board[i][j].around) + 1)
                            self._board[i][j].set_around(self._board[i-1][j].around)
                    if self._board[i][j - 1].color == self._board[i][j].color or CellColor.EVERY in [self._board[i][j].color, self._board[i][j - 1].color]:
                        if self._board[i][j - 1].state == CellState.HEART and self._board[i][j].state in [CellState.SIMPLE, CellState.DOUBLE]:
                            self._board[i][j].set_around(self._board[i][j].around+1)
                        elif self._board[i][j - 1].state in [CellState.SIMPLE, CellState.DOUBLE] and self._board[i][j].state == CellState.HEART:
                            self._board[i][j - 1].set_around(self._board[i][j - 1].around+1)
                        elif self._board[i][j - 1].state in [CellState.SIMPLE, CellState.DOUBLE] and self._board[i][j].state in [CellState.SIMPLE, CellState.DOUBLE]:
                            self._board[i][j - 1].set_around(max(self._board[i][j - 1].around,self._board[i][j].around) + 1)
                            self._board[i][j].set_around(self._board[i][j-1].around)

    def check_match(self) -> bool:
        for i in range(0, len(self._board)):
            for j in range(0, len(self._board[i])):
                if self._board[i][j].around >= 3:
                    return True
        return False

    def refill_board(self) -> None:
        for i in range(0, len(self._board)):
            for j in range(0, len(self._board[i])):
                if self._board[i][j].state == CellState.SIMPLE or self._board[i][j].state == CellState.DOUBLE:
                    self._board[i][j].set_color(self.random_tile())

    def bomb(self, col: int, row: int) -> []:
        res = []
        if col - 1 >= 0:
            if self._board[col - 1][row].state in [CellState.SIMPLE, CellState.DOUBLE, CellState.HEART, CellState.TIME]:
                res.append([col - 1, row])
                if self._board[col - 1][row].state == CellState.TIME:
                    self.add_time = self.add_time + 15
            elif self._board[col - 1][row].state == CellState.BOMB:
                self._board[col - 1][row] = GameCell(self.random_tile(), 1)
                res.extend(self.bomb(col - 1, row))
            if row - 1 >= 0:
                if self._board[col - 1][row - 1].state in [CellState.SIMPLE, CellState.DOUBLE, CellState.HEART,
                                                           CellState.TIME]:
                    res.append([col - 1, row - 1])
                    if self._board[col - 1][row - 1].state == CellState.TIME:
                        self.add_time = self.add_time + 15
                elif self._board[col - 1][row - 1].state == CellState.BOMB:
                    self._board[col - 1][row - 1] = GameCell(self.random_tile(), 1)
                    res.extend(self.bomb(col - 1, row - 1))
            if row + 1 < self.row_count:
                if self._board[col - 1][row + 1].state in [CellState.SIMPLE, CellState.DOUBLE, CellState.HEART,
                                                           CellState.TIME]:
                    res.append([col - 1, row + 1])
                    if self._board[col - 1][row + 1].state == CellState.TIME:
                        self.add_time = self.add_time + 15
                elif self._board[col - 1][row + 1].state == CellState.BOMB:
                    self._board[col - 1][row + 1] = GameCell(self.random_tile(), 1)
                    res.extend(self.bomb(col - 1, row + 1))
        if col + 1 < self.col_count:
            if self._board[col + 1][row].state in [CellState.SIMPLE, CellState.DOUBLE, CellState.HEART, CellState.TIME]:
                res.append([col + 1, row])
                if self._board[col + 1][row].state == CellState.TIME:
                    self.add_time = self.add_time + 15
            elif self._board[col + 1][row].state == CellState.BOMB:
                self._board[col + 1][row] = GameCell(self.random_tile(), 1)
                res.extend(self.bomb(col + 1, row))
            if row - 1 >= 0:
                if self._board[col + 1][row - 1].state in [CellState.SIMPLE, CellState.DOUBLE, CellState.HEART,
                                                           CellState.TIME]:
                    res.append([col + 1, row - 1])
                    if self._board[col + 1][row - 1].state == CellState.TIME:
                        self.add_time = self.add_time + 15
                elif self._board[col + 1][row - 1].state == CellState.BOMB:
                    self._board[col + 1][row - 1] = GameCell(self.random_tile(), 1)
                    res.extend(self.bomb(col + 1, row - 1))
            if row + 1 < self.row_count:
                if self._board[col + 1][row + 1].state in [CellState.SIMPLE, CellState.DOUBLE, CellState.HEART,
                                                           CellState.TIME]:
                    res.append([col + 1, row + 1])
                    if self._board[col + 1][row + 1].state == CellState.TIME:
                        self.add_time = self.add_time + 15
                elif self._board[col + 1][row + 1].state == CellState.BOMB:
                    self._board[col + 1][row + 1] = GameCell(self.random_tile(), 1)
                    res.extend(self.bomb(col + 1, row + 1))
        if row - 1 >= 0:
            if self._board[col][row - 1].state in [CellState.SIMPLE, CellState.DOUBLE, CellState.HEART, CellState.TIME]:
                res.append([col, row - 1])
                if self._board[col][row - 1].state == CellState.TIME:
                    self.add_time = self.add_time + 15
            elif self._board[col][row - 1].state == CellState.BOMB:
                self._board[col][row - 1] = GameCell(self.random_tile(), 1)
                res.extend(self.bomb(col, row - 1))
        if row + 1 < self.row_count:
            if self._board[col][row + 1].state in [CellState.SIMPLE, CellState.DOUBLE, CellState.HEART, CellState.TIME]:
                res.append([col, row + 1])
                if self._board[col][row + 1].state == CellState.TIME:
                    self.add_time = self.add_time + 15
            elif self._board[col][row + 1].state == CellState.BOMB:
                self._board[col][row + 1] = GameCell(self.random_tile(), 1)
                res.extend(self.bomb(col, row + 1))
        return res

    def del_cell(self, selected: []) -> None:
        if self.state != GameState.PLAYING:
            return
        select = []
        for i in range(0, len(selected)):
            if self._board[selected[i][0]][selected[i][1]].state in [CellState.SIMPLE, CellState.DOUBLE, CellState.HEART]:
                if selected[i][1] + 1 < self.row_count:
                    if self._board[selected[i][0]][selected[i][1] + 1].state == CellState.BLOCK:  # BLOCK
                        self._board[selected[i][0]][selected[i][1] + 1].set_state(CellState.BREAK)
                    elif self._board[selected[i][0]][selected[i][1] + 1].state == CellState.BREAK:  # BREAK
                        self._board[selected[i][0]][selected[i][1] + 1] = GameCell(self.random_tile(), 1)
                        select.append([selected[i][0], selected[i][1] + 1])
                    elif self._board[selected[i][0]][selected[i][1] + 1].state == CellState.BOMB:  # BOMB
                        self._board[selected[i][0]][selected[i][1] + 1] = GameCell(self.random_tile(), 1)
                        select.extend(self.bomb(selected[i][0], selected[i][1] + 1))
                        select.append([selected[i][0], selected[i][1] + 1])
                    elif self._board[selected[i][0]][selected[i][1] + 1].state == CellState.TIME:  # TIME
                        self._board[selected[i][0]][selected[i][1] + 1] = GameCell(self.random_tile(), 1)
                        self.add_time = self.add_time + 15
                        select.append([selected[i][0], selected[i][1] + 1])
                if selected[i][0] + 1 < self.col_count:
                    if self._board[selected[i][0] + 1][selected[i][1]].state == CellState.BLOCK:  # BLOCK
                        self._board[selected[i][0] + 1][selected[i][1]].set_state(CellState.BREAK)
                    elif self._board[selected[i][0] + 1][selected[i][1]].state == CellState.BREAK:  # BREAK
                        self._board[selected[i][0] + 1][selected[i][1]] = GameCell(self.random_tile(), 1)
                        select.append([selected[i][0] + 1, selected[i][1]])
                    elif self._board[selected[i][0] + 1][selected[i][1]].state == CellState.BOMB:  # BOMB
                        self._board[selected[i][0] + 1][selected[i][1]] = GameCell(self.random_tile(), 1)
                        select.extend(self.bomb(selected[i][0] + 1, selected[i][1]))
                        select.append([selected[i][0] + 1, selected[i][1]])
                    elif self._board[selected[i][0] + 1][selected[i][1]].state == CellState.TIME:  # TIME
                        self._board[selected[i][0] + 1][selected[i][1]] = GameCell(self.random_tile(), 1)
                        self.add_time = self.add_time + 15
                        select.append([selected[i][0] + 1, selected[i][1]])
                if selected[i][0] - 1 >= 0:
                    if self._board[selected[i][0] - 1][selected[i][1]].state == CellState.BLOCK:  # BLOCK
                        self._board[selected[i][0] - 1][selected[i][1]].set_state(CellState.BREAK)
                    elif self._board[selected[i][0] - 1][selected[i][1]].state == CellState.BREAK:  # BREAK
                        self._board[selected[i][0] - 1][selected[i][1]] = GameCell(self.random_tile(), 1)
                        select.append([selected[i][0] - 1, selected[i][1]])
                    elif self._board[selected[i][0] - 1][selected[i][1]].state == CellState.BOMB:  # BOMB
                        self._board[selected[i][0] - 1][selected[i][1]] = GameCell(self.random_tile(), 1)
                        select.extend(self.bomb(selected[i][0] - 1, selected[i][1]))
                        select.append([selected[i][0] - 1, selected[i][1]])
                    elif self._board[selected[i][0] - 1][selected[i][1]].state == CellState.TIME:  # TIME
                        self._board[selected[i][0] - 1][selected[i][1]] = GameCell(self.random_tile(), 1)
                        self.add_time = self.add_time + 15
                        select.append([selected[i][0] - 1, selected[i][1]])
                if selected[i][1] - 1 >= 0:
                    if self._board[selected[i][0]][selected[i][1] - 1].state == CellState.BLOCK:  # BLOCK
                        self._board[selected[i][0]][selected[i][1] - 1].set_state(CellState.BREAK)
                    elif self._board[selected[i][0]][selected[i][1] - 1].state == CellState.BREAK:  # BREAK
                        self._board[selected[i][0]][selected[i][1] - 1] = GameCell(self.random_tile(), 1)
                        select.append([selected[i][0], selected[i][1] - 1])
                    elif self._board[selected[i][0]][selected[i][1] - 1].state == CellState.BOMB:  # BOMB
                        self._board[selected[i][0]][selected[i][1] - 1] = GameCell(self.random_tile(), 1)
                        select.extend(self.bomb(selected[i][0], selected[i][1] - 1))
                        select.append([selected[i][0], selected[i][1] - 1])
                    elif self._board[selected[i][0]][selected[i][1] - 1].state == CellState.TIME:  # TIME
                        self._board[selected[i][0]][selected[i][1] - 1] = GameCell(self.random_tile(), 1)
                        self.add_time = self.add_time + 15
                        select.append([selected[i][0], selected[i][1] - 1])
                select.append([selected[i][0], selected[i][1]])

        select.sort()
        selected = []
        last = select[0]
        selected.append(last)
        for i in range(1, len(select)):
            if select[i][0] != last[0] or select[i][1] != last[1]:
                selected.append(select[i])
                last = select[i]
        self.score += len(selected)*10
        self.del_arr(selected)
        self.match()

    def del_arr(self, selected: []) -> None:
        for i in range(0, len(selected)):
            check = True
            if (self._board[selected[i][0]][selected[i][1] - 1].state == CellState.MAN
                    and self._board[selected[i][0]][selected[i][1] + 1].state == CellState.WOMAN):
                self.count_man = self.count_man - 1
            for j in range(selected[i][1], 0, -1):
                if self._board[selected[i][0]][j].state == CellState.DOUBLE and j == selected[i][1]:
                    self._board[selected[i][0]][j].set_state(CellState.SIMPLE)
                    check = False
                    break
                elif (self._board[selected[i][0]][j].state == CellState.BLOCK
                        or self._board[selected[i][0]][j].state == CellState.BREAK
                        or self._board[selected[i][0]][j].state == CellState.DOUBLE):
                    check = False
                    break
                elif self._board[selected[i][0]][j].state == CellState.MAN and self._board[selected[i][0]][j+1].state == CellState.WOMAN:
                        check = False
                        break
                elif self._board[selected[i][0]][j - 1].state in [CellState.DOUBLE, CellState.BLOCK, CellState.BREAK]:
                    if self._board[selected[i][0]][j].state == CellState.SIMPLE:
                        self._board[selected[i][0]][j] = GameCell(self.random_tile(), 1)
                    #check = False
                    #break
                else:
                    self._board[selected[i][0]][j] = self._board[selected[i][0]][j - 1]
            if check and self._board[selected[i][0]][0].state not in [CellState.DOUBLE, CellState.BOMB]:
                self._board[selected[i][0]][0] = GameCell(self.random_tile(), 1)


    def bonus_dell_cell(self, column: int, row: int) -> None:
        if self.state != GameState.PLAYING:
            return
        self.del_arr([[column, row]])
        self.match()

    def check_win(self) -> bool:
        if self.count_man != 0:
            return False
        self.state = GameState.WIN
        return True


    def __getitem__(self, indices: tuple) -> GameCell:
        return self._board[indices[0]][indices[1]]