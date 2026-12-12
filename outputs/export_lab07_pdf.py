from pathlib import Path

import win32com.client


root = Path(__file__).resolve().parents[1]
docx = root / 'submissions/lab07/01_实验报告/实验报告_何嘉欣_2410311411.docx'
pdf = root / 'submissions/lab07/01_实验报告/实验报告_何嘉欣_2410311411.pdf'
word = None
document = None
try:
    word = win32com.client.DispatchEx('Word.Application')
    word.Visible = False
    word.DisplayAlerts = 0
    document = word.Documents.Open(
        str(docx), ConfirmConversions=False, ReadOnly=True, AddToRecentFiles=False
    )
    document.ExportAsFixedFormat(
        OutputFileName=str(pdf),
        ExportFormat=17,
        OpenAfterExport=False,
        OptimizeFor=0,
        Range=0,
        Item=0,
        IncludeDocProps=True,
        KeepIRM=True,
        CreateBookmarks=0,
        DocStructureTags=True,
        BitmapMissingFonts=True,
        UseISO19005_1=False,
    )
    print('EXPORTED', pdf)
finally:
    if document is not None:
        document.Close(False)
    if word is not None:
        word.Quit()
