# Caption Editing Rules

Apply these rules to every subtitle file under this directory.

## Generated language-specific files

- Edit the bilingual source file (for example, `lecture01/lec01.srt`) as the source of truth. The repository workflow generates sibling files named `<lecture>.en.srt` and `<lecture>.zh.srt` whenever a bilingual source changes.
- Do not edit generated `.en.srt` or `.zh.srt` files by hand; update the bilingual source and let the workflow regenerate and overwrite both outputs with the latest source contents on each run.
- The splitter scans this directory recursively, so adding a bilingual source such as `lecture02/lec02.srt` automatically adds its English and Chinese outputs.

## Numbered network layers

- In Chinese, spell out the layer number with a Chinese numeral and include the ordinal prefix: `第一层`、`第二层`、`第三层`，and so on. Do not use Arabic numerals (`第 1 层`) or omit `第` (`二层报头`).
- In English, capitalize `Layer` and use Arabic numerals: `Layer 1`, `Layer 2`, and so on. Do not write `layer 1` or spell out the number (`Layer one`).
- In English lists and ranges, keep the same form, for example `Layer 1, Layer 2, and Layer 3` and `Layer 4 through Layer 7`. In Chinese, write `第一层、第二层和第三层` and `第四层到第七层`.

## Chinese spacing and proper names

- In Chinese subtitles, put a space at every boundary between Chinese text and Latin letters or Arabic numerals. This includes English words and abbreviations: write `路由器 9` and `鲍勃也是 CEO`, not `路由器9` or `鲍勃也是CEO`. Keep the spacing clear in lists too: `路由器 2、5 和 9`.
- Personal names, place names, and other proper names may retain their original spelling instead of being transliterated or translated (for example, `Alice` and `Bob`). Choose a form that reads clearly and use it consistently throughout the subtitle file.
