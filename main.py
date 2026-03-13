import cv2
import matplotlib.pyplot as plt
import numpy as np

# Configuration constants
SHOW_GUI = True
DEBUG = True
NUM_FRAMES_FOR_AVERAGE = 100
MOTION_THRESHOLD = 0.6
RESIZE_DIMENSIONS = (150, 100)
HISTOGRAM_BINS = 256
HISTOGRAM_RANGE = (0, 255)
HISTOGRAM_YLIM = 300

def setup_gui():
    """Initialize matplotlib GUI for visualization."""
    plt.ion()
    fig, (ax, ax1) = plt.subplots(1, 2, figsize=(10, 5))
    _, _, bar_container = ax.hist([], bins=HISTOGRAM_BINS, range=HISTOGRAM_RANGE, color='gray')
    ax.set_title("Grayscale Histogram")
    ax.set_ylim(0, HISTOGRAM_YLIM)
    return fig, ax, ax1

def initialize_tracking():
    """Initialize variables for motion tracking."""
    brightness_history = np.zeros(NUM_FRAMES_FOR_AVERAGE)
    delta_mean_max = 0
    frame_count = 0
    return brightness_history, delta_mean_max, frame_count

def process_frame(frame, brightness_history, frame_count):
    """Process a single frame: convert to gray, resize, calculate mean."""
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    resized_gray = cv2.resize(gray, RESIZE_DIMENSIONS)
    current_brightness = resized_gray.mean()
    brightness_history[frame_count] = current_brightness
    return resized_gray, current_brightness

def calculate_motion(current_brightness, brightness_history, delta_mean_max):
    """Calculate normalized delta mean for motion detection."""
    avg_brightness = brightness_history.mean()
    delta_mean = abs(current_brightness - avg_brightness)
    delta_mean_max = max(delta_mean, delta_mean_max * 0.95, 2)  # Decay for adaptation
    normalized_delta = delta_mean / delta_mean_max if delta_mean_max > 0 else 0
    return delta_mean, delta_mean_max, normalized_delta, avg_brightness

def update_gui(ax, ax1, resized_gray, current_brightness, avg_brightness, normalized_delta):
    """Update matplotlib GUI with current frame data."""
    # Histogram
    ax.cla()
    ax.hist(resized_gray.ravel(), bins=HISTOGRAM_BINS, range=HISTOGRAM_RANGE, color='gray')
    ax.set_title("Grayscale Histogram")
    ax.set_ylim(0, HISTOGRAM_YLIM)
    px_arr_mean = np.full(HISTOGRAM_BINS, current_brightness)
    ax.plot(np.arange(HISTOGRAM_BINS), px_arr_mean, 'r')

    # Brightness plot
    ax1.cla()
    ax1.set_title("Average Brightness")
    ax1.set_ylim(0, 255)
    ax1.set_xlim(0, 255)
    ax1.axhline(current_brightness, color='r', linestyle='-')
    ax1.axhline(avg_brightness, color='gray', linestyle='--')

    # Status text
    status_text = "HAREKET VAR!" if normalized_delta > MOTION_THRESHOLD else "Sakin"
    status_color = 'red' if normalized_delta > MOTION_THRESHOLD else 'green'
    ax.text(10, 270, status_text, color=status_color, fontsize=12, fontweight='bold',
            bbox=dict(facecolor='white', alpha=0.5))

    plt.pause(0.001)

def print_debug_info(current_brightness, avg_brightness, delta_mean, normalized_delta, delta_mean_max):
    """Print debug information if DEBUG is enabled."""
    if DEBUG:
        print("-" * 30)
        print(f"Ortalama Parlaklık: {current_brightness:.2f}")
        print(f"Ortalama Parlaklık (Son {NUM_FRAMES_FOR_AVERAGE} Kare): {avg_brightness:.2f}")
        print(f"Delta Mean: {delta_mean:.2f}")
        print(f"Normalized Delta Mean: {normalized_delta:.2f}")
        print(f"Delta Mean Max: {delta_mean_max:.2f}")
        print("-" * 30)

def capture_video():
    """Main function to capture video and detect motion."""
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open video capture.")
        return

    brightness_history, delta_mean_max, frame_count = initialize_tracking()

    if SHOW_GUI:
        fig, ax, ax1 = setup_gui()

    try:
        while True:
            ret, frame = cap.read()
            if not ret:
                break

            resized_gray, current_brightness = process_frame(frame, brightness_history, frame_count)
            delta_mean, delta_mean_max, normalized_delta, avg_brightness = calculate_motion(
                current_brightness, brightness_history, delta_mean_max)

            if normalized_delta > MOTION_THRESHOLD:
                print("Hareket Algılandı! Normalized Delta Mean:", normalized_delta)

            if SHOW_GUI:
                update_gui(ax, ax1, resized_gray, current_brightness, avg_brightness, normalized_delta)
                cv2.imshow('live_frame', resized_gray)

            print_debug_info(current_brightness, avg_brightness, delta_mean, normalized_delta, delta_mean_max)

            frame_count = (frame_count + 1) % NUM_FRAMES_FOR_AVERAGE

            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
    finally:
        cap.release()
        cv2.destroyAllWindows()
        if SHOW_GUI:
            plt.close('all')

if __name__ == "__main__":
    capture_video()

def main():
    capture_video()

if __name__ == "__main__":
    main()