from collections import deque

from testgame import Map,Floor,StartTile,EndTile


def find_path_corners(map: Map):
    grid = [
        [0 if tile.tileobject else 1 for tile in row]
        for row in map.tiles
    ]
    for xt in range(len(map.tiles)):
        for yt in range(len(map.tiles[xt])):
            tile = map.tiles[xt][yt]
            if tile.tileobject.__class__.__name__ == 'StartTile':
                start = (xt, yt)
            elif tile.tileobject.__class__.__name__ == 'EndTile':
                end = (xt, yt)
    rows, cols = len(grid), len(grid[0])

    # Направления движения: вверх, вниз, влево, вправо
    directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    queue = deque([start])
    # Словарь для восстановления пути: {текущая_клетка: предыдущая_клетка}
    came_from = {start: None}

    # 1. Стандартный BFS для поиска кратчайшего пути
    while queue:
        current = queue.popleft()

        if current == end:
            break

        for dr, dc in directions:
            nr, nc = current[0] + dr, current[1] + dc
            neighbor = (nr, nc)

            # Проверяем границы поля, проходимость и посещение
            if (0 <= nr < rows and 0 <= nc < cols and
                    grid[nr][nc] == 0 and neighbor not in came_from):
                queue.append(neighbor)
                came_from[neighbor] = current

    # Если путь не найден
    if end not in came_from:
        return []

    # 2. Восстанавливаем полный путь от конца к началу и разворачиваем его
    path = []
    curr = end
    while curr is not None:
        path.append(curr)
        curr = came_from[curr]
    path.reverse()

    # Если путь состоит из 1 или 2 клеток, поворотов быть не может
    if len(path) <= 2:
        return []

    # 3. Ищем углы (точки, где меняется вектор движения)
    start = (start[0] * map.tile_size[0] + 25, start[1] * map.tile_size[1] + 25)
    corners = [start]
    for i in range(1, len(path) - 1):
        prev_r, prev_c = path[i - 1]
        curr_r, curr_c = path[i]
        next_r, next_c = path[i + 1]

        # Вычисляем вектор входа в клетку и вектор выхода из неё
        dir_in = (curr_r - prev_r, curr_c - prev_c)
        dir_out = (next_r - curr_r, next_c - curr_c)

        # Если направление изменилось — это угол
        if dir_in != dir_out:
            kletka = path[i]
            corner = (kletka[0] * map.tile_size[0] + 25, kletka[1] * map.tile_size[1] + 25)
            corners.append(corner)
    end = (end[0] * map.tile_size[0] + 25, end[1] * map.tile_size[1] + 25)
    corners.append(end)
    return corners
