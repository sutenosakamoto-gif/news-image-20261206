# main.py - entrypoint for news-image-20261206.
# The page is rendered at build time (see render.py) and committed as
# page.png; this entrypoint emits it as the entry image (entry.png),
# byte-identical on every run. No network, no inputs, no state.
import os
import shutil

HERE = os.path.dirname(os.path.abspath(__file__))


def main():
    src = os.path.join(HERE, "page.png")
    dst = os.path.join(os.getcwd(), "entry.png")
    shutil.copyfile(src, dst)


if __name__ == "__main__":
    main()
