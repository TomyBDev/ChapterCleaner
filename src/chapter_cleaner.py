import pathlib
import zipremove as zipfile

import typer
import re
from typing_extensions import Annotated

EXT = ".cbz"
COMIC_INFO = "ComicInfo.xml"
CHAPTER_MIN = 0
CHAPTER_MAX = 9999


def chapter_cleaner(input_str: str,
                    volume: Annotated[int, typer.Option("--volume", "-v", min=1)] = None,
                    lower_bound: Annotated[int, typer.Option("--lower-bound", "-l", min=0)] = None,
                    upper_bound: Annotated[int, typer.Option("--upper-bound", "-u", min=0)] = None):
    volume_str = f" v{volume:02d}" if volume is not None else ""
    lower_bound = lower_bound or CHAPTER_MIN
    upper_bound = upper_bound or CHAPTER_MAX

    typer.echo(f"Input: {input_str}")

    try:
        if lower_bound > upper_bound:
            raise ValueError("Lower bound must be less than upper bound")

        files = get_files(input_str, lower_bound, upper_bound)

        for file in files:
            clean_status = clean_comic_info(file)
            rename_status = rename_file(file, volume_str)
            typer.echo(f"{file.name} --> Clean: {clean_status}, Rename: {rename_status}")

    except ValueError as e:
        typer.echo(e)
        raise typer.Exit(code=1)

def get_files(file_str: str, lb: int, ub: int):
    file_path = pathlib.Path(file_str)

    if file_path.is_file():
        if file_path.suffix != EXT:
            raise ValueError("Only cbz files are supported")
        return [file_path]

    if not file_path.is_dir():
        raise ValueError("Invalid input")

    files = list(file_path.glob(f"*{EXT}"))
    if len(files) == 0:
        raise ValueError("No files found")

    files = [f for f in files if f.is_file() and lb <= get_chapter_number(f.name) <= ub]

    if len(files) == 0:
        raise ValueError("No files in chapter bound found")

    files.sort(key=lambda f: get_chapter_number(f.name))

    return files

def get_chapter_number(file_name: str):
    match = re.search(r"c(\d+)", file_name)
    if match is None:
        return -1
    return int(match.group(1))

def get_chapter_info(file_name: str):  # New function
    match = re.search(r"c(\d+)", file_name)
    if match is None:
        return None, None
    return int(match.group(1)), file_name[:match.start(0) - 1]

def clean_comic_info(file_name):
    try:
        with zipfile.ZipFile(file_name, 'a') as zf:
            zf.remove(COMIC_INFO)
            zf.repack()
        return "Cleaned"
    except KeyError:
        return "Not found"

def rename_file(file_name, volume_str: str):
    try:
        # Remove Square Brackets
        name = re.sub(r'\s*\[.*?\]', '', file_name.stem)

        # Get chapter number and Series Title
        chapter_number, series_title = get_chapter_info(name)

        # Remove Volume Number from Series Title
        series_title = re.sub(r' v(\d+)', '', series_title)

        # Format chapter number
        chapter_string = f" c{chapter_number:03d}"

        # Rename file
        new_name = f"{series_title}{volume_str}{chapter_string}{EXT}"
        file_name.rename(file_name.with_name(new_name))

        return "Renamed"
    except ValueError:
        return "Failed"