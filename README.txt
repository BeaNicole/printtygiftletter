BOOK GIFT  -  how to change things
==================================

TO CHANGE A PICTURE: replace the PNG next to book-gift.html, keep the same name.
    wrapper.png    the wrapping paper
    ribbon.png     the ribbon
    gift.png       the book inside (its shape sets the book's shape)
    myletter.png   the letter in the envelope (tall images are fine)

TO CHANGE THE WORDS: open book-gift.html in a text editor and edit the CONFIG block near the top:
    title      the title shown after the book is opened
    author     optional line under the title
    tagLine1   the big words on the little tag on the ribbon
    tagLine2   optional smaller line under it (e.g. "from Anna")
    stickers   the stickers on the paper ([] = none)
    showLetter false hides the envelope

HOW TO VIEW IT
  * On a website / server: upload book-gift.html and the 4 PNGs to the same folder.
  * On your computer: double-click start.bat (needs Python); it opens http://localhost:8000/book-gift.html
  * Double-clicking book-gift.html directly works too, but the browser blocks wrapper/ribbon/gift.png
    and shows built-in sample pictures instead. The envelope and letter still work.

THE ENVELOPE
  The two envelope photos are built INTO book-gift.html (as embedded data), so there is no file to just
  swap. The originals are in the envelope-source folder:
      envelope-closed.png   envelope-open.png
  To use different envelope photos:
    1. Put your two photos in envelope-source (same names). The open one must show the flap raised and a
       card inside, on a white background.
    2. In envelope-source/build.py, the numbers (card position, hinge line y=406, flap shape, body edges)
       are tuned for these two photos. For new photos they need adjusting: ask Claude to redo it and
       send the new photos + this zip.
    3. Run:  pip install pillow numpy scipy opencv-python
             python build.py
             python patch.py
       (run from inside envelope-source; patch.py rewrites ../book-gift.html)
  (patch.py starts from envelope-source/book-gift.original.html, the page before the new envelope.)
