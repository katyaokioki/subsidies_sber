from download.download_main import download_main
from parser_pdf.parser_main import parser_main
from classifier.predict_registry import predict_main

def main():
    download_main()
    parser_main()
    predict_main()
    

if __name__ == "__main__":
    main()