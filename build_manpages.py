# To my such immense shame this script is written in python and not in J
# I am still so severely lacking.

import os
import re
import time
import requests
from bs4 import BeautifulSoup, Comment
from bs4.element import NavigableString

NUVOC_URL = "https://code.jsoftware.com/wiki/NuVoc"
BASE = "https://code.jsoftware.com"
PATTERN = r'href="(/wiki/Vocabulary/[^"#]+)(?:#[^"]*)?"'

URLS_FILE = "links.txt"
HTML_DIR = "html"
MAN_DIR = "man1"

os.makedirs(HTML_DIR, exist_ok=True)
os.makedirs(MAN_DIR, exist_ok=True)

session = requests.Session()
session.headers.update(
    {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/122.0.0.0 Safari/537.36"
        ),
        "Accept-Language": "en-US,en;q=0.9",
    }
)


def download_html(url, h_path):
    print(f"Downloading {url} to {h_path}")
    for _ in range(3):
        try:
            resp = session.get(url, timeout=20)
            resp.raise_for_status()
            with open(h_path, "w", encoding="utf-8") as f:
                f.write(resp.text)
            time.sleep(0.5)
            return True
        except Exception as e:
            print(f"Error downloading {url}: {e}")
            time.sleep(2)
    return False


def parse_html_to_manpage(h_path, m_path, b_name):
    with open(h_path, "r", encoding="utf-8") as f:
        html = f.read()

    soup = BeautifulSoup(html, "html.parser")
    content = soup.select_one("div#mw-content-text div.mw-parser-output")
    if not content:
        print(f"Could not find main content in {h_path}")
        return

    # Remove navigation
    for a in content.find_all("a"):
        text = a.get_text(strip=True)
        if text in [
            ">>",
            "<<",
            "Down to: Dyad",
            "Down to: Monad",
            "Back to: Vocabulary",
            "Thru to: Dictionary",
            "WHY IS THIS IMPORTANT?",
        ]:
            a.decompose()

    # Remove empty smalls that might have contained the nav links
    for small in content.find_all("small"):
        if not small.get_text(strip=True):
            small.decompose()

    out = []

    title = f"Vocabulary/{b_name}"
    out.append("'\\\" t\n")
    out.append(f'.TH {title} 1 "NuVoc"\n')

    def process_node(node):
        if hasattr(node, "decompose") and not node.parent:
            return ""

        if isinstance(node, Comment):
            return ""

        if isinstance(node, NavigableString):
            return str(node)

        tag = node.name
        if tag == "br":
            return "\n"

        elif tag == "hr":
            return "\n--------------------------------------------------------------------\n"

        elif tag == "h3":
            headline = node.select_one("span.mw-headline")
            if headline:
                text = headline.get_text(strip=True)
                return f"\n.SH {text}\n\n"
            return f"\n.SH {node.get_text(strip=True)}\n\n"

        elif tag == "div" and ("mw-highlight" in node.get("class", [])):
            pre = node.select_one("pre")
            if pre:
                text = pre.get_text()
                # Ensure no trailing newlines in the text block itself inside the RE
                text = text.rstrip("\n")
                return f"\n.RS\n.nf\n{text}\n.fi\n.RE\n\n"
            return node.get_text()

        elif tag == "pre":
            text = node.get_text().rstrip("\n")
            return f"\n.RS\n.nf\n{text}\n.fi\n.RE\n\n"

        elif tag == "p":
            span = node.select_one("span[id]")
            if span and span.get("id", "").lower() in ["monadic", "dyadic"]:
                text = span["id"].upper()
                return f"\n.SH {text}\n"

            text = "".join(process_node(c) for c in node.children)
            return f"{text}\n\n"

        elif tag == "table":
            trs = node.find_all("tr")
            if not trs:
                return ""

            # Non uniform tables are the bane of my life
            out_tbl = ["\n.TS", "allbox;"]
            max_cols = 0
            for tr in trs:
                cols = 0
                for td in tr.find_all(["td", "th"]):
                    val = "".join(c for c in str(td.get("colspan", "1")) if c.isdigit())
                    cols += int(val) if val else 1
                max_cols = max(max_cols, cols)
            max_rows = len(trs)

            if max_cols == 0 or max_rows == 0:
                return ""

            grid_char = [["l" for _ in range(max_cols)] for _ in range(max_rows)]
            grid_text = [[None for _ in range(max_cols)] for _ in range(max_rows)]

            for r, tr in enumerate(trs):
                col = 0
                for td in tr.find_all(["td", "th"]):
                    while col < max_cols and grid_text[r][col] is not None:
                        col += 1
                    if col >= max_cols:
                        break

                    r_val = "".join(
                        c for c in str(td.get("rowspan", "1")) if c.isdigit()
                    )
                    c_val = "".join(
                        c for c in str(td.get("colspan", "1")) if c.isdigit()
                    )
                    rowspan = int(r_val) if r_val else 1
                    colspan = int(c_val) if c_val else 1

                    cell_text = "".join(process_node(c) for c in td.children).strip()
                    cell_text = cell_text.replace("\t", " ")
                    if "\n" in cell_text or len(cell_text) >= 40:  # HACK
                        cell_text = "T{\n" + cell_text + "\nT}"

                    grid_text[r][col] = cell_text

                    for dr in range(rowspan):
                        for dc in range(colspan):
                            if r + dr < max_rows and col + dc < max_cols:
                                if dr == 0 and dc == 0:
                                    grid_char[r + dr][col + dc] = "l"
                                elif dr == 0 and dc > 0:
                                    grid_char[r + dr][col + dc] = "s"
                                else:
                                    grid_char[r + dr][col + dc] = "^"

                                if not (dr == 0 and dc == 0):
                                    grid_text[r + dr][col + dc] = "OMIT"

                    col += colspan

            fmt_lines = [" ".join(grid_char[r]) for r in range(max_rows)]
            if fmt_lines:
                out_tbl.append(",\n".join(fmt_lines) + ".")

            for r in range(max_rows):
                row_data = []
                for c in range(max_cols):
                    if grid_char[r][c] == "s":
                        continue

                    if grid_text[r][c] is None or grid_text[r][c] == "OMIT":
                        row_data.append("")
                    else:
                        row_data.append(grid_text[r][c])

                if any(x for x in row_data):
                    out_tbl.append("\t".join(row_data))
                else:
                    # just empty tabs matching table width
                    out_tbl.append("\t" * max(0, len(row_data) - 1))

            out_tbl.append(".TE\n")
            return "\n".join(out_tbl) + "\n"

        elif tag == "small":
            text = "".join(process_node(c) for c in node.children).strip()
            if text:
                return f"({text})"
            return ""

        else:
            return "".join(process_node(c) for c in getattr(node, "children", []))

    for child in content.children:
        if hasattr(child, "decompose") and not child.parent:
            continue
        text = process_node(child)
        if text:
            out.append(text)

    final_text = "".join(out)
    final_text = final_text.replace("\xa0", " ")
    final_text = final_text.replace(" --)", ")")

    # Clean up excess newlines
    final_text = re.sub(r"\n{3,}", "\n\n", final_text)

    with open(m_path, "w", encoding="utf-8") as f:
        f.write(final_text.strip() + "\n")


if __name__ == "__main__":
    base_resp = session.get(NUVOC_URL, timeout=20)
    base_resp.raise_for_status()
    matches = re.findall(PATTERN, base_resp.text)

    urls = sorted({BASE + m for m in matches})

    for u in urls:
        base_name = u.split("/")[-1]
        html_path = os.path.join(HTML_DIR, f"{base_name}.html")
        man_path = os.path.join(MAN_DIR, f"{base_name}.1")

        if not os.path.exists(html_path):
            success = download_html(u, html_path)
            if not success:
                print(f"Failed to fetch {u}")
                continue

        print(f"Generating {man_path}")
        parse_html_to_manpage(html_path, man_path, base_name)
