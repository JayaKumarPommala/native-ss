"""Build the SS-only static source reader; no external runtime dependencies."""
from pathlib import Path
import argparse,shutil
from accuracy import build_accuracy
def main():
    p=argparse.ArgumentParser();p.add_argument('--output',default='_site');args=p.parse_args()
    out=Path(args.output);out.mkdir(parents=True,exist_ok=True);(out/'data').mkdir(exist_ok=True)
    shutil.copyfile(Path(__file__).with_name('style.css'),out/'style.css')
    content=build_accuracy(out)
    (out/'index.html').write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Native Sūrya Siddhānta</title><link rel="stylesheet" href="style.css"></head><body><header><div class="wrap"><nav><a href="https://github.com/JayaKumarPommala/native-ss/tree/feature/native-ss-engine-optimization">GitHub repository</a></nav><div class="hero"><h1>Native Sūrya Siddhānta</h1><p>SS-ACCURACY-10 · Source ledger and Sanskrit chapter reader</p></div></div></header><main class="wrap">{content}</main><footer class="wrap">500 verse records · 14 chapters</footer></body></html>',encoding='utf-8')
    assert len(list(out.glob('ss-chapter-*.html')))==14
if __name__=='__main__':main()
