import customtkinter as ctk
from ui import NaverBlogApp

# CustomTkinter 테마 설정
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")


def main():
    app = NaverBlogApp()
    app.mainloop()


if __name__ == "__main__":
    main()
