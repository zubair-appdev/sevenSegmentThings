import tkinter as tk
from tkinter import ttk
from tkinter import messagebox
import tm1637
import time
import threading

# Initialize TM1637 Display (CLK=GPIO21, DIO=GPIO20)
display = tm1637.TM1637(clk=21, dio=20)
display.brightness = 5
display.show('    ')  # clear initially

clock_running = False
clock_blink = False
clock_hours = 0
clock_minutes = 0


# Function to test display sequence
def test_display():
    def run():
        print("Testing display sequence...")
        display.show('PiHi')
        time.sleep(2)
        display.number(1234)
        time.sleep(2)

        for i in range(9, -1, -1):
            display.number(i)
            time.sleep(0.5)

        display.show('donE')
        time.sleep(2)
        display.show('    ')
        print("Test completed.")
    threading.Thread(target=run, daemon=True).start()


# Function to clear display
def clear_display():
    display.show('    ')
    print("Display cleared.")


# Function to display entered text
def show_text():
    text = entry.get().strip()
    if not text:
        messagebox.showwarning("Warning", "Please enter some text!")
        return

    display.show(text[:4])  # Only first 4 characters fit
    print(f"Displayed text: {text}")


# Function to scroll entered text
def scroll_text():
    text = entry.get().strip()
    if not text:
        messagebox.showwarning("Warning", "Please enter text to scroll!")
        return

    def run():
        scroll_str = " " + text + " "
        print(f"Scrolling text: {text}")
        for _ in range(5):  # scroll 5 times
            for i in range(len(scroll_str) - 3):
                display.show(scroll_str[i:i+4])
                time.sleep(0.4)
        display.show('    ')
        print("Scrolling completed.")
    threading.Thread(target=run, daemon=True).start()
    
def set_brightness():
    text = entry.get().strip()
    if not text.isdigit():
        messagebox.showwarning("Warning", "Please enter a number between 0 and 7!")
        return

    value = int(text)
    if 0 <= value <= 7:
        display.brightness = value
        print(f"Brightness set to {value}")
        messagebox.showinfo("Success", "Brightness set successfully!")
    else:
        messagebox.showwarning("Warning", "Brightness must be between 0 and 7!")
        
    

def increment_value():
    text = entry.get().strip()
    if not text.isdigit():
        messagebox.showwarning("Warning", "Please enter a valid number first!")
        return
    
    value = int(text)
    if value < 9999:  # limit for 4-digit display
        value += 1
        entry.delete(0, tk.END)
        entry.insert(0, str(value))
        display.number(value)
        print(f"Incremented: {value}")
    else:
        messagebox.showinfo("Info", "Maximum value (9999) reached!")


def decrement_value():
    text = entry.get().strip()
    if not text.isdigit():
        messagebox.showwarning("Warning", "Please enter a valid number first!")
        return
    
    value = int(text)
    if value > 0:
        value -= 1
        entry.delete(0, tk.END)
        entry.insert(0, str(value))
        display.number(value)
        print(f"Decremented: {value}")
    else:
        messagebox.showinfo("Info", "Minimum value (0) reached!")



# Stopwatch variables
stopwatch_running = False
stopwatch_seconds = 0
stopwatch_label = None


def start_stopwatch():
    global stopwatch_running, stopwatch_seconds, blink_state
    if stopwatch_running:
        messagebox.showinfo("Info", "Stopwatch is already running!")
        return

    stopwatch_running = True
    stopwatch_seconds = 0
    blink_state = False
    update_stopwatch()
    print("Stopwatch started!")


def update_stopwatch():
    global stopwatch_seconds, stopwatch_running, blink_state
    if not stopwatch_running:
        return

    minutes = stopwatch_seconds // 60
    seconds = stopwatch_seconds % 60
    time_str = f"{minutes:02d}{seconds:02d}"

    # Prepare segments for display
    segments = display.encode_string(time_str)

    # Toggle colon blink every second
    blink_state = not blink_state
    if blink_state:
        segments[1] |= 0x80  # Turn colon ON

    display.write(segments)
    stopwatch_label.config(text=f"{minutes:02d}:{seconds:02d}")

    stopwatch_seconds += 1
    root.after(1000, update_stopwatch)  # schedule next update


def stop_stopwatch():
    global stopwatch_running
    if not stopwatch_running:
        messagebox.showinfo("Info", "Stopwatch is not running!")
        return

    stopwatch_running = False
    display.show('STOP')
    print("Stopwatch stopped.")

    
# ----- CLOCK FUNCTIONALITY -----

def set_time():
    """Set custom start time from entry box in hh:mm format"""
    global clock_hours, clock_minutes
    text = entry.get().strip()

    if not text or ":" not in text:
        messagebox.showwarning("Warning", "Enter time in HH:MM format!")
        return

    try:
        hh, mm = map(int, text.split(":"))
        if not (0 <= hh < 24 and 0 <= mm < 60):
            raise ValueError
        clock_hours, clock_minutes = hh, mm
        display.numbers(clock_hours, clock_minutes, sep=True)
        messagebox.showinfo("Time Set", f"Time set to {clock_hours:02d}:{clock_minutes:02d}")
        print(f"Clock time set to {clock_hours:02d}:{clock_minutes:02d}")
    except ValueError:
        messagebox.showerror("Error", "Invalid time format or range!")


def start_clock():
    """Start ticking every minute and blink colon every second"""
    global clock_running, clock_hours, clock_minutes, clock_blink
    if clock_running:
        messagebox.showinfo("Info", "Clock is already running!")
        return

    clock_running = True
    clock_blink = False
    update_clock()
    print("Clock started!")


def update_clock():
    global clock_running, clock_hours, clock_minutes, clock_blink
    if not clock_running:
        return

    # Blink colon every second
    clock_blink = not clock_blink
    display.numbers(clock_hours, clock_minutes, sep=clock_blink)

    # Update label
    time_str = f"{clock_hours:02d}:{clock_minutes:02d}"
    clock_label.config(text=time_str)

    # Increment time every 60 seconds
    current_second = int(time.time()) % 60
    if current_second == 0:
        clock_minutes += 1
        if clock_minutes >= 60:
            clock_minutes = 0
            clock_hours = (clock_hours + 1) % 24

    root.after(1000, update_clock)


def stop_clock():
    """Stop the clock display"""
    global clock_running
    if not clock_running:
        messagebox.showinfo("Info", "Clock is not running!")
        return

    clock_running = False
    display.show('STOP')
    print("Clock stopped.")


# Create main window
root = tk.Tk()
root.title("TM1637 Controller")
root.geometry("400x450")
root.resizable(False, False)

# ttk style
style = ttk.Style(root)
style.configure("TButton", padding=6, font=("Segoe UI", 10))
style.configure("TLabel", font=("Segoe UI", 10))
style.configure("Title.TLabel", font=("Segoe UI", 12, "bold"))

# Top: title
title = ttk.Label(root, text="TM1637 Controller", style="Title.TLabel")
title.grid(row=0, column=0, columnspan=2, pady=(10, 6))

# Entry row
entry_label = ttk.Label(root, text="Input (text/HH:MM/num):")
entry_label.grid(row=1, column=0, columnspan=2, sticky="w", padx=12)
entry = ttk.Entry(root, font=("Segoe UI", 12))
entry.grid(row=2, column=0, columnspan=2, sticky="we", padx=12, pady=(0, 8))

# Primary action buttons (big, two-column)
btn_frame = ttk.Frame(root)
btn_frame.grid(row=3, column=0, columnspan=2, sticky="we", padx=8)

# Use a 2x3 grid inside btn_frame
btn_frame.columnconfigure((0, 1), weight=1)

ttk.Button(btn_frame, text="Test Display", command=test_display).grid(row=0, column=0, padx=6, pady=6, sticky="we")
ttk.Button(btn_frame, text="Display Text", command=show_text).grid(row=0, column=1, padx=6, pady=6, sticky="we")
ttk.Button(btn_frame, text="Scroll Text", command=scroll_text).grid(row=1, column=0, padx=6, pady=6, sticky="we")
ttk.Button(btn_frame, text="Clear Display", command=clear_display).grid(row=1, column=1, padx=6, pady=6, sticky="we")
ttk.Button(btn_frame, text="Set Brightness", command=set_brightness).grid(row=2, column=0, padx=6, pady=6, sticky="we")
ttk.Label(btn_frame, text=" "*10+"Shaik Zubair Ahmad", font=("Segoe UI", 11, "bold")).grid(row=2, column=1, padx=6, pady=8, sticky="we")

# Small control row (increment / decrement)
small_frame = ttk.Frame(root)
small_frame.grid(row=4, column=0, columnspan=2, sticky="we", padx=12, pady=(6,0))
small_frame.columnconfigure((0,1,2), weight=1)

ttk.Button(small_frame, text="─", command=decrement_value).grid(row=0, column=0, sticky="we", padx=4)
ttk.Button(small_frame, text="Set Time", command=set_time).grid(row=0, column=1, sticky="we", padx=4)
ttk.Button(small_frame, text="+", command=increment_value).grid(row=0, column=2, sticky="we", padx=4)

# Separator
sep = ttk.Separator(root, orient="horizontal")
sep.grid(row=5, column=0, columnspan=2, sticky="we", pady=8, padx=8)

# Stopwatch & Clock area (compact)
status_frame = ttk.Frame(root)
status_frame.grid(row=6, column=0, columnspan=2, sticky="we", padx=12)
status_frame.columnconfigure(0, weight=1)
status_frame.columnconfigure(1, weight=1)

# Stopwatch column
sw_label = ttk.Label(status_frame, text="Stopwatch", font=("Segoe UI", 10, "bold"))
sw_label.grid(row=0, column=0, sticky="w")
stopwatch_label = ttk.Label(status_frame, text="00:00", font=("Segoe UI", 14))
stopwatch_label.grid(row=1, column=0, sticky="w", pady=(4,0))

ttk.Button(status_frame, text="Start SW", command=start_stopwatch).grid(row=2, column=0, sticky="we", pady=6)
ttk.Button(status_frame, text="Stop SW", command=stop_stopwatch).grid(row=3, column=0, sticky="we")

# Clock column
clock_label_title = ttk.Label(status_frame, text="Clock", font=("Segoe UI", 10, "bold"))
clock_label_title.grid(row=0, column=1, sticky="e")
clock_label = ttk.Label(status_frame, text="--:--", font=("Segoe UI", 14))
clock_label.grid(row=1, column=1, sticky="e", pady=(4,0))

ttk.Button(status_frame, text="Start Clock", command=start_clock).grid(row=2, column=1, sticky="we", pady=6)
ttk.Button(status_frame, text="Stop Clock", command=stop_clock).grid(row=3, column=1, sticky="we")

# Bottom spacer (for touch-friendly padding)
root.grid_rowconfigure(7, weight=1)

# Make columns expand to fill width
root.grid_columnconfigure(0, weight=1)
root.grid_columnconfigure(1, weight=1)

# Focus the entry initially
entry.focus_set()

# Start mainloop
root.mainloop()


