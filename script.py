import os
import datetime
import shutil
from pypdf import PdfReader, PdfWriter
import fitz  # PyMuPDF


OUTPUT_DIR = "output"
RESET = "\033[0m"
BOLD = "\033[1m"
DIM = "\033[2m"
CYAN = "\033[96m"
BLUE = "\033[94m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"


def supports_color():
    return os.getenv("TERM") not in (None, "dumb") and os.isatty(1)


USE_COLOR = supports_color()


def create_output_folder():
    os.makedirs(OUTPUT_DIR, exist_ok=True)


def get_timestamp():
    return datetime.datetime.now().strftime("%Y%m%d_%H%M%S")


def get_pdf_files():
    return [
        file for file in os.listdir(".")
        if file.lower().endswith(".pdf")
    ]


def style(text, *codes):
    if not USE_COLOR:
        return text
    return f"{''.join(codes)}{text}{RESET}"


def terminal_width():
    return max(72, min(shutil.get_terminal_size(fallback=(100, 24)).columns, 120))


def hr(char="─"):
    return char * terminal_width()


def print_header(title, subtitle=None):
    width = terminal_width()
    print()
    print(style("┌" + "─" * (width - 2) + "┐", CYAN))
    print(style("│", CYAN) + style(title.center(width - 2), BOLD, CYAN) + style("│", CYAN))
    if subtitle:
        print(style("├" + "─" * (width - 2) + "┤", CYAN))
        print(style("│", CYAN) + style(subtitle.center(width - 2), DIM) + style("│", CYAN))
    print(style("└" + "─" * (width - 2) + "┘", CYAN))


def print_message(message, color=GREEN):
    print(style(message, color))


def print_error(message):
    print(style(message, RED, BOLD))


def ask_choice(prompt):
    return input(style(f"{prompt} ", BOLD, BLUE)).strip()


def show_pdf_files(pdf_files, include_all=False):
    print_header("SELECT PDF", f"{len(pdf_files)} file(s) found")
    for index, pdf in enumerate(pdf_files, start=1):
        number = style(f"{index:>2}", BOLD, CYAN)
        print(f"  {number}  {pdf}")
    next_option = len(pdf_files) + 1
    if include_all:
        number = style(f"{next_option:>2}", BOLD, YELLOW)
        print(f"  {number}  All PDFs")
        next_option += 1
    number = style(f"{next_option:>2}", BOLD, RED)
    print(f"  {number}  Exit")


def select_pdf(include_all=False):
    pdf_files = get_pdf_files()

    if not pdf_files:
        print_error("No PDF files found in the root folder.")
        return None

    show_pdf_files(pdf_files, include_all=include_all)

    try:
        choice = int(ask_choice("Enter PDF number:"))

        exit_option = len(pdf_files) + (2 if include_all else 1)
        if choice == exit_option:
            return None

        if include_all and choice == len(pdf_files) + 1:
            return pdf_files

        if choice < 1 or choice > len(pdf_files):
            print_error("Invalid PDF number.")
            return None

        return pdf_files[choice - 1]

    except ValueError:
        print_error("Please enter a valid number.")
        return None


def merge_pdfs():
    pdf_files = get_pdf_files()

    if len(pdf_files) < 2:
        print_error("At least 2 PDF files are required to merge.")
        return

    print_header("MERGE PDFS", "Merging all PDFs from root folder")

    writer = PdfWriter()

    for pdf in pdf_files:
        try:
            reader = PdfReader(pdf)

            for page in reader.pages:
                writer.add_page(page)

            print_message(f"Added: {pdf}", CYAN)

        except Exception as e:
            print_error(f"Failed to add {pdf}: {e}")

    output_file = os.path.join(
        OUTPUT_DIR,
        f"merged_{get_timestamp()}.pdf"
    )

    with open(output_file, "wb") as file:
        writer.write(file)

    print_message(f"Merged PDF saved at: {output_file}")


def split_pdf():
    selected_pdf = select_pdf(include_all=True)

    if selected_pdf is None:
        return

    try:
        pdf_files = selected_pdf if isinstance(selected_pdf, list) else [selected_pdf]

        for pdf_file in pdf_files:
            reader = PdfReader(pdf_file)

            output_folder = os.path.join(
                OUTPUT_DIR,
                f"split_{os.path.splitext(pdf_file)[0]}_{get_timestamp()}"
            )

            os.makedirs(output_folder, exist_ok=True)

            for page_number, page in enumerate(reader.pages, start=1):
                writer = PdfWriter()
                writer.add_page(page)

                output_file = os.path.join(
                    output_folder,
                    f"page_{page_number}.pdf"
                )

                with open(output_file, "wb") as file:
                    writer.write(file)

            print_message(f"PDF split completed: {pdf_file}")
            print_message(f"Files saved in: {output_folder}", CYAN)

    except Exception as e:
        print_error(f"Error while splitting PDF: {e}")


def compress_single_pdf(pdf_file):
    doc = fitz.open(pdf_file)
    output_file = os.path.join(
        OUTPUT_DIR,
        f"compressed_{os.path.splitext(pdf_file)[0]}_{get_timestamp()}.pdf"
    )

    doc.save(
        output_file,
        garbage=4,
        deflate=True,
        clean=True
    )
    doc.close()

    original_size = os.path.getsize(pdf_file) / 1024
    compressed_size = os.path.getsize(output_file) / 1024
    return output_file, original_size, compressed_size


def compress_pdf():
    selected_pdf = select_pdf(include_all=True)

    if selected_pdf is None:
        return

    try:
        if isinstance(selected_pdf, list):
            print_header("COMPRESS PDFS", "Compressing all PDFs from root folder")
            for pdf_file in selected_pdf:
                try:
                    output_file, original_size, compressed_size = compress_single_pdf(pdf_file)
                    print_message(f"Compressed: {pdf_file}", GREEN)
                    print_message(
                        f"  {original_size:.2f} KB -> {compressed_size:.2f} KB | {output_file}",
                        CYAN
                    )
                except Exception as e:
                    print_error(f"Failed to compress {pdf_file}: {e}")
            return

        output_file, original_size, compressed_size = compress_single_pdf(selected_pdf)
        print_message("PDF compression completed.")
        print_message(f"Original size: {original_size:.2f} KB", CYAN)
        print_message(f"Compressed size: {compressed_size:.2f} KB", CYAN)
        print_message(f"File saved at: {output_file}", CYAN)

    except Exception as e:
        print_error(f"Error while compressing PDF: {e}")


def extract_images_and_text():
    selected_pdf = select_pdf()

    if selected_pdf is None:
        return

    try:
        doc = fitz.open(selected_pdf)

        output_folder = os.path.join(
            OUTPUT_DIR,
            f"extracted_{os.path.splitext(selected_pdf)[0]}_{get_timestamp()}"
        )

        os.makedirs(output_folder, exist_ok=True)

        text_output = ""

        for page_index in range(len(doc)):
            page = doc[page_index]

            page_text = page.get_text()
            text_output += f"\n\n===== Page {page_index + 1} =====\n"
            text_output += page_text

            images = page.get_images(full=True)

            for image_index, image in enumerate(images, start=1):
                xref = image[0]
                base_image = doc.extract_image(xref)

                image_bytes = base_image["image"]
                image_extension = base_image["ext"]

                image_name = (
                    f"page_{page_index + 1}_image_{image_index}.{image_extension}"
                )

                image_path = os.path.join(output_folder, image_name)

                with open(image_path, "wb") as image_file:
                    image_file.write(image_bytes)

        text_file_path = os.path.join(output_folder, "extracted_text.txt")

        with open(text_file_path, "w", encoding="utf-8") as text_file:
            text_file.write(text_output)

        doc.close()

        print_message("Extraction completed.")
        print_message(f"Text and images saved in: {output_folder}", CYAN)

    except Exception as e:
        print_error(f"Error while extracting text/images: {e}")


def show_menu():
    print_header("PDF TOOLS AUTOMATION", "Fast terminal PDF workflow")
    options = [
        ("1", "Merge PDFs"),
        ("2", "Split PDF Pages"),
        ("3", "Compress PDF"),
        ("4", "Extract Images and Text"),
        ("5", "Exit"),
    ]
    for key, label in options:
        badge_color = RED if label == "Exit" else BLUE
        badge = style(f" {key} ", BOLD, badge_color)
        print(f"  {badge}  {label}")
    print()
    print(style(hr(), DIM))


def main():
    create_output_folder()

    while True:
        show_menu()

        choice = ask_choice("Enter your choice:")

        if choice == "1":
            merge_pdfs()

        elif choice == "2":
            split_pdf()

        elif choice == "3":
            compress_pdf()

        elif choice == "4":
            extract_images_and_text()

        elif choice == "5":
            print_message("Exiting PDF Tools Automation.", YELLOW)
            break

        else:
            print_error("Invalid choice. Please enter 1, 2, 3, 4, or 5.")


if __name__ == "__main__":
    main()
