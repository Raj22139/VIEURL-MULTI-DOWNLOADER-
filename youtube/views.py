


from django.shortcuts import render
from .forms import YoutubeForm
from django.http import FileResponse, HttpResponse
import yt_dlp
import os
import uuid
import shutil


def index(request):
    if request.method == 'POST':
        form = YoutubeForm(request.POST)
        url = request.POST.get('url')
        quality = request.POST.get('quality')
        platform = request.POST.get('platform', 'youtube')
        action = request.POST.get('action', 'video')

        if not url:
            return HttpResponse("URL required", status=400)

        # Create downloads folder if not exists
        if not os.path.exists('downloads'):
            os.makedirs('downloads')

        # Generate a unique file ID
        unique_id = str(uuid.uuid4())

        try:

            # ===============================
            # STEP 1 → ONLY FETCH QUALITY LIST
            # ===============================
            if  not quality  and action != "thumbnail":

                ydl_opts = {"quiet": True, "skip_download": True}

                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(url, download=False)

                # ------ FOR VIDEO ------
                if action == "video":
                    formats = [
                        f for f in info["formats"]
                        if f.get("vcodec") != "none"
                        and f.get("acodec") != "none"
                        and f.get("ext") == "mp4"
                        and f.get("height")  # must have height
                    ]

                    qualities = [{
                        "format_id": f["format_id"],
                        "resolution": f.get("format_note") or f'{f.get("height")}p',
                        "filesize": f.get("filesize") or f.get("filesize_approx"),
                        "ext": f.get("ext"),
                    } for f in formats]

                # ------ FOR AUDIO ------
                elif action == "audio":
                    formats = [
                        f for f in info["formats"]
                        if f.get("acodec") != "none"
                        and f.get("vcodec") == "none"
                    ]

                    qualities = [{
                        "format_id": f["format_id"],
                        "resolution": f"{f.get('abr', 'Unknown')}kbps",
                        "filesize": f.get("filesize") or f.get("filesize_approx"),
                        "ext": "mp3",
                    } for f in formats]

                return render(request, "youtube/index.html", {
                    "form": form,
                    "qualities": qualities,
                    "url": url,
                    "action": action,
                    "platform": platform
                })

            # ===============================
            # STEP 2 → DOWNLOAD CONTENT
            # ===============================
            # ------ DOWNLOAD THUMBNAIL ------
            if action == "thumbnail":
                thumb_path = f"downloads/{unique_id}.jpg"

                ydl_opts = {
                    "outtmpl": thumb_path,
                    "writethumbnail": True,
                    "skip_download": True,
                }

                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.download([url])

                # Find downloaded thumbnail
                for file in os.listdir("downloads"):
                    if file.startswith(unique_id):
                        thumb = f"downloads/{file}"
                        return FileResponse(open(thumb, "rb"), as_attachment=True, filename=f"thumbnail.jpg")

                return HttpResponse("Thumbnail not found", status=500)

            # ------ DOWNLOAD VIDEO ------
            if action == "video":
                output_path = f"downloads/{unique_id}.%(ext)s"

                ydl_opts = {
                    "outtmpl": output_path,
                    "format": quality,
                    "merge_output_format": "mp4",
                }

                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.download([url])

                # Find downloaded file
                for file in os.listdir("downloads"):
                    if file.startswith(unique_id):
                        fpath = f"downloads/{file}"
                        return FileResponse(open(fpath, "rb"), as_attachment=True, filename="video.mp4")

            # ------ DOWNLOAD AUDIO (MP3) ------
            if action == "audio":
                output_path = f"downloads/{unique_id}.%(ext)s"

                ydl_opts = {
                    "outtmpl": output_path,
                    "format": quality,
                    "postprocessors": [{
                        "key": "FFmpegExtractAudio",
                        "preferredcodec": "mp3",
                        "preferredquality": "192",
                    }],
                }

                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    ydl.download([url])

                # Find final MP3 file
                for file in os.listdir("downloads"):
                    if file.startswith(unique_id) and file.endswith(".mp3"):
                        fpath = f"downloads/{file}"
                        return FileResponse(open(fpath, "rb"), as_attachment=True, filename="audio.mp3")

            return HttpResponse("File creation failed", status=500)

        except Exception as e:
            return HttpResponse(f"Error: {str(e)}", status=500)

    # GET request
    return render(request, "youtube/index.html", {"form": YoutubeForm()})


def about(request):
    return render(request, "youtube/about.html")

def feedback(request):
    return render(request, "youtube/feedback.html")

def privacy_policy(request):
    return render(request, "youtube/privacy_policy.html")

def terms(request):
    return render(request, "youtube/terms.html")

def disclaimer(request):
    return render(request, "youtube/disclaimer.html")

