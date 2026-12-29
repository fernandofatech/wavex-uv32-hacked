---
title: Test status
description: What was tested on a real UV-32 in the Hacked Edition, what is still beta and the CI status.
nav: versoes
banner: duo
kicker: Transparency
---
# Test status

What each version has been through. "On a radio" means a UV-32 flashed over the cable with `tools/wx.py`.

| Version | Base | How it was tested |
| --- | --- | --- |
| hx4 (hx-9.2.2) | WaveX 9.0 | <span class="selo ok">yes, on a radio</span> |
| hx3 (hx-9.2.1) | WaveX 9.0 | <span class="selo ok">yes, on a radio</span> |
| hx2 (hx-9.1.1) | WaveX 9.0 | <span class="selo ok">yes, on a radio</span> |
| hx1 (hx-9.0.1) | WaveX 9.0 | <span class="selo ok">yes, on a radio</span> |

## Site tools {#ferramentas}

| Tool | State |
| --- | --- |
| Browser installer (backup, install, voice, Studio) | <span class="selo ok">tested on a radio</span> |
| Channel editor: read, edit, export | tested on a computer (Node tests against `wx.py`) |
| Channel editor: write to the radio | <span class="selo ok">tested on a radio</span> (the same path as `wx.py channels`) |
| Satellites: work out and write to the radio | <span class="selo ok">tested on a radio</span> (the page's image, written with the same routine, read back identical) |

## CI {#ci}

Every push to the `hacked` branch builds the firmware and publishes the site. The badges below come straight from GitHub Actions.

<div class="selos-ci"><a href="https://github.com/fernandofatech/wavex-uv32-hacked/actions/workflows/build.yml"><img src="https://github.com/fernandofatech/wavex-uv32-hacked/actions/workflows/build.yml/badge.svg?branch=hacked" alt="Build" width="120" height="20" loading="lazy"></a><a href="https://github.com/fernandofatech/wavex-uv32-hacked/actions/workflows/pages.yml"><img src="https://github.com/fernandofatech/wavex-uv32-hacked/actions/workflows/pages.yml/badge.svg?branch=hacked" alt="Pages" width="120" height="20" loading="lazy"></a></div>

Found a problem? Open an [issue](https://github.com/fernandofatech/wavex-uv32-hacked/issues) with the version shown in Settings.
