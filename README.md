YouTube Downloader (Parallel Version)

Description

This is a powerful, parallel-processing YouTube downloader written in Python. It allows you to download a single video, a full playlist, or an entire channel's video library using multiple threads to speed up the process.

It is designed to be run from the command line and will guide you through the process, prompting for all necessary information. For each download session, it creates a unique, timestamped folder (e.g., MyVideoTitle_2025-11-15_16-45-00) to keep your downloads perfectly organized.

Features

Download Types: Supports downloading single videos, full playlists, or entire channels.

Parallel Processing: Uses a user-defined number of worker threads to download multiple videos at once, dramatically speeding up large downloads.

Format Selection: Lets you choose your desired video format (mp4, mkv, webm, or best).

Organized Output: Automatically creates a unique, named, and timestamped folder for each download session.

Robust & Resilient: Built on yt-dlp to handle errors, retries, and format conversions seamlessly.

High Quality: Downloads the best available pre-combined 720p streams.

Cross-Platform: Works on Windows, macOS, and Linux (as long as prerequisites are met).

Prerequisites

This script has three requirements.

1. Python 3

You must have Python 3.6 or newer installed. You can download it from python.org.

2. The yt-dlp Python Library

This is the core library that handles the downloading. You can install it using pip:

pip install yt-dlp


3. FFmpeg (CRITICAL)

ffmpeg is a free, open-source tool for handling video and audio. yt-dlp uses it for format conversions (e.g., saving as MP4).

Your system MUST have ffmpeg installed and accessible from your command line.

Windows:

Download the ffmpeg binaries from gyan.dev (get the "full" build).

Extract the .zip file.

Inside, find the bin folder (which contains ffmpeg.exe).

You must add this bin folder to your system's PATH environment variable. (How-to guide).

macOS:
The easiest way is using Homebrew:

brew install ffmpeg


Linux (Debian/Ubuntu):

sudo apt update
sudo apt install ffmpeg


To check if it's installed correctly, open a new terminal or command prompt and type ffmpeg -version. If you see version information, you are good to go.

How to Use

Save the yt_channel_downloader.py file to your computer.

Open your terminal or command prompt.

Navigate to the directory where you saved the file.

Run the script:

python yt_channel_downloader.py


The script will prompt you for:

Download Type: (Video, Playlist, or Channel)

The URL: (e.g., a video link, playlist link, or channel link)

Video Format: (e.g., 1 for MP4)

Base Output Directory: (Where your new, timestamped folder will be created)

Number of Workers: (e.g., 4 for four parallel downloads)

The script will then create the session folder and begin downloading.

Reporting Issues

If you encounter a bug or have a feature request, please open an issue on GitHub. Please include steps to reproduce the bug and the full error message, if any.

Contributing

Contributions are welcome! If you'd like to improve the script, please follow these steps:

Fork the repository.

Create a new branch for your feature (git checkout -b feature/AmazingFeature).

Commit your changes (git commit -m 'Add some AmazingFeature').

Push to the branch (git push origin feature/AmazingFeature).

Open a Pull Request.

License

This project is licensed under the MIT License - see the LICENSE file (you will need to create this) for details.

Disclaimer

Please be responsible and respect copyright. Only download content that you have the right to, or that is in the public domain.
