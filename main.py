import converter
import webview
import base64
import io

class Api():

    def convert_file(self, file, file_name):
        try:
            print(f"file type: {type(file)}")
            print("trying..")

            header, encoded = file.split(",", 1)
            file_bytes = base64.b64decode(encoded)
            file_buffer = io.BytesIO(file_bytes)
            data = converter.extract_data(file_buffer)

            path = save_file(window)
            if path:
                print(path)
                converter.write_csv(path[0], data)

            return {
                "ok": True
            }
        
        except Exception as e:
            print(f"SERVER ERROR: {e}")
            return {
                "ok": False,
                "error": str(e)
            }
        
    def log(self, value):
        print(value)

def save_file(window):
    path = window.create_file_dialog(
        webview.FileDialog.SAVE,
        directory="/",
        save_filename = "converted.csv",
        file_types = ("CSV Files (*.csv)",)
    )
    print(path)
    return path[0]

window = webview.create_window(
    title="BML PDF to CSV", 
    url="http://localhost:5173/",
    confirm_close=True,
    js_api=Api()
    )

webview.start()