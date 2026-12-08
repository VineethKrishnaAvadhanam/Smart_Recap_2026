import pygame
import random
import time

pygame.init()

# ============================================================
#                  VISUALIZATION ENGINE
# ============================================================

WIDTH = 1100
HEIGHT = 750

WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Sorting Algorithm Visualizer")

CLOCK = pygame.time.Clock()

# ------------------------------------------------------------
# Colors
# ------------------------------------------------------------

BG = (18, 18, 24)
PANEL = (30, 30, 40)

WHITE = (240, 240, 240)
GREY = (100, 100, 110)

GREEN = (50, 220, 130)
RED = (255, 85, 85)
BLUE = (80, 140, 255)
YELLOW = (255, 210, 80)

# ------------------------------------------------------------
# Fonts
# ------------------------------------------------------------

FONT = pygame.font.SysFont("arial", 24)
SMALL_FONT = pygame.font.SysFont("arial", 18)
BIG_FONT = pygame.font.SysFont("arial", 32, bold=True)


# ============================================================
#                   VISUALIZER CLASS
# ============================================================

class SortingVisualizer:

    def __init__(self, array_size=50):

        self.array_size = array_size

        self.arr = self.generate_array()

        self.algorithm = bubble_sort
        self.algorithm_name = "Bubble Sort"

        self.generator = None

        self.running = False
        self.paused = False
        self.finished = False

        self.speed = 10

        self.comparisons = 0
        self.swaps = 0

        self.highlight = {}

        self.sorted_indices = set()

        self.last_step_time = 0

    # --------------------------------------------------------
    # Generate Array
    # --------------------------------------------------------

    def generate_array(self):

        return [
            random.randint(10, 100)
            for _ in range(self.array_size)
        ]

    # --------------------------------------------------------
    # Reset
    # --------------------------------------------------------

    def reset(self):

        self.arr = self.generate_array()

        self.generator = None

        self.running = False
        self.paused = False
        self.finished = False

        self.comparisons = 0
        self.swaps = 0

        self.highlight = {}

        self.sorted_indices = set()

    # --------------------------------------------------------
    # Start Sorting
    # --------------------------------------------------------

    def start(self):

        if self.finished:
            return

        if self.generator is None:

            self.generator = self.algorithm(self.arr)

        self.running = True
        self.paused = False

    # --------------------------------------------------------
    # Pause
    # --------------------------------------------------------

    def pause(self):

        if self.running:

            self.paused = not self.paused

    # --------------------------------------------------------
    # Change Algorithm
    # --------------------------------------------------------

    def set_algorithm(self, algorithm, name):

        self.algorithm = algorithm
        self.algorithm_name = name

        self.reset()

    # --------------------------------------------------------
    # Process Algorithm Events
    # --------------------------------------------------------

    def process_event(self, event):

        event_type = event["type"]

        self.highlight = {}

        # ----------------------------------------------------
        # Comparison
        # ----------------------------------------------------

        if event_type == "compare":

            i = event["i"]
            j = event["j"]

            self.highlight[i] = GREEN
            self.highlight[j] = RED

            self.comparisons += 1

        # ----------------------------------------------------
        # Swap
        # ----------------------------------------------------

        elif event_type == "swap":

            i = event["i"]
            j = event["j"]

            self.highlight[i] = RED
            self.highlight[j] = GREEN

            self.swaps += 1

        # ----------------------------------------------------
        # Sorted Position
        # ----------------------------------------------------

        elif event_type == "sorted":

            index = event["index"]

            self.sorted_indices.add(index)

            self.highlight[index] = BLUE

        # ----------------------------------------------------
        # Complete
        # ----------------------------------------------------

        elif event_type == "done":

            self.finished = True
            self.running = False

            self.sorted_indices = set(range(len(self.arr)))

            self.highlight = {}

    # --------------------------------------------------------
    # Update Animation
    # --------------------------------------------------------

    def update(self):

        if not self.running or self.paused:
            return

        current_time = time.time()

        delay = 1 / self.speed

        if current_time - self.last_step_time < delay:
            return

        self.last_step_time = current_time

        try:

            event = next(self.generator)

            self.process_event(event)

        except StopIteration:

            self.running = False
            self.finished = True

            self.sorted_indices = set(range(len(self.arr)))

    # --------------------------------------------------------
    # Draw Bars
    # --------------------------------------------------------

    def draw_bars(self):

        padding = 60

        top = 200

        bottom = 80

        available_width = WIDTH - 2 * padding

        available_height = HEIGHT - top - bottom

        bar_width = available_width / len(self.arr)

        max_value = max(self.arr)

        for i, value in enumerate(self.arr):

            bar_height = int(
                (value / max_value) * available_height
            )

            x = int(padding + i * bar_width)

            y = HEIGHT - bottom - bar_height

            # ------------------------------------------------
            # Color Selection
            # ------------------------------------------------

            if i in self.highlight:

                color = self.highlight[i]

            elif i in self.sorted_indices:

                color = BLUE

            else:

                color = GREY

            # ------------------------------------------------
            # Draw Bar
            # ------------------------------------------------

            pygame.draw.rect(
                WIN,
                color,
                (
                    x,
                    y,
                    max(1, int(bar_width - 2)),
                    bar_height
                ),
                border_radius=2
            )

    # --------------------------------------------------------
    # Draw Text
    # --------------------------------------------------------

    def draw_text(self, text, font, color, x, y):

        surface = font.render(text, True, color)

        WIN.blit(surface, (x, y))

    # --------------------------------------------------------
    # Draw UI
    # --------------------------------------------------------

    def draw(self):

        WIN.fill(BG)

        # ----------------------------------------------------
        # Header
        # ----------------------------------------------------

        title = BIG_FONT.render(
            "SORTING ALGORITHM VISUALIZER",
            True,
            WHITE
        )

        WIN.blit(
            title,
            (
                WIDTH // 2 - title.get_width() // 2,
                20
            )
        )

        # ----------------------------------------------------
        # Algorithm
        # ----------------------------------------------------

        self.draw_text(
            f"Algorithm: {self.algorithm_name}",
            FONT,
            YELLOW,
            50,
            80
        )

        # ----------------------------------------------------
        # Status
        # ----------------------------------------------------

        if self.finished:

            status = "COMPLETED"

            status_color = GREEN

        elif self.paused:

            status = "PAUSED"

            status_color = YELLOW

        elif self.running:

            status = "SORTING"

            status_color = GREEN

        else:

            status = "READY"

            status_color = WHITE

        self.draw_text(
            f"Status: {status}",
            FONT,
            status_color,
            50,
            115
        )

        # ----------------------------------------------------
        # Statistics
        # ----------------------------------------------------

        self.draw_text(
            f"Comparisons: {self.comparisons}",
            FONT,
            WHITE,
            400,
            80
        )

        self.draw_text(
            f"Swaps: {self.swaps}",
            FONT,
            WHITE,
            400,
            115
        )

        self.draw_text(
            f"Array Size: {len(self.arr)}",
            FONT,
            WHITE,
            750,
            80
        )

        self.draw_text(
            f"Speed: {self.speed} steps/sec",
            FONT,
            WHITE,
            750,
            115
        )

        # ----------------------------------------------------
        # Bars
        # ----------------------------------------------------

        self.draw_bars()

        # ----------------------------------------------------
        # Controls
        # ----------------------------------------------------

        controls = [
            "SPACE : Start / Pause",
            "R : Reset Array",
            "B : Bubble Sort",
            "I : Insertion Sort",
            "S : Selection Sort",
            "+ / - : Speed",
            "UP / DOWN : Array Size",
            "ESC : Exit"
        ]

        y = HEIGHT - 55

        for control in controls:

            surface = SMALL_FONT.render(
                control,
                True,
                WHITE
            )

            WIN.blit(
                surface,
                (50, y)
            )

            y += 22

        pygame.display.flip()


# ============================================================
#                    SORTING ALGORITHMS
# ============================================================
#
# Write your algorithms below.
#
# The visualizer understands these event types:
#
# compare:
#   yield {"type": "compare", "i": i, "j": j}
#
# swap:
#   yield {"type": "swap", "i": i, "j": j}
#
# sorted:
#   yield {"type": "sorted", "index": i}
#
# done:
#   yield {"type": "done"}
#
# ============================================================


# ------------------------------------------------------------
# Bubble Sort
# ------------------------------------------------------------

def bubble_sort(arr):

    n = len(arr)

    for i in range(n):

        for j in range(n - i - 1):

            # Visualize comparison
            yield {
                "type": "compare",
                "i": j,
                "j": j + 1
            }

            if arr[j] > arr[j + 1]:

                # Actual sorting logic
                arr[j], arr[j + 1] = arr[j + 1], arr[j]

                # Visualize swap
                yield {
                    "type": "swap",
                    "i": j,
                    "j": j + 1
                }

        # This position is sorted
        yield {
            "type": "sorted",
            "index": n - i - 1
        }

    yield {"type": "done"}


# ------------------------------------------------------------
# Insertion Sort
# ------------------------------------------------------------

def insertion_sort(arr):

    n = len(arr)

    for i in range(1, n):

        j = i

        while j > 0:

            yield {
                "type": "compare",
                "i": j - 1,
                "j": j
            }

            if arr[j - 1] <= arr[j]:

                break

            # Actual sorting logic
            arr[j - 1], arr[j] = arr[j], arr[j - 1]

            yield {
                "type": "swap",
                "i": j - 1,
                "j": j
            }

            j -= 1

    yield {"type": "done"}


# ------------------------------------------------------------
# Selection Sort
# ------------------------------------------------------------

def selection_sort(arr):

    n = len(arr)

    for i in range(n):

        min_index = i

        for j in range(i + 1, n):

            yield {
                "type": "compare",
                "i": min_index,
                "j": j
            }

            if arr[j] < arr[min_index]:

                min_index = j

        if min_index != i:

            arr[i], arr[min_index] = arr[min_index], arr[i]

            yield {
                "type": "swap",
                "i": i,
                "j": min_index
            }

        yield {
            "type": "sorted",
            "index": i
        }

    yield {"type": "done"}


# ============================================================
#                       MAIN PROGRAM
# ============================================================

def main():

    visualizer = SortingVisualizer(array_size=50)

    running = True

    while running:

        CLOCK.tick(60)

        # ----------------------------------------------------
        # Update
        # ----------------------------------------------------

        visualizer.update()

        # ----------------------------------------------------
        # Draw
        # ----------------------------------------------------

        visualizer.draw()

        # ----------------------------------------------------
        # Events
        # ----------------------------------------------------

        for event in pygame.event.get():

            if event.type == pygame.QUIT:

                running = False

            # ------------------------------------------------
            # Keyboard
            # ------------------------------------------------

            if event.type == pygame.KEYDOWN:

                # Start / Pause
                if event.key == pygame.K_SPACE:

                    if visualizer.running:

                        visualizer.pause()

                    else:

                        visualizer.start()

                # Reset
                elif event.key == pygame.K_r:

                    visualizer.reset()

                # Bubble Sort
                elif event.key == pygame.K_b:

                    visualizer.set_algorithm(
                        bubble_sort,
                        "Bubble Sort"
                    )

                # Insertion Sort
                elif event.key == pygame.K_i:

                    visualizer.set_algorithm(
                        insertion_sort,
                        "Insertion Sort"
                    )

                # Selection Sort
                elif event.key == pygame.K_s:

                    visualizer.set_algorithm(
                        selection_sort,
                        "Selection Sort"
                    )

                # Increase speed
                elif event.key in (
                    pygame.K_PLUS,
                    pygame.K_EQUALS,
                    pygame.K_KP_PLUS
                ):

                    visualizer.speed = min(
                        100,
                        visualizer.speed + 5
                    )

                # Decrease speed
                elif event.key in (
                    pygame.K_MINUS,
                    pygame.K_KP_MINUS
                ):

                    visualizer.speed = max(
                        1,
                        visualizer.speed - 5
                    )

                # Increase array size
                elif event.key == pygame.K_UP:

                    visualizer.array_size = min(
                        200,
                        visualizer.array_size + 10
                    )

                    visualizer.reset()

                # Decrease array size
                elif event.key == pygame.K_DOWN:

                    visualizer.array_size = max(
                        10,
                        visualizer.array_size - 10
                    )

                    visualizer.reset()

                # Exit
                elif event.key == pygame.K_ESCAPE:

                    running = False

    pygame.quit()


# ============================================================
# ENTRY POINT
# ============================================================

if __name__ == "__main__":

    main()