jfconv-scripts: Simplified/Traditional Chinese Converter
==========

How To Use
----------


Download the **recommended pruned models** from the
[models-v4 release](https://github.com/hiroshi-manabe/jfconv-scripts/releases/tag/models-v4)
and place both files next to the conversion scripts.

- [fanti.bin](https://github.com/hiroshi-manabe/jfconv-scripts/releases/download/models-v4/fanti.bin) for Traditional Chinese output
- [jianti.bin](https://github.com/hiroshi-manabe/jfconv-scripts/releases/download/models-v4/jianti.bin) for Simplified Chinese output
- [SHA256SUMS](https://github.com/hiroshi-manabe/jfconv-scripts/releases/download/models-v4/SHA256SUMS) to verify the downloads with `shasum -a 256 -c SHA256SUMS`

These are the pruned models used by the hosted converter.

### Older versions

- [models-v3 release](https://github.com/hiroshi-manabe/jfconv-scripts/releases/tag/models-v3) ([fanti.bin](https://github.com/hiroshi-manabe/jfconv-scripts/releases/download/models-v3/fanti.bin), [jianti.bin](https://github.com/hiroshi-manabe/jfconv-scripts/releases/download/models-v3/jianti.bin), [SHA256SUMS](https://github.com/hiroshi-manabe/jfconv-scripts/releases/download/models-v3/SHA256SUMS))
- [models-v2 release](https://github.com/hiroshi-manabe/jfconv-scripts/releases/tag/models-v2)

- [Original unpruned fanti.bin on Google Drive](https://drive.google.com/file/d/18lF4lrxtWFACRJdEiZDkBIokoKmJQQfM/view)
- [Original unpruned jianti.bin on Google Drive](https://drive.google.com/file/d/1Mj-7-8ib1AIt8pPPLCayLJPhqKxJ9XXH/view)

### Train and prune your own models

Install [KenLM](https://github.com/kpu/kenlm) with the `lmplz` and
`build_binary` tools, plus Python 3. Prepare UTF-8 training text with one
sentence or line per record. This example builds a character-level Simplified
Chinese model from `jianti.txt`:

```sh
perl -Mutf8 -CSD -ne 'chomp; tr/ /\x{e000}/; print join(" ", split(//)), "\n"' jianti.txt > jianti_space.txt
lmplz -o 4 --prune 0 5 10 15 < jianti_space.txt > jianti.arpa
python3 prune_4grams.py fanjian_all.txt jianti.arpa jianti-pruned.arpa
build_binary jianti-pruned.arpa jianti.bin
```

For Traditional Chinese output, use a Traditional Chinese corpus and
`jianfan_all.txt`, and name the binary `fanti.bin`. Keep the unpruned ARPA
so you can regenerate the smaller model if the mapping list changes.

The script protects every output character from each one-to-many mapping.
It removes only 4-grams that contain none of those characters and keeps
`<unk>` entries and all lower-order probabilities and backoff weights.
Use the mapping list that the converter will use at runtime. Before replacing
an existing model, build a binary from the unpruned ARPA as well and compare
both binaries on representative inputs, especially ambiguous conversions.
The amount of space saved depends on the corpus and mappings.

Now you can perform conversion:

    $ echo "干燥 干部 干涉" | ./jianfan.sh
    乾燥 幹部 干涉

    $ echo "乾燥 乾坤" | ./fanjian.sh
    干燥 乾坤

The results may vary depending on the corpora.
