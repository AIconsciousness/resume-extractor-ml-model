
import sys, json
from extractor import cli_extract

def main():
    if len(sys.argv) < 2:
        print("Usage: python test_on_sample.py <path_to_resume.pdf/docx/txt>")
        sys.exit(1)
    path = sys.argv[1]
    data = cli_extract(path)
    print(json.dumps(data, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
