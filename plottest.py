import matplotlib.pyplot as plt
import numpy as np

# Initial data for two lines
x = np.linspace(0, 2 * np.pi, 100)
y1 = np.sin(x)
y2 = np.cos(x)

# Create the initial plot
plt.ion() # Turn on interactive mode for dynamic updates
fig, ax = plt.subplots()
line1, = ax.plot(x, y1, 'r-', label='Line 1') # Note the comma to unpack the list
line2, = ax.plot(x, y2, 'b--', label='Line 2')
ax.legend()
plt.title("Updating Two Lines")
plt.xlabel("X-axis")
plt.ylabel("Y-axis")
plt.show()

# Simulate updates
for i in range(1, 10):
    # Generate new data for the lines
    new_y1 = np.sin(x + i * 0.1)
    new_y2 = np.cos(x + i * 0.1)

    # Update the data of the existing Line2D objects
    line1.set_ydata(new_y1)
    line2.set_ydata(new_y2)

    # Redraw the canvas to reflect the changes
    fig.canvas.draw()
    fig.canvas.flush_events() # Process GUI events
    plt.pause(0.1) # Pause for a short duration