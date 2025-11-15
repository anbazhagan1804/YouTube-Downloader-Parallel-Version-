#!/usr/bin/env python3

"""
YouTube Downloader (Parallel Version)

A Python script to download a single video, a playlist, or a full channel
in parallel, using a pool of worker threads. It downloads media in a
user-selected format (e.g., mp4, mkv, webm).

It creates a unique folder for each download session named after the
target (video/playlist/channel) and the time of download.

This script requires the 'yt-dlp' Python library and the 'ffmpeg'
executable to be installed and available in the system's PATH.
"""

import yt_dlp
import sys
import os
import threading
import queue
import datetime
from typing import List, Dict, Any, Tuple


def get_user_input():
    """
    Prompts the user for download type, URL, format, base output directory, and worker count.

    Returns:
        tuple: (download_type, url, selected_format, base_output_dir, num_workers)
               or (None, None, None, None, None) on invalid input.
    """

    # 1. Get Download Type
    print("What do you want to download?")
    print("  1: A single video")
    print("  2: A playlist")
    print("  3: A full channel")
    type_choice = input("Enter choice (1-3): ").strip()

    type_map = {
        '1': 'video',
        '2': 'playlist',
        '3': 'channel'
    }
    download_type = type_map.get(type_choice)
    if not download_type:
        print("Error: Invalid choice.", file=sys.stderr)
        return None, None, None, None, None

    # 2. Get URL
    url = input(f"Enter the YouTube {download_type} URL: ").strip()
    if not url:
        print("Error: URL cannot be empty.", file=sys.stderr)
        return None, None, None, None, None

    # 3. Get Desired Format
    print("\nSelect desired video format:")
    print("  1: mp4 (Best quality, H.264/AAC, most compatible)")
    print("  2: mkv (Best quality, flexible container, preserves original streams)")
    print("  3: webm (Best quality, VP9/Opus, open-source)")
    print("  4: best (Let yt-dlp decide, may result in mixed formats)")

    format_choice = input("Enter choice (1-4): ").strip()
    format_map = {
        '1': 'mp4',
        '2': 'mkv',
        '3': 'webm',
        '4': 'best'
    }

    selected_format = format_map.get(format_choice)
    if not selected_format:
        print("Error: Invalid format choice.", file=sys.stderr)
        return None, None, None, None, None

    # 4. Get Base Output Directory
    default_dir = os.path.join(os.getcwd(), 'YouTube_Downloads')
    output_dir_prompt = f"Enter BASE output directory (default: {default_dir}): "
    base_output_dir = input(output_dir_prompt).strip()

    if not base_output_dir:
        base_output_dir = default_dir

    # 5. Get Number of Workers
    num_workers_str = input("Enter number of parallel downloads (e.g., 4): ").strip()
    try:
        num_workers = int(num_workers_str)
        if num_workers <= 0:
            raise ValueError
    except ValueError:
        print("Error: Invalid number of workers. Must be a positive integer.", file=sys.stderr)
        return None, None, None, None, None

    return download_type, url, selected_format, base_output_dir, num_workers


def sanitize_filename(name: str) -> str:
    """Sanitizes a string to be a valid folder/file name."""
    # Remove characters forbidden in Windows/Linux/macOS filenames
    forbidden_chars = r'<>:"/\|?*'
    sanitized = "".join(c for c in name if c not in forbidden_chars)
    # Replace spaces with underscores for cleaner folder names
    sanitized = sanitized.replace(' ', '_')
    return sanitized.strip() or "Unnamed_Download"


def get_target_details(download_type: str, url: str) -> Tuple[str, List[str]]:
    """
    Uses yt-dlp to extract the target's name (for the folder) and
    the list of video URLs to download.

    Returns:
        tuple: (folder_name, video_urls_list)
    """
    print("Fetching details for the URL... (This may take a moment)")
    ydl_opts = {
        'quiet': True,
        'extract_flat': True,  # Only get metadata, don't probe video details
        'ignoreerrors': True,
    }

    video_urls = []
    folder_name = "Download"

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)

            if download_type == 'video':
                folder_name = sanitize_filename(info.get('title', 'Video_Download'))
                video_urls = [info.get('webpage_url', url)]

            elif download_type == 'playlist':
                folder_name = sanitize_filename(info.get('title', 'Playlist_Download'))
                entries = info.get('entries', [])
                video_urls = [entry['url'] for entry in entries if entry and 'url' in entry]

            elif download_type == 'channel':
                folder_name = sanitize_filename(info.get('uploader') or info.get('title') or 'Channel_Download')
                entries = info.get('entries', [])
                video_urls = [entry['url'] for entry in entries if entry and 'url' in entry]

    except Exception as e:
        print(f"Error extracting details: {e}", file=sys.stderr)

    return folder_name, video_urls


def download_worker(video_queue: queue.Queue, ydl_opts: Dict[str, Any], print_lock: threading.Lock):
    """
    The target function for each worker thread.
    Pulls a URL from the queue and downloads it.
    """

    # Create a *new* YoutubeDL instance for this thread
    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        while True:
            try:
                # Get a URL from the queue
                url = video_queue.get_nowait()
            except queue.Empty:
                # No more items in queue, thread can exit
                break

            thread_name = threading.current_thread().name

            try:
                # Get video title for logging
                info_opts = {'quiet': True, 'extract_flat': True}
                with yt_dlp.YoutubeDL(info_opts) as info_ydl:
                    info = info_ydl.extract_info(url, download=False)
                    title = info.get('title', 'Unknown Title')

                with print_lock:
                    print(f"[{thread_name}] Starting: {title[:50]}...")

                # Download the video
                ydl.download([url])

                with print_lock:
                    print(f"[{thread_name}] FINISHED: {title[:50]}...")

            except Exception as e:
                with print_lock:
                    print(f"[{thread_name}] ERROR on video {url}: {e}", file=sys.stderr)
            finally:
                # Signal to the queue that this task is done
                video_queue.task_done()


def start_download_session(download_type, url, selected_format, base_output_dir, num_workers):
    """
    Configures yt-dlp and starts the parallel download process.
    """

    # --- Get Target Details ---
    folder_name, video_urls = get_target_details(download_type, url)

    if not video_urls:
        print("No videos found or error retrieving list. Exiting.")
        return

    print(f"Found {len(video_urls)} video(s) to download.")

    # --- Create the unique session folder ---
    try:
        timestamp = datetime.datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
        session_folder_name = f"{folder_name}_{timestamp}"

        # This is the final, unique directory for this run
        output_dir = os.path.join(base_output_dir, session_folder_name)

        if not os.path.exists(output_dir):
            os.makedirs(output_dir)
            print(f"Created session directory: {output_dir}")

    except OSError as e:
        print(f"Error: Could not create directory {output_dir}. {e}", file=sys.stderr)
        sys.exit(1)

    # --- Create Queue and populate it ---
    video_queue = queue.Queue()
    for vid_url in video_urls:
        video_queue.put(vid_url)

    # --- yt-dlp Configuration ---
    # This config will be passed to each thread
    # Use the new unique output_dir
    output_template = os.path.join(output_dir, '%(title)s - %(id)s.%(ext)s')

    ydl_opts = {
        'format': 'best[vcodec!=none][acodec!=none]/best',
        'outtmpl': output_template,
        'ignoreerrors': True,
        'nocheckcertificate': True,
        'postprocessors': [],
        'quiet': True,  # Suppress yt-dlp's own stdout
        'noprogress': True,  # We are doing our own logging
    }

    # --- Format Selection Logic ---
    if selected_format != 'best':
        ydl_opts['postprocessors'].append({
            'key': 'FFmpegVideoConvertor',
            'preferedformat': selected_format,
        })
    else:
        pass

    # --- Create Lock and Start Threads ---
    print_lock = threading.Lock()
    threads = []

    print(f"\nStarting {num_workers} download workers...")

    for i in range(num_workers):
        t = threading.Thread(
            target=download_worker,
            args=(video_queue, ydl_opts, print_lock),
            name=f"Worker-{i + 1}"
        )
        t.daemon = True  # Allows script to exit even if threads are stuck
        t.start()
        threads.append(t)

    # --- Wait for Queue to be Empty ---
    try:
        # This blocks the main thread until all items in the queue
        # have received a task_done() call.
        video_queue.join()

        print("\n" + "=" * 30)
        print("Download process finished.")
        print(f"All available media should be in: {output_dir}")
        print("=" * 30)

    except KeyboardInterrupt:
        print("\n\nUser interrupt detected! Stopping...")
        # Note: This will exit, but daemon threads will be killed.
        # A more complex setup would be needed to gracefully stop workers.
        sys.exit(1)


def main():
    print("=" * 30)
    print("   YouTube Downloader (Parallel Version)")
    print("=" * 30)
    print("NOTE: This script requires 'ffmpeg' to be installed and")
    print("      available in your system's PATH for format conversion.")
    print("-" * 30)

    user_choices = get_user_input()

    if not all(user_choices):
        print("Exiting due to invalid input.", file=sys.stderr)
        sys.exit(1)

    start_download_session(*user_choices)


if __name__ == "__main__":
    main()