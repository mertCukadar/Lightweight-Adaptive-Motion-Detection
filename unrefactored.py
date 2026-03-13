import cv2
import matplotlib.pyplot as plt
import numpy as np

SHOW_GUI = True 
DEBUG = True

n_mean = 100
arr_mean_list = np.zeros(n_mean)


def capture_video():
    delta_mean = 0
    d_mean_max = 0
    normalized_d_mean = 0
    frame_count = 0
    cap = cv2.VideoCapture(0) 

    if SHOW_GUI:
        plt.ion() 
        fig, (ax, ax1) = plt.subplots(1,2, figsize=(10, 5))
        _, _, bar_container = ax.hist([], bins=256, range=(0, 255), color='gray')
        ax.set_title("Grayscale Histogram")
        ax.set_ylim(0, 300)

    while True:
        ret, frame = cap.read() 
        if not ret:
            break

      
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        resized_gray = cv2.resize(gray, (150, 100))
        px_arr_mean = np.full(255, resized_gray.mean())

        arr_mean_list[frame_count] = resized_gray.mean()
        frame_count += 1

        if frame_count >= n_mean:
            frame_count = 0

        delta_mean = abs(resized_gray.mean() - arr_mean_list.mean())
        if delta_mean > d_mean_max:
            d_mean_max = delta_mean
        else:
            d_mean_max = max(d_mean_max * 0.95, 2) #decays d_mean_max to adapting change in lighting conditions
        
        # 0-1 normalisation for delta_mean
        if d_mean_max > 0:
            normalized_d_mean = delta_mean / d_mean_max
        else:
            normalized_d_mean = 0

        if normalized_d_mean > 0.6: 
            print("Hareket Algılandı! Normalized Delta Mean:", normalized_d_mean)
            

        if SHOW_GUI:
            cv2.imshow('live_frame', resized_gray)
            
            ax.cla() 
            ax.hist(resized_gray.ravel(), bins=256, range=(0, 255), color='gray')
            ax.set_title("Grayscale Histogram")
            ax.set_ylim(0, 300)
            ax.plot(np.arange(255), px_arr_mean, 'r') 

            
            ax1.cla() 
            ax1.set_title("Average Brightness")
            ax1.set_ylim(0, 255)
            ax1.set_xlim(0, 255) 
            ax1.axhline(resized_gray.mean(), color='r', linestyle='-') 
            ax1.axhline(arr_mean_list.mean(), color='gray', linestyle='--')

            status_text = "HAREKET VAR!" if normalized_d_mean > 0.6 else "Sakin"
            status_color = 'red' if normalized_d_mean > 0.6 else 'green'
            
            ax.text(10, 270, status_text, color=status_color, fontsize=12, fontweight='bold', 
                    bbox=dict(facecolor='white', alpha=0.5)) 

            if DEBUG:
                print("-" * 30)
                print(f"Ortalama Parlaklık: {resized_gray.mean():.2f}")
                print(f"Ortalama Parlaklık (Son {n_mean} Kare): {arr_mean_list.mean():.2f}")
                print(f"Delta Mean: {delta_mean:.2f}")
                print(f"Normalized Delta Mean: {normalized_d_mean:.2f}")
                print(f"Delta Mean Max: {d_mean_max:.2f}")
                print("-" * 30)

            plt.pause(0.001) 
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        else:
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

    cap.release()
    cv2.destroyAllWindows()
    plt.close('all')

def main():
    capture_video()

if __name__ == "__main__":
    main()