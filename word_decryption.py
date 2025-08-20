import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import pandas as pd
import numpy as np
import sys

# verify csv columns:
def verify_cols(csv):
    if 'timestamp' not in csv.columns or 'velocity_x' not in csv.columns or 'velocity_y' not in csv.columns:
        raise ValueError("Missing required columns.")

def main():
    # check if file is passed as an arg
    if len(sys.argv) != 2:
        print("python .\word_decryption.py <csv_file>")
        sys.exit(1)

    # retrieve file path
    filepath = sys.argv[1]

    # load csv and verify correct columns
    df = pd.read_csv(filepath)
    verify_cols(df)

    # define starting position
    x, y = [0], [0]

    # calculate positions
    for dx, dy in zip(df['velocity_x'], df['velocity_y']):
        x.append(x[-1] + dx)
        y.append(y[-1] + dy)

    # drop initial position
    df["x"] = x[1:]
    df["y"] = y[1:]

    # invert y-axis
    df["y"] = -df["y"]

    # break if both velocities are 0
    is_break = (df['velocity_x'] == 0) & (df['velocity_y'] == 0)
    n = len(df)

    # compute last break index
    last_break_idx = np.empty(n, dtype=int)
    last = -1
    for i in range(n):
        if is_break.iat[i]:
            last = i
        last_break_idx[i] = last

    # setup plot
    fig, ax = plt.subplots(figsize=(6,6))
    ax.invert_yaxis()
    ax.axis("equal")
    ax.set_xlim(df["x"].min()-10, df["x"].max()+10)
    ax.set_ylim(df["y"].min()-10, df["y"].max()+10)
    (line,) = ax.plot([], [], lw=2)

    # animation functions
    def init():
        line.set_data([], [])
        return line,
    
    def update(i):
        # clear frame if break
        if is_break.iat[i]:
            line.set_data([], [])
            return line,

        # draw from last sample break 
        start = last_break_idx[i] + 1
        line.set_data(df["x"].iloc[start:i+1], df["y"].iloc[start:i+1])
        return line,
    
    # create animation
    ani = FuncAnimation(fig, update, frames=len(df), init_func=init, interval=-1, blit=True)
    plt.show()

main()