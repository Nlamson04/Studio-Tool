# FX Designer Studio MIT License

[Tiếng Việt](MIT.vi.md) · **English**　|　[License file](../LICENSE.md) · [English README](../README.md)

This page explains the license for Studio's source code and shows how it applies to common distribution scenarios. The [license file that ships with the project](../LICENSE.md) contains the governing terms. The examples below add no conditions.

## MIT License

Copyright (c) 2026 FX Designer Studio contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

## Applying the license

| Scenario | Practical guidance |
| --- | --- |
| Using Studio in a game development team | MIT permits use and modification, including commercial work. Keep the license with copies of the software. |
| Forking Studio and changing the interface | Retain the original copyright and permission notices. You may document your own changes separately. |
| Shipping a substantial portion of Studio code in a paid product | Include the original notices in the distribution. One practical approach is to ship the complete license in a third-party notices folder. |
| Bundling Blender, FFmpeg, ComfyUI or model files | Review the terms for each component before bundling it. Studio's MIT grant covers only the software within its scope. |
| Selling or delivering exported images, audio, GLB files or video | Check the rights associated with references, recordings, models and other inputs. Exporting a file from Studio alone does not determine its commercial usage rights. |

## Before sharing a build

1. **Identify the deliverables.** Studio source code, bundled tools, model weights and finished assets may have different terms.
2. **Identify sources and versions.** Use the [dependency list](SOURCES.md), [engine commits](engine-versions.json) and [download manifest](../installer/sources.json) to locate the release or model card corresponding to the version you used.
3. **Keep required notices.** For Studio code, a simple approach is to ship [LICENSE.md](../LICENSE.md). For other components, retain the notices and meet the obligations specified by their respective licenses.
4. **Inspect the export.** A complete ZIP can contain prompts, filenames or logs. Review personal information, credentials and client materials before sharing.

## Frequently asked questions

**Do I have to publish modified source code?**

This MIT license does not require publishing modified source. The notice condition still applies to copies or substantial portions of the software. Review any additional components that you ship.

**Do I owe Studio royalties for selling a copy?**

The MIT license grants permission free of charge for the software it covers, including permission to sell copies. Separate services and resources may have their own costs.

**Does Studio guarantee that every model runs or every result is suitable for commercial release?**

The software is provided as is. Test your hardware and review the rights to your content before release.

[MIT at the Open Source Initiative](https://opensource.org/license/mit) · [GitHub license detection](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/licensing-a-repository#detecting-a-license) · [Tiếng Việt](MIT.vi.md)
