from download.download_main import download_main
from download.clean_subsidies import clean_subsidies_folder
from parser_pdf.parser_main import parser_main
from classifier.predict_registry import predict_main
import pandas as pd
from send_email import main_send_email
def main():
    # a = download_main()
    # clean_subsidies_folder()
    # predict_main(a)
    # parser_main(a)
    # predict_main(a)
    # df = pd.read_excel("Реестр отборов_classified.xlsx")
    # pdf_path = 'subsidies/22-0540-62294-1-0023.pdf'
    # df = parse_pdf_requirements(pdf_path, df)
    # print(df)
    # df.to_excel('db.xlsx', index=False)
    db = pd.read_excel("db.xlsx").head(5)
    main_send_email(db)
if __name__ == "__main__":
    main()