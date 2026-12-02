import tkinter as tk
from collections import deque

# 0 = طريق مفتوح، 1 = حائط
MAZE = [
    "#####################",
    "#S#       #         #",
    "# # ##### # ######  #",
    "# #     # #      #  #",
    "# ##### # ###### #  #",
    "#     # #      # #  #",
    "##### # ###### # #  #",
    "#   # #      # # #  #",
    "# # # ###### # # #  #",
    "# #        # #   #  #",
    "# ######## # #####  #",
    "#          #       E#",
    "#####################"
]

CELL_SIZE = 36
WALL = "#"
START = "S"
END = "E"


class MazeSolver:
    def __init__(self, root):
        self.root = root
        self.root.title("Maze Solver - BFS & DFS")
        self.root.resizable(False, False)

        self.rows = len(MAZE)
        self.cols = len(MAZE[0])
        self.grid = [list(row) for row in MAZE]

        self.start = self.find_cell(START)
        self.end = self.find_cell(END)

        self.visited_cells = set()
        self.path_cells = set()
        self.animation_job = None

        title = tk.Label(
            root,
            text="Maze Solver",
            font=("Arial", 20, "bold"),
            fg="#183153"
        )
        title.pack(pady=(12, 4))

        subtitle = tk.Label(
            root,
            text="Find a path using BFS (shortest) or DFS",
            font=("Arial", 10)
        )
        subtitle.pack(pady=(0, 10))

        self.canvas = tk.Canvas(
            root,
            width=self.cols * CELL_SIZE,
            height=self.rows * CELL_SIZE,
            bg="white",
            highlightthickness=0
        )
        self.canvas.pack(padx=12)

        buttons = tk.Frame(root)
        buttons.pack(pady=12)

        tk.Button(
            buttons, text="Solve with BFS",
            command=lambda: self.solve("BFS"),
            bg="#247BA0", fg="white",
            font=("Arial", 10, "bold"),
            width=14
        ).grid(row=0, column=0, padx=5)

        tk.Button(
            buttons, text="Solve with DFS",
            command=lambda: self.solve("DFS"),
            bg="#2A9D8F", fg="white",
            font=("Arial", 10, "bold"),
            width=14
        ).grid(row=0, column=1, padx=5)

        tk.Button(
            buttons, text="Reset",
            command=self.reset,
            bg="#555555", fg="white",
            font=("Arial", 10, "bold"),
            width=10
        ).grid(row=0, column=2, padx=5)

        self.status = tk.Label(
            root,
            text="Choose BFS or DFS to solve the maze.",
            font=("Arial", 10),
            fg="#333333"
        )
        self.status.pack(pady=(0, 12))

        self.draw_maze()

    def find_cell(self, symbol):
        for r in range(self.rows):
            for c in range(self.cols):
                if self.grid[r][c] == symbol:
                    return (r, c)
        return None

    def neighbors(self, cell):
        r, c = cell
        # Up, Down, Left, Right
        for nr, nc in ((r - 1, c), (r + 1, c),
                       (r, c - 1), (r, c + 1)):
            if (0 <= nr < self.rows and
                    0 <= nc < self.cols and
                    self.grid[nr][nc] != WALL):
                yield (nr, nc)

    def bfs(self):
        queue = deque([self.start])
        visited = {self.start}
        parent = {self.start: None}
        visit_order = []

        while queue:
            current = queue.popleft()
            visit_order.append(current)

            if current == self.end:
                break

            for neighbor in self.neighbors(current):
                if neighbor not in visited:
                    visited.add(neighbor)
                    parent[neighbor] = current
                    queue.append(neighbor)

        if self.end not in parent:
            return visit_order, []

        path = []
        current = self.end
        while current is not None:
            path.append(current)
            current = parent[current]
        path.reverse()

        return visit_order, path

    def dfs(self):
        stack = [self.start]
        visited = {self.start}
        parent = {self.start: None}
        visit_order = []

        while stack:
            current = stack.pop()
            visit_order.append(current)

            if current == self.end:
                break

            # Reverse keeps the search order easy to follow
            for neighbor in reversed(list(self.neighbors(current))):
                if neighbor not in visited:
                    visited.add(neighbor)
                    parent[neighbor] = current
                    stack.append(neighbor)

        if self.end not in parent:
            return visit_order, []

        path = []
        current = self.end
        while current is not None:
            path.append(current)
            current = parent[current]
        path.reverse()

        return visit_order, path

    def draw_maze(self):
        self.canvas.delete("all")

        for r in range(self.rows):
            for c in range(self.cols):
                x1 = c * CELL_SIZE
                y1 = r * CELL_SIZE
                x2 = x1 + CELL_SIZE
                y2 = y1 + CELL_SIZE
                cell = (r, c)

                if self.grid[r][c] == WALL:
                    color = "#263238"
                elif cell in self.path_cells:
                    color = "#FFD166"
                elif cell in self.visited_cells:
                    color = "#90CAF9"
                else:
                    color = "#FFFFFF"

                self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=color,
                    outline="#B0BEC5"
                )

                if cell == self.start:
                    self.canvas.create_text(
                        (x1 + x2) / 2, (y1 + y2) / 2,
                        text="S", fill="#1B5E20",
                        font=("Arial", 14, "bold")
                    )
                elif cell == self.end:
                    self.canvas.create_text(
                        (x1 + x2) / 2, (y1 + y2) / 2,
                        text="E", fill="#B71C1C",
                        font=("Arial", 14, "bold")
                    )

    def solve(self, method):
        if self.animation_job is not None:
            self.root.after_cancel(self.animation_job)
            self.animation_job = None

        self.visited_cells.clear()
        self.path_cells.clear()

        if method == "BFS":
            visit_order, path = self.bfs()
        else:
            visit_order, path = self.dfs()

        if not path:
            self.draw_maze()
            self.status.config(text="No path found!")
            return

        self.status.config(text=f"{method}: searching...")
        self.animate(visit_order, path, 0, 0, method)

    def animate(self, visit_order, path, visit_index, path_index, method):
        # First show the cells visited by the search algorithm
        if visit_index < len(visit_order):
            self.visited_cells.add(visit_order[visit_index])
            self.draw_maze()
            self.animation_job = self.root.after(
                25,
                lambda: self.animate(
                    visit_order, path, visit_index + 1,
                    path_index, method
                )
            )
            return

        # Then highlight the final route
        if path_index < len(path):
            self.path_cells.add(path[path_index])
            self.draw_maze()
            self.animation_job = self.root.after(
                65,
                lambda: self.animate(
                    visit_order, path, visit_index,
                    path_index + 1, method
                )
            )
            return

        self.animation_job = None
        self.status.config(
            text=f"{method} finished! Path length: {len(path) - 1} steps."
        )

    def reset(self):
        if self.animation_job is not None:
            self.root.after_cancel(self.animation_job)
            self.animation_job = None

        self.visited_cells.clear()
        self.path_cells.clear()
        self.draw_maze()
        self.status.config(text="Maze reset. Choose BFS or DFS.")


if __name__ == "__main__":
    window = tk.Tk()
    app = MazeSolver(window)
    window.mainloop()
