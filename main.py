import webview

class Api():
    def log(self, value):
        print(value)

window = webview.create_window(
    title="Test", 
    url="http://localhost:5173/",
    confirm_close=True,
    js_api=Api()
    )

webview.start()