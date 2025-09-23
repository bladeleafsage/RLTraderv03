import time
import sys

def msgCollapse(d):
    dc = ""
    for key in d.keys():
        val = d[key]
        dc += f"{key}={val}"

    return dc

def update_in_place(data):
    sys.stdout.write('\033[F')  # Move cursor to the beginning of the line
    sys.stdout.write('\033[K')  # Clear line from cursor to end
    print(data)
    sys.stdout.flush()

i = 0
while True:
    data = f"Data update: {i} \n"
    update_in_place(data)
    i += 1
    time.sleep(0.5)
