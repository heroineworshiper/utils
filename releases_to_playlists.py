#!/usr/bin/env python3

# show the contents of the gootube playlists listed in a "releases" page


import sys
import subprocess

def main():
    if len(sys.argv) != 2:
        print(f"Usage: {sys.argv[0]} <file>", file=sys.stderr)
        sys.exit(1)


    playlists = []

    filename = sys.argv[1]
#    needle = b"watch?"
    needle = b"\\u0026list="
    quotes = b"\""
    url_prefix = "https://www.youtube.com"

    try:
        with open(filename, "rb") as f:
            data = f.read()
    except OSError as e:
        print(f"Error opening file: {e}", file=sys.stderr)
        sys.exit(1)

    offset = 0
    while True:
        pos = data.find(needle, offset)
        if pos == -1:
            break
#        print("0x%x" % pos)

        # Search left for the nearest quote
        left = -1
        for i in range(pos - 1, -1, -1):
            if data[i:i+1] in quotes:
                left = i
                break

        # Search right for the nearest quote
        right = -1
        for i in range(pos + len(needle), len(data)):
            if data[i:i+1] in quotes:
                right = i
                break

        if left != -1 and right != -1 and left < right:
            text = data[left + 1 : right]
            try:
                url = text.decode("utf-8")
                if(not url.startswith(url_prefix)):
                    url = url_prefix + url
                url = url.strip().replace(r"\u0026", "&")
                right = url.find("&pp=")
                if right != -1: 
                    url = url[:right]
                #print("playlist: " + url)
                

                if True:
                    left = url.find("list=")
                    stripped = url[left:]
                    if not stripped in [playlist for playlist in playlists]:
                        print(url)
                        playlists.append(stripped)

                        if True:
                            cmd = ["/root/yt-dlp/yt-dlp.sh", "--flat-playlist", "--print", "title", url]
                            try:
                                result = subprocess.run(
                                    cmd,
                                    capture_output=True,
                                    text=True,
                                    check=True,
                                )
                                # Print the titles (one per line from yt-dlp)
                                lines = result.stdout.split("\n")
                                for line in lines:
                                    print("\t" + line)
                            except subprocess.CalledProcessError as e:
                                print(f"Error processing '{url}':", file=sys.stderr)
                                print(e.stderr, file=sys.stderr, end="")
                            except FileNotFoundError:
                                print("Error: yt-dlp not found. Make sure it is installed and in your PATH.", file=sys.stderr)
                                sys.exit(1)


            except UnicodeDecodeError:
                print(text.decode("utf-8", errors="replace"))

        offset = pos + 1  # continue searching after this match

if __name__ == "__main__":
    main()
    
