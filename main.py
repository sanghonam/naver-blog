import multiprocessing

if __name__ == "__main__":
    multiprocessing.freeze_support()

    import customtkinter as ctk
    from ui import NaverBlogApp

    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    app = NaverBlogApp()
    app.mainloop()
