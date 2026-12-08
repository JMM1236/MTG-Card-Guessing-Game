
import tkinter as tk
from gui import QuizGUI


def main():

    window = tk.Tk()

    game = QuizGUI(window)

    window.mainloop()


if __name__ == "__main__":
    main()
