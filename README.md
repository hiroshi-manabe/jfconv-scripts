jfconv-scripts: Simplified/Traditional Chinese Converter
==========

How To Use
----------


Download the **recommended pruned models** from the
[models-v2 release](https://github.com/hiroshi-manabe/jfconv-scripts/releases/tag/models-v2)
and place both files next to the conversion scripts.

- [fanti.bin](https://github.com/hiroshi-manabe/jfconv-scripts/releases/download/models-v2/fanti.bin) for Traditional Chinese output
- [jianti.bin](https://github.com/hiroshi-manabe/jfconv-scripts/releases/download/models-v2/jianti.bin) for Simplified Chinese output
- [SHA256SUMS](https://github.com/hiroshi-manabe/jfconv-scripts/releases/download/models-v2/SHA256SUMS) to verify the downloads with `shasum -a 256 -c SHA256SUMS`

The pruned models are about 26% smaller combined. The original models remain
available on Google Drive:

- [Original fanti.bin](https://drive.google.com/file/d/18lF4lrxtWFACRJdEiZDkBIokoKmJQQfM/view)
- [Original jianti.bin](https://drive.google.com/file/d/1Mj-7-8ib1AIt8pPPLCayLJPhqKxJ9XXH/view)

Alternately, you can build your own language models.

Install KenLM on your system and prepare Chinese corpora in simplified and traditional Chinese. (ex. jianti.txt, fanti.txt)

Then build the language models (names must be jianti.bin and fanti.bin):

    $ perl -Mutf8 -CSD -F/\\t/ -nale 'tr/ /\x{e000}/; print join(" ", split(//, $_))' jianti.txt > jianti_space.txt
    $ lmplz -o4 --prune 0 5 10 15 < jianti_space.txt > jianti.arpa
    $ build_binary jianti.arpa jianti.bin


Now you can perform conversion:

    $ echo "干燥 干部 干涉" | ./jianfan.sh
    乾燥 幹部 干涉

    $ echo "乾燥 乾坤" | ./fanjian.sh
    干燥 乾坤

The results may vary depending on the corpora.
