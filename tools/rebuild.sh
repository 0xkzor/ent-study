set -e
cd "$(dirname "$0")/.."
export PYTHONIOENCODING=utf-8
python tools/make_fixes.py
python tools/build_book.py
python tools/post_fixes.py >/dev/null
python tools/autocorrect.py
python tools/unlabel.py
PF_LAST=1 python tools/post_fixes.py
python tools/make_docs.py
echo REBUILD DONE
