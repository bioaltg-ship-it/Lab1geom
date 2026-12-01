from dataclasses import dataclass
GRID_WIDTH = 40
GRID_HEIGHT = 20
TRIANGLE_VERTEX_COUNT = 3
AXIS_LABEL_WIDTH = 3
EMPTY_PIXEL = "."
BORDER_PIXEL = "#"
FILL_PIXEL = "*"
NEIGHBOR_OFFSETS = ((1, 0), (-1, 0), (0, 1), (0, -1),)
@dataclass(frozen=True)
class Point:
    x: int
    y: int
@dataclass
class FillStatistics:
    pixel_count: int = 0
    max_stack_size: int = 0
class PixelGrid:
    def __init__(self):
        self.pixels = [[EMPTY_PIXEL for _ in range(GRID_WIDTH)] for _ in range(GRID_HEIGHT)]
    def contains(self, point):
        return (0 <= point.x < GRID_WIDTH and 0 <= point.y < GRID_HEIGHT)
    def get_pixel(self, point):
        return self.pixels[point.y][point.x]
    def set_pixel(self, point, color):
        self.pixels[point.y][point.x] = color
    def count_pixels(self, color):
        return sum(row.count(color) for row in self.pixels)
    def copy(self):
        result = PixelGrid()
        result.pixels = [row.copy() for row in self.pixels]
        return result
def read_integer(prompt, minimum, maximum):
    while True:
        try:
            value = int(input(prompt))
        except ValueError:
            print("Ошибка: необходимо ввести целое число.")
            continue
        if minimum <= value <= maximum:
            return value
        print(f"Ошибка: допустимый диапазон "f"от {minimum} до {maximum}.")
def read_point(point_name):
    print(point_name)
    coordinate_x = read_integer("  x: ", 0, GRID_WIDTH - 1)
    coordinate_y = read_integer("  y: ", 0, GRID_HEIGHT - 1)
    return Point(coordinate_x, coordinate_y)
def print_grid(grid):
    print()
    for row in range(GRID_HEIGHT - 1, -1, -1):
        print(f"{row:>{AXIS_LABEL_WIDTH}} " + "".join(grid.pixels[row]))
    indent = " " * (AXIS_LABEL_WIDTH + 1)
    print(indent + "".join(str(column // 10) for column in range(GRID_WIDTH)))
    print(indent + "".join(str(column % 10) for column in range(GRID_WIDTH)))
    print()
def draw_line(grid, start, end, color=BORDER_PIXEL):
    if not grid.contains(start) or not grid.contains(end):
        raise ValueError("Концы отрезка должны находиться в сетке.")
    current_x = start.x
    current_y = start.y
    delta_x = abs(end.x - start.x)
    delta_y = abs(end.y - start.y)
    direction_x = 1 if start.x < end.x else -1
    direction_y = 1 if start.y < end.y else -1
    error = delta_x - delta_y
    pixel_count = 0
    while True:
        grid.set_pixel(Point(current_x, current_y), color)
        pixel_count += 1
        if current_x == end.x and current_y == end.y:
            return pixel_count
        doubled_error = 2 * error
        if doubled_error > -delta_y:
            error -= delta_y
            current_x += direction_x
        if doubled_error < delta_x:
            error += delta_x
            current_y += direction_y
def calculate_double_area(vertices):
    first, second, third = vertices
    return ((second.x - first.x) * (third.y - first.y) - (second.y - first.y) * (third.x - first.x))
def read_triangle():
    while True:
        vertices = [read_point(f"Вершина {vertex_index + 1}:") for vertex_index in range(TRIANGLE_VERTEX_COUNT)]
        if calculate_double_area(vertices) != 0:
            return vertices
        print("Ошибка: вершины совпадают или лежат на одной прямой. Повторите ввод.")
def draw_triangle(grid, vertices):
    for vertex_index in range(TRIANGLE_VERTEX_COUNT):
        next_vertex_index = (
            vertex_index + 1
        ) % TRIANGLE_VERTEX_COUNT
        draw_line(grid, vertices[vertex_index], vertices[next_vertex_index],)
def touches_grid_edge(point):
    return (point.x == 0 or point.y == 0 or point.x == GRID_WIDTH - 1 or point.y == GRID_HEIGHT - 1)
def fill_area(grid, seed, fill_color=FILL_PIXEL):
    statistics = FillStatistics()
    if not grid.contains(seed):
        return "Затравка находится вне сетки.", statistics
    original_color = grid.get_pixel(seed)
    if original_color == BORDER_PIXEL:
        return "Затравка находится на границе.", statistics
    if original_color == fill_color:
        return "Этот пиксель уже имеет цвет заливки.", statistics
    candidate_grid = grid.copy()
    candidate_grid.set_pixel(seed, fill_color)
    pending_pixels = [seed]
    statistics.pixel_count = 1
    statistics.max_stack_size = 1
    while pending_pixels:
        current_pixel = pending_pixels.pop()
        if touches_grid_edge(current_pixel):
            return ("Область достигает края сетки: затравка снаружи или контур не замкнут. Заливка отменена.",FillStatistics(),)
        for offset_x, offset_y in NEIGHBOR_OFFSETS:
            neighbor = Point(
                current_pixel.x + offset_x,
                current_pixel.y + offset_y,
            )
            if not candidate_grid.contains(neighbor):
                continue
            if candidate_grid.get_pixel(neighbor) != original_color:
                continue
            candidate_grid.set_pixel(neighbor, fill_color)
            pending_pixels.append(neighbor)
            statistics.pixel_count += 1
            statistics.max_stack_size = max(statistics.max_stack_size, len(pending_pixels),)
    grid.pixels = candidate_grid.pixels
    return "Заливка выполнена.", statistics
def main():
    print("Растеризация отрезков и заливка замкнутых областей")
    print(f"Размер сетки: {GRID_WIDTH} × {GRID_HEIGHT}")
    print("Начало координат — в левом нижнем углу.")
    print(f"Обозначения: {EMPTY_PIXEL} — фон, "f"{BORDER_PIXEL} — граница, {FILL_PIXEL} — заливка.")
    print("\nШаг 1. Растеризация отрезка")
    line_grid = PixelGrid()
    start = read_point("Начало отрезка:")
    end = read_point("Конец отрезка:")
    line_pixel_count = draw_line(line_grid, start, end)
    print_grid(line_grid)
    print(f"Пикселей отрезка: {line_pixel_count}")
    print(f"Переходов между пикселями: {line_pixel_count - 1}")
    print("\nШаг 2. Построение треугольника")
    vertices = read_triangle()
    polygon_grid = PixelGrid()
    draw_triangle(polygon_grid, vertices)
    print_grid(polygon_grid)
    print("Количество пикселей границы:", polygon_grid.count_pixels(BORDER_PIXEL),)
    print("\nШаг 3. Заливка области")
    print("Выберите затравку внутри треугольника.")
    print("У очень маленького или узкого треугольника может не оказаться внутренних свободных пикселей.")
    while True:
        choice = read_integer("\n1 — указать затравку, 0 — завершить: ",0, 1,)
        if choice == 0:
            break
        seed = read_point("Точка-затравка:")
        message, statistics = fill_area(polygon_grid, seed)
        print(message)
        if statistics.pixel_count > 0:
            print_grid(polygon_grid)
            print("Новых закрашенных пикселей:", statistics.pixel_count,)
            print("Максимальный размер стека:", statistics.max_stack_size,)
if __name__ == "__main__":
    try:
        main()
    except (EOFError, KeyboardInterrupt):
        print("\nРабота программы завершена.")