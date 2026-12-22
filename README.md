## Start in VS Code on Windows

1. Install 64-bit Python 3.12, VS Code and the Microsoft Python extension. Extract the ZIP first.
2. Open the inner ScholarLens folder containing app.py using File → Open Folder. Choose Terminal → New Terminal.
3. Run these commands one at a time. Installation needs an internet connection.

~~~powershell
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe app.py
~~~

Open http://127.0.0.1:5000 in a browser. Keep the terminal running. Press Ctrl+C to stop. Next time only run the last command. For the VS Code Run button, use Ctrl+Shift+P → Python: Select Interpreter and select the .venv interpreter before running app.py.

If py is missing, try python --version and use python instead of py -3.12 if it shows 3.12. If port 5000 is busy, change port=5000 at the bottom of app.py to port=5050 and open http://127.0.0.1:5050.

## macOS or Linux with Python 3.12

~~~sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python app.py
~~~
