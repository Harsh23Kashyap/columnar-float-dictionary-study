# Third-party notices

## Unslop (design review method)
The site's design review used the Unslop skill and its signs list (references/signs.md) by Damir Sokolovsky (https://x.com/heydamir, https://heydamir.design/unslop), commit 620163e, licensed under CC BY 4.0 (https://creativecommons.org/licenses/by/4.0/). No Unslop text is copied into the site; website/UNSLOP_REVIEW.md records the signs checked.

## Paper code
"An Empirical Evaluation of Columnar Storage Formats" artifact repositories: EvaluationOfColumnarFormats (commit 4ccb020) and OpenFormat-Public (commit 49a9ec7), MIT License, copyright 2023 Xinyu Zeng, Yulong Hui, Jiahong Shen. The default settings files were read from them; the writer used here is our own code on pyarrow.

## Site build tools
Vite and TypeScript (website/package.json devDependencies), MIT and Apache 2.0 licenses, used at build time only.

## Python packages
pyarrow 18.1.0 (Apache License 2.0), numpy 2.1.3 (BSD 3-Clause) and pytest 8.3.4 (MIT), pinned in environment/uv.lock and installed by uv. None of their code is copied here.
