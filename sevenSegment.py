import tm1637
import time

print("Seven segment LCD Display tm1637 script started")


# Create TM1637 object (CLK=GPIO21, DIO=GPIO20)
print("Setting clk as GPIO pin 21 and dio as 20")
display = tm1637.TM1637(clk=21, dio=20)

# Blinky ON/OFF
# Turn colon ON
display.numbers(12, 34, sep=True)
time.sleep(2)

# Turn colon OFF
display.numbers(12, 34, sep=False)
time.sleep(2)


# Set brightness level (0–7)
print("Setting display brightness at level 5")
display.brightness = 5



# Clear the display first
print("Clearing display")
display.show('    ')


# Display a message
print("Displaying message PiHi")
display.show('PiHi')
time.sleep(2)

# Display numbers
print("Displaying number 1234")
display.number(1234)
time.sleep(2)

# Countdown demo
print("Counting numbers from 9 to 0")
for i in range(9, -1, -1):
    display.number(i)
    time.sleep(0.5)


# Done
print("Displaying message donE")
display.show('donE')
time.sleep(2)

# Display Zubair
text = " Zubair "  # Add spaces for smooth scrolling

cycles = 0
print("Showing 5 cycles of Zubair text scrolling")
while cycles < 5:  # Stop after 5 full scrolls
    for i in range(len(text) - 3):
        display.show(text[i:i+4])
        time.sleep(0.5)
    cycles += 1
    
print("Resetting display")
display.show('    ')



