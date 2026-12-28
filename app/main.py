import os, sys
import webview

def resource(name):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)

if __name__ == "__main__":
    webview.create_window("مغامرة الشامي", resource("game.html"), width=1280, height=800, min_size=(900, 600))
    webview.start()
