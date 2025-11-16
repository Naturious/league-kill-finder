from datetime import timedelta
import cv2
from cv2.gapi.streaming import timestamp
import pytesseract
import re
import os
from moviepy import VideoFileClip


def extract_text_from_frame(frame):
    """Extract text from a frame using Tesseract OCR."""
    inv = cv2.bitwise_not(frame)
    # text = pytesseract.image_to_string(inv, config = '--psm 6')  # Extract text
    text = pytesseract.image_to_string(inv, config='--psm 6 -c tessedit_char_whitelist=0123456789/')
    return text


VIDEO_PATH = "gameplay.mp4"  # Change to your actual video path

def kills(timestamp):
    cap = cv2.VideoCapture(VIDEO_PATH)
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))

    cap.set(cv2.CAP_PROP_POS_FRAMES, timestamp * fps)
    ret, frame = cap.read() # Skip frames
    if ret:
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        kda = extract_kda(frame)
        if kda is None:
            return None
        return kda.get("kills")
    else:
        print("No frame found.")
        return None

def extract_timestamps():
    """Return timstamps of each kill event in the video."""
    """This will use a divide and conquer approach to extract the timestamps."""
    cap = cv2.VideoCapture(VIDEO_PATH)
    fps = int(cap.get(cv2.CAP_PROP_FPS))
    total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    duration = total_frames / fps  # Total video duration in seconds
    print(f"Video duration: {duration} seconds, {total_frames} frames")
 
    n = int(duration)
    def find_left_bound(lo, hi):
        while lo < hi:
            mid = (lo + hi) // 2
            if kills(mid) is None:
                lo = mid + 1
            else:
                hi = mid
        return lo if kills(lo) is not None else None

    def find_right_bound(lo, hi):
        while lo < hi:
            mid = (lo + hi + 1) // 2
            if kills(mid) is None:
                hi = mid - 1
            else:
                lo = mid
        return lo if kills(lo) is not None else None

    left = find_left_bound(0, n - 1)
    right = find_right_bound(0, n - 1)

    if left is None or right is None or left >= right:
        return []

    changes = set()
    stack = [(left, right)]

    while stack:
        lo, hi = stack.pop()

        if lo >= hi:
            continue

        lo_kill = kills(lo)
        hi_kill = kills(hi)

        if lo_kill == hi_kill:
            continue

        mid = (lo + hi) // 2
        print(f"At timestamp {mid}")
        mid_kill = kills(mid)
        mid_minus_kill = kills(mid - 1) if mid - 1 >= 0 else None
        mid_plus_kill = kills(mid + 1) if mid + 1 < n else None

        if mid_kill is not None and mid_minus_kill is not None and mid_kill != mid_minus_kill:
            changes.add(mid)

        if mid_kill is not None and mid_plus_kill is not None and mid_kill != mid_plus_kill:
            changes.add(mid + 1)

        stack.append((lo, mid - 1))
        stack.append((mid + 1, hi))

    return sorted(changes)

def cut_timestamps(video_path, output_folder, timestamps, clip_length=10):
    """Extract 10-second clips before each kill event."""
    os.makedirs(output_folder, exist_ok=True)

    duration = 1500
    # Extract clips using moviepy
    video = VideoFileClip(video_path)
    for i, timestamp in enumerate(timestamps):
        start_time = max(0, timestamp-clip_length)  # Ensure start time is within video duration
        end_time = min(start_time + clip_length, duration)
        clip = video.subclipped(start_time, end_time)
        output_filename = os.path.join(output_folder, f"kill_clip_{i + 1}.mp4")
        clip.write_videofile(output_filename, codec="libx264")
        print(f"Saved clip: {output_filename}")

    print("All kill clips extracted!")


def get_frame(cap, n_seconds: int):
    FPS = cap.get(cv2.CAP_PROP_FPS)
    count = FPS * n_seconds
    cap.set(cv2.CAP_PROP_POS_FRAMES, count)
    ret, frame = cap.read() # Skip frames
    if ret:
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        return frame
    else:
        print("No frame found.")
        return None

def extract_kda(frame):
    kda_zone = frame[0:30, 1665:1740]  # Extract text from a specific region
    # TODO: FIX THIS: IT'S DETECTINNG 0 as o'
    text = extract_text_from_frame(kda_zone)
    print(f"Text: {text}")
    match = re.search(r'\d+/\d+/\d+', text)
    if match is None:
        print("No match found.")
        print("This frame is likely not from a game stream")
        print("This is the text anyways:", text)
        return None
    kda = match.group().split('/')
    kda = list(map(int, kda))
    return {
        "kills": kda[0],
        "deaths": kda[1],
        "assists": kda[2]
    }

# Example usage

if __name__ == "__main__":
    # Get random frame from video
    # cap = cv2.VideoCapture("gameplay.mp4")
    # frame = get_frame(cap, 120)
    # kills_text = extract_kills(frame)
    # print(f"Kills: {kills_text}")
    #
    # exit(0)
    # video_path = "gameplay.mp4"  # Change to your actual video path
    # output_folder = "kill_clips"
    # # # timestamps = extract_kill_clips(video_path, output_folder)
    # # timestamps = [400, 960, 1190, 1870, 1880]
    # timestamps = [393, 954, 959, 1187]
    #
    # cut_timestamps(video_path, output_folder, timestamps)
    #
    # timestamps = extract_timestamps()
    # print(timestamps)
    # Test with a new video
    VIDEO_PATH = "gameplay_test.mp4"
    output_folder = "kill_clips_test"

    timestamps = extract_timestamps()
    print(timestamps)
    cut_timestamps(VIDEO_PATH, output_folder, timestamps)

